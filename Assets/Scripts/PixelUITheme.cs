// ---- System notes ----
// PixelUITheme.cs
//   The button ROLES (UI unification step 3): one Inspector place for what each kind of button looks like. A button is made with a role
//   (PixelUIKit.CreateButton(..., ButtonRole role, ...)) or switched to one later (PixelUIKit.SetRole - a tab turning Selected), and takes its
//   colour from here; 'follows' = it also takes the player's custom button colour (Settings > Interface > 'Custom UI button colour').
//   Roles: Neutral (ordinary buttons, the window X / header buttons, inactive tabs), Primary (the main action of a box: Buy, Play...),
//   Selected (the open tab / chosen item), Success (green: confirm, accept), Danger (red: quit, delete, reject). Neutral, Primary and
//   Selected follow the custom colour; Success and Danger keep their meaning colour. Buttons made with a plain colour are role Custom
//   (the old rule: only weakly coloured ones follow the custom colour). Changing a colour here in Play mode recolours every button at once.
//   THE THEME (UI unification step 4): also the window backgrounds (windowColor for big windows / dialogs, toolWindowColor for tool windows -
//   PixelUIKit.StyleWindow(image, WindowShade) / CreateWindow without a colour), title colour, text / dim text colour (WindowColor... statics,
//   read when a window is built) and the highlight frame colour (PixelHighlight). Live: buttons, window backgrounds, titles. On rebuild: body text.
//   Also the two ACCENT colours (the rim and glow of every window run from one to the other; PixelUISkin) and the Effects switches (button glow / sweep /
//   ring, the flare of an opening window, the lights round its rim and the pixels in its title bar). A scene that still holds the old grey default colours gets the new ones once (UpgradeColors); colours
//   changed by hand stay.
// ---------------------------------------------------
using UnityEngine;

public enum ButtonRole { Custom, Neutral, Primary, Selected, Success, Danger }

/// <summary>Which theme colour a window background takes (PixelUIKit.StyleWindow(image, shade) / CreateWindow without a colour).</summary>
public enum WindowShade { Window, ToolWindow }

public class PixelUITheme : MonoBehaviour
{
    [System.Serializable]
    public class RoleLook
    {
        [Tooltip("The button colour for this role.")]
        public Color color = Color.grey;
        [Tooltip("Also take the player's custom button colour (Settings > Interface > 'Custom UI button colour') when it is on.")]
        public bool followsCustomColor = true;
        public RoleLook(Color c, bool follows) { color = c; followsCustomColor = follows; }
    }

    [Header("Button roles")]
    [Tooltip("Ordinary buttons, the window X and header buttons, inactive tabs.")]
    [SerializeField] private RoleLook neutral = new RoleLook(new Color(0.2f, 0.23f, 0.33f, 1f), true);
    [Tooltip("The main action of a box (Buy, Play, Show...).")]
    [SerializeField] private RoleLook primary = new RoleLook(new Color(0.25f, 0.42f, 0.95f, 1f), true);
    [Tooltip("The open tab / the chosen item of a row of buttons.")]
    [SerializeField] private RoleLook selected = new RoleLook(new Color(0.1f, 0.5f, 0.95f, 1f), true);
    [Tooltip("Confirm / accept (green).")]
    [SerializeField] private RoleLook success = new RoleLook(new Color(0.1f, 0.6f, 0.4f, 1f), false);
    [Tooltip("Quit / delete / reject (red).")]
    [SerializeField] private RoleLook danger = new RoleLook(new Color(0.72f, 0.18f, 0.3f, 1f), false);

    [Header("Windows (backgrounds of every standard window; live)")]
    [Tooltip("Big windows and dialogs: Inventory, Log, Shop, Skills, Crafting, Bank, Toggles, Database, the pause menu...")]
    [SerializeField] private Color windowColor = new Color(0.065f, 0.075f, 0.125f, 0.98f);
    [Tooltip("Small tool windows: View, Pocket, Next up (a little bluer so they read as tools).")]
    [SerializeField] private Color toolWindowColor = new Color(0.07f, 0.09f, 0.16f, 0.96f);
    [Tooltip("The first accent colour: the rim and glow of every window start in it (top left) and run to the second one.")]
    [SerializeField] private Color accentColor = new Color(0.25f, 0.85f, 1f, 1f);
    [Tooltip("The second accent colour (bottom right). The player's own UI colour (Settings > Interface) replaces both while it is on.")]
    [SerializeField] private Color accentColor2 = new Color(0.62f, 0.35f, 1f, 1f);

