// ---- System notes ----
// PixelIntroModel.cs
//   The studio intro's Blender side (PixelStudioIntro uses it): the files in Assets/Resources/IntroModels, made by tools/intro-models (its README says
//   how to change them).
//   * PixelIntroModel.Load: a 'PIM1' model (Alien, Arcade) = named nodes with pivots, one texture atlas per model (<Name>_Color / _Normal / _Mask /
//     _Glow, import settings from Editor/PixelBlockModelImport.cs). Empty nodes mark places (the screen, the bulbs...).
//   * PixelIntroClip: the 'PIA1' performance (Show) = per frame the camera, the pose of named nodes and the points of the bendy tubes (arms, legs,
//     antennae). Markers in seconds say where each scene starts, so the intro can stretch a scene to its own length.
//   * PixelIntroHose: one bendy tube, rebuilt from its three points every frame (no allocations).
//   Everything made (meshes, materials) is added to the caller's 'owned' list, to be destroyed with it.
// ---------------------------------------------------
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

/// <summary>Builds the intro's Blender models out of their .bytes files.</summary>
public static class PixelIntroModel
{
    private const string Folder = "IntroModels/";

    /// <summary>Builds the model's nodes under 'parent' and adds them to 'nodes' by name. False (with a warning) if its file isn't there.</summary>
    public static bool Load(string name, Transform parent, PixelFactoryKit kit, Dictionary<string, Transform> nodes, List<UnityEngine.Object> owned)
    {
        TextAsset file = Resources.Load<TextAsset>(Folder + name);
        if (file == null) { Warn(name, "the file is missing"); return false; }
        Material mat = kit.UniqueMat(Color.white);
        owned.Add(mat);
        Texture2D color = Resources.Load<Texture2D>(Folder + name + "_Color");
        PixelBlockModels.Apply(mat, color, Resources.Load<Texture2D>(Folder + name + "_Normal"),
                               Resources.Load<Texture2D>(Folder + name + "_Mask"), Resources.Load<Texture2D>(Folder + name + "_Glow"));
        try
        {
            using (BinaryReader r = new BinaryReader(new MemoryStream(file.bytes)))
            {
                if (new string(r.ReadChars(4)) != "PIM1") throw new FormatException("not a PIM1 file");
                int count = r.ReadInt32();
                Transform[] made = new Transform[count];
                for (int i = 0; i < count; i++)
                {
                    string nodeName = r.ReadString();
                    int up = r.ReadInt32();
                    Transform t = new GameObject(nodeName).transform;
                    t.SetParent(up >= 0 ? made[up] : parent, false);
                    t.localPosition = ReadVector(r);
                    made[i] = t;
                    nodes[nodeName] = t;
                    int vertices = r.ReadInt32(), corners = r.ReadInt32();
                    if (vertices == 0) continue;
                    Mesh mesh = ReadMesh(r, "Studio Intro " + nodeName, vertices, corners);
                    owned.Add(mesh);
                    t.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
                    t.gameObject.AddComponent<MeshRenderer>().sharedMaterial = mat;
                }
            }
        }
        catch (Exception e) { Warn(name, e.Message); return false; }
        return true;
    }

    public static void Warn(string name, string why) =>
        Debug.LogWarning("Studio intro: could not load Resources/" + Folder + name + " (" + why + ") - copy the whole Assets folder together. The cabinet scene is skipped.");

    private static Vector3 ReadVector(BinaryReader r) => new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());

    private static Mesh ReadMesh(BinaryReader r, string name, int n, int corners)
    {
        float Short() => r.ReadInt16() / 32767f;
        float Unsigned() => r.ReadUInt16() / 65535f;
        Vector3[] positions = new Vector3[n], normals = new Vector3[n];
        Vector4[] tangents = new Vector4[n];
        Vector2[] uvs = new Vector2[n];
        int[] triangles = new int[corners];
        for (int i = 0; i < n; i++) positions[i] = ReadVector(r);
        for (int i = 0; i < n; i++) normals[i] = new Vector3(Short(), Short(), Short());
        for (int i = 0; i < n; i++) tangents[i] = new Vector4(Short(), Short(), Short(), Short() < 0f ? -1f : 1f);
        for (int i = 0; i < n; i++) uvs[i] = new Vector2(Unsigned(), Unsigned());
        for (int i = 0; i < corners; i++) triangles[i] = r.ReadUInt16();
        Mesh mesh = new Mesh { name = name };
        mesh.SetVertices(positions);
        mesh.SetNormals(normals);
        mesh.SetTangents(tangents);
        mesh.SetUVs(0, uvs);
        mesh.SetTriangles(triangles, 0);
        return mesh;
    }
}

