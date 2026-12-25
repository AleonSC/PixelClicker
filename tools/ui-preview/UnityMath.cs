// The few Unity maths types PixelUISkinShapes uses, with Unity's formulas (the real assembly can't run outside the engine).
namespace UnityEngine
{
    using System;
    public static class Mathf
    {
        public const float PI = (float)Math.PI;
        public static float Abs(float a) => Math.Abs(a);
        public static float Min(float a, float b) => a < b ? a : b;
        public static float Max(float a, float b) => a > b ? a : b;
        public static float Sqrt(float a) => (float)Math.Sqrt(a);
        public static float Pow(float a, float b) => (float)Math.Pow(a, b);
        public static float Sin(float a) => (float)Math.Sin(a);
        public static float Cos(float a) => (float)Math.Cos(a);
        public static float Floor(float a) => (float)Math.Floor(a);
        public static int RoundToInt(float a) => (int)Math.Round(a);
        public static float Clamp(float v, float lo, float hi) => v < lo ? lo : v > hi ? hi : v;
        public static float Clamp01(float v) => Clamp(v, 0f, 1f);
        public static float Lerp(float a, float b, float t) => a + (b - a) * Clamp01(t);
        public static float InverseLerp(float a, float b, float v) => a != b ? Clamp01((v - a) / (b - a)) : 0f;
        public static float GammaToLinearSpace(float v) => v <= 0.04045f ? v / 12.92f : Pow((v + 0.055f) / 1.055f, 2.4f);
        public static float LinearToGammaSpace(float v) => v <= 0.0031308f ? v * 12.92f : 1.055f * Pow(v, 1f / 2.4f) - 0.055f;
        public static float Repeat(float t, float l) => Clamp(t - Floor(t / l) * l, 0f, l);
        public static float SmoothStep(float from, float to, float t) { t = Clamp01(t); t = -2f * t * t * t + 3f * t * t; return to * t + from * (1f - t); }
    }
    public struct Vector2 { public float x, y; public Vector2(float x, float y) { this.x = x; this.y = y; } }
    public struct Vector3 { public float x, y, z; public Vector3(float x, float y, float z) { this.x = x; this.y = y; this.z = z; } }
    public struct Rect
    {
        public float x, y, width, height;
        public Rect(float x, float y, float w, float h) { this.x = x; this.y = y; width = w; height = h; }
        public float xMin => x; public float yMin => y; public float xMax => x + width; public float yMax => y + height;
        public Vector2 center => new Vector2(x + width * 0.5f, y + height * 0.5f);
    }
    public struct Color32
    {
        public byte r, g, b, a;
        public Color32(byte r, byte g, byte b, byte a) { this.r = r; this.g = g; this.b = b; this.a = a; }
        private static byte B(float v) => (byte)Math.Round(Mathf.Clamp01(v) * 255f);
        public static implicit operator Color32(Color c) => new Color32(B(c.r), B(c.g), B(c.b), B(c.a));
    }
    public struct Color
    {
        public float r, g, b, a;
        public Color(float r, float g, float b, float a) { this.r = r; this.g = g; this.b = b; this.a = a; }
        public static Color white => new Color(1f, 1f, 1f, 1f);
        public static Color black => new Color(0f, 0f, 0f, 1f);
        public static Color Lerp(Color x, Color y, float t) { t = Mathf.Clamp01(t); return new Color(x.r + (y.r - x.r) * t, x.g + (y.g - x.g) * t, x.b + (y.b - x.b) * t, x.a + (y.a - x.a) * t); }
        public static void RGBToHSV(Color c, out float h, out float s, out float v)
        {
            float max = Mathf.Max(c.r, Mathf.Max(c.g, c.b)), min = Mathf.Min(c.r, Mathf.Min(c.g, c.b)), d = max - min;
            v = max; s = max > 0f ? d / max : 0f; h = 0f;
            if (d <= 0f) return;
            h = max == c.r ? (c.g - c.b) / d : max == c.g ? 2f + (c.b - c.r) / d : 4f + (c.r - c.g) / d;
            h /= 6f; if (h < 0f) h += 1f;
        }
        public static Color HSVToRGB(float h, float s, float v)
        {
            float k = h * 6f; int i = (int)Math.Floor(k); float f = k - i;
            float p = v * (1f - s), q = v * (1f - s * f), t = v * (1f - s * (1f - f));
            switch (((i % 6) + 6) % 6)
            {
                case 0: return new Color(v, t, p, 1f); case 1: return new Color(q, v, p, 1f); case 2: return new Color(p, v, t, 1f);
                case 3: return new Color(p, q, v, 1f); case 4: return new Color(t, p, v, 1f); default: return new Color(v, p, q, 1f);
            }
        }
    }
}