    [Header("Effects")]
    [Tooltip("How strongly a button lights up under the mouse (0 = not at all).")]
    [Range(0f, 1f)] [SerializeField] private float buttonHoverGlow = 0.8f;
    [Tooltip("A light sweeps across a button when the mouse comes in.")]
    [SerializeField] private bool buttonShine = true;
    [Tooltip("A click sends a neon ring out from the button.")]
    [SerializeField] private bool buttonRing = true;
    [Tooltip("How strongly a window's rim and glow flare up as it opens (0 = not at all).")]
    [Range(0f, 1f)] [SerializeField] private float windowFlash = 0.8f;
    [Tooltip("How bright the two lights are that run round the rim of an open window (0 = none).")]
    [Range(0f, 1f)] [SerializeField] private float windowLight = 0.9f;
    [Tooltip("Seconds those lights take for one lap.")]
    [Range(2f, 40f)] [SerializeField] private float windowLightSeconds = 11f;
    [Tooltip("How bright the little pixels twinkling in a window's title bar are (0 = none).")]
    [Range(0f, 1f)] [SerializeField] private float titlePixels = 0.8f;

    [Header("Text")]
    [Tooltip("Window titles (live).")]
    [SerializeField] private Color titleColor = Color.white;
    [Tooltip("Ordinary text in windows (taken when a window is built: shows after a restart).")]
    [SerializeField] private Color textColor = Color.white;
    [Tooltip("Quieter text: hints, captions, 'none yet' lines (taken when a window is built).")]
    [SerializeField] private Color dimTextColor = new Color(0.68f, 0.74f, 0.88f, 1f);

    [Header("Highlight")]
    [Tooltip("The pulsing frame that points the player at something (PixelHighlight: the Shop button, a skill card...).")]
    [SerializeField] private Color highlightColor = new Color(1f, 0.82f, 0.25f, 1f);

    [SerializeField, HideInInspector] private int themeVersion;   // 1 = the old grey default colours were replaced (UpgradeColors)

    private static readonly Color DefWindow = new Color(0.065f, 0.075f, 0.125f, 0.98f), DefTool = new Color(0.07f, 0.09f, 0.16f, 0.96f),
                                  DefDim = new Color(0.68f, 0.74f, 0.88f, 1f), DefHighlight = new Color(1f, 0.82f, 0.25f, 1f),
                                  DefAccent = new Color(0.25f, 0.85f, 1f, 1f), DefAccent2 = new Color(0.62f, 0.35f, 1f, 1f);
    public static Color WindowColor => instance != null ? instance.windowColor : DefWindow;
    public static Color ToolWindowColor => instance != null ? instance.toolWindowColor : DefTool;
    public static Color ColorOf(WindowShade shade) => shade == WindowShade.ToolWindow ? ToolWindowColor : WindowColor;
    public static Color TitleColor => instance != null ? instance.titleColor : Color.white;
    public static Color TextColor => instance != null ? instance.textColor : Color.white;
    public static Color DimTextColor => instance != null ? instance.dimTextColor : DefDim;
    public static Color HighlightColor => instance != null ? instance.highlightColor : DefHighlight;

    public static Color AccentColor => instance != null ? instance.accentColor : DefAccent;
    public static Color AccentColor2 => instance != null ? instance.accentColor2 : DefAccent2;
    public static float ButtonHoverGlow => instance != null ? instance.buttonHoverGlow : 0.8f;
    public static bool ButtonShine => instance == null || instance.buttonShine;
    public static bool ButtonRing => instance == null || instance.buttonRing;
    public static float WindowFlash => instance != null ? instance.windowFlash : 0.8f;