/// <summary>The intro's performance: the camera, node poses and tube points, 30 times a second.</summary>
public sealed class PixelIntroClip
{
    /// <summary>One bendy tube: its thickness at both ends, colour and smoothness.</summary>
    public struct Hose { public string name; public float startRadius, endRadius, smooth; public Color color; }

    private const int PoseSize = 10;   // position 3, turn 4, size 3

    private float fps;
    private int frames;
    private readonly Dictionary<string, float> markers = new Dictionary<string, float>();
    private string[] tracks;
    private Vector3[] camera, points;   // camera: place + aim per frame; points: 3 per tube per frame
    private float[] pose;
    private bool[] shown;
    private Transform[] bound;

    public Hose[] Hoses { get; private set; }

    /// <summary>Where a scene (or moment) starts in the performance, in seconds.</summary>
    public float Marker(string name) => markers.TryGetValue(name, out float t) ? t : 0f;

    /// <summary>Loads Resources/IntroModels/Show, or null (with a warning).</summary>
    public static PixelIntroClip Load()
    {
        TextAsset file = Resources.Load<TextAsset>("IntroModels/Show");
        if (file == null) { PixelIntroModel.Warn("Show", "the file is missing"); return null; }
        try
        {
            using (BinaryReader r = new BinaryReader(new MemoryStream(file.bytes))) return Read(r);
        }
        catch (Exception e) { PixelIntroModel.Warn("Show", e.Message); return null; }
    }

    private static PixelIntroClip Read(BinaryReader r)
    {
        if (new string(r.ReadChars(4)) != "PIA1") throw new FormatException("not a PIA1 file");
        PixelIntroClip c = new PixelIntroClip();
        c.frames = r.ReadInt32();
        c.fps = r.ReadSingle();
        int markerCount = r.ReadInt32();
        for (int i = 0; i < markerCount; i++) { string name = r.ReadString(); c.markers[name] = r.ReadSingle(); }
        c.Hoses = new Hose[r.ReadInt32()];
        for (int i = 0; i < c.Hoses.Length; i++)
        {
            Hose h = new Hose { name = r.ReadString(), startRadius = r.ReadSingle(), endRadius = r.ReadSingle() };
            h.color = new Color32(r.ReadByte(), r.ReadByte(), r.ReadByte(), 255);
            h.smooth = r.ReadSingle();
            c.Hoses[i] = h;
        }
        c.tracks = new string[r.ReadInt32()];
        for (int i = 0; i < c.tracks.Length; i++) c.tracks[i] = r.ReadString();

        c.camera = new Vector3[c.frames * 2];
        c.points = new Vector3[c.frames * c.Hoses.Length * 3];
        c.pose = new float[c.frames * c.tracks.Length * PoseSize];
        c.shown = new bool[c.frames * c.tracks.Length];
        Vector3 Three() => new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
        for (int f = 0; f < c.frames; f++)
        {
            c.camera[f * 2] = Three();
            c.camera[f * 2 + 1] = Three();
            for (int i = 0; i < c.Hoses.Length * 3; i++) c.points[f * c.Hoses.Length * 3 + i] = Three();
            for (int i = 0; i < c.tracks.Length; i++)
            {
                int at = (f * c.tracks.Length + i) * PoseSize;
                for (int k = 0; k < PoseSize; k++) c.pose[at + k] = r.ReadSingle();
                c.shown[f * c.tracks.Length + i] = r.ReadByte() != 0;
            }
        }
        return c;
    }

    /// <summary>The nodes the performance moves (by name; names it can't find are left alone).</summary>
    public void Bind(Dictionary<string, Transform> nodes)
    {
        bound = new Transform[tracks.Length];
        for (int i = 0; i < tracks.Length; i++) nodes.TryGetValue(tracks[i], out bound[i]);
    }

    // The two frames either side of time t and how far between them.
    private void At(float t, out int a, out int b, out float k)
    {
        float f = Mathf.Clamp(t * fps, 0f, frames - 1);
        a = (int)f;
        b = Mathf.Min(a + 1, frames - 1);
        k = f - a;
    }

