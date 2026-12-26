// ---- System notes ----
// PixelDeviceModels.cs
//   The placed devices, machines and items as models MADE IN BLENDER (the blocks have PixelBlockModels.cs). The files live in Assets/Resources/DeviceModels, one set per device
//   (Recycler.bytes, Recycler_Color...), made by the recipes in tools/device-models (its README says how to change one or add another).
//   * The code still builds the whole machine out of plain parts, exactly as before: its colliders, sockets, moving parts (lid, doors, lamps, bars) and sizes are the real thing. The LAST line
//     of a build calls Dress(): it hangs the Blender pieces on those parts and makes the plain parts invisible (they keep their size, so everything measured from them stays right).
//     Without the files, or with PixelClicker's 'Use Blender Models' off (also the Look Studio's 'Blender models' box), the plain parts are simply seen again: the old looks are the backup.
//   * A PIECE hangs on the code-built part it names ("" = the device itself) and moves with it. It is stored where it stands on the finished device at its default size; Dress works out the
//     rest, so a recipe needs no numbers from the code. SWAP = the piece takes the place of that part's own mesh (the code can go on hiding, scaling and recolouring it).
//     UNFOLDED = the part is folded up when built (a lid scaled to nothing): the piece is stored as if it had its full size. HOME = stored in the part's own space (a part that stands
//     somewhere else in every build, like the Funnel's cone under the cube). FIT = for machines that come in any size (belts, the elevator, the belt jump): the piece takes the place of EVERY
//     part of that name ("Post", or "Launch Rail|Landing Rail"); a part of another size keeps the piece's ends and stretches its middle, or repeats it along the axes marked in the file.
//   * A machine that is REBUILT (a new length, width or height) calls PixelDeviceModels.ClearParts first (old parts go at once) and Dress again at the end.
//   * What a piece is drawn with: its own pictures; TINT = its pictures times the device's colour (attuned devices, Inspector colours); SEE-THROUGH; or OWN = whatever the code gives that part
//     (a lamp that changes colour: only the shape is new).
//   * keep = parts named in the file that stay as the code made them (a screen, a text, a bar).
//   * Placing ghosts wear the same models, see-through. Materials are shared per device: per-object colours go through a MaterialPropertyBlock or renderer.material, as everywhere.
// ---------------------------------------------------
using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

/// <summary>The devices modelled in Blender: loads the pieces and hangs them on the parts the game built in code.</summary>
public static class PixelDeviceModels
{
    private const string Folder = "DeviceModels/";
    private const int SwapFlag = 1, UnfoldedFlag = 2, HomeFlag = 4, FitFlag = 8, RepeatX = 16, RepeatY = 32, RepeatZ = 64, RoundFlag = 128;   // (the file's flags, tools/device-models/dkit.py)

    private enum Look { Pictures, Tint, SeeThrough, Own }

    /// <summary>One piece of a model, in the device's own space at its default size.</summary>
    private class Piece
    {
        public string name, at;
        public bool swap, unfolded, home, fit;
        public bool repeatX, repeatY, repeatZ;
        public bool round;          // (fit: a cylinder that comes in other radii: it just gets wider)
        public string[] parts;      // (fit: the names of the parts it dresses)
        public Vector3 fitSize;     // (fit: the size of the part it was modelled for)
        public Look look;
        public Vector3[] positions, normals;
        public Vector4[] tangents;
        public Vector2[] uvs;
        public int[] triangles;
        public readonly List<KeyValuePair<Matrix4x4, Mesh>> meshes = new List<KeyValuePair<Matrix4x4, Mesh>>();   // (made once per place the part can have)
        public readonly Dictionary<Vector3, Mesh> fitted = new Dictionary<Vector3, Mesh>();   // (fit: one per size, see FitMesh)
    }

    private class Model
    {
        public string name;
        public bool ok, picturesLoaded;
        public float glow;
        public readonly HashSet<string> keep = new HashSet<string>();
        public Piece[] pieces;
        public Texture2D color, normal, mask, glowMap;
        public readonly Dictionary<string, Material> materials = new Dictionary<string, Material>();
    }

