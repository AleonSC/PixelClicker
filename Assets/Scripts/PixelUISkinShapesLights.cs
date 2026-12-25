// ---- System notes ----
// PixelUISkinShapesLights.cs
//   Part of PixelUISkinShapes (partial): the light that runs ALONG a rounded edge, and the pixel dust.
//   * Strip: a soft line following a stretch of a window's rounded edge. Corners() uses it for the lit corners of every window (still, part of the window itself).
//   * BuildLights: the MOVING lights of one window, drawn by PixelWindowLights on a layer of its own: two lights chasing each other round the rim (their
//     colour follows the rim's), and small squares twinkling at both ends of the title bar, thinning out towards the title.
//   Plain maths like the rest of PixelUISkinShapes, so tools/ui-preview draws it too.
// ---------------------------------------------------
using UnityEngine;

/// <summary>Everything the moving lights of one window depend on (PixelWindowLights).</summary>
public struct SkinLights
{
    /// <summary>The window's body colour and the two accent colours (as in SkinLook).</summary>
    public Color body, accentA, accentB;
    /// <summary>The window's opacity.</summary>
    public float alpha;
    /// <summary>Height of its title bar (0 = none, so no pixels either).</summary>
    public float header;
    /// <summary>How far round the rim the first light is (1 = a whole lap; the second one is always half a lap ahead).</summary>
    public float lap;
    /// <summary>Seconds, for the twinkling.</summary>
    public float time;
    /// <summary>How strong the running lights / the pixels are (0 = none).</summary>
    public float light, pixels;
    /// <summary>1 as the window opens, fading to 0: everything is brighter.</summary>
    public float boost;
}

public static partial class PixelUISkinShapes
{
    /// <summary>The line down the middle of a window's rim, measured clockwise from the left end of its top side.</summary>
    private struct Edge4
    {
        private float left, bottom, right, top, radius, across, down, arc;
        public float length;

        public Edge4(Rect r, float scale, float inset)
        {
            radius = Mathf.Max(0.5f, Mathf.Min(CornerRadius * scale, Mathf.Min(r.width, r.height) * 0.5f) - inset);
            left = r.xMin + inset; right = r.xMax - inset; bottom = r.yMin + inset; top = r.yMax - inset;
            across = Mathf.Max(0f, right - left - 2f * radius);
            down = Mathf.Max(0f, top - bottom - 2f * radius);
            arc = radius * Mathf.PI * 0.5f;
            length = 2f * (across + down) + 4f * arc;
        }

        /// <summary>Where the top left corner's middle is / the bottom right one's.</summary>
        public float TopLeft => length - arc * 0.5f;
        public float BottomRight => across + arc + down + arc * 0.5f;

        /// <summary>The stretch 's' is on: 0 top, 1 its right corner, 2 right side, ... 7 the top left corner. 'along' = how far into it, 'size' = how long it is.</summary>
        private int Part(float s, out float along, out float size)
        {
            along = Mathf.Repeat(s, length);
            for (int i = 0; ; i++)
            {
                size = (i & 1) == 1 ? arc : (i & 2) == 0 ? across : down;
                if (along < size || i == 7) return i;
                along -= size;
            }
        }

        /// <summary>The point 's' along the edge and the direction pointing outwards there.</summary>
        public void At(float s, out float x, out float y, out float outX, out float outY)
        {
            int part = Part(s, out float along, out _);
            // The corner this stretch is, or starts from; angles clockwise from straight up.
            float angle = (part >> 1) * 90f + ((part & 1) == 1 ? along / arc * 90f : 0f), a = angle * Mathf.PI / 180f;
            outX = Mathf.Sin(a); outY = Mathf.Cos(a);
            switch (part)
            {
                case 0: x = left + radius + along; y = top; return;
                case 2: x = right; y = top - radius - along; return;
                case 4: x = right - radius - along; y = bottom; return;
                case 6: x = left; y = bottom + radius + along; return;
            }
            x = (part == 1 || part == 3 ? right - radius : left + radius) + outX * radius;
            y = (part == 1 || part == 7 ? top - radius : bottom + radius) + outY * radius;
        }

        /// <summary>The next point worth a vertex: short steps round a corner, up to 'step' on a side, never past the end of either.</summary>
        public float Next(float s, float step)
        {
            int part = Part(s, out float along, out float size);
            return s + Mathf.Max(0.05f, Mathf.Min(size - along, (part & 1) == 1 ? arc / 6f + 0.01f : step));
        }
    }

    /// <summary>A soft line along the edge, from 'from' on for 'length'. A comet: faint tail, bright round head; otherwise strongest in the middle. Coloured like the rim at each place, 'white' = how much lighter.</summary>
    private static void Strip(SkinMesh mesh, Rect r, Edge4 edge, float from, float length, float halfWidth, Color a, Color b, float white, float strength, bool comet)
    {
        float s = from, end = from + length, head = comet ? Mathf.Min(halfWidth * 2f, length * 0.3f) : 0f;   // (head = its last stretch, where it narrows to a round end)
        int before = -1;
        while (true)
        {
            float t = (s - from) / length, left = end - s, width = halfWidth;
            float k = comet ? t * t : Mathf.Sin(t * Mathf.PI);
            if (left < head) { float u = 1f - Mathf.Max(0f, left) / head; width *= Mathf.Sqrt(Mathf.Max(0f, 1f - u * u)); }
            edge.At(s, out float x, out float y, out float outX, out float outY);
            Color c = Color.Lerp(a, b, ((x - r.xMin) / r.width + (r.yMax - y) / r.height) * 0.5f);
            c = Alpha(Color.Lerp(c, Color.white, white * k), strength * k);
            Color none = Alpha(c, 0f);
            int first = mesh.Add(x - outX * width, y - outY * width, SolidUV, none);
            mesh.Add(x, y, SolidUV, c);
            mesh.Add(x + outX * width, y + outY * width, SolidUV, none);
            if (before >= 0)
            {
                mesh.Quad(before, before + 1, first + 1, first);
                mesh.Quad(before + 1, before + 2, first + 2, first + 1);
            }
            before = first;
            if (s >= end - 0.01f) return;
            s = Mathf.Min(end, edge.Next(s, left <= head + 0.01f ? head / 7f : Mathf.Min(length / 16f, left - head)));
        }
    }