    public void Camera(float t, out Vector3 position, out Vector3 aim)
    {
        At(t, out int a, out int b, out float k);
        position = Vector3.Lerp(camera[a * 2], camera[b * 2], k);
        aim = Vector3.Lerp(camera[a * 2 + 1], camera[b * 2 + 1], k);
    }

    public void HosePoints(int hose, float t, out Vector3 start, out Vector3 middle, out Vector3 end)
    {
        At(t, out int a, out int b, out float k);
        int i = (a * Hoses.Length + hose) * 3, j = (b * Hoses.Length + hose) * 3;
        start = Vector3.Lerp(points[i], points[j], k);
        middle = Vector3.Lerp(points[i + 1], points[j + 1], k);
        end = Vector3.Lerp(points[i + 2], points[j + 2], k);
    }

    /// <summary>Puts every bound node where it is at time t.</summary>
    public void Apply(float t)
    {
        At(t, out int a, out int b, out float k);
        for (int i = 0; i < tracks.Length; i++)
        {
            Transform node = bound[i];
            if (node == null) continue;
            bool on = shown[a * tracks.Length + i];
            if (node.gameObject.activeSelf != on) node.gameObject.SetActive(on);
            if (!on) continue;
            int x = (a * tracks.Length + i) * PoseSize, y = (b * tracks.Length + i) * PoseSize;
            node.localPosition = Vector3.Lerp(Vec(x), Vec(y), k);
            node.localRotation = Quaternion.Slerp(Turn(x + 3), Turn(y + 3), k);
            node.localScale = Vector3.Lerp(Vec(x + 7), Vec(y + 7), k);
        }
    }

    private Vector3 Vec(int at) => new Vector3(pose[at], pose[at + 1], pose[at + 2]);
    private Quaternion Turn(int at) => new Quaternion(pose[at], pose[at + 1], pose[at + 2], pose[at + 3]);
}

/// <summary>A bendy tube through three points (a rubber-hose arm): a curve from 'start' through 'middle' to 'end'.</summary>
public sealed class PixelIntroHose
{
    private const int Rings = 16, Sides = 10;
    private static readonly Vector3 Reference = new Vector3(0.31f, 0.93f, 0.17f);

    private readonly Vector3[] vertices = new Vector3[Rings * Sides], normals = new Vector3[Rings * Sides];
    private readonly float startRadius, endRadius;
    public readonly Mesh Mesh;

    public PixelIntroHose(PixelIntroClip.Hose hose)
    {
        startRadius = hose.startRadius;
        endRadius = hose.endRadius;
        Mesh = new Mesh { name = "Studio Intro " + hose.name };
        Mesh.MarkDynamic();
        int[] triangles = new int[(Rings - 1) * Sides * 6];
        int n = 0;
        for (int i = 0; i < Rings - 1; i++)
            for (int k = 0; k < Sides; k++)
            {
                int a = i * Sides + k, b = i * Sides + (k + 1) % Sides;
                triangles[n++] = a; triangles[n++] = b; triangles[n++] = b + Sides;
                triangles[n++] = a; triangles[n++] = b + Sides; triangles[n++] = a + Sides;
            }
        Mesh.SetVertices(vertices);
        Mesh.SetNormals(normals);
        Mesh.SetTriangles(triangles, 0);
        Mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 6f);   // (it never leaves the alien)
    }

    public void Set(Vector3 start, Vector3 middle, Vector3 end)
    {
        Vector3 control = 2f * middle - (start + end) * 0.5f;
        Vector3 side = Reference;
        for (int i = 0; i < Rings; i++)
        {
            float s = i / (Rings - 1f);
            Vector3 point = (1f - s) * (1f - s) * start + 2f * (1f - s) * s * control + s * s * end;
            Vector3 along = ((1f - s) * (control - start) + s * (end - control)).normalized;
            side = (side - along * Vector3.Dot(side, along)).normalized;   // (carried along the curve, so the tube never twists)
            Vector3 other = Vector3.Cross(along, side);
            float radius = Mathf.Lerp(startRadius, endRadius, s);
            for (int k = 0; k < Sides; k++)
            {
                float a = k * Mathf.PI * 2f / Sides;
                Vector3 outward = side * Mathf.Cos(a) + other * Mathf.Sin(a);
                normals[i * Sides + k] = outward;
                vertices[i * Sides + k] = point + outward * radius;
            }
        }
        Mesh.SetVertices(vertices);
        Mesh.SetNormals(normals);
    }
}
