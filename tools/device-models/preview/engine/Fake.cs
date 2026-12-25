// A tiny stand-in for Unity's native side: just enough scene, transform, mesh and material behaviour to run the game's model-building code outside Unity.
using System; using System.Collections; using System.Collections.Generic; using System.IO; using System.Linq; using System.Runtime.CompilerServices; using UnityEngine; using UObj = UnityEngine.Object;
[AttributeUsage(AttributeTargets.Method, AllowMultiple = true)] public class PatchAttribute : Attribute { public string type, method; public PatchAttribute(string t, string m) { type = t; method = m; } }
public class RefCmp : IEqualityComparer<object> { public new bool Equals(object a, object b) => ReferenceEquals(a, b); public int GetHashCode(object o) => RuntimeHelpers.GetHashCode(o); }
public class GoS { public string name = ""; public bool active = true; public int layer; public string tag = "Untagged"; public List<Component> comps = new(); public Transform tr; }
public class TrS { public Vector3 p; public Quaternion r = Quaternion.identity; public Vector3 s = Vector3.one; public Transform parent; public List<Transform> kids = new(); }
public class MeshS { public Vector3[] v = new Vector3[0], n = new Vector3[0]; public Vector4[] t = new Vector4[0]; public Vector2[] uv = new Vector2[0]; public Color[] c = new Color[0]; public List<int[]> tris = new() { new int[0] }; public Bounds b; public string prim; }
public class MatS { public Dictionary<int, Color> col = new(); public Dictionary<int, float> f = new(); public Dictionary<int, Texture> tex = new(); public HashSet<string> kw = new(); public int queue = 2000; }
public static class Fake
{
    public static string ResourcesDir = ""; public static float Now = 1f, Delta = 0.02f; public static int Frame = 1;
    static readonly RefCmp cmp = new(); static int nextId = 1;
    static readonly Dictionary<object, int> ids = new(cmp); static readonly HashSet<object> dead = new(cmp); static readonly Dictionary<object, string> names = new(cmp);
    static readonly Dictionary<object, Dictionary<string, object>> props = new(cmp); static readonly Dictionary<object, GameObject> owner = new(cmp);
    public static readonly Dictionary<object, GoS> gos = new(cmp); static readonly Dictionary<object, TrS> trs = new(cmp); static readonly Dictionary<object, MeshS> meshes = new(cmp); static readonly Dictionary<object, MatS> mats = new(cmp);
    static readonly Dictionary<string, object> statics = new();
    public static T Own<T>(Dictionary<object, T> d, object o) where T : new() { if (!d.TryGetValue(o, out T v)) d[o] = v = new T(); return v; }
    public static GoS G(GameObject g) => Own(gos, g); public static TrS T(Transform t) => Own(trs, t); public static MeshS M(Mesh m) => Own(meshes, m); public static MatS Mt(Material m) => Own(mats, m);
    // ---- fallback for every native property
    public static void PropSet(object self, string name, object v) { if (self == null) { statics[name] = v; return; } Own(props, self)[name] = v; }
    public static V PropGet<V>(object self, string name) { if (self == null) return statics.TryGetValue(name, out object s) && s is V sv ? sv : default; return props.TryGetValue(self, out var d) && d.TryGetValue(name, out object v) && v is V vv ? vv : default; }
    public static bool HasProp(object self, string name) => props.TryGetValue(self, out var d) && d.ContainsKey(name);
    // ---- Object
    [Patch("UnityEngine.Object", "GetInstanceID")] public static int Id(UObj o) { if (o is null) return 0; if (!ids.TryGetValue(o, out int i)) ids[o] = i = nextId++; return i; }
    [Patch("UnityEngine.Object", "GetHashCode")] public static int Hash(UObj o) => Id(o);
    [Patch("UnityEngine.Object", "CompareBaseObjects")] public static bool Cmp(UObj a, UObj b) { bool x = a is null || dead.Contains(a), y = b is null || dead.Contains(b); return x || y ? x && y : ReferenceEquals(a, b); }
    [Patch("UnityEngine.Object", "IsNativeObjectAlive")] public static bool Alive(UObj o) => !(o is null) && !dead.Contains(o);
    [Patch("UnityEngine.Object", "GetCachedPtr")] public static IntPtr Ptr(UObj o) => new IntPtr(Id(o));
    [Patch("UnityEngine.Object", "get_name")] public static string Name(UObj o) => o is GameObject g ? G(g).name : o is Component c && Go(c) != null ? G(Go(c)).name : names.TryGetValue(o, out string n) ? n : "";
    [Patch("UnityEngine.Object", "set_name")] public static void SetName(UObj o, string n) { if (o is GameObject g) G(g).name = n; else if (o is Component c && Go(c) != null) G(Go(c)).name = n; else names[o] = n; }
    [Patch("UnityEngine.Object", "ToString")] public static string Str(UObj o) => Name(o) + " (" + o.GetType().Name + ")";
    [Patch("UnityEngine.Object", "Destroy")] public static void Destroy(UObj o, float t) => Kill(o);
    [Patch("UnityEngine.Object", "Destroy")] public static void Destroy1(UObj o) => Kill(o);
    [Patch("UnityEngine.Object", "DestroyImmediate")] public static void DestroyI(UObj o, bool a) => Kill(o);
    [Patch("UnityEngine.Object", "DestroyImmediate")] public static void DestroyI1(UObj o) => Kill(o);
    static void Kill(UObj o)
    {
        if (o is null || dead.Contains(o)) return;
        if (o is GameObject g) { foreach (Transform k in T(G(g).tr).kids.ToArray()) Kill(Go(k)); foreach (Component c in G(g).comps) dead.Add(c); Transform p = T(G(g).tr).parent; if (!(p is null)) T(p).kids.Remove(G(g).tr); }
        else if (o is Component c2) { GameObject h = Go(c2); if (!(h is null)) G(h).comps.Remove(c2); }
        dead.Add(o);
    }
    static UObj Copy(UObj o)
    {
        if (o is Material m) { Material c = new Material(m); SetName(c, Name(m) + " (Clone)"); return c; }
        if (o is Mesh me) { Mesh c = new Mesh(); MeshS a = M(me), b = M(c); b.v = a.v; b.n = a.n; b.t = a.t; b.uv = a.uv; b.c = a.c; b.tris = a.tris.ToList(); b.b = a.b; b.prim = a.prim; return c; }
        throw new NotSupportedException("Instantiate " + o);
    }
    [Patch("UnityEngine.Object", "Internal_CloneSingle")] public static UObj Clone(UObj o) => Copy(o);
    [Patch("UnityEngine.Object", "FindObjectsOfType")] public static UObj[] Find(Type t, bool inactive) => All(t);
    [Patch("UnityEngine.Resources", "FindObjectsOfTypeAll")] public static UObj[] FindAll(Type t) => All(t);
    static UObj[] All(Type t) { var l = gos.Keys.Where(k => !dead.Contains(k)).SelectMany(k => gos[k].comps).Where(c => t.IsInstanceOfType(c)).Cast<UObj>().ToArray(); var a = (UObj[])Array.CreateInstance(t, l.Length); l.CopyTo(a, 0); return a; }
    // ---- GameObject / Component
    [Patch("UnityEngine.GameObject", "Internal_CreateGameObject")] public static void Create(GameObject self, string name) { GoS g = G(self); g.name = name ?? "New Game Object"; g.tr = (Transform)RuntimeHelpers.GetUninitializedObject(typeof(Transform)); owner[g.tr] = self; g.comps.Add(g.tr); T(g.tr); }
    public static GameObject Go(Component c) => owner.TryGetValue(c, out GameObject g) ? g : null;
    [Patch("UnityEngine.Component", "get_gameObject")] public static GameObject CGo(Component c) => Go(c);
    [Patch("UnityEngine.Component", "get_transform")] public static Transform CTr(Component c) => c is null || Go(c) is null ? null : G(Go(c)).tr;
    [Patch("UnityEngine.GameObject", "get_transform")] public static Transform GTr(GameObject g) => G(g).tr;
    [Patch("UnityEngine.GameObject", "SetActive")] public static void SetActive(GameObject g, bool a) => G(g).active = a;
    [Patch("UnityEngine.GameObject", "get_activeSelf")] public static bool ActiveSelf(GameObject g) => G(g).active;
    [Patch("UnityEngine.GameObject", "get_activeInHierarchy")] public static bool ActiveH(GameObject g) { for (Transform t = G(g).tr; !(t is null); t = T(t).parent) if (!G(Go(t)).active) return false; return true; }
    [Patch("UnityEngine.GameObject", "get_layer")] public static int Layer(GameObject g) => G(g).layer;
    [Patch("UnityEngine.GameObject", "set_layer")] public static void SetLayer(GameObject g, int l) => G(g).layer = l;
    [Patch("UnityEngine.GameObject", "Internal_AddComponentWithType")] public static Component Add(GameObject g, Type t)
    {
        foreach (RequireComponent rc in t.GetCustomAttributes(typeof(RequireComponent), true)) foreach (Type q in new[] { rc.m_Type0, rc.m_Type1, rc.m_Type2 }) if (q != null && GetC(g, q) is null) Add(g, q);
        if (t.Name == "TextMeshPro" && GetC(g, typeof(MeshRenderer)) is null) Add(g, typeof(MeshRenderer));
        if (t.Name == "ParticleSystem") Add(g, t.Assembly.GetType("UnityEngine.ParticleSystemRenderer"));
        Component c = (Component)Activator.CreateInstance(t, true); owner[c] = g; G(g).comps.Add(c); if (c is Behaviour) PropSet(c, "enabled", true); if (c is Renderer) PropSet(c, "enabled", true); if (c is Collider) PropSet(c, "enabled", true);
        if (typeof(MonoBehaviour).IsAssignableFrom(t) && AwakeFor != null && AwakeFor(t)) { var mi = Find(t, "Awake"); try { mi?.Invoke(c, null); } catch (Exception e) { Console.Error.WriteLine("Awake " + t.Name + ": " + (e.InnerException ?? e).GetType().Name + " " + (e.InnerException ?? e).Message); } }
        return c;
    }
    public static Func<Type, bool> AwakeFor;
    public static System.Reflection.MethodInfo Find(Type t, string m) { for (; t != null && t != typeof(MonoBehaviour); t = t.BaseType) { var r = t.GetMethod(m, System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.DeclaredOnly, null, Type.EmptyTypes, null); if (r != null) return r; } return null; }
    static Component GetC(GameObject g, Type t) => G(g).comps.FirstOrDefault(c => t.IsInstanceOfType(c));
    [Patch("UnityEngine.GameObject", "GetComponent")] public static Q GGet<Q>(GameObject g) => (Q)(object)GetC(g, typeof(Q));
    [Patch("UnityEngine.Component", "GetComponent")] public static Q CGet<Q>(Component c) => Go(c) is null ? default : (Q)(object)GetC(Go(c), typeof(Q));
    [Patch("UnityEngine.GameObject", "GetComponent")] public static Component GGetT(GameObject g, Type t) => GetC(g, t);
    [Patch("UnityEngine.GameObject", "TryGetComponent")] public static bool GTry<Q>(GameObject g, out Q q) { q = GGet<Q>(g); return q != null; }
    [Patch("UnityEngine.Component", "TryGetComponent")] public static bool CTry<Q>(Component c, out Q q) { q = CGet<Q>(c); return q != null; }
    [Patch("UnityEngine.GameObject", "GetComponentInChildren")] public static Component InKids(GameObject g, Type t, bool inactive) => Walk(g, inactive).SelectMany(x => G(x).comps).FirstOrDefault(c => t.IsInstanceOfType(c));
    [Patch("UnityEngine.GameObject", "GetComponentInParent")] public static Component InPar(GameObject g, Type t, bool inactive) { for (Transform x = G(g).tr; !(x is null); x = T(x).parent) { Component c = GetC(Go(x), t); if (!(c is null)) return c; } return null; }
    static IEnumerable<GameObject> Walk(GameObject g, bool inactive) { if (!inactive && !G(g).active) yield break; yield return g; foreach (Transform k in T(G(g).tr).kids.ToArray()) foreach (GameObject x in Walk(Go(k), inactive)) yield return x; }
    [Patch("UnityEngine.GameObject", "GetComponentsInternal")] public static Array Many(GameObject g, Type t, bool useType, bool recursive, bool inactive, bool reverse, object list)
    {
        IEnumerable<GameObject> from = !recursive ? new[] { g } : reverse ? Up(g) : Walk(g, inactive); var l = from.SelectMany(x => G(x).comps).Where(c => t.IsInstanceOfType(c)).ToList();
        if (list is IList il) { il.Clear(); foreach (var c in l) il.Add(c); return null; }
        Array a = Array.CreateInstance(useType ? t : typeof(Component), l.Count); for (int i = 0; i < l.Count; i++) a.SetValue(l[i], i); return a;
    }
    static IEnumerable<GameObject> Up(GameObject g) { for (Transform x = G(g).tr; !(x is null); x = T(x).parent) yield return Go(x); }
    [Patch("UnityEngine.GameObject", "CreatePrimitive")] public static GameObject Prim(PrimitiveType type)
    {
        GameObject g = new GameObject(type.ToString()); MeshFilter mf = (MeshFilter)Add(g, typeof(MeshFilter)); Mesh m = PrimMesh(type); SetShared(mf, m); Renderer r = (Renderer)Add(g, typeof(MeshRenderer)); SetMat(r, DefaultMat());
        Add(g, type == PrimitiveType.Cube ? typeof(BoxCollider) : type == PrimitiveType.Sphere ? typeof(SphereCollider) : type == PrimitiveType.Quad || type == PrimitiveType.Plane ? typeof(MeshCollider) : typeof(CapsuleCollider)); return g;
    }
    static Material defMat; static Material DefaultMat() => defMat ??= new Material((Shader)null);
    static readonly Dictionary<PrimitiveType, Mesh> prims = new();
    static Mesh PrimMesh(PrimitiveType t)
    {
        if (prims.TryGetValue(t, out Mesh m)) return m; m = new Mesh(); SetName(m, t.ToString()); MeshS s = M(m); s.prim = t.ToString(); List<Vector3> v = new(); List<int> f = new();
        void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d) { int i = v.Count; v.AddRange(new[] { a, b, c, d }); f.AddRange(new[] { i, i + 1, i + 2, i, i + 2, i + 3 }); }
        if (t == PrimitiveType.Cube) foreach (Vector3 n in new[] { Vector3.up, Vector3.down, Vector3.left, Vector3.right, Vector3.forward, Vector3.back }) { Vector3 u = Mathf.Abs(n.y) > 0.5f ? Vector3.right : Vector3.up, w = Vector3.Cross(n, u); Quad((n - u - w) / 2, (n - u + w) / 2, (n + u + w) / 2, (n + u - w) / 2); }
        else if (t == PrimitiveType.Quad) Quad(new Vector3(-.5f, -.5f), new Vector3(-.5f, .5f), new Vector3(.5f, .5f), new Vector3(.5f, -.5f));
        else if (t == PrimitiveType.Plane) Quad(new Vector3(-5, 0, -5), new Vector3(-5, 0, 5), new Vector3(5, 0, 5), new Vector3(5, 0, -5));
        else
        {
            const int N = 24; List<(float r, float y)> prof = new(); if (t == PrimitiveType.Cylinder) prof.AddRange(new[] { (0f, -1f), (.5f, -1f), (.5f, 1f), (0f, 1f) }); else for (int i = 0; i <= 12; i++) { float a = Mathf.PI * i / 12f; prof.Add((.5f * Mathf.Sin(a), -.5f * Mathf.Cos(a) + (t == PrimitiveType.Capsule ? (i < 6 ? -.5f : .5f) : 0))); }
            for (int i = 0; i + 1 < prof.Count; i++) for (int k = 0; k < N; k++) { float a = 2 * Mathf.PI * k / N, b = 2 * Mathf.PI * (k + 1) / N; Vector3 P((float r, float y) q, float w) => new Vector3(q.r * Mathf.Cos(w), q.y, q.r * Mathf.Sin(w)); Quad(P(prof[i], a), P(prof[i + 1], a), P(prof[i + 1], b), P(prof[i], b)); }
        }
        s.v = v.ToArray(); s.tris = new() { f.ToArray() }; s.uv = new Vector2[v.Count]; RecalcN(m); RecalcB(m); return prims[t] = m;
    }
    // ---- Transform
    static Matrix4x4 TRSm(Vector3 p, Quaternion q, Vector3 s) { Matrix4x4 m = Matrix4x4.Rotate(q); m.m00 *= s.x; m.m10 *= s.x; m.m20 *= s.x; m.m01 *= s.y; m.m11 *= s.y; m.m21 *= s.y; m.m02 *= s.z; m.m12 *= s.z; m.m22 *= s.z; m.m03 = p.x; m.m13 = p.y; m.m23 = p.z; return m; }
    [Patch("UnityEngine.Matrix4x4", "TRS")] public static Matrix4x4 TRS(Vector3 p, Quaternion q, Vector3 s) => TRSm(p, q, s);
    [Patch("UnityEngine.Matrix4x4", "Inverse")] public static Matrix4x4 Inv(Matrix4x4 m)
    {
        var a = new System.Numerics.Matrix4x4(m.m00, m.m01, m.m02, m.m03, m.m10, m.m11, m.m12, m.m13, m.m20, m.m21, m.m22, m.m23, m.m30, m.m31, m.m32, m.m33); System.Numerics.Matrix4x4.Invert(a, out var i);
        return new Matrix4x4(new Vector4(i.M11, i.M21, i.M31, i.M41), new Vector4(i.M12, i.M22, i.M32, i.M42), new Vector4(i.M13, i.M23, i.M33, i.M43), new Vector4(i.M14, i.M24, i.M34, i.M44));
    }
    [Patch("UnityEngine.Matrix4x4", "Transpose")] public static Matrix4x4 Tps(Matrix4x4 m) { Matrix4x4 o = m; o.m01 = m.m10; o.m02 = m.m20; o.m03 = m.m30; o.m10 = m.m01; o.m12 = m.m21; o.m13 = m.m31; o.m20 = m.m02; o.m21 = m.m12; o.m23 = m.m32; o.m30 = m.m03; o.m31 = m.m13; o.m32 = m.m23; return o; }
    [Patch("UnityEngine.Matrix4x4", "GetDeterminant")] public static float Dtm(ref Matrix4x4 m) => m.m00 * (m.m11 * m.m22 - m.m12 * m.m21) - m.m01 * (m.m10 * m.m22 - m.m12 * m.m20) + m.m02 * (m.m10 * m.m21 - m.m11 * m.m20);
    [Patch("UnityEngine.Matrix4x4", "GetRotation")] public static Quaternion MRot(ref Matrix4x4 m) => FromBasis(((Vector3)m.GetColumn(0)).normalized, ((Vector3)m.GetColumn(1)).normalized, ((Vector3)m.GetColumn(2)).normalized);
    [Patch("UnityEngine.Matrix4x4", "GetLossyScale")] public static Vector3 MScale(ref Matrix4x4 m) => new Vector3(m.GetColumn(0).magnitude, m.GetColumn(1).magnitude, m.GetColumn(2).magnitude);
    public static Matrix4x4 L2W(Transform t) { Matrix4x4 m = Matrix4x4.identity; for (; !(t is null); t = T(t).parent) m = TRSm(T(t).p, T(t).r, T(t).s) * m; return m; }
    static Quaternion WRot(Transform t) { Quaternion q = Quaternion.identity; for (; !(t is null); t = T(t).parent) q = T(t).r * q; return q; }
    [Patch("UnityEngine.Transform", "get_localToWorldMatrix")] public static Matrix4x4 A1(Transform t) => L2W(t);
    [Patch("UnityEngine.Transform", "get_worldToLocalMatrix")] public static Matrix4x4 A2(Transform t) => Inv(L2W(t));
    [Patch("UnityEngine.Transform", "get_localPosition")] public static Vector3 A3(Transform t) => T(t).p;
    [Patch("UnityEngine.Transform", "set_localPosition")] public static void A4(Transform t, Vector3 v) => T(t).p = v;
    [Patch("UnityEngine.Transform", "get_localRotation")] public static Quaternion A5(Transform t) => T(t).r;
    [Patch("UnityEngine.Transform", "set_localRotation")] public static void A6(Transform t, Quaternion v) => T(t).r = v;
    [Patch("UnityEngine.Transform", "get_localScale")] public static Vector3 A7(Transform t) => T(t).s;
    [Patch("UnityEngine.Transform", "set_localScale")] public static void A8(Transform t, Vector3 v) => T(t).s = v;
    [Patch("UnityEngine.Transform", "get_position")] public static Vector3 A9(Transform t) => L2W(t).GetColumn(3);
    [Patch("UnityEngine.Transform", "set_position")] public static void B1(Transform t, Vector3 v) => T(t).p = T(t).parent is null ? v : Inv(L2W(T(t).parent)).MultiplyPoint3x4(v);
    [Patch("UnityEngine.Transform", "get_rotation")] public static Quaternion B2(Transform t) => WRot(t);
    [Patch("UnityEngine.Transform", "set_rotation")] public static void B3(Transform t, Quaternion q) => T(t).r = T(t).parent is null ? q : Quaternion.Inverse(WRot(T(t).parent)) * q;
    [Patch("UnityEngine.Transform", "SetPositionAndRotation")] public static void B4(Transform t, Vector3 p, Quaternion q) { B1(t, p); B3(t, q); }
    [Patch("UnityEngine.Transform", "get_lossyScale")] public static Vector3 B5(Transform t) { Matrix4x4 m = L2W(t); return MScale(ref m); }
    [Patch("UnityEngine.Transform", "get_parentInternal")] public static Transform B6(Transform t) => T(t).parent;
    [Patch("UnityEngine.Transform", "set_parentInternal")] public static void B7(Transform t, Transform p) => Par(t, p, true);
    [Patch("UnityEngine.Transform", "GetParent")] public static Transform B8(Transform t) => T(t).parent;
    [Patch("UnityEngine.Transform", "SetParent")] public static void Par(Transform t, Transform p, bool stay)
    {
        Vector3 wp = A9(t); Quaternion wr = WRot(t); Vector3 ws = B5(t); if (!(T(t).parent is null)) T(T(t).parent).kids.Remove(t); T(t).parent = p; if (!(p is null)) T(p).kids.Add(t);
        if (stay) { B1(t, wp); B3(t, wr); Vector3 ps = p is null ? Vector3.one : B5(p); T(t).s = new Vector3(ws.x / ps.x, ws.y / ps.y, ws.z / ps.z); }
    }
    [Patch("UnityEngine.Transform", "SetParent")] public static void Par1(Transform t, Transform p) => Par(t, p, true);
    [Patch("UnityEngine.Transform", "get_childCount")] public static int B9(Transform t) => T(t).kids.Count;
    [Patch("UnityEngine.Transform", "GetChild")] public static Transform C1(Transform t, int i) => T(t).kids[i];
    [Patch("UnityEngine.Transform", "GetSiblingIndex")] public static int Sib(Transform t) => T(t).parent is null ? 0 : T(T(t).parent).kids.IndexOf(t);
    [Patch("UnityEngine.Transform", "TransformPoint")] public static Vector3 C2(Transform t, Vector3 v) => L2W(t).MultiplyPoint3x4(v);
    [Patch("UnityEngine.Transform", "InverseTransformPoint")] public static Vector3 C3(Transform t, Vector3 v) => Inv(L2W(t)).MultiplyPoint3x4(v);
    [Patch("UnityEngine.Transform", "TransformVector")] public static Vector3 C4(Transform t, Vector3 v) => L2W(t).MultiplyVector(v);
    [Patch("UnityEngine.Transform", "InverseTransformVector")] public static Vector3 C5(Transform t, Vector3 v) => Inv(L2W(t)).MultiplyVector(v);
    [Patch("UnityEngine.Transform", "TransformDirection")] public static Vector3 C6(Transform t, Vector3 v) => WRot(t) * v;
    [Patch("UnityEngine.Transform", "InverseTransformDirection")] public static Vector3 C7(Transform t, Vector3 v) => Quaternion.Inverse(WRot(t)) * v;
    [Patch("UnityEngine.Transform", "FindRelativeTransformWithPath")] public static Transform C8(Transform t, string path, bool activeOnly) { foreach (string part in path.Split('/')) { t = T(t).kids.FirstOrDefault(k => Name(k) == part); if (t is null) return null; } return t; }
    [Patch("UnityEngine.Transform", "IsChildOf")] public static bool C9(Transform t, Transform p) { for (; !(t is null); t = T(t).parent) if (ReferenceEquals(t, p)) return true; return false; }
    [Patch("UnityEngine.Transform", "GetRoot")] public static Transform D1(Transform t) { while (!(T(t).parent is null)) t = T(t).parent; return t; }
    // ---- Quaternion / Vector
    [Patch("UnityEngine.Quaternion", "Internal_FromEulerRad")] public static Quaternion FromEuler(Vector3 e) { Quaternion Ax(Vector3 a, float x) => new Quaternion(a.x * Mathf.Sin(x / 2), a.y * Mathf.Sin(x / 2), a.z * Mathf.Sin(x / 2), Mathf.Cos(x / 2)); return Ax(Vector3.up, e.y) * Ax(Vector3.right, e.x) * Ax(Vector3.forward, e.z); }
    [Patch("UnityEngine.Quaternion", "Internal_ToEulerRad")] public static Vector3 ToEuler(Quaternion q) { Matrix4x4 m = Matrix4x4.Rotate(q); float x = Mathf.Asin(Mathf.Clamp(-m.m12, -1, 1)); return Mathf.Abs(m.m12) < 0.99999f ? new Vector3(x, Mathf.Atan2(m.m02, m.m22), Mathf.Atan2(m.m10, m.m11)) : new Vector3(x, Mathf.Atan2(-m.m20, m.m00), 0); }
    [Patch("UnityEngine.Quaternion", "AngleAxis")] public static Quaternion AngAx(float a, Vector3 v) { v = v.normalized; float h = a * Mathf.Deg2Rad / 2; return v == Vector3.zero ? Quaternion.identity : new Quaternion(v.x * Mathf.Sin(h), v.y * Mathf.Sin(h), v.z * Mathf.Sin(h), Mathf.Cos(h)); }
    [Patch("UnityEngine.Quaternion", "Inverse")] public static Quaternion QInv(Quaternion q) => new Quaternion(-q.x, -q.y, -q.z, q.w);
    [Patch("UnityEngine.Quaternion", "FromToRotation")] public static Quaternion FromTo(Vector3 a, Vector3 b) { a = a.normalized; b = b.normalized; float d = Vector3.Dot(a, b); if (d > 0.999999f) return Quaternion.identity; if (d < -0.999999f) { Vector3 x = Vector3.Cross(a, Vector3.right); if (x.sqrMagnitude < 1e-4f) x = Vector3.Cross(a, Vector3.up); return AngAx(180, x); } return AngAx(Mathf.Acos(d) * Mathf.Rad2Deg, Vector3.Cross(a, b)); }
    static Quaternion FromBasis(Vector3 x, Vector3 y, Vector3 z) { var m = new System.Numerics.Matrix4x4(x.x, x.y, x.z, 0, y.x, y.y, y.z, 0, z.x, z.y, z.z, 0, 0, 0, 0, 1); var q = System.Numerics.Quaternion.CreateFromRotationMatrix(m); return new Quaternion(q.X, q.Y, q.Z, q.W); }
    [Patch("UnityEngine.Quaternion", "LookRotation")] public static Quaternion Look(Vector3 f, Vector3 u) { f = f.normalized; if (f == Vector3.zero) return Quaternion.identity; Vector3 r = Vector3.Cross(u, f); if (r.sqrMagnitude < 1e-8f) return FromTo(Vector3.forward, f); r = r.normalized; return FromBasis(r, Vector3.Cross(f, r), f); }
    [Patch("UnityEngine.Quaternion", "LookRotation")] public static Quaternion Look1(Vector3 f) => Look(f, Vector3.up);
    [Patch("UnityEngine.Quaternion", "Slerp")] public static Quaternion Slerp(Quaternion a, Quaternion b, float t) { var q = System.Numerics.Quaternion.Slerp(new(a.x, a.y, a.z, a.w), new(b.x, b.y, b.z, b.w), Mathf.Clamp01(t)); return new Quaternion(q.X, q.Y, q.Z, q.W); }
    [Patch("UnityEngine.Quaternion", "Lerp")] public static Quaternion QLerp(Quaternion a, Quaternion b, float t) => Slerp(a, b, t);
    [Patch("UnityEngine.Mathf", "PerlinNoise")] public static float Perlin(float x, float y) => 0.5f + 0.25f * (Mathf.Sin(x * 6.1f + y * 2.3f) + Mathf.Sin(y * 5.3f - x * 1.7f));
    static System.Random rng = new(7);
    [Patch("UnityEngine.Random", "get_value")] public static float Rv() => (float)rng.NextDouble();
    [Patch("UnityEngine.Random", "Range")] public static float Rr(float a, float b) => a + (b - a) * Rv();
    [Patch("UnityEngine.Random", "RandomRangeInt")] public static int Ri(int a, int b) => b <= a ? a : rng.Next(a, b);
    [Patch("UnityEngine.Random", "InitState")] public static void Rs(int s) => rng = new(s);
    [Patch("UnityEngine.Time", "get_time")] public static float Tm() => Now;
    [Patch("UnityEngine.Time", "get_unscaledTime")] public static float Tu() => Now;
    [Patch("UnityEngine.Time", "get_deltaTime")] public static float Td() => Delta;
    [Patch("UnityEngine.Time", "get_unscaledDeltaTime")] public static float Tdu() => Delta;
    [Patch("UnityEngine.Time", "get_frameCount")] public static int Tf() => Frame;
    [Patch("UnityEngine.Application", "get_isPlaying")] public static bool Playing() => true;
    // ---- Debug
    [Patch("UnityEngine.Debug", "Log")] public static void Log(object o) => Console.Error.WriteLine("Log: " + o);
    [Patch("UnityEngine.Debug", "LogWarning")] public static void LogW(object o) => Console.Error.WriteLine("Warning: " + o);
    [Patch("UnityEngine.Debug", "LogError")] public static void LogE(object o) => Console.Error.WriteLine("Error: " + o);
    [Patch("UnityEngine.Debug", "LogException")] public static void LogX(Exception o) => Console.Error.WriteLine("Exception: " + o);
    // ---- Mesh
    [Patch("UnityEngine.MeshFilter", "get_sharedMesh")] public static Mesh Shared(MeshFilter f) => PropGet<Mesh>(f, "mesh");
    [Patch("UnityEngine.MeshFilter", "set_sharedMesh")] public static void SetShared(MeshFilter f, Mesh m) => PropSet(f, "mesh", m);
    [Patch("UnityEngine.MeshFilter", "get_mesh")] public static Mesh Own1(MeshFilter f) => PropGet<Mesh>(f, "mesh");
    [Patch("UnityEngine.MeshFilter", "set_mesh")] public static void Own2(MeshFilter f, Mesh m) => PropSet(f, "mesh", m);
    [Patch("UnityEngine.Mesh", "get_vertices")] public static Vector3[] Mv(Mesh m) => (Vector3[])M(m).v.Clone();
    [Patch("UnityEngine.Mesh", "set_vertices")] public static void Msv(Mesh m, Vector3[] v) { M(m).v = v; RecalcB(m); }
    [Patch("UnityEngine.Mesh", "SetVertices")] public static void Msv2(Mesh m, Vector3[] v) => Msv(m, (Vector3[])v.Clone());
    [Patch("UnityEngine.Mesh", "SetVertices")] public static void Msv3(Mesh m, List<Vector3> v) => Msv(m, v.ToArray());
    [Patch("UnityEngine.Mesh", "get_normals")] public static Vector3[] Mn(Mesh m) => (Vector3[])M(m).n.Clone();
    [Patch("UnityEngine.Mesh", "set_normals")] public static void Msn(Mesh m, Vector3[] v) => M(m).n = v;
    [Patch("UnityEngine.Mesh", "SetNormals")] public static void Msn2(Mesh m, Vector3[] v) => M(m).n = (Vector3[])v.Clone();
    [Patch("UnityEngine.Mesh", "SetNormals")] public static void Msn3(Mesh m, List<Vector3> v) => M(m).n = v.ToArray();
    [Patch("UnityEngine.Mesh", "set_tangents")] public static void Mst(Mesh m, Vector4[] v) => M(m).t = v;
    [Patch("UnityEngine.Mesh", "SetTangents")] public static void Mst2(Mesh m, Vector4[] v) => M(m).t = (Vector4[])v.Clone();
    [Patch("UnityEngine.Mesh", "get_uv")] public static Vector2[] Mu(Mesh m) => (Vector2[])M(m).uv.Clone();
    [Patch("UnityEngine.Mesh", "set_uv")] public static void Msu(Mesh m, Vector2[] v) => M(m).uv = v;
    [Patch("UnityEngine.Mesh", "SetUVs")] public static void Msu2(Mesh m, int c, Vector2[] v) { if (c == 0) M(m).uv = (Vector2[])v.Clone(); }
    [Patch("UnityEngine.Mesh", "SetUVs")] public static void Msu3(Mesh m, int c, List<Vector2> v) { if (c == 0) M(m).uv = v.ToArray(); }
    [Patch("UnityEngine.Mesh", "set_colors")] public static void Msc(Mesh m, Color[] v) => M(m).c = v;
    [Patch("UnityEngine.Mesh", "SetColors")] public static void Msc2(Mesh m, List<Color> v) => M(m).c = v.ToArray();
    static void Tri(Mesh m, IEnumerable<int> t, int sub) { while (M(m).tris.Count <= sub) M(m).tris.Add(new int[0]); M(m).tris[sub] = t.ToArray(); }
    [Patch("UnityEngine.Mesh", "get_triangles")] public static int[] Mt(Mesh m) => M(m).tris.SelectMany(x => x).ToArray();
    [Patch("UnityEngine.Mesh", "set_triangles")] public static void Mst(Mesh m, int[] t) { M(m).tris = new() { (int[])t.Clone() }; }
    [Patch("UnityEngine.Mesh", "SetTriangles")] public static void Mt1(Mesh m, int[] t, int s) => Tri(m, t, s);
    [Patch("UnityEngine.Mesh", "SetTriangles")] public static void Mt2(Mesh m, List<int> t, int s) => Tri(m, t, s);
    [Patch("UnityEngine.Mesh", "SetTriangles")] public static void Mt3(Mesh m, int[] t, int s, bool b) => Tri(m, t, s);
    [Patch("UnityEngine.Mesh", "SetTriangles")] public static void Mt4(Mesh m, List<int> t, int s, bool b) => Tri(m, t, s);
    [Patch("UnityEngine.Mesh", "GetTriangles")] public static int[] Mt5(Mesh m, int s) => M(m).tris[s];
    [Patch("UnityEngine.Mesh", "get_subMeshCount")] public static int Msub(Mesh m) => M(m).tris.Count;
    [Patch("UnityEngine.Mesh", "set_subMeshCount")] public static void Msub2(Mesh m, int n) { while (M(m).tris.Count < n) M(m).tris.Add(new int[0]); while (M(m).tris.Count > n) M(m).tris.RemoveAt(n); }
    [Patch("UnityEngine.Mesh", "get_vertexCount")] public static int Mvc(Mesh m) => M(m).v.Length;
    [Patch("UnityEngine.Mesh", "Clear")] public static void Mc(Mesh m) { string p = null; MeshS s = new(); s.prim = p; meshes[m] = s; }
    [Patch("UnityEngine.Mesh", "Clear")] public static void Mc2(Mesh m, bool k) => Mc(m);
    [Patch("UnityEngine.Mesh", "get_bounds")] public static Bounds Mb(Mesh m) => M(m).b;
    [Patch("UnityEngine.Mesh", "set_bounds")] public static void Mb2(Mesh m, Bounds b) => M(m).b = b;
    [Patch("UnityEngine.Mesh", "RecalculateBounds")] public static void RecalcB(Mesh m) { MeshS s = M(m); if (s.v.Length == 0) { s.b = default; return; } Vector3 a = s.v[0], b = a; foreach (Vector3 q in s.v) { a = Vector3.Min(a, q); b = Vector3.Max(b, q); } s.b = new Bounds((a + b) / 2, b - a); }
    [Patch("UnityEngine.Mesh", "RecalculateNormals")] public static void RecalcN(Mesh m) { MeshS s = M(m); s.n = new Vector3[s.v.Length]; foreach (int[] t in s.tris) for (int i = 0; i + 2 < t.Length; i += 3) { Vector3 n = Vector3.Cross(s.v[t[i + 1]] - s.v[t[i]], s.v[t[i + 2]] - s.v[t[i]]); s.n[t[i]] += n; s.n[t[i + 1]] += n; s.n[t[i + 2]] += n; } for (int i = 0; i < s.n.Length; i++) s.n[i] = s.n[i].normalized; }
    // ---- Renderer / Material
    [Patch("UnityEngine.Renderer", "get_sharedMaterial")] public static Material Rm(Renderer r) => PropGet<Material[]>(r, "mats")?.FirstOrDefault();
    [Patch("UnityEngine.Renderer", "set_sharedMaterial")] public static void SetMat(Renderer r, Material m) => PropSet(r, "mats", new[] { m });
    [Patch("UnityEngine.Renderer", "get_material")] public static Material Rm2(Renderer r) => Rm(r);
    [Patch("UnityEngine.Renderer", "set_material")] public static void Rm3(Renderer r, Material m) => SetMat(r, m);
    [Patch("UnityEngine.Renderer", "get_sharedMaterials")] public static Material[] Rm4(Renderer r) => PropGet<Material[]>(r, "mats") ?? new Material[0];
    [Patch("UnityEngine.Renderer", "set_sharedMaterials")] public static void Rm5(Renderer r, Material[] m) => PropSet(r, "mats", m);
    [Patch("UnityEngine.Renderer", "get_materials")] public static Material[] Rm6(Renderer r) => Rm4(r);
    [Patch("UnityEngine.Renderer", "set_materials")] public static void Rm7(Renderer r, Material[] m) => Rm5(r, m);
    [Patch("UnityEngine.Renderer", "get_bounds")] public static Bounds Rb(Renderer r) { Mesh m = GetC(Go(r), typeof(MeshFilter)) is MeshFilter f ? Shared(f) : null; Matrix4x4 w = L2W(CTr(r)); if (m is null || M(m).v.Length == 0) return new Bounds(w.GetColumn(3), Vector3.zero); Bounds b = M(m).b; Bounds o = new Bounds(w.MultiplyPoint3x4(b.center), Vector3.zero); for (int i = 0; i < 8; i++) o.Encapsulate(w.MultiplyPoint3x4(b.center + Vector3.Scale(b.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2 - 1)))); return o; }
    static readonly Dictionary<string, int> pid = new(); static readonly List<string> pname = new();
    [Patch("UnityEngine.Shader", "PropertyToID")] public static int Pid(string n) { if (!pid.TryGetValue(n, out int i)) { pid[n] = i = pname.Count; pname.Add(n); } return i; }
    public static string PName(int i) => pname[i];
    static Shader shader; [Patch("UnityEngine.Shader", "Find")] public static Shader Sh(string n) => shader ??= (Shader)RuntimeHelpers.GetUninitializedObject(typeof(Shader));
    static readonly HashSet<string> known = new("_Color _BaseColor _Metallic _Smoothness _Glossiness _GlossMapScale _EmissionColor _BaseMap _MainTex _BumpMap _BumpScale _MetallicGlossMap _EmissionMap _Surface _Blend _BlendModePreserveSpecular _SrcBlend _DstBlend _SrcBlendAlpha _DstBlendAlpha _ZWrite _Cull _Cutoff".Split(' '));
    [Patch("UnityEngine.Material", "CreateWithMaterial")] public static void Mcm(Material self, Material src) { MatS a = Mt(self); if (src is null) return; MatS b = Mt(src); a.col = new(b.col); a.f = new(b.f); a.tex = new(b.tex); a.kw = new(b.kw); a.queue = b.queue; SetName(self, Name(src)); }
    [Patch("UnityEngine.Material", "CreateWithShader")] public static void Mcs(Material self, Shader s) => Mt(self);
    [Patch("UnityEngine.Material", "get_shader")] public static Shader Msh(Material m) => Sh("");
    [Patch("UnityEngine.Material", "HasProperty")] public static bool Mh(Material m, int id) => known.Contains(PName(id));
    [Patch("UnityEngine.Material", "HasProperty")] public static bool Mh2(Material m, string id) => known.Contains(id);
    [Patch("UnityEngine.Material", "SetColorImpl")] public static void Mc1(Material m, int id, Color c) => Mt(m).col[id] = c;
    [Patch("UnityEngine.Material", "GetColorImpl")] public static Color Mc3(Material m, int id) => Mt(m).col.TryGetValue(id, out Color c) ? c : PName(id) == "_EmissionColor" ? Color.black : Color.white;
    [Patch("UnityEngine.Material", "SetFloatImpl")] public static void Mf1(Material m, int id, float v) => Mt(m).f[id] = v;
    [Patch("UnityEngine.Material", "GetFloatImpl")] public static float Mf2(Material m, int id) => Mt(m).f.TryGetValue(id, out float v) ? v : 0;
    [Patch("UnityEngine.Material", "SetTextureImpl")] public static void Mx1(Material m, int id, Texture v) => Mt(m).tex[id] = v;
    [Patch("UnityEngine.Material", "GetTextureImpl")] public static Texture Mx2(Material m, int id) => Mt(m).tex.TryGetValue(id, out Texture v) ? v : null;
    [Patch("UnityEngine.Material", "get_color")] public static Color Mg(Material m) => Mc3(m, Pid("_Color"));
    [Patch("UnityEngine.Material", "set_color")] public static void Ms(Material m, Color c) { Mt(m).col[Pid("_Color")] = c; Mt(m).col[Pid("_BaseColor")] = c; }
    [Patch("UnityEngine.Material", "EnableKeyword")] public static void Mk1(Material m, string k) => Mt(m).kw.Add(k);
    [Patch("UnityEngine.Material", "DisableKeyword")] public static void Mk2(Material m, string k) => Mt(m).kw.Remove(k);
    [Patch("UnityEngine.Material", "IsKeywordEnabled")] public static bool Mk3(Material m, string k) => Mt(m).kw.Contains(k);
    [Patch("UnityEngine.Material", "SetOverrideTag")] public static void Mo(Material m, string a, string b) { }
    // ---- Resources / textures
    [Patch("UnityEngine.Resources", "Load")] public static UObj Load(string path, Type t)
    {
        foreach (string ext in new[] { ".bytes", ".txt", ".png", ".jpg" }) { string f = Path.Combine(ResourcesDir, path + ext); if (!File.Exists(f)) continue; if (typeof(Texture).IsAssignableFrom(t) != (ext == ".png" || ext == ".jpg")) continue; if (t != typeof(TextAsset) && !typeof(Texture).IsAssignableFrom(t)) continue; UObj o = (UObj)RuntimeHelpers.GetUninitializedObject(t); SetName(o, Path.GetFileNameWithoutExtension(f)); PropSet(o, "file", f); return o; }
        return null;
    }
    [Patch("UnityEngine.TextAsset", "get_bytes")] public static byte[] Tb(TextAsset t) => File.ReadAllBytes(PropGet<string>(t, "file"));
    [Patch("UnityEngine.TextAsset", "get_text")] public static string Tt(TextAsset t) => File.ReadAllText(PropGet<string>(t, "file"));
    public static string FileOf(UObj o) => o is null ? null : PropGet<string>(o, "file");
    [Patch("UnityEngine.Texture", "get_graphicsFormat")] public static UnityEngine.Experimental.Rendering.GraphicsFormat Tgf(Texture t) => UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_UNorm;
    [Patch("UnityEngine.MonoBehaviour", "StartCoroutine")] public static Coroutine Co(MonoBehaviour b, IEnumerator e) => null;
}
