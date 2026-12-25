// ---- System notes ----
// PixelUISkinShapes.cs
//   The DRAWING MATHS of the UI skin (PixelUISkin): what a window, card, button, bar... looks like. Plain maths only (no scene objects, no
//   Texture2D), so tools/ui-preview can run this very code outside Unity and draw a picture of the UI.
//   * AtlasPixels(): one 512 x 256 white picture with four shapes, all used stretched in nine parts (corners keep their shape):
//     Fill (a solid rounded box), Rim (its thin outline), Inner (light fading inwards from the edge), Glow (light fading outwards). A fifth one, Dark,
//     is Fill in dark grey: in a Linear colour project Unity rounds dark vertex colours so coarsely that a navy window would show stripes, so dark
//     bodies are drawn as 'a bright colour on dark grey' instead (Nine does that by itself).
//   * Build(look, rect, mesh): stacks those shapes in layers, each with its own colour gradient, all from ONE base colour (the Image's colour, or
//     'body' for a window). So any colour code gives a button still works - the skin works out the lighter top, the darker bottom, the rim and the glow.
//   Part files: PixelUISkinShapesLights.cs (light running along a window's edge, the pixel dust).
//   Kinds: Window (deep gradient body, a rim running from accent A at the top left to accent B at the bottom right, those two corners lit up, outer glow +
//   drop shadow, a tinted header band), Button (gradient with a slight hue shift, lit top rim, a thin gleam along the top; a vivid colour also glows, outside and along the bottom; hover / press / shine), Swatch (a
//   colour chip: no hue shift, nothing outside its edge), Box (a flat card with a hairline rim that catches a little of both accents in its corners), Inset (a sunken field / picture frame), Track +
//   Bar (the two parts of a progress bar or scroll bar, round ends; a vivid fill has a bright tip), Glow (only the light: put it behind something), Frame (glow + rim, hollow),
//   Tip (a small window without a header, in the Image's own colour: tooltips, pop-ups), Line (a thin line from accent A to accent B, fading out at both ends).
//   Many scripts still give their boxes a plain dark grey of their own: Cool turns those into the theme's slate blue, so they match without touching each one.
//   To change how everything looks, change the numbers in the Build... methods below; then run tools/ui-preview/preview.sh to see it.
// ---------------------------------------------------
using System.Collections.Generic;
using UnityEngine;

/// <summary>What a skinned Image is drawn as (see the notes at the top of PixelUISkinShapes.cs).</summary>
public enum SkinKind { Window, Button, Swatch, Box, Inset, Track, Bar, Glow, Frame, Line, Tip }   // (only ever add at the end)

/// <summary>Everything the look of one skinned Image depends on.</summary>
public struct SkinLook
{
    public SkinKind kind;
    /// <summary>The Image's own colour (a window: white with the window's opacity).</summary>
    public Color color;
    /// <summary>Window only: the colour of its body.</summary>
    public Color body;
    /// <summary>Window, Tip, Box and Line: the two ends of the rim and glow / of the line.</summary>
    public Color accentA, accentB;
    /// <summary>Window only: height of the header band (0 = none).</summary>
    public float header;
    /// <summary>Window only: draw a thin accent line under the header band.</summary>
    public bool headerLine;
    /// <summary>Window only, 1 -> 0 after it opens: the rim and glow flare up.</summary>
    public float flash;
    /// <summary>Button only, 0 - 1: the mouse is over it.</summary>
    public float hover;
    /// <summary>Button only, 0 - 1: how far the ring sent out by a click has travelled (0 or 1 = no ring).</summary>
    public float pulse;
    /// <summary>Button only, 0 - 1: how far the light sweeping across it has come (0 or 1 = none).</summary>
    public float shine;
}

/// <summary>The vertices of one skinned Image, reused from one build to the next.</summary>
public sealed class SkinMesh
{
    public readonly List<Vector3> positions = new List<Vector3>(128);
    public readonly List<Color32> colors = new List<Color32>(128);
    public readonly List<Vector2> uvs = new List<Vector2>(128);
    public readonly List<int> triangles = new List<int>(512);
    /// <summary>Is the project in the Linear colour space? (PixelUISkin sets it from the Quality settings.)</summary>
    public bool linear;

