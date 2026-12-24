// ---- System notes ----
// PixelBlockModels.cs
//   Blocks MODELLED IN BLENDER (PixelLook.blockModel: Treasure, Meteor, Great Oak): the mesh and textures live in Assets/Resources/BlockModels, made by the
//   scripts in tools/block-models (its README says how to change one or add another).
//   * Files per model: <Name>.bytes (mesh + its rigid PARTS, format 'PBM1', written by common.py export()), <Name>_Color, _Normal, _Mask (metal in red,
//     smoothness in alpha) and _Glow (optional: what shines, lava / gold). Editor/PixelBlockModelImport.cs gives the pictures the right import settings.
//   * A model is made of rigid parts that MOVE AS THE BLOCK IS HIT (damage 0..1 = hits / hits needed): the chest's lid swings open on its gold, the meteor's
//     plates lift off its lava, the oak splits into wedges. MeshAt(model, damage) = a shared mesh in that state (husks, pictures: a few fixed states, cached);
//     PixelBlockModelLive (on the cube) moves its own copy smoothly to every new damage with a little spring.
//   * PixelClicker uses it in MeshFor / MaterialForTier / ApplyLookTexture / SetLiveDamage. Has(look) is false when the look names no model or its files are missing:
//     the look's older settings (chestTexture, meteorTexture, jagged...) then draw the block as before, so they stay in the look on purpose.
//   * Every mesh keeps the plain cube's bounds: sizes worked out from the mesh, the hit box and the husk's box stay those of the cube.
//   * Shader variants (normal map, metal map, emission) are kept in builds by Editor/PixelShaderKeepAlive.cs.
// ---------------------------------------------------
using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>The blocks modelled in Blender: loads their meshes and textures and moves their parts as the block takes damage.</summary>
public static class PixelBlockModels
{
    private const string Folder = "BlockModels/";
    private const int States = 16;               // shared meshes are made for damages in steps of 1/16

    private static readonly Dictionary<int, Model> models = new Dictionary<int, Model>();

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetStatics() { models.Clear(); }

    /// <summary>One rigid piece: from damage 'start' to 'end' it turns 'angle' degrees round 'axis' through 'pivot' and shifts by 'move'.</summary>
    private struct Part
    {
        public Vector3 pivot, move, axis;
        public float angle, start, end;
    }

    /// <summary>A loaded model: the untouched mesh data, its parts, and what was built from it.</summary>
    private class Model
    {
        public bool ok;
        public Vector3[] positions, normals;
        public Vector4[] tangents;
        public Vector2[] uvs;
        public byte[] partOf;
        public int[] triangles;
        public Part[] parts;
        public Matrix4x4[] pose;                                                         // (scratch: each part's place, reused)
        public Texture2D color, normal, mask, glow;
        public readonly Dictionary<long, Mesh> meshes = new Dictionary<long, Mesh>();
        public readonly Dictionary<int, Material> materials = new Dictionary<int, Material>();
    }

    /// <summary>Does this look draw a Blender model whose files are there?</summary>
    public static bool Has(PixelLook look) => look != null && look.blockModel != PixelLook.BlockModel.None && Get(look.blockModel).ok;

    private static Model Get(PixelLook.BlockModel which)
    {
        if (models.TryGetValue((int)which, out Model m)) return m;
        m = new Model();
        models[(int)which] = m;
        TextAsset file = Resources.Load<TextAsset>(Folder + which);
        if (file == null) { Debug.LogWarning("PixelBlockModels: Resources/" + Folder + which + ".bytes is missing - copy the whole Assets/Resources folder. The block keeps its old look."); return m; }
        try { Read(m, file.bytes); }
        catch (Exception e) { Debug.LogWarning("PixelBlockModels: could not read " + which + " (" + e.Message + "). The block keeps its old look."); return m; }
        m.color = Resources.Load<Texture2D>(Folder + which + "_Color");
        m.normal = Resources.Load<Texture2D>(Folder + which + "_Normal");
        m.mask = Resources.Load<Texture2D>(Folder + which + "_Mask");
        m.glow = Resources.Load<Texture2D>(Folder + which + "_Glow");
        m.ok = m.color != null;
        return m;
    }

