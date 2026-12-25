// ---- System notes ----
// PixelUISkin.cs
//   The modern look of the whole code-built UI. A small component PixelUIKit puts on every styled Image (StyleWindow, StyleBox, StyleButton,
//   StyleButtonLook, StyleTip, StyleProgress, StyleGlow, StyleFrame, StyleLine): it replaces the Image's own mesh with the layers from PixelUISkinShapes (glow,
//   shadow, gradient body, rim...), worked out from the Image's CURRENT colour. Nothing else changes: the same object, size, clicks and colour code.
//   * Use the PixelUIKit.Style... calls, not this component directly.
//   * All skins share one small texture (Atlas), so they draw together cheaply; a mesh is only rebuilt when its Image changes.
//   * It steps aside when some code gives the Image another sprite (then that sprite shows as usual), or when the Image is a Filled one.
//   * An Image that is also a Mask must be a Swatch / Box (a Button's glow would become part of the mask).
//   * AddLights puts the moving lights (PixelWindowLights) on a window.
//   * Hover / Pulse / Shine are driven by PixelButtonPulse (every button), Flash by PixelPop (a window lighting up as it opens).
//   * Accent colours: PixelUITheme (accentColor, accentColor2), or the player's own UI colour (Settings > Interface) when that is on.
// ---------------------------------------------------
using UnityEngine;
using UnityEngine.UI;

[DisallowMultipleComponent]
public class PixelUISkin : BaseMeshEffect
{
    private static Sprite sprite;
    private static readonly SkinMesh mesh = new SkinMesh();   // (the UI rebuilds one Image at a time)

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetStatics() { sprite = null; }

    // (serialized only so a copy made with Instantiate - a drop-down's list and rows - keeps its look; set through the PixelUIKit.Style... calls)
    [SerializeField, HideInInspector] private SkinKind kind;
    [SerializeField, HideInInspector] private Color body = Color.black;
    [SerializeField, HideInInspector] private float header;
    [SerializeField, HideInInspector] private bool headerLine;
    private float hover, pulse, shine, flash;
    private GameObject lights;

    /// <summary>The shared texture as a sprite. Shown by itself (a mask, a copy of a button's sprite) it is a plain white rounded box.</summary>
    public static Sprite SharedSprite()
    {
        if (sprite != null) return sprite;
        mesh.linear = QualitySettings.activeColorSpace == ColorSpace.Linear;
        Texture2D tex = new Texture2D(PixelUISkinShapes.AtlasWidth, PixelUISkinShapes.AtlasHeight, TextureFormat.RGBA32, true) { name = "UI Skin", filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
        tex.SetPixels32(PixelUISkinShapes.AtlasPixels());
        tex.Apply(true, true);
        float b = PixelUISkinShapes.FillBorder;
        sprite = Sprite.Create(tex, PixelUISkinShapes.FillRect, new Vector2(0.5f, 0.5f), 100f * PixelUISkinShapes.FillPixelsPerUnit, 0, SpriteMeshType.FullRect, new Vector4(b, b, b, b));
        sprite.name = "UI Skin";
        return sprite;
    }

    /// <summary>Gives 'image' the skin (or switches it to another kind).</summary>
    public static PixelUISkin Apply(Image image, SkinKind kind)
    {
        image.sprite = SharedSprite();
        image.type = Image.Type.Sliced;
        PixelUISkin skin = image.GetComponent<PixelUISkin>();
        if (skin == null) skin = image.gameObject.AddComponent<PixelUISkin>();
        skin.kind = kind;
        skin.Redraw();
        return skin;
    }

    /// <summary>The first / second accent colour: a window's rim and glow run from one to the other.</summary>
    public static Color AccentA => PixelUIKit.UiColorOn ? Color.HSVToRGB(Mathf.Repeat(PixelUIKit.UiHue - 0.03f, 1f), Mathf.Lerp(0.3f, 0.7f, PixelUIKit.UiSat), 1f) : PixelUITheme.AccentColor;
    public static Color AccentB => PixelUIKit.UiColorOn ? Color.HSVToRGB(Mathf.Repeat(PixelUIKit.UiHue + 0.07f, 1f), Mathf.Lerp(0.4f, 0.8f, PixelUIKit.UiSat), 1f) : PixelUITheme.AccentColor2;

    /// <summary>A window's body colour (its Image colour stays white: only its opacity counts).</summary>
    public Color Body { get => body; set { if (body != value) { body = value; Redraw(); } } }

    /// <summary>A window's tinted header band, 'height' tall (0 = none), with or without the thin accent line under it.</summary>
    public void SetHeader(float height, bool line)
    {
        if (header == height && headerLine == line) return;
        header = height;
        headerLine = line;
        Redraw();
    }

    /// <summary>Height of a window's header band (0 = none).</summary>
    public float Header => header;

    /// <summary>How solid a window is (its Image's opacity; 0 while the Image is switched off).</summary>
    public float Opacity => graphic != null && graphic.enabled ? graphic.color.a : 0f;

    /// <summary>A window: the lights running round its rim and the pixels in its title bar (once; PixelWindowLights).</summary>
    public void AddLights()
    {
        if (lights == null && IsWindow) lights = PixelWindowLights.Attach(this);
    }

    /// <summary>Switches a window's moving lights off and on again.</summary>
    public void ShowLights(bool on) { if (lights != null && lights.activeSelf != on) lights.SetActive(on); }

    /// <summary>Is this the look of a window (not of a box, button...)?</summary>
    public bool IsWindow => kind == SkinKind.Window;

    /// <summary>A button: how strongly it is lit by the mouse (0 - 1).</summary>
    public float Hover { set => Set(ref hover, value); }

    /// <summary>A button: how far the ring from a click has travelled (0 or 1 = none).</summary>
    public float Pulse { set => Set(ref pulse, value); }

    /// <summary>A button: how far the light sweeping across it has come (0 or 1 = none).</summary>
    public float Shine { set => Set(ref shine, value); }

    /// <summary>A window: 1 as it opens, fading to 0.</summary>
    public float Flash { set => Set(ref flash, value); }

    private void Set(ref float field, float value)
    {
        if (field == value) return;
        field = value;
        Redraw();
    }

    /// <summary>Draws it again (after an accent colour changed).</summary>
    public void Redraw() { if (graphic != null) graphic.SetVerticesDirty(); }

    public override void ModifyMesh(VertexHelper vh)
    {
        if (!IsActive()) return;
        Image image = graphic as Image;
        if (image == null || image.sprite == null || image.sprite != sprite || image.type == Image.Type.Filled) return;   // (someone gave it another picture)

        SkinLook look = new SkinLook
        {
            kind = kind, color = image.color, body = body, header = header, headerLine = headerLine, flash = flash, hover = hover, pulse = pulse, shine = shine,
        };
        if (kind == SkinKind.Window || kind == SkinKind.Tip || kind == SkinKind.Box || kind == SkinKind.Line) { look.accentA = AccentA; look.accentB = AccentB; }
        PixelUISkinShapes.Build(look, image.rectTransform.rect, mesh);

        Fill(vh, mesh);
    }

    /// <summary>Hands a finished mesh to the UI (in place of what was there).</summary>
    internal static void Fill(VertexHelper vh, SkinMesh mesh)
    {
        vh.Clear();
        for (int i = 0; i < mesh.positions.Count; i++) vh.AddVert(mesh.positions[i], mesh.colors[i], mesh.uvs[i]);
        for (int i = 0; i + 2 < mesh.triangles.Count; i += 3) vh.AddTriangle(mesh.triangles[i], mesh.triangles[i + 1], mesh.triangles[i + 2]);
    }
}
