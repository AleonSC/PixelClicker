// Builds the machines with the game's own code on the stand-in engine and writes every part (place, mesh, material, collider, text) as JSON: parts.sh. A new machine: add its Do(...) line in Main.
using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Linq; using System.Reflection; using System.Text; using UnityEngine;
public static class Runner
{
    const BindingFlags All = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
    static string F(float f) => f.ToString("0.#####", CultureInfo.InvariantCulture);
    static string C(Color c) => "[" + F(c.r) + "," + F(c.g) + "," + F(c.b) + "," + F(c.a) + "]";
    static string Q(string s) => "\"" + (s ?? "").Replace("\\", "\\\\").Replace("\"", "'").Replace("\n", " ").Replace("\r", "") + "\"";
    public static void Set(object o, string f, object v) { for (Type t = o.GetType(); t != null; t = t.BaseType) { FieldInfo x = t.GetField(f, All); if (x != null) { x.SetValue(o, v); return; } } throw new Exception("no field " + f); }
    public static object Get(object o, string f) { for (Type t = o.GetType(); t != null; t = t.BaseType) { FieldInfo x = t.GetField(f, All); if (x != null) return x.GetValue(o); } throw new Exception("no field " + f); }
    static void Dump(string file, GameObject root)
    {
        StringBuilder sb = new StringBuilder("{\"name\":" + Q(root.name) + ",\"nodes\":["); bool first = true;
        void Walk(Transform t, string path, bool on, int parent, ref int count)
        {
            int me = count++; on &= t.gameObject.activeSelf; if (!first) sb.Append(",\n"); first = false; Matrix4x4 m = t.localToWorldMatrix; Vector3 lp = t.localPosition, ls = t.localScale, le = t.localEulerAngles;
            sb.Append("{\"path\":" + Q(path) + ",\"parent\":" + parent + ",\"on\":" + (on ? 1 : 0) + ",\"lp\":[" + F(lp.x) + "," + F(lp.y) + "," + F(lp.z) + "],\"le\":[" + F(le.x) + "," + F(le.y) + "," + F(le.z) + "],\"ls\":[" + F(ls.x) + "," + F(ls.y) + "," + F(ls.z) + "],\"m\":[" + string.Join(",", Enumerable.Range(0, 12).Select(i => F(m[i / 4, i % 4]))) + "]");
            var comps = Fake.G(t.gameObject).comps; sb.Append(",\"comps\":[" + string.Join(",", comps.Skip(1).Select(c => Q(c.GetType().Name))) + "]");
            Renderer r = t.GetComponent<Renderer>(); MeshFilter mf = t.GetComponent<MeshFilter>(); Mesh mesh = mf != null ? mf.sharedMesh : null;
            if (r != null && mesh != null && r.enabled)
            {
                MeshS ms = Fake.M(mesh); sb.Append(",\"mesh\":" + Q(ms.prim ?? "custom"));
                if (ms.prim == null) { sb.Append(",\"v\":[" + string.Join(",", ms.v.Select(v => F(v.x) + "," + F(v.y) + "," + F(v.z))) + "],\"n\":[" + string.Join(",", ms.n.Select(v => F(v.x) + "," + F(v.y) + "," + F(v.z))) + "],\"uv\":[" + string.Join(",", ms.uv.Select(v => F(v.x) + "," + F(v.y))) + "],\"t\":[" + string.Join(",", ms.tris.Select(x => "[" + string.Join(",", x) + "]")) + "]"); }
                sb.Append(",\"mats\":[" + string.Join(",", r.sharedMaterials.Select(x => { if (x == null) return "null"; MatS s = Fake.Mt(x); string Tx(string n) { Texture q = x.HasProperty(n) ? x.GetTexture(n) : null; return Q(q is null ? "" : Fake.FileOf(q) ?? "code"); } return "{\"c\":" + C(x.GetColor("_BaseColor")) + ",\"m\":" + F(x.GetFloat("_Metallic")) + ",\"s\":" + F(x.GetFloat("_Smoothness")) + ",\"e\":" + (x.IsKeywordEnabled("_EMISSION") ? C(x.GetColor("_EmissionColor")) : "null") + ",\"base\":" + Tx("_BaseMap") + ",\"nor\":" + Tx("_BumpMap") + ",\"mask\":" + Tx("_MetallicGlossMap") + ",\"glow\":" + Tx("_EmissionMap") + "}"; })) + "]");
            }
            var tmp = t.GetComponent<TMPro.TMP_Text>(); if (tmp != null) sb.Append(",\"text\":" + Q(tmp.text));
            Collider col = t.GetComponent<Collider>(); if (col != null) { sb.Append(",\"col\":" + Q(col.GetType().Name + (col.isTrigger ? " trigger" : ""))); if (col is BoxCollider b && Fake.HasProp(b, "size")) sb.Append(",\"box\":[" + F(b.center.x) + "," + F(b.center.y) + "," + F(b.center.z) + "," + F(b.size.x) + "," + F(b.size.y) + "," + F(b.size.z) + "]"); }
            sb.Append("}"); foreach (Transform k in Fake.T(t).kids) Walk(k, path + "/" + k.name, on, me, ref count);
        }
        int n = 0; Walk(root.transform, "", true, -1, ref n); sb.Append("]}"); File.WriteAllText(file, sb.ToString());
        Console.WriteLine(Path.GetFileNameWithoutExtension(file) + ": " + n + " nodes");
    }
    public static int Main(string[] a)
    {
        string outDir = a[0]; Fake.ResourcesDir = Path.GetFullPath(Path.Combine(outDir, "../../../../../Assets/Resources")); Directory.CreateDirectory(outDir); var only = new HashSet<string>(a.Skip(1).Where(x => !x.StartsWith("-")));
        Material mat = new Material((Shader)null) { name = "Default" }; mat.SetFloat("_Metallic", 0); mat.SetFloat("_Smoothness", 0.5f); mat.SetFloat("_Glossiness", 0.5f);
        GameObject cube = GameObject.CreatePrimitive(PrimitiveType.Cube); cube.name = "Cube"; PixelClicker clicker = cube.AddComponent<PixelClicker>(); Set(clicker, "defaultMaterial", mat); Set(clicker, "pixelRenderer", cube.GetComponent<Renderer>());
        if (a.Contains("-old")) { Set(clicker, "useBlenderModels", false); PixelBlockModels.On = false; }   // (the old looks)
        PixelConsumables pc = new GameObject("Consumables").AddComponent<PixelConsumables>(); Set(pc, "clicker", clicker);
        Type T = typeof(PixelConsumables); T.GetMethod("EnsureDefaultPotions", All).Invoke(pc, T.GetMethod("EnsureDefaultPotions", All).GetParameters().Select(p => p.HasDefaultValue ? p.DefaultValue : null).ToArray());
        Console.WriteLine("sizes: PixelBaseSize " + F(clicker.PixelBaseSize) + " OldPixelWorldSize " + F(clicker.OldPixelWorldSize));
        void Do(string name, Func<GameObject> make) { if (only.Count > 0 && !only.Contains(name)) return; try { GameObject g = make(); if (g == null) { Console.WriteLine(name + ": null"); return; } Dump(Path.Combine(outDir, name + ".json"), g); } catch (Exception e) { while (e is TargetInvocationException && e.InnerException != null) e = e.InnerException; Console.WriteLine(name + ": FAILED " + e.GetType().Name + " " + e.Message + " " + string.Join(" < ", (e.StackTrace ?? "").Split('\n').Take(4).Select(x => x.Trim().Split(" in ")[0]))); } }
        foreach (PixelConsumables.DeviceKind k in Enum.GetValues(typeof(PixelConsumables.DeviceKind))) Do(k.ToString(), () => pc.CreateDisplayModel(k));
        object[] Args(MethodInfo m) => m.GetParameters().Select(p => p.ParameterType == typeof(PixelClicker) ? clicker : p.Name.ToLower().Contains("width") ? 1.35f * clicker.OldPixelWorldSize : p.ParameterType == typeof(bool) ? false : p.ParameterType == typeof(string) ? "x" : p.HasDefaultValue ? p.DefaultValue : p.ParameterType.IsValueType ? Activator.CreateInstance(p.ParameterType) : null).ToArray();
        foreach (Type t in new[] { typeof(PixelKiln), typeof(PixelControlLever), typeof(PixelTrashCan), typeof(PixelVacuumCleaner), typeof(PixelHuskSource), typeof(PixelCraftingCube) }) Do(t.Name.Substring(5), () => { MethodInfo m = t.GetMethod("Build", All); return (GameObject)m.Invoke(null, Args(m)); });
        PixelCoupling Coup(PixelSocketFlow flow, Color tint) { PixelCoupling c = new GameObject("Coupling").AddComponent<PixelCoupling>(); Set(c, "socket", new PixelSocket("x", Vector3.zero, Vector3.forward, flow)); c.GetType().GetMethod("Build", All).Invoke(c, new object[] { false, tint }); return c; }
        Do("CouplingWorld", () => Coup(PixelSocketFlow.Both, new Color(0.3f, 0.6f, 1f)).gameObject);
        Do("CouplingFitted", () => { PixelCoupling c = Coup(PixelSocketFlow.Intake, new Color(1f, 0.6f, 0.2f)); c.SetHoseFitting(true, 0.34f); return c.gameObject; });
        Do("DeliveryCrate", () => { GameObject g = new GameObject("Delivery Crate"); PixelDeliveryCrate c = g.AddComponent<PixelDeliveryCrate>(); var job = new DeliveryState.Job { vendor = "farmer" }; for (int i = 0; i < 3; i++) job.lines.Add(new DeliveryState.Line { type = 1 + i }); Set(c, "clicker", clicker); Set(c, "job", job); Set(c, "vendorColor", new Color(0.35f, 0.8f, 0.35f)); try { c.GetType().GetMethod("Build", All).Invoke(c, null); } catch (Exception e) { Console.WriteLine("crate: " + e.InnerException); } return g; });
        Do("ConveyorCorner", () => { GameObject all = new GameObject("Corner"), A = PixelConveyor.Place(clicker, new Vector3(0, 0, 0), new Vector3(1.5f, 0, 0)), B = PixelConveyor.Place(clicker, new Vector3(1.5f, 0, 0), new Vector3(1.5f, 0, 1.5f)); foreach (GameObject g in new[] { A, B }) typeof(PixelConveyor).GetMethod("OnEnable", All).Invoke(g.GetComponent<PixelConveyor>(), null); string key = null; GameObject j = null; PixelConveyorJoint.Refresh(A.GetComponent<PixelConveyor>(), clicker, ref key, ref j); if (j == null) Console.WriteLine("no corner"); A.transform.SetParent(all.transform, true); B.transform.SetParent(all.transform, true); return all; });
        Do("Conveyor", () => PixelConveyor.Place(clicker, new Vector3(0, 0, 0), new Vector3(4, 0, 0)));
        return 0;
    }
}