    public static float WindowLight => instance != null ? instance.windowLight : 0.9f;
    public static float WindowLightSeconds => instance != null ? Mathf.Max(1f, instance.windowLightSeconds) : 11f;
    public static float TitlePixels => instance != null ? instance.titlePixels : 0.8f;

    private static PixelUITheme instance;
    // The same values as the fields above, used before the component exists (or if it is missing).
    private static readonly RoleLook[] fallback =
    {
        new RoleLook(new Color(0.2f, 0.23f, 0.33f, 1f), false),   // Custom (unused)
        new RoleLook(new Color(0.2f, 0.23f, 0.33f, 1f), true),
        new RoleLook(new Color(0.25f, 0.42f, 0.95f, 1f), true),
        new RoleLook(new Color(0.1f, 0.5f, 0.95f, 1f), true),
        new RoleLook(new Color(0.1f, 0.6f, 0.4f, 1f), false),
        new RoleLook(new Color(0.72f, 0.18f, 0.3f, 1f), false),
    };

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetStatics() { instance = null; }

    private void Awake() { instance = this; UpgradeColors(); RefreshAll(); }
    private void OnDestroy() { if (instance == this) instance = null; }
    private void OnValidate()
    {
        UpgradeColors();
        if (Application.isPlaying && instance == this) RefreshAll();   // (tuning in Play mode shows at once)
    }

    /// <summary>
    /// Once, for a component saved in the scene before the neon look: new defaults in the code don't reach the values saved with it, so every colour that
    /// is still the old default is replaced here (one changed by hand is left alone).
    /// </summary>
    private void UpgradeColors()
    {
        if (themeVersion >= 1) return;
        themeVersion = 1;
        neutral.color = Upgrade(neutral.color, new Color(0.3f, 0.3f, 0.35f, 1f), fallback[(int)ButtonRole.Neutral].color);
        primary.color = Upgrade(primary.color, new Color(0.25f, 0.45f, 0.8f, 1f), fallback[(int)ButtonRole.Primary].color);
        selected.color = Upgrade(selected.color, new Color(0.2f, 0.45f, 0.9f, 1f), fallback[(int)ButtonRole.Selected].color);
        success.color = Upgrade(success.color, new Color(0.2f, 0.55f, 0.3f, 1f), fallback[(int)ButtonRole.Success].color);
        danger.color = Upgrade(danger.color, new Color(0.5f, 0.22f, 0.22f, 1f), fallback[(int)ButtonRole.Danger].color);
        windowColor = Upgrade(windowColor, new Color(0.1f, 0.1f, 0.13f, 0.97f), DefWindow);
        toolWindowColor = Upgrade(toolWindowColor, new Color(0.1f, 0.12f, 0.2f, 0.95f), DefTool);
        dimTextColor = Upgrade(dimTextColor, new Color(0.7f, 0.75f, 0.85f, 1f), DefDim);
    }

    private static Color Upgrade(Color now, Color old, Color fresh) => now == old ? fresh : now;

    /// <summary>Recolours everything that follows the theme live: buttons, window backgrounds, window titles.</summary>
    private static void RefreshAll()
    {
        PixelUIKit.RefreshButtons();
        PixelUIKit.RefreshWindows();
        PixelUIKit.RefreshTitles();
    }

    private RoleLook Look(ButtonRole role)
    {
        switch (role)
        {
            case ButtonRole.Neutral: return neutral;
            case ButtonRole.Primary: return primary;
            case ButtonRole.Selected: return selected;
            case ButtonRole.Success: return success;
            case ButtonRole.Danger: return danger;
            default: return fallback[0];
        }
    }

    /// <summary>The colour of a role (before the custom button colour).</summary>
    public static Color ColorOf(ButtonRole role) => instance != null ? instance.Look(role).color : fallback[(int)role].color;

    /// <summary>Does this role take the player's custom button colour?</summary>
    public static bool Follows(ButtonRole role) => instance != null ? instance.Look(role).followsCustomColor : fallback[(int)role].followsCustomColor;
}