    private static readonly Dictionary<string, Model> models = new Dictionary<string, Model>();
    private static readonly Dictionary<int, Mesh> hollow = new Dictionary<int, Mesh>();

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetStatics() { models.Clear(); hollow.Clear(); }   // (meshes and materials are not scene objects: they stay valid across a Restart)

    /// <summary>Is there a Blender model for this device, and are the Blender models switched on?</summary>
    public static bool Has(string model) => PixelBlockModels.On && Get(model).ok;

    /// <summary>Is there a Blender model of that name (whether or not the models are switched on)?</summary>
    public static bool Exists(string model) => Get(model).ok;

    /// <summary>
    /// Dresses a machine the code has just built (call it last, while every part still stands where it was built) in its Blender model.
    /// ghost / alpha = a see-through placing preview; tint = the device's colour for the pieces that take it; scale = its size next to the size it was modelled at.
    /// Does nothing when there is no model of that name.
    /// </summary>
    public static void Dress(PixelClicker clicker, GameObject root, string model, bool ghost = false, float alpha = 1f, Color? tint = null, Vector3? scale = null)
    {
        if (root == null || clicker == null) return;
        Model m = Get(model);
        if (!m.ok) return;
        PixelDeviceDress dress = root.GetComponent<PixelDeviceDress>();
        if (dress == null) dress = root.AddComponent<PixelDeviceDress>();
        else dress.Forget();   // (rebuilt in another size)
        Dictionary<string, Transform> parts = new Dictionary<string, Transform>();
        Collect(root.transform, parts);
        foreach (MeshFilter f in root.GetComponentsInChildren<MeshFilter>(true))
            if (!m.keep.Contains(f.name) && f.GetComponent<TMP_Text>() == null && f.sharedMesh != null) dress.Hide(f, Hollow(f.sharedMesh));
        Matrix4x4 size = Matrix4x4.Scale(scale ?? Vector3.one), toRoot = root.transform.worldToLocalMatrix;
        foreach (Piece p in m.pieces)
        {
            if (p.fit) { Fit(clicker, dress, m, p, parts.Values, toRoot, scale ?? Vector3.one, ghost, alpha, tint ?? Color.white); continue; }
            Transform at = root.transform;
            if (p.at.Length > 0 && !parts.TryGetValue(p.at, out at)) continue;   // (that part is not built this time, e.g. a button only the placed one has)
            Matrix4x4 place = toRoot * at.localToWorldMatrix;
            if (p.unfolded) place *= Matrix4x4.Scale(new Vector3(1f / at.localScale.x, 1f / at.localScale.y, 1f / at.localScale.z));
            Mesh mesh = MeshFor(m, p, p.home ? Matrix4x4.identity : place.inverse * size);
            Material mat = p.look == Look.Own ? null : MaterialFor(clicker, m, p.look, ghost, alpha, tint ?? Color.white);
            MeshFilter own = p.swap ? at.GetComponent<MeshFilter>() : null;
            if (own != null) dress.Swap(own, mesh, mat);
            else dress.Add(at, p.name, mesh, mat, ghost);
        }
        dress.Show(PixelBlockModels.On);
    }

    /// <summary>Takes away everything a machine was built from, before it is built again in another size (off and out of the machine at once: Destroy alone leaves it there until the frame ends).</summary>
    public static void ClearParts(Transform root)
    {
        for (int i = root.childCount - 1; i >= 0; i--)
        {
            GameObject old = root.GetChild(i).gameObject;
            old.SetActive(false);
            old.transform.SetParent(null, false);
            UnityEngine.Object.Destroy(old);
        }
    }

