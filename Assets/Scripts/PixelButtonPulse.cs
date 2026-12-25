// ---- System notes ----
// PixelButtonPulse.cs
//   The LIVE EFFECTS of every button (PixelUIKit.CreateButton and CreateDropdown add it): it glows while the mouse is over it, a light sweeps across
//   as the mouse comes in, and a click sends a neon ring in the button's colour out from its edge. It only sets three numbers on the button's skin
//   (PixelUISkin: Hover, Shine, Pulse); the drawing is in PixelUISkinShapes.BuildButton. Position, size, colour and clicks are not touched.
//   * Runs only while something is moving or the mouse is on the button (a coroutine on unscaled time, so also in the pause menu); a button at rest
//     costs nothing.
//   * A button that can't be used (not interactable) doesn't light up. A PixelFancyButton (HUD, pause menu, shop) has a sweep of its own: no second one.
//   * Strengths / on-off: PixelUITheme > Effects.
// ---------------------------------------------------
using System.Collections;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

/// <summary>A button's glow under the mouse, the light sweeping across it and the ring a click sends out (see the notes above).</summary>
[DisallowMultipleComponent]
public class PixelButtonPulse : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
{
    private const float HoverSeconds = 0.12f, ShineSeconds = 0.55f, RingSeconds = 0.45f;

    private Selectable button;
    private PixelUISkin skin;
    private bool over;
    private float hover, shine = 1f, ring = 1f;   // (shine, ring: 0 -> 1 while they run, 1 = done)
    private Coroutine running;

    private void Awake()
    {
        button = GetComponent<Selectable>();
        if (button is Button b) b.onClick.AddListener(Ring);
    }

    private bool Usable => button == null || button.IsInteractable();

    public void OnPointerEnter(PointerEventData e)
    {
        over = true;
        if (Usable && PixelUITheme.ButtonShine && GetComponent<PixelFancyButton>() == null) shine = 0f;
        Run();
    }

    public void OnPointerExit(PointerEventData e) { over = false; }

    private void Ring()
    {
        if (!PixelUITheme.ButtonRing) return;
        ring = 0f;
        Run();
    }

    private void Run()
    {
        if (running == null && isActiveAndEnabled) running = StartCoroutine(Play());
    }

    private IEnumerator Play()
    {
        while (true)
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            hover = Mathf.MoveTowards(hover, over && Usable ? 1f : 0f, dt / HoverSeconds);
            shine = Mathf.MoveTowards(shine, 1f, dt / ShineSeconds);
            ring = Mathf.MoveTowards(ring, 1f, dt / RingSeconds);
            Show();
            if (!over && hover <= 0f && shine >= 1f && ring >= 1f) break;
            yield return null;
        }
        running = null;
    }

    private void Show()
    {
        if (skin == null) skin = GetComponent<PixelUISkin>();
        if (skin == null) return;
        skin.Hover = hover * PixelUITheme.ButtonHoverGlow;
        skin.Shine = shine;
        skin.Pulse = ring;
    }

    // The window closed under the mouse: start again from rest.
    private void OnDisable()
    {
        StopAllCoroutines();
        running = null;
        over = false;
        hover = 0f;
        shine = ring = 1f;
        Show();
    }
}