    /// <summary>The 'PBM1' file (tools/block-models/common.py export): counts, then packed positions, normals, tangents, uvs, part numbers, triangles and the parts.</summary>
    private static void Read(Model m, byte[] d)
    {
        if (d.Length < 16 || d[0] != 'P' || d[1] != 'B' || d[2] != 'M' || d[3] != '1') throw new FormatException("not a PBM1 file");
        int n = BitConverter.ToInt32(d, 4), corners = BitConverter.ToInt32(d, 8), parts = BitConverter.ToInt32(d, 12), at = 16;
        float Short() { float v = BitConverter.ToInt16(d, at) / 32767f; at += 2; return v; }
        float Float() { float v = BitConverter.ToSingle(d, at); at += 4; return v; }
        Vector3 Three() => new Vector3(Short(), Short(), Short());
        Vector3 ThreeFloats() => new Vector3(Float(), Float(), Float());

        m.positions = new Vector3[n]; m.normals = new Vector3[n]; m.tangents = new Vector4[n]; m.uvs = new Vector2[n]; m.partOf = new byte[n]; m.triangles = new int[corners];
        for (int i = 0; i < n; i++) m.positions[i] = Three();
        for (int i = 0; i < n; i++) m.normals[i] = Three();
        for (int i = 0; i < n; i++) m.tangents[i] = new Vector4(Short(), Short(), Short(), Short() < 0f ? -1f : 1f);
        for (int i = 0; i < n; i++) { m.uvs[i] = new Vector2(BitConverter.ToUInt16(d, at) / 65535f, BitConverter.ToUInt16(d, at + 2) / 65535f); at += 4; }
        Buffer.BlockCopy(d, at, m.partOf, 0, n); at += n;
        for (int i = 0; i < corners; i++) { m.triangles[i] = BitConverter.ToUInt16(d, at); at += 2; }
        m.parts = new Part[parts];
        for (int i = 0; i < parts; i++)
            m.parts[i] = new Part { pivot = ThreeFloats(), move = ThreeFloats(), axis = ThreeFloats(), angle = Float(), start = Float(), end = Float() };
        m.pose = new Matrix4x4[parts];
    }

    /// <summary>Where the parts stand at this damage, written into the arrays (positions sized to the game's cube).</summary>
    private static void Pose(Model m, float damage, Bounds cube, Vector3[] positions, Vector3[] normals, Vector4[] tangents)
    {
        for (int i = 0; i < m.parts.Length; i++)
        {
            Part p = m.parts[i];
            float k = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(p.start, p.end, damage));
            m.pose[i] = Matrix4x4.TRS(p.pivot + p.move * k, Quaternion.AngleAxis(p.angle * k, p.axis), Vector3.one) * Matrix4x4.Translate(-p.pivot);
        }
        Vector3 size = cube.size, centre = cube.center;
        for (int i = 0; i < positions.Length; i++)
        {
            Matrix4x4 t = m.pose[m.partOf[i]];
            positions[i] = Vector3.Scale(t.MultiplyPoint3x4(m.positions[i]), size) + centre;
            normals[i] = t.MultiplyVector(m.normals[i]);
            Vector4 tan = m.tangents[i];
            Vector3 dir = t.MultiplyVector(new Vector3(tan.x, tan.y, tan.z));
            tangents[i] = new Vector4(dir.x, dir.y, dir.z, tan.w);
        }
    }

    /// <summary>A new mesh of this model at 'damage' (0 = whole, 1 = about to break).</summary>
    private static Mesh Build(Model m, string name, float damage, Bounds cube)
    {
        int n = m.positions.Length;
        Vector3[] p = new Vector3[n], nor = new Vector3[n];
        Vector4[] t = new Vector4[n];
        Pose(m, damage, cube, p, nor, t);
        Mesh mesh = new Mesh { name = name };
        mesh.SetVertices(p);
        mesh.SetNormals(nor);
        mesh.SetTangents(t);
        mesh.SetUVs(0, m.uvs);
        mesh.SetTriangles(m.triangles, 0, false);
        mesh.bounds = cube;
        return mesh;
    }

    /// <summary>The shared mesh of a model at (about) this damage; built once per state. 'cube' = the plain cube mesh it stands in for.</summary>
    public static Mesh MeshAt(PixelLook.BlockModel which, float damage, Mesh cube)
    {
        Model m = Get(which);
        if (!m.ok || cube == null) return cube;
        int state = Mathf.RoundToInt(Mathf.Clamp01(damage) * States);
        long key = ((long)PixelObjectId.Of(cube) << 8) + state;
        if (m.meshes.TryGetValue(key, out Mesh made) && made != null) return made;
        made = Build(m, "Block Model " + which + " " + state, state / (float)States, cube.bounds);
        m.meshes[key] = made;
        return made;
    }

    /// <summary>The model's material: a copy of the game's pixel material with the model's colour, normal, metal / smoothness and glow pictures.</summary>
    public static Material MaterialFor(PixelLook.BlockModel which, Material source)
    {
        Model m = Get(which);
        if (!m.ok || source == null) return source;
        int key = PixelObjectId.Of(source);
        if (m.materials.TryGetValue(key, out Material made) && made != null) return made;
        made = new Material(source) { name = source.name + " (" + which + ")" };
        Apply(made, m.color, m.normal, m.mask, m.glow);
        m.materials[key] = made;
        return made;
    }

    /// <summary>Puts a model's pictures on a material and switches on what they need (also used by the Editor script that keeps these shader variants in builds).</summary>
    public static void Apply(Material mat, Texture2D color, Texture2D normal, Texture2D mask, Texture2D glow)
    {
        void Tex(string property, Texture2D tex) { if (tex != null && mat.HasProperty(property)) mat.SetTexture(property, tex); }
        void Num(string property, float v) { if (mat.HasProperty(property)) mat.SetFloat(property, v); }

        Tex("_BaseMap", color); Tex("_MainTex", color);
        // A normal map imported as an ordinary (sRGB) picture would light the block wrongly: better none (Editor/PixelBlockModelImport.cs sets it right).
        if (normal != null && !UnityEngine.Experimental.Rendering.GraphicsFormatUtility.IsSRGBFormat(normal.graphicsFormat))
        {
            Tex("_BumpMap", normal);
            Num("_BumpScale", 1f);
            mat.EnableKeyword("_NORMALMAP");
        }
        if (mask != null)
        {
            Tex("_MetallicGlossMap", mask);
            Num("_Smoothness", 1f); Num("_GlossMapScale", 1f);   // (the picture's own smoothness, unscaled: URP / built-in)
            Num("_Metallic", 1f);
            mat.EnableKeyword("_METALLICSPECGLOSSMAP");          // URP
            mat.EnableKeyword("_METALLICGLOSSMAP");              // built-in Standard
        }
        if (glow != null)
        {
            Tex("_EmissionMap", glow);
            if (mat.HasProperty("_EmissionColor")) mat.SetColor("_EmissionColor", Color.white);
            mat.EnableKeyword("_EMISSION");
            mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
        }
    }

    /// <summary>The cube's own moving copy of a model (PixelBlockModelLive): the arrays it writes into and the mesh that shows them.</summary>
    public class Moving
    {
        private readonly Model model;
        private readonly Vector3[] positions, normals;
        private readonly Vector4[] tangents;
        private readonly Bounds cube;
        public readonly Mesh Mesh;

        public Moving(PixelLook.BlockModel which, Mesh cubeMesh)
        {
            model = Get(which);
            cube = cubeMesh.bounds;
            Mesh = Build(model, "Live Block Model " + which, 0f, cube);
            Mesh.MarkDynamic();
            int n = model.positions.Length;
            positions = new Vector3[n]; normals = new Vector3[n]; tangents = new Vector4[n];
        }

        public void SetDamage(float damage)
        {
            Pose(model, damage, cube, positions, normals, tangents);
            Mesh.SetVertices(positions);
            Mesh.SetNormals(normals);
            Mesh.SetTangents(tangents);
            Mesh.bounds = cube;
        }
    }
}