    /// <summary>A FIT piece: every part of its names gets it, at that part's own size.</summary>
    private static void Fit(PixelClicker clicker, PixelDeviceDress dress, Model m, Piece p, IEnumerable<Transform> parts, Matrix4x4 toRoot, Vector3 scale, bool ghost, float alpha, Color tint)
    {
        Material mat = p.look == Look.Own ? null : MaterialFor(clicker, m, p.look, ghost, alpha, tint);
        foreach (Transform t in parts)
        {
            if (Array.IndexOf(p.parts, t.name) < 0) continue;
            MeshFilter own = t.GetComponent<MeshFilter>();
            if (own == null) continue;
            Matrix4x4 place = toRoot * t.localToWorldMatrix;
            Vector3 size = new Vector3(place.GetColumn(0).magnitude, place.GetColumn(1).magnitude, place.GetColumn(2).magnitude) / Mathf.Max(0.0001f, scale.y);
            Vector3 ratio = new Vector3(size.x / p.fitSize.x, size.y / p.fitSize.y, size.z / p.fitSize.z);
            if (p.round) ratio.x = ratio.z = 1f;   // (its own scale does the widening)
            dress.Swap(own, FitMesh(m, p, ratio), mat);
        }
    }

    /// <summary>
    /// The piece for a part 'ratio' times the size it was modelled for, in the part's own space (which the part's scale stretches to its real size). Along a repeating axis: as many copies as fit
    /// best, squeezed or stretched a little to fill it; along another: the outer quarters keep their real size and the middle gives. One mesh per number of copies / size, so a belt being drawn makes few.
    /// </summary>
    private static Mesh FitMesh(Model m, Piece p, Vector3 ratio)
    {
        int Copies(bool repeat, float r) => repeat ? Mathf.Clamp(Mathf.RoundToInt(r), 1, 200) : 0;
        int nx = Copies(p.repeatX, ratio.x), ny = Copies(p.repeatY, ratio.y), nz = Copies(p.repeatZ, ratio.z);
        float Round(float r) => Mathf.Max(0.02f, Mathf.Round(r * 50f) / 50f);
        Vector3 key = new Vector3(nx > 0 ? -nx : Round(ratio.x), ny > 0 ? -ny : Round(ratio.y), nz > 0 ? -nz : Round(ratio.z));
        if (p.fitted.TryGetValue(key, out Mesh made) && made != null) return made;
        int n = p.positions.Length, copies = Mathf.Max(1, nx) * Mathf.Max(1, ny) * Mathf.Max(1, nz);
        Vector3[] positions = new Vector3[n * copies], normals = new Vector3[n * copies];
        Vector4[] tangents = new Vector4[n * copies];
        Vector2[] uvs = new Vector2[n * copies];
        int[] triangles = new int[p.triangles.Length * copies];
        Vector3 most = Vector3.zero;
        foreach (Vector3 v in p.positions) most = Vector3.Max(most, new Vector3(Mathf.Abs(v.x), Mathf.Abs(v.y), Mathf.Abs(v.z)));
        Vector3 grow = new Vector3(nx > 0 ? nx : key.x, ny > 0 ? ny : key.y, nz > 0 ? nz : key.z);   // (how much the part's own scale stretches a corner of the piece)
        int copy = 0;
        for (int ix = 0; ix < Mathf.Max(1, nx); ix++)
            for (int iy = 0; iy < Mathf.Max(1, ny); iy++)
                for (int iz = 0; iz < Mathf.Max(1, nz); iz++, copy++)
                {
                    int first = copy * n;
                    for (int i = 0; i < n; i++)
                    {
                        Vector3 v = p.positions[i], no = p.normals[i];
                        Vector4 ta = p.tangents[i];
                        positions[first + i] = new Vector3(nx > 0 ? Repeat(v.x, ix, nx) : Stretch(v.x, most.x, key.x), ny > 0 ? Repeat(v.y, iy, ny) : Stretch(v.y, most.y, key.y), nz > 0 ? Repeat(v.z, iz, nz) : Stretch(v.z, most.z, key.z));
                        normals[first + i] = Vector3.Scale(no, grow).normalized;
                        Vector3 dir = new Vector3(ta.x / grow.x, ta.y / grow.y, ta.z / grow.z).normalized;
                        tangents[first + i] = new Vector4(dir.x, dir.y, dir.z, ta.w);
                        uvs[first + i] = p.uvs[i];
                    }
                    for (int i = 0; i < p.triangles.Length; i++) triangles[copy * p.triangles.Length + i] = p.triangles[i] + first;
                }
        made = new Mesh { name = "Device Model " + m.name + " " + p.name };
        if (positions.Length > 65000) made.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
        made.SetVertices(positions);
        made.SetNormals(normals);
        made.SetTangents(tangents);
        made.SetUVs(0, uvs);
        made.SetTriangles(triangles, 0, false);
        made.RecalculateBounds();
        p.fitted[key] = made;
        return made;
    }

