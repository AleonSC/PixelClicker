// Reads one skinned element per line from standard input, builds it with the game's PixelUISkinShapes and prints its triangles (for render.py).
// Line: kind x y w h  color(4) body(4) accentA(4) accentB(4)  header headerLine flash hover pulse shine        (all numbers, colours 0 - 1; y up)
// Kind 'Lights' = a window's moving lights (PixelWindowLights): flash = boost, hover = lap, pulse = strength of the lights, shine = of the pixels.
// The shared picture goes to the file named by the first argument. Output per element: 'M <vertices> <triangle corners>' + the vertices + the corners.
using System;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;

public static class Program
{
    public static void Main(string[] args)
    {
        Color32[] atlas = PixelUISkinShapes.AtlasPixels();
        byte[] pixels = new byte[atlas.Length * 2];   // grey + alpha per texel, bottom row first
        for (int i = 0; i < atlas.Length; i++) { pixels[i * 2] = atlas[i].r; pixels[i * 2 + 1] = atlas[i].a; }
        File.WriteAllBytes(args[0], pixels);

        SkinMesh mesh = new SkinMesh { linear = true };   // (render.py blends like a Linear colour space project)
        StringBuilder o = new StringBuilder();
        CultureInfo inv = CultureInfo.InvariantCulture;
        string line;
        while ((line = Console.ReadLine()) != null)
        {
            string[] p = line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            if (p.Length == 0) continue;
            float F(int i) => float.Parse(p[i], inv);
            Color C(int i) => new Color(F(i), F(i + 1), F(i + 2), F(i + 3));
            Rect r = new Rect(F(1), F(2), F(3), F(4));
            if (p[0] == "Lights")
                PixelUISkinShapes.BuildLights(new SkinLights { body = C(9), alpha = F(8), accentA = C(13), accentB = C(17), header = F(21), boost = F(23), lap = F(24), time = F(24) * 11f, light = F(25), pixels = F(26) }, r, mesh);
            else PixelUISkinShapes.Build(new SkinLook
            {
                kind = (SkinKind)Enum.Parse(typeof(SkinKind), p[0]), color = C(5), body = C(9), accentA = C(13), accentB = C(17),
                header = F(21), headerLine = F(22) > 0.5f, flash = F(23), hover = F(24), pulse = F(25), shine = F(26),
            }, r, mesh);
            o.Append("M ").Append(mesh.positions.Count).Append(' ').Append(mesh.triangles.Count).Append('\n');
            for (int i = 0; i < mesh.positions.Count; i++)
            {
                Vector3 v = mesh.positions[i]; Vector2 u = mesh.uvs[i]; Color32 c = mesh.colors[i];
                o.Append(v.x.ToString("R", inv)).Append(' ').Append(v.y.ToString("R", inv)).Append(' ').Append(u.x.ToString("R", inv)).Append(' ').Append(u.y.ToString("R", inv))
                 .Append(' ').Append(c.r).Append(' ').Append(c.g).Append(' ').Append(c.b).Append(' ').Append(c.a).Append('\n');
            }
            for (int i = 0; i < mesh.triangles.Count; i++) o.Append(mesh.triangles[i]).Append(i + 1 < mesh.triangles.Count ? ' ' : '\n');
        }
        Console.Out.Write(o);
    }
}
