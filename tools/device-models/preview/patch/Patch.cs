// Copies the Unity assemblies and puts the methods of engine/Fake.cs (marked [Patch]) in place of the native ones: patch.dll <unity dlls> <FakeUnity.dll> <out>.
using Mono.Cecil; using Mono.Cecil.Cil; using System; using System.Collections.Generic; using System.IO; using System.Linq;
string inDir = args[0], fakeDll = args[1], outDir = args[2]; Directory.CreateDirectory(outDir);
var res = new DefaultAssemblyResolver(); res.AddSearchDirectory(inDir); res.AddSearchDirectory(Path.GetDirectoryName(fakeDll));
var fake = AssemblyDefinition.ReadAssembly(fakeDll, new ReaderParameters { AssemblyResolver = res }).MainModule; var ft = fake.GetType("Fake");
var patches = new Dictionary<string, List<MethodDefinition>>();
foreach (var m in ft.Methods) foreach (var a in m.CustomAttributes.Where(a => a.AttributeType.Name == "PatchAttribute")) { string k = a.ConstructorArguments[0].Value + "::" + a.ConstructorArguments[1].Value; if (!patches.TryGetValue(k, out var l)) patches[k] = l = new(); l.Add(m); }
var used = new HashSet<string>(); int ext = 0, hit = 0;
string N(TypeReference t) { t = t is RequiredModifierType q ? q.ElementType : t; if (t is GenericParameter) return "T"; if (t is ByReferenceType b) return N(b.ElementType) + "&"; if (t is ArrayType a) return N(a.ElementType) + "[]"; if (t is GenericInstanceType g) return g.ElementType.Name + "<" + string.Join(",", g.GenericArguments.Select(N)) + ">"; return t.Name; }
foreach (string f in Directory.GetFiles(inDir, "*.dll"))
{
    var asm = AssemblyDefinition.ReadAssembly(f, new ReaderParameters { AssemblyResolver = res }); var mod = asm.MainModule;
    if (Path.GetFileName(f) == "UnityEngine.dll") { asm.Write(Path.Combine(outDir, Path.GetFileName(f))); continue; }
    var getP = ft.Methods.First(m => m.Name == "PropGet"); var setP = ft.Methods.First(m => m.Name == "PropSet");
    foreach (var t in mod.GetTypes()) foreach (var m in t.Methods.ToArray())
    {
        bool isExt = !m.HasBody && !m.IsAbstract && !m.IsRuntime; string key = t.FullName + "::" + m.Name; MethodDefinition rep = null;
        if (patches.TryGetValue(key, out var cand)) { var sig = m.Parameters.Select(p => N(p.ParameterType)).ToList(); if (!m.IsStatic) sig.Insert(0, N(t) + (t.IsValueType ? "&" : "")); rep = cand.FirstOrDefault(c => c.GenericParameters.Count == m.GenericParameters.Count && c.Parameters.Select(p => N(p.ParameterType)).SequenceEqual(sig)); if (rep != null) { used.Add(rep.Name); hit++; } }
        if (rep == null && !isExt) continue; if (rep == null) ext++;
        m.PInvokeInfo = null; m.IsPInvokeImpl = false; m.ImplAttributes = MethodImplAttributes.IL | MethodImplAttributes.Managed;
        m.Body = new MethodBody(m) { InitLocals = true }; var il = m.Body.GetILProcessor(); int off = m.IsStatic ? 0 : 1; bool self = !m.IsStatic && !t.IsValueType;
        if (rep != null) { for (int i = 0; i < m.Parameters.Count + off; i++) il.Emit(OpCodes.Ldarg, i == 0 && off == 1 ? m.Body.ThisParameter : m.Parameters[i - off]); MethodReference r = mod.ImportReference(rep); if (m.HasGenericParameters) { var g = new GenericInstanceMethod(r); foreach (var p in m.GenericParameters) g.GenericArguments.Add(p); r = g; } il.Emit(OpCodes.Call, r); il.Emit(OpCodes.Ret); continue; }
        string n = m.Name; bool inj = n.EndsWith("_Injected"); string pn = inj ? n[..^9] : n; bool usable = m.IsStatic || self; string prop = pn.Length > 4 ? (m.IsStatic ? t.Name + "." : "") + pn[4..] : "";
        void This() { if (self) il.Emit(OpCodes.Ldarg_0); else il.Emit(OpCodes.Ldnull); il.Emit(OpCodes.Ldstr, prop); }
        bool simple(TypeReference x) => !(x is PointerType) && !(x is ByReferenceType) && !(x is GenericParameter) && x.Name != "Void";
        if (usable && pn.StartsWith("get_") && !inj && m.Parameters.Count == 0 && simple(m.ReturnType)) { This(); var g = new GenericInstanceMethod(mod.ImportReference(getP)); g.GenericArguments.Add(m.ReturnType); il.Emit(OpCodes.Call, g); il.Emit(OpCodes.Ret); continue; }
        if (usable && pn.StartsWith("get_") && inj && m.Parameters.Count == 1) { var vt = ((ByReferenceType)m.Parameters[0].ParameterType).ElementType; il.Emit(OpCodes.Ldarg, m.Parameters[0]); This(); var g = new GenericInstanceMethod(mod.ImportReference(getP)); g.GenericArguments.Add(vt); il.Emit(OpCodes.Call, g); il.Emit(OpCodes.Stobj, vt); il.Emit(OpCodes.Ret); continue; }
        if (usable && pn.StartsWith("set_") && m.Parameters.Count == 1 && m.ReturnType.Name == "Void") { var pt = m.Parameters[0].ParameterType; This(); il.Emit(OpCodes.Ldarg, m.Parameters[0]); if (inj) { pt = ((ByReferenceType)pt).ElementType; il.Emit(OpCodes.Ldobj, pt); } if (!(pt is PointerType)) { if (pt.IsValueType) il.Emit(OpCodes.Box, pt); il.Emit(OpCodes.Call, mod.ImportReference(setP)); } il.Emit(OpCodes.Ret); continue; }
        foreach (var p in m.Parameters.Where(p => p.IsOut && p.ParameterType is ByReferenceType)) { il.Emit(OpCodes.Ldarg, p); il.Emit(OpCodes.Initobj, ((ByReferenceType)p.ParameterType).ElementType); }
        if (m.ReturnType.Name != "Void") { var v = new VariableDefinition(m.ReturnType); m.Body.Variables.Add(v); if (m.ReturnType is ByReferenceType) { il.Emit(OpCodes.Ldnull); il.Emit(OpCodes.Throw); continue; } il.Emit(OpCodes.Ldloca, v); il.Emit(OpCodes.Initobj, m.ReturnType); il.Emit(OpCodes.Ldloc, v); }
        il.Emit(OpCodes.Ret);
    }
    asm.Write(Path.Combine(outDir, Path.GetFileName(f)));
}
Console.WriteLine($"patched {hit}, native {ext}; unused: " + string.Join(" ", patches.SelectMany(p => p.Value.Select(m => (p.Key, m))).Where(x => !used.Contains(x.m.Name)).Select(x => x.Key + "(" + string.Join(",", x.m.Parameters.Select(q => N(q.ParameterType))) + ")")));