    /// <summary>Copy number i of n, side by side in the part's -0.5 .. 0.5.</summary>
    private static float Repeat(float v, int i, int n) => (v + i + 0.5f) / n - 0.5f;

    /// <summary>A corner of a piece in a part r times as large: the outer half of each side keeps its real distance from the end, the rest stretches ('most' = how far the piece reaches).</summary>
    private static float Stretch(float v, float most, float r)
    {
        if (most < 0.0001f || Mathf.Abs(r - 1f) < 0.001f) return v;
        float half = most * 0.5f, a = Mathf.Abs(v);
        if (r < 0.75f) return v;   // (much smaller: the whole piece shrinks with its part)
        float to = a >= half ? (a + most * (r - 1f)) / r : a / half * ((half + most * (r - 1f)) / r);
        return v < 0f ? -to : to;
    }

    /// <summary>Every part by name (the first one of a name wins; "Wheel#2" = the second Wheel).</summary>
    private static void Collect(Transform t, Dictionary<string, Transform> parts)
    {
        foreach (Transform child in t)
        {
            string name = child.name;
            for (int i = 2; parts.ContainsKey(name); i++) name = child.name + "#" + i;
            parts[name] = child;
            Collect(child, parts);
        }
    }

    /// <summary>A mesh with nothing in it but the same size: a part that is measured, not seen.</summary>
    private static Mesh Hollow(Mesh of)
    {
        int key = PixelObjectId.Of(of);
        if (hollow.TryGetValue(key, out Mesh made) && made != null) return made;
        return hollow[key] = new Mesh { name = "Hidden " + of.name, bounds = of.bounds };
    }

    /// <summary>The piece in its part's own space ('to' = device space to part space).</summary>
    private static Mesh MeshFor(Model m, Piece p, Matrix4x4 to)
    {
        foreach (KeyValuePair<Matrix4x4, Mesh> known in p.meshes)
            if (known.Value != null && Same(known.Key, to)) return known.Value;
        int n = p.positions.Length;
        Vector3[] positions = new Vector3[n], normals = new Vector3[n];
        Vector4[] tangents = new Vector4[n];
        Matrix4x4 turn = to.inverse.transpose;
        float side = to.determinant < 0f ? -1f : 1f;
        for (int i = 0; i < n; i++)
        {
            positions[i] = to.MultiplyPoint3x4(p.positions[i]);
            normals[i] = turn.MultiplyVector(p.normals[i]).normalized;
            Vector4 t = p.tangents[i];
            Vector3 dir = to.MultiplyVector(new Vector3(t.x, t.y, t.z)).normalized;
            tangents[i] = new Vector4(dir.x, dir.y, dir.z, t.w * side);
        }
        Mesh mesh = new Mesh { name = "Device Model " + m.name + " " + p.name };
        mesh.SetVertices(positions);
        mesh.SetNormals(normals);
        mesh.SetTangents(tangents);
        mesh.SetUVs(0, p.uvs);
        mesh.SetTriangles(p.triangles, 0, false);
        mesh.RecalculateBounds();
        if (p.meshes.Count > 24) p.meshes.RemoveAt(0);   // (a machine built in ever new sizes)
        p.meshes.Add(new KeyValuePair<Matrix4x4, Mesh>(to, mesh));
        return mesh;
    }

    private static bool Same(Matrix4x4 a, Matrix4x4 b)
    {
        for (int i = 0; i < 16; i++) if (Mathf.Abs(a[i] - b[i]) > 0.0005f * (1f + Mathf.Abs(a[i]))) return false;
        return true;
    }

