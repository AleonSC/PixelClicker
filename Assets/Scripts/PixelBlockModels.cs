// ---- System notes ----
// PixelBlockModels.cs
//   EVERY block is a model MADE IN BLENDER: the mesh and textures live in Assets/Resources/BlockModels, one set per pixel type and named after it (Copper.bytes,
//   Copper_Color...), made by the recipes in tools/block-models (its README says how to change one or add another). A new pixel type gets its model by simply adding
//   the files; without them the block draws its old look.
//   * The OLD looks (cube + drawn texture + outline..., PixelLooks) are kept as a backup: 'Use Blender Models' on PixelClicker or the 'Blender models' tick box in the
//     Look Studio switches all blocks (On), PixelLook.oldLook one type. Has(look) = is this look drawn by a model right now?
//   * Files per model: <Type>.bytes (mesh + its rigid PARTS, format 'PBM2', written by common.py export()), <Type>_Color (.jpg, or .png with see-through parts), _Normal,
//     _Mask (metal in red, smoothness in alpha) and _Glow (optional: what shines). Editor/PixelBlockModelImport.cs gives the pictures the right import settings.
//     The pictures are only loaded when the block is first drawn.
//   * A model is made of rigid parts that MOVE AS THE BLOCK IS HIT (damage 0..1 = hits / hits needed): the chest's lid swings open on its gold, the meteor's
//     plates lift off its lava, the oak splits into wedges. MeshAt(type, damage) = a shared mesh in that state (husks, pictures: a few fixed states, cached);
//     PixelBlockModelLive (on the cube) moves its own copy smoothly to every new damage with a little spring.
//   * The file also says how strongly the model glows (whole / about to break) and how broken its husks look; the look's modelGlow, modelGlowBroken and
//     modelHuskDamage overrule it when they are 0 or more. FLAT models have the plain cube's flat sides, so the moving shine and the colour-blind marks fit on them.
//   * SEE-THROUGH models are one mesh whose triangles are already in the right order (far glass, contents, near glass), so they also write depth.
//   * PixelClicker uses it in MeshFor / MaterialForTier / ApplyLookTexture / SetLiveDamage / BlockEmission, PixelLooks.AddExtras leaves out what the model already has.
//   * Every mesh keeps the plain cube's bounds: sizes worked out from the mesh, the hit box and the husk's box stay those of the cube.
//   * Shader variants (normal map, metal map, emission, see-through) are kept in builds by Editor/PixelShaderKeepAlive.cs.
// ---------------------------------------------------
using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>The blocks modelled in Blender: loads their meshes and textures and moves their parts as the block takes damage.</summary>
public static class PixelBlockModels
{
    private const string Folder = "BlockModels/";
    private const int States = 16;               // shared meshes are made for damages in steps of 1/16

    private const int SeeThroughFlag = 1, FlatFlag = 2;   // (the file's flags, common.py SEE / FLAT)

    private static readonly Dictionary<int, Model> models = new Dictionary<int, Model>();

    /// <summary>Draw the Blender models at all? Off = every block shows its old look (PixelClicker's 'Use Blender Models' sets it).</summary>
    public static bool On { get; set; } = true;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetStatics() { models.Clear(); On = true; }

    /// <summary>One rigid piece: from damage 'start' to 'end' it turns 'angle' degrees round 'axis' through 'pivot' and shifts by 'move'.</summary>
    private struct Part
    {
        public Vector3 pivot, move, axis;
        public float angle, start, end;
    }

    /// <summary>A loaded model: the untouched mesh data, its parts, and what was built from it.</summary>
    private class Model
    {
        public string name;
        public bool ok, seeThrough, flat, picturesLoaded;
        public float glow, glowBroken, huskDamage;
        public Vector3[] positions, normals;
        public Vector4[] tangents;
        public Vector2[] uvs;
        public byte[] partOf;
        public int[] triangles;
        public Part[] parts;
        public Matrix4x4[] pose;                                                         // (scratch: each part's place, reused)
        public Texture2D color, normal, mask, glowMap;
        public readonly Dictionary<long, Mesh> meshes = new Dictionary<long, Mesh>();
        public readonly Dictionary<int, Material> materials = new Dictionary<int, Material>();
    }

    /// <summary>Is this look drawn by a Blender model right now (switched on, and its file is there)?</summary>
    public static bool Has(PixelLook look) => look != null && On && !look.oldLook && Get(look.type).ok;

    /// <summary>Does this look's model have the plain cube's flat sides (so marks and the moving shine can lie on them)?</summary>
    public static bool IsFlat(PixelLook look) => Has(look) && Get(look.type).flat;

    /// <summary>How strongly the model shines at this damage (0..1): the look's own numbers, or (-1) the ones the model was made with.</summary>
    public static float GlowAt(PixelLook look, float damage)
    {
        Model m = Get(look.type);
        return Mathf.Lerp(look.modelGlow >= 0f ? look.modelGlow : m.glow, look.modelGlowBroken >= 0f ? look.modelGlowBroken : m.glowBroken, damage);
    }

    /// <summary>How broken this look's husks are drawn (0..1; 0 without a model).</summary>
    public static float HuskDamage(PixelLook look) => !Has(look) ? 0f : look.modelHuskDamage >= 0f ? look.modelHuskDamage : Get(look.type).huskDamage;