    /// <summary>The lit top left and bottom right corners of a window.</summary>
    private static void Corners(SkinMesh mesh, Rect r, float scale, Color rimA, Color rimB, float strength)
    {
        if (r.width < 40f || r.height < 30f) return;
        Edge4 edge = new Edge4(r, scale, RimWidth * scale * 0.5f);
        float length = CornerRadius * scale * 1.6f + Mathf.Min(r.width, r.height) * 0.34f;
        for (int i = 0; i < 2; i++)
        {
            float from = (i == 0 ? edge.TopLeft : edge.BottomRight) - length * 0.5f;
            Strip(mesh, r, edge, from, length, 15f * scale, rimA, rimB, 0f, 0.4f * strength, false);
            Strip(mesh, r, edge, from, length, 5f * scale, rimA, rimB, 0.55f, strength, false);
        }
    }

    /// <summary>The moving lights of one window (see the notes at the top).</summary>
    public static void BuildLights(SkinLights look, Rect r, SkinMesh mesh)
    {
        mesh.Clear();
        if (r.width < 60f || r.height < 40f || look.alpha <= 0.001f) return;
        Color rimA = look.accentA, rimB = look.accentB;
        OwnColor(look.body, ref rimA, ref rimB);
        if (look.pixels > 0f && look.header > 30f && look.header < r.height + 1f) Dust(mesh, r, look, rimA, rimB);
        if (look.light <= 0f) return;
        Edge4 edge = new Edge4(r, WindowScale, RimWidth * WindowScale * 0.5f);
        float length = Mathf.Min(edge.length * 0.2f, 460f), strength = Mathf.Clamp01(look.light * (0.85f + 0.4f * look.boost)) * look.alpha;
        for (int i = 0; i < 2; i++)
        {
            float from = Mathf.Repeat(look.lap + i * 0.5f, 1f) * edge.length;
            Strip(mesh, r, edge, from, length, 13f + 8f * look.boost, rimA, rimB, 0.2f, 0.5f * strength, true);
            Strip(mesh, r, edge, from, length, 3f, rimA, rimB, 0.95f, strength, true);
        }
    }

    /// <summary>Little squares on a grid at both ends of the title bar, fewer and fainter towards the title, each twinkling in its own time.</summary>
    private static void Dust(SkinMesh mesh, Rect r, SkinLights look, Color rimA, Color rimB)
    {
        const float margin = 5f;
        float cell = Mathf.Clamp(look.header / 8f, 6f, 11f), square = cell - 2f, reach = Mathf.Min(r.width * 0.34f, 340f);
        float corner = CornerRadius * WindowScale;
        int columns = (int)(reach / cell), rows = (int)((look.header - margin - 3f) / cell);
        for (int side = 0; side < 2; side++)
            for (int cx = 0; cx < columns; cx++)
                for (int cy = 0; cy < rows; cy++)
                {
                    float near = 1f - (cx + 0.5f) / columns, high = 1f - cy / (float)rows;
                    if (Random01(cx, cy, side) > near * near * (0.3f + 0.5f * high)) continue;
                    float dx = margin + cx * cell, dy = margin + cy * cell;   // (its corner nearest the window's corner, from there)
                    float ox = corner - dx, oy = corner - dy;
                    if (ox > 0f && oy > 0f && ox * ox + oy * oy > (corner - 4f) * (corner - 4f)) continue;   // (it would stick out of the round corner)
                    float own = Random01(cx, cy, side + 2), wave = 0.5f + 0.5f * Mathf.Sin(look.time * (0.7f + 1.8f * own) + own * 40f);
                    float strength = Mathf.Clamp01(look.pixels * (0.12f + 0.5f * wave * wave) * (0.35f + 0.65f * near) * (1f + look.boost)) * look.alpha;
                    Color c = Alpha(Color.Lerp(side == 0 ? rimA : rimB, Color.white, 0.25f * wave), strength);
                    float x = side == 0 ? r.xMin + dx : r.xMax - dx - square, y = r.yMax - dy - square;
                    int id = mesh.Add(x, y, SolidUV, c);
                    mesh.Add(x, y + square, SolidUV, c);
                    mesh.Add(x + square, y + square, SolidUV, c);
                    mesh.Add(x + square, y, SolidUV, c);
                    mesh.Quad(id, id + 1, id + 2, id + 3);
                }
    }

    /// <summary>A number 0 - 1 that is always the same for the same place.</summary>
    private static float Random01(int x, int y, int z)
    {
        unchecked
        {
            uint h = (uint)(x * 374761393 + y * 668265263 + z * 1274126177);
            h = (h ^ (h >> 13)) * 1274126177u;
            h ^= h >> 16;
            return (h & 0xFFFF) / 65536f;
        }
    }
}