    private static Material MaterialFor(PixelClicker clicker, Model m, Look look, bool ghost, float alpha, Color tint)
    {
        Color c = look == Look.Tint ? new Color(tint.r, tint.g, tint.b, 1f) : Color.white;
        if (ghost) c.a = Mathf.Clamp01(alpha);
        bool clear = ghost || look == Look.SeeThrough;
        string key = (clear ? "clear " : "solid ") + c;
        if (m.materials.TryGetValue(key, out Material made) && made != null) return made;
        LoadPictures(m);
        made = clicker.CreateVisualMaterial(c, clear);
        if (made == null) return null;
        made.name = "Device Model " + m.name;
        PixelBlockModels.Apply(made, m.color, m.normal, m.mask, ghost ? null : m.glowMap);
        if (m.glowMap != null && !ghost && made.HasProperty("_EmissionColor")) made.SetColor("_EmissionColor", Color.white * m.glow);
        if (clear) PixelBlockModels.MakeSeeThrough(made);
        m.materials[key] = made;
        return made;
    }

    // ---- the files ----

    private static Model Get(string name)
    {
        if (models.TryGetValue(name, out Model m)) return m;
        m = new Model { name = name };
        models[name] = m;
        TextAsset file = Resources.Load<TextAsset>(Folder + name);
        if (file == null) return m;   // (no model: the machine keeps its old look)
        try { Read(m, file.bytes); m.ok = true; }
        catch (Exception e) { Debug.LogWarning("PixelDeviceModels: could not read " + name + " (" + e.Message + ") - copy the whole Assets folder together. The device keeps its old look."); }
        return m;
    }

    private static void LoadPictures(Model m)
    {
        if (m.picturesLoaded) return;
        m.picturesLoaded = true;
        m.color = Resources.Load<Texture2D>(Folder + m.name + "_Color");
        m.normal = Resources.Load<Texture2D>(Folder + m.name + "_Normal");
        m.mask = Resources.Load<Texture2D>(Folder + m.name + "_Mask");
        m.glowMap = Resources.Load<Texture2D>(Folder + m.name + "_Glow");
        if (m.color == null) Debug.LogWarning("PixelDeviceModels: Resources/" + Folder + m.name + "_Color is missing - copy the whole Assets/Resources folder.");
    }

    /// <summary>The 'PDM1' file (tools/device-models/dkit.py write): number of pieces, glow, the kept parts, then every piece with packed positions, normals, tangents, uvs and triangles.</summary>
    private static void Read(Model m, byte[] d)
    {
        if (d.Length < 16 || d[0] != 'P' || d[1] != 'D' || d[2] != 'M' || d[3] != '1') throw new FormatException("not a PDM1 file");
        int at = 4;
        int Int() { int v = BitConverter.ToInt32(d, at); at += 4; return v; }
        float Float() { float v = BitConverter.ToSingle(d, at); at += 4; return v; }
        float Short() { float v = BitConverter.ToInt16(d, at) / 32767f; at += 2; return v; }
        string Text() { int n = d[at]; string s = System.Text.Encoding.ASCII.GetString(d, at + 1, n); at += n + 1; return s; }
        Vector3 Three() => new Vector3(Short(), Short(), Short());
        Vector3 ThreeFloats() => new Vector3(Float(), Float(), Float());

        int pieces = Int();
        m.glow = Float();
        for (int kept = Int(); kept > 0; kept--) m.keep.Add(Text());
        m.pieces = new Piece[pieces];
        for (int k = 0; k < pieces; k++)
        {
            Piece p = m.pieces[k] = new Piece { name = Text(), at = Text() };
            int flags = Int();
            p.swap = (flags & SwapFlag) != 0; p.unfolded = (flags & UnfoldedFlag) != 0; p.home = (flags & HomeFlag) != 0;
            p.fit = (flags & FitFlag) != 0; p.repeatX = (flags & RepeatX) != 0; p.repeatY = (flags & RepeatY) != 0; p.repeatZ = (flags & RepeatZ) != 0; p.round = (flags & RoundFlag) != 0;
            if (p.fit) { p.parts = p.at.Split('|'); p.fitSize = ThreeFloats(); }
            p.look = (Look)Int();
            Vector3 centre = ThreeFloats(), half = ThreeFloats();
            int n = Int(), corners = Int();
            p.positions = new Vector3[n]; p.normals = new Vector3[n]; p.tangents = new Vector4[n]; p.uvs = new Vector2[n]; p.triangles = new int[corners];
            for (int i = 0; i < n; i++) p.positions[i] = Vector3.Scale(Three(), half) + centre;
            for (int i = 0; i < n; i++) p.normals[i] = Three();
            for (int i = 0; i < n; i++) p.tangents[i] = new Vector4(Short(), Short(), Short(), Short() < 0f ? -1f : 1f);
            for (int i = 0; i < n; i++) { p.uvs[i] = new Vector2(BitConverter.ToUInt16(d, at) / 65535f, BitConverter.ToUInt16(d, at + 2) / 65535f); at += 4; }
            for (int i = 0; i < corners; i++) { p.triangles[i] = BitConverter.ToUInt16(d, at); at += 2; }
        }
    }
}

