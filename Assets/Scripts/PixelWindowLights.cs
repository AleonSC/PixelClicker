// ---- System notes ----
// PixelWindowLights.cs
//   The MOVING LIGHTS of a window: two lights running round its rim and little pixels twinkling in its title bar (drawn by PixelUISkinShapes.BuildLights).
//   Added by PixelUISkin.AddLights - every CreateWindow window and the pause menu's screens have it; tooltips, pop-ups and HUD boxes don't.
//   * It is a layer of its own inside the window, behind all its contents, with its own small Canvas: only that layer is redrawn while it moves,
//     not the whole window. Redrawn framesPerSecond times a second, only while the window is open. It never catches the mouse.
//   * The pinned Inventory switches them off (PixelUISkin.ShowLights): it stays on screen while you play.
//   * As the window opens the lights race once round and everything is brighter for a moment.
//   * Strength, speed, off (0): PixelUITheme > Effects.
// ---------------------------------------------------
using UnityEngine;
using UnityEngine.UI;

/// <summary>The lights running round a window's rim and the pixels twinkling in its title bar (see the notes above).</summary>
[DisallowMultipleComponent]
[RequireComponent(typeof(CanvasRenderer))]
public class PixelWindowLights : MaskableGraphic
{
    private const float FramesPerSecond = 30f;

    private static readonly SkinMesh mesh = new SkinMesh();

    private PixelUISkin skin;
    private float opened, nextDraw;
    private bool drawn;

    /// <summary>Gives the window 'skin' belongs to its lights (once).</summary>
    public static GameObject Attach(PixelUISkin skin)
    {
        GameObject go = new GameObject("Window Lights", typeof(RectTransform));
        go.layer = skin.gameObject.layer;
        go.transform.SetParent(skin.transform, false);
        go.transform.SetAsFirstSibling();   // behind everything in the window
        PixelUIKit.Stretch(go.GetComponent<RectTransform>());
        go.AddComponent<Canvas>();          // (only now, inside the window: a Canvas without a parent would take charge of its own size)
        go.AddComponent<LayoutElement>().ignoreLayout = true;
        PixelWindowLights lights = go.AddComponent<PixelWindowLights>();
        lights.raycastTarget = false;
        lights.skin = skin;
        return go;
    }

    public override Texture mainTexture => PixelUISkin.SharedSprite().texture;

    protected override void OnEnable()
    {
        base.OnEnable();
        opened = Time.unscaledTime;
        nextDraw = 0f;
    }

    private void Update()
    {
        float now = Time.unscaledTime;
        if (now < nextDraw) return;
        nextDraw = now + 1f / FramesPerSecond;
        bool on = PixelUITheme.WindowLight > 0f || PixelUITheme.TitlePixels > 0f;
        if (on || drawn) SetVerticesDirty();   // (switched off: once more, to clear it)
        drawn = on;
    }

    protected override void OnPopulateMesh(VertexHelper vh)
    {
        vh.Clear();
        if (skin == null || !skin.IsWindow) return;
        float now = Time.unscaledTime, age = Mathf.Max(0f, now - opened);
        SkinLights look = new SkinLights
        {
            body = skin.Body, accentA = PixelUISkin.AccentA, accentB = PixelUISkin.AccentB, alpha = skin.Opacity, header = skin.Header,
            lap = now / PixelUITheme.WindowLightSeconds + 0.8f * (1f - Mathf.Exp(-3f * age)), time = now,
            light = PixelUITheme.WindowLight, pixels = PixelUITheme.TitlePixels, boost = Mathf.Exp(-2.5f * age),
        };
        PixelUISkinShapes.BuildLights(look, rectTransform.rect, mesh);
        PixelUISkin.Fill(vh, mesh);
    }
}