    public void Clear() { positions.Clear(); colors.Clear(); uvs.Clear(); triangles.Clear(); }

    public int Add(float x, float y, Vector2 uv, Color c)
    {
        positions.Add(new Vector3(x, y, 0f));
        uvs.Add(uv);
        colors.Add(c);
        return positions.Count - 1;
    }

    /// <summary>A quad from its corners: bottom left, top left, top right, bottom right.</summary>
    public void Quad(int bl, int tl, int tr, int br)
    {
        triangles.Add(bl); triangles.Add(tl); triangles.Add(tr);
        triangles.Add(tr); triangles.Add(br); triangles.Add(bl);
    }
}

public static partial class PixelUISkinShapes
{
    // ---- the shared picture (texels) ----
    public const int AtlasWidth = 512, AtlasHeight = 256;
    private const int Cell = 96, CornerRadius = 32, Edge = 33;           // Fill / Rim / Inner: the rounded box fills its cell; Edge = the part that is a corner
    private const int GlowCell = 128, GlowReach = 36, GlowRadius = 24, GlowEdge = GlowReach + GlowRadius;   // Glow: the box sits GlowReach in from its cell's edge
    private const float RimWidth = 4f, InnerReach = 22f;

    private struct Shape { public int x, y, size, edge; }
    private static readonly Shape FillShape = new Shape { x = 8, y = 8, size = Cell, edge = Edge };
    private static readonly Shape RimShape = new Shape { x = 112, y = 8, size = Cell, edge = Edge };
    private static readonly Shape InnerShape = new Shape { x = 8, y = 112, size = Cell, edge = Edge };
    private static readonly Shape GlowShape = new Shape { x = 112, y = 112, size = GlowCell, edge = GlowEdge };

    private static readonly Shape DarkShape = new Shape { x = 264, y = 8, size = Cell, edge = Edge };
    private const float DarkGrey = 72f / 255f;   // the Dark shape's grey: bodies up to this bright use it

    /// <summary>The Fill shape's place in the atlas (the skinned Images' sprite: a plain rounded box wherever a mask or a copied sprite needs one).</summary>
    public static Rect FillRect => new Rect(FillShape.x, FillShape.y, Cell, Cell);
    public const float FillBorder = Edge;
    /// <summary>Texels per canvas unit that give the plain sprite the same corners as a button.</summary>
    public const float FillPixelsPerUnit = 1f / ButtonScale;

    // ---- corner sizes on screen (canvas units per texel: x 32 = the corner radius) ----
    private const float ButtonScale = 0.36f, BoxScale = 0.32f, WindowScale = 0.62f, TipScale = 0.45f;

    /// <summary>Distance from a point to a rounded square of the given half size and corner radius round the origin (below 0 = inside).</summary>
    private static float RoundedDistance(float x, float y, float half, float radius)
    {
        float qx = Mathf.Abs(x) - (half - radius), qy = Mathf.Abs(y) - (half - radius);
        float ox = Mathf.Max(qx, 0f), oy = Mathf.Max(qy, 0f);
        return Mathf.Sqrt(ox * ox + oy * oy) + Mathf.Min(Mathf.Max(qx, qy), 0f) - radius;
    }

    /// <summary>The shared picture: white everywhere, only the opacity differs (so the smaller mip levels never pick up a dark fringe) - and Dark, the grey copy of Fill.</summary>
    public static Color32[] AtlasPixels()
    {
        Color32[] px = new Color32[AtlasWidth * AtlasHeight];
        for (int i = 0; i < px.Length; i++) px[i] = new Color32(255, 255, 255, 0);
        Paint(px, FillShape, d => Mathf.Clamp01(0.5f - d));
        Paint(px, DarkShape, d => Mathf.Clamp01(0.5f - d));
        byte grey = (byte)Mathf.RoundToInt(DarkGrey * 255f);
        for (int y = 0; y < Cell + 16; y++)
            for (int x = -8; x < Cell + 16; x++)   // (with a margin, so its edge blends with its own grey)
            {
                int i = y * AtlasWidth + DarkShape.x + x;
                px[i] = new Color32(grey, grey, grey, px[i].a);
            }
        Paint(px, RimShape, d => Mathf.Clamp01(0.5f - d) * Mathf.Clamp01(RimWidth + 0.5f + d));
        Paint(px, InnerShape, d => Mathf.Clamp01(0.5f - d) * Mathf.Pow(Mathf.Clamp01(1f + d / InnerReach), 2f));
        float half = GlowCell * 0.5f;
        for (int y = 0; y < GlowCell; y++)
            for (int x = 0; x < GlowCell; x++)
            {
                float d = RoundedDistance(x + 0.5f - half, y + 0.5f - half, half - GlowReach, GlowRadius);
                float a = d >= 0f ? Mathf.Pow(Mathf.Clamp01(1f - d / (GlowReach - 1f)), 2.4f) : Mathf.Clamp01(1f + d / (GlowRadius * 0.6f));   // (fades inwards too, so its middle can be left out)
                px[(GlowShape.y + y) * AtlasWidth + GlowShape.x + x].a = (byte)Mathf.RoundToInt(255f * a);
            }
        return px;
    }