    private static Model Get(PixelClicker.PixelType type)
    {
        if (models.TryGetValue((int)type, out Model m)) return m;
        m = new Model { name = type.ToString() };
        models[(int)type] = m;
        TextAsset file = Resources.Load<TextAsset>(Folder + m.name);
        if (file == null) return m;   // (no model for this type: it draws its old look)
        try { Read(m, file.bytes); m.ok = true; }
        catch (Exception e) { Debug.LogWarning("PixelBlockModels: could not read " + m.name + " (" + e.Message + ") - copy the whole Assets folder together. The block keeps its old look."); }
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
    }

    /// <summary>The 'PBM2' file (tools/block-models/common.py export): counts, flags, glow and husk damage, then packed positions, normals, tangents, uvs, part numbers, triangles and the parts.</summary>
    private static void Read(Model m, byte[] d)
    {
        if (d.Length < 32 || d[0] != 'P' || d[1] != 'B' || d[2] != 'M' || d[3] != '2') throw new FormatException("not a PBM2 file");
        int n = BitConverter.ToInt32(d, 4), corners = BitConverter.ToInt32(d, 8), parts = BitConverter.ToInt32(d, 12), flags = BitConverter.ToInt32(d, 16), at = 20;
        float Short() { float v = BitConverter.ToInt16(d, at) / 32767f; at += 2; return v; }
        float Float() { float v = BitConverter.ToSingle(d, at); at += 4; return v; }
        m.seeThrough = (flags & SeeThroughFlag) != 0; m.flat = (flags & FlatFlag) != 0;
        m.glow = Float(); m.glowBroken = Float(); m.huskDamage = Float();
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
    public static Mesh MeshAt(PixelClicker.PixelType type, float damage, Mesh cube)
    {
        Model m = Get(type);
        if (!m.ok || cube == null) return cube;
        int state = Mathf.RoundToInt(Mathf.Clamp01(damage) * States);
        long key = ((long)PixelObjectId.Of(cube) << 8) + state;
        if (m.meshes.TryGetValue(key, out Mesh made) && made != null) return made;
        made = Build(m, "Block Model " + m.name + " " + state, state / (float)States, cube.bounds);
        m.meshes[key] = made;
        return made;
    }

    /// <summary>The model's material: a copy of the game's pixel material with the model's colour, normal, metal / smoothness and glow pictures (see-through if the model is).</summary>
    public static Material MaterialFor(PixelClicker.PixelType type, Material source)
    {
        Model m = Get(type);
        if (!m.ok || source == null) return source;
        int key = PixelObjectId.Of(source);
        if (m.materials.TryGetValue(key, out Material made) && made != null) return made;
        LoadPictures(m);
        if (m.color == null) { m.ok = false; Debug.LogWarning("PixelBlockModels: Resources/" + Folder + m.name + "_Color is missing - copy the whole Assets/Resources folder. The block keeps its old look."); return source; }
        made = new Material(source) { name = source.name + " (" + m.name + ")" };
        Apply(made, m.color, m.normal, m.mask, m.glowMap);
        if (m.seeThrough) MakeSeeThrough(made);
        m.materials[key] = made;
        return made;
    }

    /// <summary>Glass: the picture's alpha says how clear it is, highlights stay bright on clear parts (premultiplied), and it writes depth (the mesh is drawn in the right order by itself).</summary>
    public static void MakeSeeThrough(Material mat)
    {
        void Num(string property, float v) { if (mat.HasProperty(property)) mat.SetFloat(property, v); }

        Num("_Surface", 1f);                                       // URP: transparent, alpha blending that keeps the highlights
        Num("_Blend", 0f);
        Num("_BlendModePreserveSpecular", 1f);
        Num("_Mode", 3f);                                          // built-in Standard: Transparent
        Num("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.One);
        Num("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
        Num("_SrcBlendAlpha", (float)UnityEngine.Rendering.BlendMode.One);
        Num("_DstBlendAlpha", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
        Num("_ZWrite", 1f);
        mat.SetOverrideTag("RenderType", "Transparent");
        if (mat.HasProperty("_Surface")) mat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
        mat.EnableKeyword("_ALPHAPREMULTIPLY_ON");
        mat.DisableKeyword("_ALPHATEST_ON");
        mat.DisableKeyword("_ALPHABLEND_ON");
        mat.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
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
        else mat.DisableKeyword("_EMISSION");   // (nothing shines: without this a glowing source material would light the whole block white)
    }

    /// <summary>The cube's own moving copy of a model (PixelBlockModelLive): the arrays it writes into and the mesh that shows them.</summary>
    public class Moving
    {
        private readonly Model model;
        private readonly Vector3[] positions, normals;
        private readonly Vector4[] tangents;
        private readonly Bounds cube;
        public readonly Mesh Mesh;

        public Moving(PixelClicker.PixelType type, Mesh cubeMesh)
        {
            model = Get(type);
            cube = cubeMesh.bounds;
            Mesh = Build(model, "Live Block Model " + model.name, 0f, cube);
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
    private PixelClicker.PixelType shownModel;
    private MeshFilter filter;
    private float shown, target, speed;

    /// <summary>The block was hit: move the parts to where they stand at this damage (0..1).</summary>
    public void Hit(PixelClicker.PixelType type, Mesh cube, float damage)
    {
        if (filter == null) filter = GetComponent<MeshFilter>();
        if (filter == null || cube == null) return;
        if (moving == null || shownModel != type)
        {
            if (moving != null) Destroy(moving.Mesh);
            moving = new PixelBlockModels.Moving(type, cube);
            shownModel = type;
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