/// <summary>
/// Sits on the cube while it shows a Blender model that has been hit: every hit gives a new target damage and the parts spring there
/// (a little past it and back), so the lid claps up and the plates jolt apart. Rest() puts it away when the next block appears.
/// </summary>
public class PixelBlockModelLive : MonoBehaviour
{
    [Min(1f)]
    [Tooltip("How hard the parts are pulled to their new place after a hit (higher = snappier).")]
    [SerializeField] private float stiffness = 420f;

    [Min(0f)]
    [Tooltip("How quickly the swing dies down (higher = no overshoot).")]
    [SerializeField] private float damping = 22f;

    private PixelBlockModels.Moving moving;
    private PixelLook.BlockModel shownModel = PixelLook.BlockModel.None;
    private MeshFilter filter;
    private float shown, target, speed;

    /// <summary>The block was hit: move the parts to where they stand at this damage (0..1).</summary>
    public void Hit(PixelLook.BlockModel which, Mesh cube, float damage)
    {
        if (filter == null) filter = GetComponent<MeshFilter>();
        if (filter == null || cube == null) return;
        if (moving == null || shownModel != which)
        {
            if (moving != null) Destroy(moving.Mesh);
            moving = new PixelBlockModels.Moving(which, cube);
            shownModel = which;
        }
        if (!enabled) { shown = 0f; speed = 0f; moving.SetDamage(0f); }   // a fresh block starts whole
        target = Mathf.Clamp01(damage);
        filter.sharedMesh = moving.Mesh;
        enabled = true;
    }

    /// <summary>Stops moving (the cube shows another block now; whoever calls this sets the mesh).</summary>
    public void Rest() { enabled = false; }

    private void Update()
    {
        if (moving == null || (shown == target && speed == 0f)) return;
        float left = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
        while (left > 0f)   // (small steps, so the spring stays calm at a low frame rate)
        {
            float dt = Mathf.Min(left, 0.008f);
            speed += ((target - shown) * stiffness - speed * damping) * dt;
            shown += speed * dt;
            left -= dt;
        }
        if (Mathf.Abs(target - shown) < 0.0005f && Mathf.Abs(speed) < 0.01f) { shown = target; speed = 0f; }
        moving.SetDamage(shown);
    }

    private void OnDestroy()
    {
        if (moving != null) Destroy(moving.Mesh);
    }
}