    private static void Paint(Color32[] px, Shape s, System.Func<float, float> alpha)
    {
        float half = s.size * 0.5f;
        for (int y = 0; y < s.size; y++)
            for (int x = 0; x < s.size; x++)
                px[(s.y + y) * AtlasWidth + s.x + x].a = (byte)Mathf.RoundToInt(255f * Mathf.Clamp01(alpha(RoundedDistance(x + 0.5f - half, y + 0.5f - half, half, CornerRadius))));
    }

    /// <summary>A solid white spot of the atlas, for shapes that are not one of the four.</summary>
    private static Vector2 SolidUV => new Vector2((FillShape.x + FillShape.size * 0.5f) / AtlasWidth, (FillShape.y + FillShape.size * 0.5f) / AtlasHeight);

    // ---- colour helpers ----

    /// <summary>A gradient over a whole element: three colours from bottom to top, or from left to right, or - diagonal - from the top left corner to the bottom right one.</summary>
    private struct Gradient
    {
        public Color from, middle, to;
        public bool diagonal, across;

        public static Gradient Up(Color bottom, Color middle, Color top) => new Gradient { from = bottom, middle = middle, to = top };
        public static Gradient Up(Color bottom, Color top) => Up(bottom, Color.Lerp(bottom, top, 0.5f), top);
        public static Gradient Flat(Color c) => Up(c, c, c);
        public static Gradient Diagonal(Color topLeft, Color middle, Color bottomRight) => new Gradient { from = topLeft, middle = middle, to = bottomRight, diagonal = true };

        public static Gradient Across(Color left, Color right) => new Gradient { from = left, middle = Color.Lerp(left, right, 0.5f), to = right, across = true };

        /// <summary>The colour at (tx, ty), both 0 - 1 from the bottom left.</summary>
        public Color At(float tx, float ty)
        {
            float t = diagonal ? (tx + 1f - ty) * 0.5f : across ? tx : ty;
            return t < 0.5f ? Color.Lerp(from, middle, t * 2f) : Color.Lerp(middle, to, t * 2f - 1f);
        }
    }

    private static Color Alpha(Color c, float a) => new Color(c.r, c.g, c.b, Mathf.Clamp01(a));

    /// <summary>The neon version of a colour: its brightest channel stretched to full, lightened a little.</summary>
    public static Color Neon(Color c)
    {
        float peak = Mathf.Max(c.r, Mathf.Max(c.g, c.b));
        Color n = peak > 0.01f ? new Color(c.r / peak, c.g / peak, c.b / peak, 1f) : Color.white;
        return Color.Lerp(n, Color.white, 0.15f);
    }

    /// <summary>
    /// 'c' brighter or darker, with its hue turned a little (more for a vivid colour, not at all for a grey) so a gradient looks rich instead of muddy:
    /// cool colours turn towards cyan as they get lighter and violet as they get darker, warm ones towards yellow and red.
    /// </summary>
    private static Color Shade(Color c, float brightness, float turn)
    {
        Color.RGBToHSV(c, out float h, out float s, out float v);
        if (h < 0.22f || h > 0.88f) turn = -turn;                     // (warm colours turn the other way: gold must not go olive, nor red go pink)
        float value = v * brightness;
        Color o = Color.HSVToRGB(Mathf.Repeat(h + turn * s, 1f), s, Mathf.Clamp01(value));
        if (value > 1f) o = Color.Lerp(o, Color.white, Mathf.Min(0.5f, (value - 1f) * 0.8f));   // (already as bright as it gets: towards white)
        o.a = c.a;
        return o;
    }