/// <summary>Sits on a machine wearing a Blender model and can switch between that and the plain parts it was built from (the old look).</summary>
public class PixelDeviceDress : MonoBehaviour
{
    private struct Part { public MeshFilter filter; public Mesh plain, dressed; public Renderer renderer; public Material plainMaterial, dressedMaterial; }

    private static readonly List<PixelDeviceDress> all = new List<PixelDeviceDress>();
    private readonly List<Part> parts = new List<Part>();
    private readonly List<GameObject> added = new List<GameObject>();
    private bool shown;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetStatics() => all.Clear();

    /// <summary>Switches every machine in the scene to its Blender model or back (PixelClicker.UseBlenderModels).</summary>
    public static void ShowAll(bool on) { foreach (PixelDeviceDress d in all) if (d != null) d.Show(on); }

    /// <summary>The machine is built again: its old parts are gone.</summary>
    public void Forget()
    {
        parts.Clear();
        foreach (GameObject go in added) if (go != null) Destroy(go);
        added.Clear();
    }

    /// <summary>This part is only measured, not seen, while the model shows.</summary>
    public void Hide(MeshFilter f, Mesh nothing) => parts.Add(new Part { filter = f, plain = f.sharedMesh, dressed = nothing });

    /// <summary>The model's piece takes this part's place (its material too, unless null).</summary>
    public void Swap(MeshFilter f, Mesh mesh, Material mat)
    {
        Renderer r = f.GetComponent<Renderer>();
        Part p = new Part { filter = f, plain = f.sharedMesh, dressed = mesh };
        int known = parts.FindIndex(x => x.filter == f);
        if (known >= 0) { p.plain = parts[known].plain; parts.RemoveAt(known); }
        if (mat != null && r != null) { p.renderer = r; p.plainMaterial = r.sharedMaterial; p.dressedMaterial = mat; }
        parts.Add(p);
    }

    /// <summary>A piece that moves with 'on'.</summary>
    public void Add(Transform on, string pieceName, Mesh mesh, Material mat, bool ghost)
    {
        GameObject go = new GameObject("Model " + pieceName, typeof(MeshFilter), typeof(MeshRenderer));
        go.layer = on.gameObject.layer;
        go.transform.SetParent(on, false);
        go.GetComponent<MeshFilter>().sharedMesh = mesh;
        MeshRenderer r = go.GetComponent<MeshRenderer>();
        r.sharedMaterial = mat;
        r.shadowCastingMode = ghost ? UnityEngine.Rendering.ShadowCastingMode.Off : UnityEngine.Rendering.ShadowCastingMode.On;
        r.receiveShadows = !ghost;
        added.Add(go);
    }

    public void Show(bool on)
    {
        shown = on;
        foreach (Part p in parts)
        {
            if (p.filter == null) continue;
            p.filter.sharedMesh = on ? p.dressed : p.plain;
            if (p.renderer != null) p.renderer.sharedMaterial = on ? p.dressedMaterial : p.plainMaterial;
        }
        foreach (GameObject go in added) if (go != null) go.SetActive(on);
    }

    /// <summary>Is the Blender model showing (not the old look)?</summary>
    public bool Shown => shown;

    private void OnEnable() { if (!all.Contains(this)) all.Add(this); }
    private void OnDestroy() => all.Remove(this);
}