    /// <summary>
    /// A dark, (nearly) grey colour turned into slate blue, just as bright: the many boxes and buttons that still bring a plain dark grey of their own
    /// then match the theme. Any other hue, a clear colour or a light grey is left as it is.
    /// </summary>
    private static Color Cool(Color c)
    {
        Color.RGBToHSV(c, out float h, out float s, out float v);
        const float slateHue = 0.64f, slate = 0.36f;
        if (v > 0.5f || s >= slate || (s > 0.06f && (h < 0.55f || h > 0.72f))) return c;
        Color o = Color.HSVToRGB(slateHue, Mathf.Lerp(slate, s, Mathf.InverseLerp(0.38f, 0.5f, v)), v);
        o.a = c.a;
        return o;
    }

    /// <summary>0 for a grey or dark colour, 1 for a bright, strongly coloured one: how much it should glow.</summary>
    private static float Vivid(Color c)
    {
        Color.RGBToHSV(c, out _, out float s, out float v);
        return Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.45f, 0.78f, s)) * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.3f, 0.7f, v));
    }

    private static bool IsDark(Color c) => c.r <= DarkGrey && c.g <= DarkGrey && c.b <= DarkGrey;

    /// <summary>The vertex colour that gives 'c' when it is drawn over the Dark shape's grey.</summary>
    private static Color OnDark(Color c, bool linear) => new Color(OverGrey(c.r, linear), OverGrey(c.g, linear), OverGrey(c.b, linear), c.a);

    private static float OverGrey(float v, bool linear) => linear ? Mathf.LinearToGammaSpace(Mathf.GammaToLinearSpace(v) / Mathf.GammaToLinearSpace(DarkGrey)) : v / DarkGrey;

    // ---- building ----

    /// <summary>Fills 'mesh' with the layers of one element, back to front.</summary>
    public static void Build(SkinLook look, Rect r, SkinMesh mesh)
    {
        mesh.Clear();
        if (r.width < 0.5f || r.height < 0.5f || look.color.a <= 0.001f) return;
        switch (look.kind)
        {
            case SkinKind.Window: BuildWindow(look, r, mesh, WindowScale); break;
            case SkinKind.Tip: look.body = look.color; BuildWindow(look, r, mesh, TipScale); break;
            case SkinKind.Button: BuildButton(look, r, mesh); break;
            case SkinKind.Swatch: BuildSwatch(look, r, mesh); break;
            case SkinKind.Box: BuildBox(look, r, mesh); break;
            case SkinKind.Inset: BuildInset(look, r, mesh, BoxScale); break;
            case SkinKind.Track: BuildInset(look, r, mesh, 100f); break;   // (a huge corner: always cut down to half the height = round ends)
            case SkinKind.Bar: BuildBar(look, r, mesh); break;
            case SkinKind.Glow: Outer(mesh, r, 34f, 0f, Gradient.Flat(Alpha(look.color, look.color.a * 1.6f))); break;
            case SkinKind.Frame: BuildFrame(look, r, mesh); break;
            case SkinKind.Line: AccentLine(mesh, r, look.accentA, look.accentB, look.color.a); break;
        }
    }

    /// <summary>A window with a colour of its own (Cubie's teal, the Gauntlet's gold) lights up partly in that colour.</summary>
    private static void OwnColor(Color body, ref Color rimA, ref Color rimB)
    {
        Color.RGBToHSV(body, out _, out float s, out float v);
        float own = Mathf.InverseLerp(0.5f, 0.75f, s) * Mathf.InverseLerp(0.08f, 0.25f, v) * 0.75f;
        rimA = Color.Lerp(rimA, Neon(body), own);
        rimB = Color.Lerp(rimB, Neon(body), own);
    }

    private static void BuildWindow(SkinLook look, Rect r, SkinMesh mesh, float scale)
    {
        float a = look.color.a, small = Mathf.Min(r.width, r.height);
        Color body = Alpha(Cool(look.body), a), rimA = look.accentA, rimB = look.accentB;
        OwnColor(look.body, ref rimA, ref rimB);
        Color rimMiddle = Color.Lerp(rimA, rimB, 0.5f);

        float flare = look.flash * look.flash;
        Outer(mesh, r, Mathf.Min(44f, small * 0.45f), -Mathf.Min(10f, small * 0.08f), Gradient.Flat(new Color(0f, 0f, 0f, 0.6f * a)));   // the drop shadow
        float glow = (0.34f + 0.5f * flare) * a;
        Outer(mesh, r, Mathf.Min(30f + 14f * flare, small * 0.4f), 0f, Gradient.Diagonal(Alpha(rimA, glow), Alpha(rimMiddle, glow * 0.55f), Alpha(rimB, glow)));
        Nine(mesh, FillShape, r, scale, true, Gradient.Up(Shade(body, 0.72f, 0.04f), body, Shade(body, 1.35f, 0f)));
        if (look.header > 1f && look.header < r.height - 4f)
        {
            TopBand(mesh, r, look.header, scale, Alpha(rimMiddle, 0f), Alpha(rimA, 0.22f * a), Alpha(rimB, 0.22f * a));
            if (look.headerLine) AccentLine(mesh, new Rect(r.x + 24f, r.yMax - look.header - 1f, r.width - 48f, 2f), rimA, rimB, 0.7f * a);
        }
        float inner = (0.13f + 0.25f * flare) * a;
        Nine(mesh, InnerShape, r, scale, false, Gradient.Diagonal(Alpha(rimA, inner), Alpha(rimMiddle, inner * 0.5f), Alpha(rimB, inner)));
        Nine(mesh, RimShape, r, scale, false, Gradient.Diagonal(Alpha(Color.Lerp(rimA, Color.white, 0.15f + 0.5f * flare), a), Alpha(rimMiddle, (0.42f + 0.5f * flare) * a), Alpha(rimB, 0.95f * a)));
        Corners(mesh, r, scale, rimA, rimB, 0.85f * a);
    }

    private static void BuildButton(SkinLook look, Rect r, SkinMesh mesh)
    {
        Color c = Cool(look.color);
        float a = c.a, h = Mathf.Clamp01(look.hover), vivid = Vivid(c);
        Color neon = Neon(c);
        float reach = Mathf.Min(16f, r.height * 0.4f);
        Outer(mesh, r, reach * 0.8f, -3f, Gradient.Flat(new Color(0f, 0f, 0f, 0.5f * a)));               // a soft shadow under it
        float glow = (0.30f * vivid + 0.55f * h) * a;
        if (glow > 0.02f) Outer(mesh, r, reach * (1f + 0.25f * h), 0f, Gradient.Flat(Alpha(neon, glow)));
        float lift = 1f + 0.14f * h;
        Nine(mesh, FillShape, r, ButtonScale, true, Gradient.Up(Shade(c, 0.7f * lift, 0.05f), Shade(c, 0.98f * lift, 0f), Shade(c, 1.3f * lift, -0.05f)));
        Nine(mesh, InnerShape, r, ButtonScale, false, Gradient.Up(Alpha(neon, 0f), Alpha(neon, 0f), Alpha(Color.Lerp(neon, Color.white, 0.4f), (0.2f + 0.2f * h) * a)));   // light caught under the top edge
        if (vivid > 0.02f) Nine(mesh, InnerShape, r, ButtonScale, false, Gradient.Up(Alpha(neon, (0.55f + 0.25f * h) * vivid * a), Alpha(neon, 0f), Alpha(neon, 0f)));   // a vivid one is lit from below too
        float gleam = Mathf.Min(ButtonScale * CornerRadius, r.height * 0.5f);
        AccentLine(mesh, new Rect(r.x + gleam, r.yMax - 3.4f, r.width - 2f * gleam, 1.6f), Color.white, Color.white, (0.26f + 0.24f * vivid + 0.3f * h) * a);
        if (look.shine > 0f && look.shine < 1f) Shine(mesh, r, look.shine, a);
        Color rim = Color.Lerp(neon, Color.white, 0.25f);
        Nine(mesh, RimShape, r, ButtonScale, false, Gradient.Up(Alpha(neon, (0.22f + 0.6f * h) * a), Alpha(neon, (0.34f + 0.6f * h) * a), Alpha(rim, (0.62f + 0.38f * h) * a)));
        if (look.pulse > 0f && look.pulse < 1f)
        {
            float k = look.pulse, out01 = 1f - (1f - k) * (1f - k), grow = 1f + 13f * out01;
            Nine(mesh, RimShape, new Rect(r.x - grow, r.y - grow, r.width + 2f * grow, r.height + 2f * grow), ButtonScale * 1.35f, false, Gradient.Flat(Alpha(neon, (1f - k) * (1f - k) * a)));
        }
    }

    private static void BuildSwatch(SkinLook look, Rect r, SkinMesh mesh)
    {
        Color c = look.color;
        Nine(mesh, FillShape, r, BoxScale, true, Gradient.Up(Shade(c, 0.84f, 0f), c, Shade(c, 1.12f, 0f)));
        Nine(mesh, RimShape, r, BoxScale, false, Gradient.Up(Alpha(Color.Lerp(c, Color.white, 0.2f), 0.35f * c.a), Alpha(Color.Lerp(c, Color.white, 0.6f), 0.75f * c.a)));
    }

    private static void BuildBox(SkinLook look, Rect r, SkinMesh mesh)
    {
        Color c = Cool(look.color);
        float shown = Mathf.InverseLerp(0f, 0.2f, c.a);   // (a barely visible box keeps a barely visible rim)
        Nine(mesh, FillShape, r, BoxScale, true, Gradient.Up(Shade(c, 0.85f, 0.03f), c, Shade(c, 1.16f, 0f)));
        Color rim = Color.Lerp(Neon(c), Color.white, 0.35f);
        float tint = 0.6f * (1f - Vivid(c));   // (a clearly coloured box keeps a rim in its own colour)
        Nine(mesh, RimShape, r, BoxScale, false, Gradient.Diagonal(Alpha(Color.Lerp(rim, look.accentA, tint), 0.5f * shown), Alpha(rim, 0.13f * shown), Alpha(Color.Lerp(rim, look.accentB, tint), 0.42f * shown)));
    }

    /// <summary>Sunken: darker under its top edge, a faint light along the bottom. Track = the same with round ends.</summary>
    private static void BuildInset(SkinLook look, Rect r, SkinMesh mesh, float scale)
    {
        Color c = Cool(look.color);
        float shown = Mathf.InverseLerp(0f, 0.2f, c.a);
        Nine(mesh, FillShape, r, scale, true, Gradient.Up(Shade(c, 1.12f, 0f), c, Shade(c, 0.8f, 0f)));
        Nine(mesh, InnerShape, r, scale, false, Gradient.Up(new Color(0f, 0f, 0f, 0f), new Color(0f, 0f, 0f, 0.18f * shown), new Color(0f, 0f, 0f, 0.5f * shown)));
        Color rim = Color.Lerp(Neon(c), Color.white, 0.35f);
        Nine(mesh, RimShape, r, scale, false, Gradient.Up(Alpha(rim, 0.3f * shown), Alpha(rim, 0.13f * shown), Alpha(rim, 0.09f * shown)));
    }

    /// <summary>The filled part of a progress bar (or a scroll bar's handle): round ends, a lit top, and - when its colour is vivid - a glow and a bright tip.</summary>
    private static void BuildBar(SkinLook look, Rect r, SkinMesh mesh)
    {
        Color c = look.color, neon = Neon(c);
        float glow = 0.4f * Vivid(c) * c.a;
        if (glow > 0.02f) Outer(mesh, r, Mathf.Min(12f, r.height), 0f, Gradient.Flat(Alpha(neon, glow)));
        Nine(mesh, FillShape, r, 100f, true, Gradient.Up(Shade(c, 0.78f, 0.05f), Shade(c, 1.02f, 0f), Shade(c, 1.35f, -0.04f)));
        Nine(mesh, RimShape, r, 100f, false, Gradient.Up(Alpha(neon, 0.15f * c.a), Alpha(Color.Lerp(neon, Color.white, 0.4f), 0.6f * c.a)));
        if (glow <= 0.02f || r.height < 7f || r.width < r.height) return;   // (a dull, very thin or upright one, such as a scroll bar's handle: no tip)
        float strength = glow / 0.4f * Mathf.Lerp(1f, 0.55f, Mathf.InverseLerp(16f, 30f, r.height)), tip = Mathf.Min(r.width, Mathf.Max(r.height * 4f, 50f));   // (softer on a tall bar: those carry a text)
        Color light = Color.Lerp(neon, Color.white, 0.6f);
        for (int i = 0; i < 3; i++, tip = Mathf.Max(r.height, tip * 0.55f))   // (three laid over each other: the light swells towards the tip instead of starting with an edge)
            Nine(mesh, FillShape, new Rect(r.xMax - tip, r.y, tip, r.height), 100f, true, Gradient.Across(Alpha(light, 0f), Alpha(light, 0.32f * strength)));
        Outer(mesh, new Rect(r.xMax - r.height, r.y, r.height, r.height), Mathf.Min(16f, r.height * 1.2f), 0f, Gradient.Flat(Alpha(Color.Lerp(neon, Color.white, 0.3f), 0.5f * strength)));
    }

    /// <summary>A hollow frame round something (PixelHighlight's pulsing gold frame).</summary>
    private static void BuildFrame(SkinLook look, Rect r, SkinMesh mesh)
    {
        Color c = look.color;
        Outer(mesh, r, 26f, 0f, Gradient.Flat(Alpha(c, c.a * 1.8f)));
        Nine(mesh, RimShape, r, ButtonScale * 1.5f, false, Gradient.Flat(Alpha(Color.Lerp(c, Color.white, 0.2f), c.a * 2.8f)));
    }

    // ---- layers ----

    /// <summary>Light (or shadow) spreading 'reach' units outwards from the edge of 'r', moved up by 'up'. Its middle is left out, so a big window costs no extra drawing.</summary>
    private static void Outer(SkinMesh mesh, Rect r, float reach, float up, Gradient g)
    {
        if (reach < 0.5f) return;
        Nine(mesh, GlowShape, new Rect(r.x - reach, r.y - reach + up, r.width + 2f * reach, r.height + 2f * reach), reach / GlowReach, false, g);
    }

    private static readonly float[] xs = new float[4], us = new float[4], ys = new float[5], vs = new float[5];
    private static readonly int[] ids = new int[20];

    /// <summary>
    /// One shape stretched over 'r' in nine parts: corners at 'scale' units per texel (cut down when the element is too small for them), sides and middle
    /// stretched. The middle row is split halfway up so a three-colour gradient comes out exactly.
    /// </summary>
    private static void Nine(SkinMesh mesh, Shape s, Rect r, float scale, bool center, Gradient g)
    {
        float corner = Mathf.Min(s.edge * scale, Mathf.Min(r.width, r.height) * 0.5f);
        xs[0] = r.xMin; xs[1] = r.xMin + corner; xs[2] = r.xMax - corner; xs[3] = r.xMax;
        ys[0] = r.yMin; ys[1] = r.yMin + corner; ys[2] = r.center.y; ys[3] = r.yMax - corner; ys[4] = r.yMax;
        if (s.x == FillShape.x && s.y == FillShape.y && IsDark(g.from) && IsDark(g.middle) && IsDark(g.to))
        {
            s = DarkShape;
            g.from = OnDark(g.from, mesh.linear); g.middle = OnDark(g.middle, mesh.linear); g.to = OnDark(g.to, mesh.linear);
        }
        const float k = 1f / AtlasWidth, kv = 1f / AtlasHeight;
        us[0] = s.x * k; us[1] = (s.x + s.edge) * k; us[2] = (s.x + s.size - s.edge) * k; us[3] = (s.x + s.size) * k;
        vs[0] = s.y * kv; vs[1] = (s.y + s.edge) * kv; vs[2] = (s.y + s.size * 0.5f) * kv; vs[3] = (s.y + s.size - s.edge) * kv; vs[4] = (s.y + s.size) * kv;
        for (int y = 0; y < 5; y++)
            for (int x = 0; x < 4; x++)
                ids[y * 4 + x] = mesh.Add(xs[x], ys[y], new Vector2(us[x], vs[y]), g.At((xs[x] - r.xMin) / r.width, (ys[y] - r.yMin) / r.height));
        for (int y = 0; y < 4; y++)
            for (int x = 0; x < 3; x++)
            {
                if (!center && x == 1 && (y == 1 || y == 2)) continue;
                mesh.Quad(ids[y * 4 + x], ids[(y + 1) * 4 + x], ids[(y + 1) * 4 + x + 1], ids[y * 4 + x + 1]);
            }
    }

    /// <summary>A band across the top of 'r' ('height' tall, with the element's own top corners), fading from its top edge down to nothing.</summary>
    private static void TopBand(SkinMesh mesh, Rect r, float height, float scale, Color low, Color topLeft, Color topRight)
    {
        float corner = Mathf.Min(FillShape.edge * scale, Mathf.Min(r.width, r.height) * 0.5f);
        if (height < corner + 1f) return;
        const float k = 1f / AtlasWidth, kv = 1f / AtlasHeight;
        xs[0] = r.xMin; xs[1] = r.xMin + corner; xs[2] = r.xMax - corner; xs[3] = r.xMax;
        us[0] = FillShape.x * k; us[1] = (FillShape.x + FillShape.edge) * k; us[2] = (FillShape.x + FillShape.size - FillShape.edge) * k; us[3] = (FillShape.x + FillShape.size) * k;
        ys[0] = r.yMax - height; ys[1] = r.yMax - corner; ys[2] = r.yMax;
        vs[0] = (FillShape.y + FillShape.size * 0.5f) * kv; vs[1] = (FillShape.y + FillShape.size - FillShape.edge) * kv; vs[2] = (FillShape.y + FillShape.size) * kv;
        for (int y = 0; y < 3; y++)
            for (int x = 0; x < 4; x++)
            {
                Color top = Color.Lerp(topLeft, topRight, (xs[x] - r.xMin) / r.width);
                float t = (ys[y] - ys[0]) / height;
                ids[y * 4 + x] = mesh.Add(xs[x], ys[y], new Vector2(us[x], vs[y]), Color.Lerp(new Color(top.r, top.g, top.b, low.a), top, t));
            }
        for (int y = 0; y < 2; y++)
            for (int x = 0; x < 3; x++) mesh.Quad(ids[y * 4 + x], ids[(y + 1) * 4 + x], ids[(y + 1) * 4 + x + 1], ids[y * 4 + x + 1]);
    }

    /// <summary>A line from colour 'a' to colour 'b' that fades out over its first and last sixth.</summary>
    private static void AccentLine(SkinMesh mesh, Rect r, Color a, Color b, float strength)
    {
        Vector2 uv = SolidUV;
        int before = -1;
        for (int i = 0; i < 4; i++)
        {
            float t = i == 0 ? 0f : i == 1 ? 1f / 6f : i == 2 ? 5f / 6f : 1f;
            Color c = Alpha(Color.Lerp(a, b, t), i == 0 || i == 3 ? 0f : strength);
            int low = mesh.Add(r.x + r.width * t, r.yMin, uv, c);
            mesh.Add(r.x + r.width * t, r.yMax, uv, c);
            if (before >= 0) mesh.Quad(before, before + 1, low + 1, low);
            before = low;
        }
    }

    /// <summary>A slanted band of light on its way across a button (t 0 - 1), brightest halfway, kept inside the button's edges.</summary>
    private static void Shine(SkinMesh mesh, Rect r, float t, float alpha)
    {
        float half = Mathf.Clamp(r.width * 0.1f, 8f, 34f), slant = r.height * 0.35f, inset = 1.5f;
        float at = Mathf.Lerp(r.xMin - half - slant, r.xMax + half, t), lo = r.xMin + 4f, hi = r.xMax - 4f;
        Color light = new Color(1f, 1f, 1f, 0.32f * Mathf.Sin(t * Mathf.PI) * alpha), none = new Color(1f, 1f, 1f, 0f);
        Vector2 uv = SolidUV;
        int[] b = shineIds;
        for (int i = 0; i < 3; i++)
        {
            float x = at + (i - 1) * half;
            Color c = i == 1 ? light : none;
            b[i * 2] = mesh.Add(Mathf.Clamp(x, lo, hi), r.yMin + inset, uv, c);
            b[i * 2 + 1] = mesh.Add(Mathf.Clamp(x + slant, lo, hi), r.yMax - inset, uv, c);
        }
        mesh.Quad(b[0], b[1], b[3], b[2]);
        mesh.Quad(b[2], b[3], b[5], b[4]);
    }

    private static readonly int[] shineIds = new int[6];
}
