// ---- System notes (moved here from CLAUDE.md) ----
// Skill tree window (PixelSkillsWindow.cs, PixelScrollFadeX.cs)
//   The tree's nodes sit in a SIDEWAYS scroll view (nodeView + nodeScroll, wheel / drag; RefreshTree widens nodeArea when the tree is
//   wider than the view) whose left / right edges fade out while there is more to see (PixelScrollFadeX: a CanvasGroup on every node
//   and connector line, alpha by distance to the edge). A button at the tree window's TOP LEFT (treeExpandButton, arrow glyph) makes
//   the tree cover the Skills window (treeExpanded: UpdateTreeLayout starts the tree at the window's left edge); pressing again,
//   closing the tree or the window gives the window back.
//   Both windows are standard Fixed windows (PixelUIKit.CreateWindow): Skills has the pin in the left header slot and ? in the right one,
//   the tree has the expand arrow in the left slot. Both keep their own anchoring (Skills at the left edge, the tree stretched beside it).
// ---------------------------------------------------
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// The Skills window and its docked tab (part of <see cref="PixelSkills"/>). The tab sits on the left edge directly under the Bank + Hose buttons and
/// appears once there is a skill pack besides Standard. The window opens from the left edge like the Bank window: a header with the pack you are
/// training, a list of pack cards on the left (Standard is a card too, so swapping away is one click), and the selected pack's details on the right
/// (what it replaces and spawns, where its XP comes from, its perks) with a Train button.
/// </summary>
public partial class PixelSkills
{
    [Header("Window")]
    [Tooltip("Size of the Skills window (canvas units).")]
    [SerializeField] private Vector2 windowSize = new Vector2(980f, 820f);

    [Tooltip("Gap between the screen edge's docked tab and the window.")]
    [SerializeField] private float gapToButton = 14f;

    [Tooltip("Title shown at the top of the Skills window.")]
    [SerializeField] private string windowTitle = "Skills";
    [Tooltip("Label on the HUD Skills button.")]
    [SerializeField] private string tabText = "Skills";
    [Tooltip("Train button label for a skill you can switch to.")]
    [SerializeField] private string trainText = "Train";
    [Tooltip("Train button label on Offline Progression (a passive skill: it only earns XP from offline progress).")]
    [SerializeField] private string passiveText = "Earns while away";
    [Tooltip("Train button label for the skill you are training now.")]
    [SerializeField] private string trainingText = "Training";
    [Tooltip("Train button label on the Standard skill (switches back to standard pixels).")]
    [SerializeField] private string useStandardText = "Use standard pixels";
    [Tooltip("Badge shown on the card of the skill being trained.")]
    [SerializeField] private string activeBadgeText = "ACTIVE";
    [Tooltip("Name shown for a skill that is not unlocked yet.")]
    [SerializeField] private string lockedName = "???";
    [Tooltip("Label on the button that opens the selected skill's tree.")]
    [SerializeField] private string treeButtonText = "Skill tree";

    [Tooltip("Text after the skill name in the skill tree window's title.")]
    [SerializeField] private string treeTitleText = "Skill tree";

    [Tooltip("Size of one skill tree node (canvas units).")]
    [SerializeField] private Vector2 nodeSize = new Vector2(190f, 90f);

    [Tooltip("Height of the area the skill tree nodes are laid out in (canvas units).")]
    [SerializeField] private float treeAreaHeight = 400f;

    [Tooltip("The HUD Skills button's own colour (each HUD corner button has an identity colour of its own).")]
    [SerializeField] private Color tabColor = new Color(0.22f, 0.3f, 0.45f, 1f);
    [Tooltip("Colour of a skill tree node you cannot unlock yet (the skill cards and pack buttons use the Neutral / Selected button roles).")]
    [SerializeField] private Color cardColor = new Color(0.17f, 0.17f, 0.21f, 1f);
    private Color textColor => PixelUITheme.TextColor;   // (the theme: PixelUITheme)
    [Tooltip("Colour of the dim text (skill descriptions, card levels).")]
    [SerializeField] private Color dimTextColor = new Color(1f, 1f, 1f, 0.55f);
    [Tooltip("Colour of unlocked perks: tree links, the points label and the ACTIVE badge.")]
    [SerializeField] private Color perkUnlockedColor = new Color(0.55f, 1f, 0.6f, 1f);
    [Tooltip("Canvas sorting order of the Skills window (higher = drawn on top).")]
    [SerializeField] private int sortingOrder = 131;

    private class Card
    {
        public SkillPack pack;
        public Button button, treeButton;
        public Image background, barFill;
        public TMP_Text nameLabel, levelLabel, badge;
    }

    private GameObject canvasRoot, windowObject, tabObject;
    private PixelWindowParts windowParts, treeParts;   // the standard windows (PixelUIKit.CreateWindow) of the Skills window and the tree window
    private Button tabButton, trainButton;
    private PixelDockedButton tabDock;
    private CanvasGroup tabGroup;
    private RectTransform windowRect, listContent, headerFill;
    private ScrollRect listScroll;
    private GameObject listBar;
    private TMP_Text minigameBonusLabel, headerLabel, detailName, detailDesc, detailInfo, trainLabel;
    private readonly List<Card> cards = new List<Card>();
    private readonly List<Button> perkHeads = new List<Button>();
    private readonly List<TMP_Text> perkHeadLabels = new List<TMP_Text>();
    private readonly List<TMP_Text> perkBodies = new List<TMP_Text>();
    private readonly HashSet<string> perkOpen = new HashSet<string>();   // "<pack id>:<level>" of the sections that are expanded
    private ScrollRect perkScroll;
    private RectTransform perkContent;
    private GameObject perkBar;
    private int selected, selectedNode;
    private Button treeToggle, unlockButton;
    private TMP_Text treeToggleLabel, pointsLabel, nodeInfoLabel, unlockLabel, treeTitle, tipText;
    private RectTransform nodeArea, nodeView, treeRect, tipRect;
    private ScrollRect nodeScroll;
    private Button treeExpandButton;
    private Transform treeExpandGlyph;
    private bool treeExpanded;   // the tree covers the Skills window for a bigger view
    private GameObject treeWindow;
    private System.Func<string> hoverTip;   // set while the mouse is over a card's orange '!' box
    private readonly object treeKey = new object();
    private readonly List<Button> nodeButtons = new List<Button>();
    private readonly List<Image> nodeImages = new List<Image>();
    private readonly List<TMP_Text> nodeLabels = new List<TMP_Text>();
    private readonly List<Image> treeLines = new List<Image>();
    private readonly List<Button> pixelPackButtons = new List<Button>();
    private readonly List<TMP_Text> pixelPackLabels = new List<TMP_Text>();
    private RectTransform pixelPackParent;   // (the detail panel the Offline task buttons sit in)
    private float refreshTimer;
    private bool built;

    public bool WindowOpen => windowObject != null && PixelPop.IsOpen(windowObject);

    /// <summary>Closes the window if it is open (the Bank, Inventory and Log call this when they open).</summary>
    public static void CloseWindowIfOpen()
    {
        PixelSkills s = Instance;
        if (s != null && s.WindowOpen) PixelPop.Hide(s.windowObject);
    }

    private TMP_FontAsset Font => clicker != null ? clicker.UIFont : null;

    private void BuildWindow()
    {
        LoadTrackerPrefs();
        PixelHud hud = PixelHud.Ensure(gameObject);
        canvasRoot = PixelUIKit.CreateCanvas("PixelSkills Canvas", sortingOrder, new Vector2(1920f, 1080f), true);

        // ---- The tab: left edge, directly under the Bank + Hose buttons (same width as the pair). ----
        tabButton = PixelUIKit.CreateButton(Font, canvasRoot.transform, "Skills Button", tabText, hud.ButtonSize, tabColor, textColor, 30f);   // (role Custom: the HUD button's own identity colour)
        tabObject = tabButton.gameObject;
        RectTransform tabRect = tabButton.GetComponent<RectTransform>();
        // Bottom-left corner of the bars: Log (corner), then the Skills tab.
        hud.Dock(tabRect, new Vector2(0f, 0f), () => WindowOpen || (tabDock != null && tabDock.PointerNear()), 0f, 1f, hud.ButtonSize.x + hud.CornerGap);
        tabDock = tabButton.GetComponent<PixelDockedButton>();
        tabDock.blockPointer = () => { PixelBank b = PixelFind.Cached<PixelBank>(); return b != null && b.WindowIsOpen; };
        tabGroup = tabObject.AddComponent<CanvasGroup>();
        tabButton.onClick.AddListener(Toggle);
        PixelMenuKeys.Register(PixelAction.Skills, tabButton);
        tabObject.SetActive(false);

        // ---- The window: the standard Fixed window (PixelUIKit.CreateWindow: title, X, header slots). ----
        windowParts = PixelUIKit.CreateWindow(Font, canvasRoot.transform, "Skills Window", windowTitle, windowSize,
                                              PixelUIKit.WindowKind.Fixed, () => PixelPop.Hide(windowObject));
        windowObject = windowParts.Root;
        windowRect = windowParts.Rect;
        // (The builder centres Fixed windows; this one opens from the left edge, taking the place of the tabs while it is open.)
        windowRect.anchorMin = windowRect.anchorMax = windowRect.pivot = new Vector2(0f, 0.5f);
        windowRect.anchoredPosition = new Vector2(gapToButton + hud.SideShownInset, 0f);
        float header = windowParts.HeaderHeight;
        // '?' in the right header slot (next to the X): plays Cubie's skills intro again, for anyone who wants to go into it more.
        Button help = windowParts.AddHeaderButton("Help", "?", false, ButtonRole.Primary);
        help.onClick.AddListener(StartTutorial);
        PixelMenuFx.AddWindowLine(windowObject.transform, header);
        BuildPinButton();   // left header slot: pins the training skill with an XP bar in a small window you can move
        BuildWindowHeader(header);   // "Training: Mining  Lv 3" + an XP bar, the minigame bonus on the right

        BuildMasteryBar();   // along the bottom: progress across all skills

        // Left: the pack cards.
        listScroll = PixelUIKit.CreateScrollView(windowObject.transform, "Pack List", new Color(1f, 1f, 1f, 0.35f), 10f, 60f, out listContent, out listBar);
        RectTransform lr = listScroll.GetComponent<RectTransform>();
        lr.anchorMin = new Vector2(0f, 0f);
        lr.anchorMax = new Vector2(0f, 1f);
        lr.pivot = new Vector2(0f, 0.5f);
        lr.offsetMin = new Vector2(26f, 84f);
        lr.offsetMax = new Vector2(26f + 330f, -(header + 114f));
        for (int i = 0; i < packs.Count; i++) cards.Add(BuildCard(i));

        BuildDetailPanel(header);   // right: the selected pack

        BuildTreeWindow();
        BuildTip();
        windowObject.SetActive(false);
        PixelWindows.Register(this, 14, () => WindowOpen, () => PixelPop.Hide(windowObject));
        // (Changed also fires on every XP gain - twice per collected block - so it only moves the next refresh up to within 0.1 s
        //  instead of re-laying out the whole window on every click; Update does the refresh)
        Changed += () => { if (WindowOpen) refreshTimer = Mathf.Min(refreshTimer, 0.1f); };
        built = true;
    }

    // BuildWindow, step: the header row - "Training: Mining  Lv 3" + an XP bar, and the minigame XP bonus on the right.
    private void BuildWindowHeader(float header)
    {
        // Header: "Training: Mining  Lv 3" + an XP bar.
        headerLabel = PixelUIKit.CreateText(Font, windowObject.transform, "Header", "", 34f, TextAlignmentOptions.MidlineLeft, FontStyles.Bold, textColor);
        Place(headerLabel.rectTransform, 0f, 1f, 0.6f, 1f, new Vector2(30f, -(header + 68f)), new Vector2(-6f, -(header + 10f)));   // the left part of the row (the minigame bonus has the right part, so they never overlap)
        headerLabel.enableAutoSizing = true; headerLabel.fontSizeMax = 34f; headerLabel.fontSizeMin = 16f;
        headerLabel.textWrappingMode = TextWrappingModes.NoWrap;
        // Right side of the header: the XP multiplier from the minigames that are switched on.
        minigameBonusLabel = PixelUIKit.CreateText(Font, windowObject.transform, "Minigame Bonus", "", 28f, TextAlignmentOptions.MidlineRight, FontStyles.Bold, new Color(1f, 0.85f, 0.35f, 1f));
        Place(minigameBonusLabel.rectTransform, 0.6f, 1f, 1f, 1f, new Vector2(0f, -(header + 68f)), new Vector2(-30f, -(header + 10f)));
        minigameBonusLabel.raycastTarget = false;
        minigameBonusLabel.enableAutoSizing = true; minigameBonusLabel.fontSizeMax = 28f; minigameBonusLabel.fontSizeMin = 13f;
        minigameBonusLabel.textWrappingMode = TextWrappingModes.NoWrap;
        GameObject track = new GameObject("XP Bar", typeof(RectTransform), typeof(Image));
        track.transform.SetParent(windowObject.transform, false);
        AddXpTip(track, () => Find(TrainingId));   // hover the header's XP bar: the XP box of the skill in training
        Image trackImage = track.GetComponent<Image>();
        trackImage.color = new Color(0.05f, 0.05f, 0.08f, 1f);
        Place(track.GetComponent<RectTransform>(), 0f, 1f, 1f, 1f, new Vector2(30f, -(header + 98f)), new Vector2(-30f, -(header + 72f)));
        GameObject fill = new GameObject("Fill", typeof(RectTransform), typeof(Image));
        fill.transform.SetParent(track.transform, false);
        fill.GetComponent<Image>().color = new Color(0.3f, 0.8f, 0.45f, 1f);
        PixelUIKit.StyleProgress(trackImage, fill.GetComponent<Image>());
        headerFill = fill.GetComponent<RectTransform>();
        headerFill.anchorMin = new Vector2(0f, 0f);
        headerFill.anchorMax = new Vector2(0f, 1f);
        headerFill.offsetMin = new Vector2(3f, 3f);
        headerFill.offsetMax = new Vector2(-3f, -3f);
        headerFill.pivot = new Vector2(0f, 0.5f);
    }

    // BuildWindow, step: the right side - the selected pack (name, info, perk sections, skill tree button, Train button).
    private void BuildDetailPanel(float header)
    {
        // Right: the selected pack.
        GameObject detail = new GameObject("Detail", typeof(RectTransform), typeof(Image));
        detail.transform.SetParent(windowObject.transform, false);
        Image detailImage = detail.GetComponent<Image>();
        detailImage.color = new Color(0.13f, 0.13f, 0.17f, 1f);
        PixelUIKit.StyleBox(detailImage);
        RectTransform dr = detail.GetComponent<RectTransform>();
        dr.anchorMin = new Vector2(0f, 0f);
        dr.anchorMax = new Vector2(1f, 1f);
        dr.offsetMin = new Vector2(380f, 84f);
        dr.offsetMax = new Vector2(-26f, -(header + 114f));

        detailName = PixelUIKit.CreateText(Font, detail.transform, "Name", "", 44f, TextAlignmentOptions.MidlineLeft, FontStyles.Bold, textColor);
        PixelUIKit.Caps(detailName);
        Place(detailName.rectTransform, 0f, 1f, 1f, 1f, new Vector2(22f, -62f), new Vector2(-200f, -10f));
        detailName.enableAutoSizing = true;   // one line: a long name ("Offline Progression") shrinks instead of wrapping over the text below
        detailName.fontSizeMax = 44f;
        detailName.fontSizeMin = 20f;
        BuildGuideBook(detail.transform);   // the guide book after the name (PixelSkillsGuide)
#if UNITY_2023_1_OR_NEWER
        detailName.textWrappingMode = TextWrappingModes.NoWrap;
#else
        detailName.enableWordWrapping = false;
#endif
        detailDesc = PixelUIKit.CreateText(Font, detail.transform, "Description", "", 24f, TextAlignmentOptions.TopLeft, FontStyles.Normal, dimTextColor);
        detailDesc.enableAutoSizing = true;   // always fits its band
        detailDesc.fontSizeMax = 24f;
        detailDesc.fontSizeMin = 13f;
        Place(detailDesc.rectTransform, 0f, 1f, 1f, 1f, new Vector2(22f, -158f), new Vector2(-22f, -66f));
        detailDesc.gameObject.SetActive(false);   // the description lives in the card's '!' tooltip now
        detailInfo = PixelUIKit.CreateText(Font, detail.transform, "Info", "", 22f, TextAlignmentOptions.TopLeft, FontStyles.Normal, textColor);
        detailInfo.richText = true;
        detailInfo.enableAutoSizing = true;
        detailInfo.fontSizeMax = 22f;
        detailInfo.fontSizeMin = 13f;
        Place(detailInfo.rectTransform, 0f, 1f, 1f, 1f, new Vector2(22f, -122f), new Vector2(-22f, -70f));
        // The perks: one collapsible section per level (a header button, the text underneath when open).
        perkScroll = PixelUIKit.CreateScrollView(detail.transform, "Perks", new Color(0f, 0f, 0f, 0f), 12f, 40f, out perkContent, out perkBar);
        RectTransform psr = perkScroll.GetComponent<RectTransform>();
        psr.anchorMin = Vector2.zero;
        psr.anchorMax = Vector2.one;
        psr.offsetMin = new Vector2(14f, 106f);
        psr.offsetMax = new Vector2(-14f, -84f);
        for (int i = 0; i < 8; i++)
        {
            int index = i;
            Button head = PixelUIKit.CreateButton(Font, perkContent, "Perk Header " + i, "", new Vector2(10f, 44f), ButtonRole.Neutral, 24f);
            TMP_Text hl = head.GetComponentInChildren<TMP_Text>();
            hl.alignment = TextAlignmentOptions.MidlineLeft;
            hl.richText = true;
            hl.margin = new Vector4(16f, 0f, 8f, 0f);
            head.onClick.AddListener(() =>
            {
                if (selected < 0 || selected >= packs.Count || packs[selected].perks == null || index >= packs[selected].perks.Length) return;
                string key = packs[selected].id + ":" + packs[selected].perks[index].level;
                if (!perkOpen.Add(key)) perkOpen.Remove(key);
                RefreshWindow();
            });
            head.gameObject.SetActive(false);
            perkHeads.Add(head);
            perkHeadLabels.Add(hl);

            TMP_Text body = PixelUIKit.CreateText(Font, perkContent, "Perk Body " + i, "", 24f, TextAlignmentOptions.TopLeft, FontStyles.Normal, new Color(1f, 1f, 1f, 0.92f));
            body.richText = true;
            body.gameObject.SetActive(false);
            perkBodies.Add(body);
        }

        BuildTreeUi(detail.transform);

        trainButton = PixelUIKit.CreateButton(Font, detail.transform, "Train", trainText, new Vector2(10f, 70f), ButtonRole.Success, 34f);
        PixelUIKit.Caps(trainButton);
        trainLabel = trainButton.GetComponentInChildren<TMP_Text>();
        RectTransform tr = trainButton.GetComponent<RectTransform>();
        tr.anchorMin = new Vector2(0f, 0f);
        tr.anchorMax = new Vector2(1f, 0f);
        tr.pivot = new Vector2(0.5f, 0f);
        tr.offsetMin = new Vector2(22f, 18f);
        tr.offsetMax = new Vector2(-22f, 88f);
        trainButton.onClick.AddListener(() =>
        {
            if (selected >= 0 && selected < packs.Count) SetActive(packs[selected].id);
            RefreshWindow();
        });
    }

    /// <summary>The 'Skill tree' button in the detail panel, the separate skill tree window and the pixel-pack buttons of Offline Progression.</summary>
    private void BuildTreeUi(Transform detail)
    {
        treeToggle = PixelUIKit.CreateButton(Font, detail, "Tree Toggle", treeButtonText, new Vector2(170f, 48f), ButtonRole.Neutral, 24f);
        PixelUIKit.Caps(treeToggle);
        treeToggleLabel = treeToggle.GetComponentInChildren<TMP_Text>();
        RectTransform tt = treeToggle.GetComponent<RectTransform>();
        tt.anchorMin = tt.anchorMax = tt.pivot = new Vector2(1f, 1f);
        tt.anchoredPosition = new Vector2(-18f, -14f);
        treeToggle.onClick.AddListener(ToggleTreeWindow);
        treeToggle.gameObject.SetActive(false);

        // Offline Progression: which pack's pixels to play with (one button per available pack, made as needed by RefreshOfflineTaskButtons).
        pixelPackParent = detail as RectTransform;
    }

    /// <summary>Makes the next Offline task button (slot = its place among the available packs, Offline Progression left out).</summary>
    private void AddPixelPackButton()
    {
        int slot = pixelPackButtons.Count;
        Button b = PixelUIKit.CreateButton(Font, pixelPackParent, "Pixel Pack " + slot, "", new Vector2(10f, 50f), ButtonRole.Neutral, 26f);
        RectTransform r = b.GetComponent<RectTransform>();
        r.anchorMin = new Vector2(0f, 1f);
        r.anchorMax = new Vector2(1f, 1f);
        r.pivot = new Vector2(0.5f, 1f);
        TMP_Text label = b.GetComponentInChildren<TMP_Text>();
        label.enableAutoSizing = true;   // (shrinks a long name to fit when the buttons go two to a row)
        label.fontSizeMax = 26f;
        label.fontSizeMin = 14f;
        b.onClick.AddListener(() =>
        {
            int n = 0;
            foreach (SkillPack pack in packs)
            {
                if (pack.id == OfflineId || !IsAvailable(pack)) continue;
                if (n++ == slot) { OfflineTask = pack.id; break; }   // (what your character does while you are away)
            }
            RefreshWindow();
        });
        b.gameObject.SetActive(false);
        pixelPackButtons.Add(b);
        pixelPackLabels.Add(label);
    }

    /// <summary>
    /// Places the Offline task buttons between the info line and the Train button: one full-width column (50 high, 58 apart) while they fit,
    /// else two columns, squeezed (down to 30 high) when even those run out of room.
    /// </summary>
    private void LayoutPixelPackButtons(int count)
    {
        const float top = 128f, bottom = 106f, pitch = 58f, gap = 8f, side = 22f;
        float area = pixelPackParent != null && pixelPackParent.rect.height > 1f ? pixelPackParent.rect.height - top - bottom : count * pitch;
        int columns = count * pitch <= area + gap ? 1 : 2;
        int rows = Mathf.Max(1, (count + columns - 1) / columns);
        float rowPitch = Mathf.Clamp((area + gap) / rows, 30f + gap, pitch);
        for (int i = 0; i < count && i < pixelPackButtons.Count; i++)
        {
            RectTransform r = pixelPackButtons[i].GetComponent<RectTransform>();
            int col = i % columns, row = i / columns;
            r.anchorMin = new Vector2(col / (float)columns, 1f);
            r.anchorMax = new Vector2((col + 1) / (float)columns, 1f);
            float left = col == 0 ? side : gap * 0.5f, right = col == columns - 1 ? side : gap * 0.5f;
            r.offsetMin = new Vector2(left, -(top + row * rowPitch + rowPitch - gap));
            r.offsetMax = new Vector2(-right, -(top + row * rowPitch));
        }
    }

    /// <summary>The skill tree window: opens to the right of the Skills window, stretches to the right edge of the screen and is as tall as the Skills window.</summary>
    private void BuildTreeWindow()
    {
        PixelHud hud = PixelHud.Ensure(gameObject);
        // The standard Fixed window (PixelUIKit.CreateWindow); its title is set per skill in RefreshWindow.
        treeParts = PixelUIKit.CreateWindow(Font, canvasRoot.transform, "Skill Tree Window", "", windowSize,
                                            PixelUIKit.WindowKind.Fixed, () => PixelPop.Hide(treeWindow));
        treeWindow = treeParts.Root;
        treeRect = treeParts.Rect;
        treeTitle = treeParts.Title;
        // (The builder centres Fixed windows; this one stretches from right of the Skills window to the right screen edge - UpdateTreeLayout keeps it there.)
        float left = windowRect.anchoredPosition.x + windowSize.x + 14f;
        float right = gapToButton + hud.SideShownInset;
        treeRect.anchorMin = new Vector2(0f, 0.5f);
        treeRect.anchorMax = new Vector2(1f, 0.5f);
        treeRect.pivot = new Vector2(0f, 0.5f);
        treeRect.offsetMin = new Vector2(left, -windowSize.y * 0.5f);
        treeRect.offsetMax = new Vector2(-right, windowSize.y * 0.5f);
        float header = treeParts.HeaderHeight;

        // Left header slot: makes the tree cover the Skills window for a bigger view; pressing it again gives the window back.
        treeExpandButton = treeParts.AddHeaderButton("Expand", "<", true);
        PixelUIKit.UseArrowGlyph(treeExpandButton, true);
        treeExpandGlyph = treeExpandButton.transform.Find("Triangle");
        treeExpandButton.onClick.AddListener(() => { treeExpanded = !treeExpanded; ApplyTreeExpandGlyph(); UpdateTreeLayout(); if (nodeScroll != null) nodeScroll.horizontalNormalizedPosition = 0f; RefreshWindow(); });   // re-laid out in the same frame, so nothing jumps

        pointsLabel = PixelUIKit.CreateText(Font, treeWindow.transform, "Points", "", 30f, TextAlignmentOptions.MidlineLeft, FontStyles.Bold, perkUnlockedColor);
        Place(pointsLabel.rectTransform, 0f, 1f, 1f, 1f, new Vector2(34f, -(header + 60f)), new Vector2(-34f, -(header + 10f)));

        // The nodes live in a sideways scroll view (wheel / drag) whose left and right edges fade out while there is more to see.
        GameObject view = new GameObject("Node View", typeof(RectTransform), typeof(Image), typeof(RectMask2D), typeof(ScrollRect), typeof(PixelScrollFadeX));
        view.transform.SetParent(treeWindow.transform, false);
        view.GetComponent<Image>().color = new Color(0f, 0f, 0f, 0f);   // invisible, but takes wheel / drag input
        nodeView = view.GetComponent<RectTransform>();
        nodeView.anchorMin = new Vector2(0f, 1f);
        nodeView.anchorMax = new Vector2(1f, 1f);
        nodeView.pivot = new Vector2(0f, 1f);
        nodeView.offsetMin = new Vector2(34f, -(header + 60f) - treeAreaHeight);
        nodeView.offsetMax = new Vector2(-34f, -(header + 60f));

        GameObject area = new GameObject("Nodes", typeof(RectTransform));
        area.transform.SetParent(view.transform, false);
        nodeArea = area.GetComponent<RectTransform>();
        nodeArea.anchorMin = nodeArea.anchorMax = nodeArea.pivot = new Vector2(0f, 1f);
        nodeArea.anchoredPosition = Vector2.zero;
        nodeArea.sizeDelta = new Vector2(100f, treeAreaHeight);

        nodeScroll = view.GetComponent<ScrollRect>();
        nodeScroll.viewport = nodeView;
        nodeScroll.content = nodeArea;
        nodeScroll.horizontal = true;
        nodeScroll.vertical = false;
        nodeScroll.movementType = ScrollRect.MovementType.Clamped;
        nodeScroll.scrollSensitivity = 40f;
        PixelScrollFadeX fadeX = view.GetComponent<PixelScrollFadeX>();
        fadeX.view = nodeView;
        fadeX.content = nodeArea;

        for (int i = 0; i < 75; i++)   // connector lines first so the nodes draw over them
        {
            GameObject g = new GameObject("Line " + i, typeof(RectTransform), typeof(Image), typeof(CanvasGroup));
            g.transform.SetParent(nodeArea, false);
            Image im = g.GetComponent<Image>();
            im.raycastTarget = false;
            RectTransform r = g.GetComponent<RectTransform>();
            r.anchorMin = r.anchorMax = r.pivot = new Vector2(0f, 1f);
            g.SetActive(false);
            treeLines.Add(im);
        }
        for (int i = 0; i < 20; i++)
        {
            Button b = PixelUIKit.CreateButton(Font, nodeArea, "Node " + i, "", nodeSize, cardColor, textColor, 26f);   // (role Custom: owned / can-unlock / locked colours plus a lighter selected node, see RefreshTree)
            b.gameObject.AddComponent<CanvasGroup>();
            RectTransform r = b.GetComponent<RectTransform>();
            r.anchorMin = r.anchorMax = r.pivot = new Vector2(0f, 1f);
            TMP_Text label = b.GetComponentInChildren<TMP_Text>();
            label.enableAutoSizing = true;
            label.fontSizeMax = 28f;
            label.fontSizeMin = 12f;
            label.richText = true;
            label.rectTransform.offsetMin = new Vector2(6f, 4f);
            label.rectTransform.offsetMax = new Vector2(-6f, -4f);
            int captured = i;
            b.onClick.AddListener(() => { selectedNode = captured; RefreshWindow(); });
            b.gameObject.SetActive(false);
            nodeButtons.Add(b);
            nodeImages.Add(b.GetComponent<Image>());
            nodeLabels.Add(label);
        }

        nodeInfoLabel = PixelUIKit.CreateText(Font, treeWindow.transform, "Node Info", "", 28f, TextAlignmentOptions.TopLeft, FontStyles.Normal, textColor);
        nodeInfoLabel.richText = true;
        nodeInfoLabel.enableAutoSizing = true;
        nodeInfoLabel.fontSizeMax = 28f;
        nodeInfoLabel.fontSizeMin = 14f;
        Place(nodeInfoLabel.rectTransform, 0f, 0f, 1f, 0f, new Vector2(34f, 108f), new Vector2(-34f, 236f));

        unlockButton = PixelUIKit.CreateButton(Font, treeWindow.transform, "Unlock", "Unlock", new Vector2(10f, 70f), ButtonRole.Primary, 32f);
        PixelUIKit.Caps(unlockButton);
        unlockLabel = unlockButton.GetComponentInChildren<TMP_Text>();
        RectTransform ur = unlockButton.GetComponent<RectTransform>();
        ur.anchorMin = new Vector2(0f, 0f);
        ur.anchorMax = new Vector2(1f, 0f);
        ur.pivot = new Vector2(0.5f, 0f);
        ur.offsetMin = new Vector2(34f, 26f);
        ur.offsetMax = new Vector2(-34f, 96f);
        unlockButton.onClick.AddListener(() =>
        {
            SkillPack sp = packs[Mathf.Clamp(selected, 0, packs.Count - 1)];
            if (sp.nodes != null && selectedNode >= 0 && selectedNode < sp.nodes.Length) UnlockNode(sp, sp.nodes[selectedNode]);
        });

        treeWindow.SetActive(false);
        PixelWindows.Register(treeKey, 15, () => TreeOpen, () => PixelPop.Hide(treeWindow));
    }

    public bool TreeOpen => treeWindow != null && PixelPop.IsOpen(treeWindow);

    private void ApplyTreeExpandGlyph()
    {
        if (treeExpandGlyph != null) treeExpandGlyph.localRotation = Quaternion.Euler(0f, 0f, treeExpanded ? 90f : -90f);   // points left = grow over the window, right = give it back
    }

    private void ToggleTreeWindow()
    {
        if (TreeOpen) { PixelPop.Hide(treeWindow); return; }
        selectedNode = 0;
        treeExpanded = false;
        ApplyTreeExpandGlyph();
        PixelPop.Show(treeWindow);
        RefreshWindow();
    }

    /// <summary>The lowest tree row a node can use (0 = top). Standard's husk branch uses rows 3 and 4.</summary>
    private const int MaxTreeRow = 4;

    /// <summary>Shows the selected pack's skill tree: nodes laid out by depth (column) and row over the whole width of the window, joined by lines.</summary>
    private void RefreshTree(SkillPack p)
    {
        int count = p.nodes != null ? Mathf.Min(p.nodes.Length, nodeButtons.Count) : 0;
        selectedNode = Mathf.Clamp(selectedNode, 0, Mathf.Max(0, count - 1));
        PixelUIKit.SetText(treeTitle, ShownName(p) + " - " + treeTitleText);
        PixelUIKit.SetText(pointsLabel, "Skill points: " + PointsAvailable(p) + "   (one per level)");

        // Three rows at least; a tree with more (Standard's husk branch uses rows 3 and 4) spreads its rows over the same height, and when they
        // don't fit at full node height the nodes get shorter (nodeH) so nothing overlaps or is cut off.
        int maxDepth = 0, maxRow = 2;
        for (int i = 0; i < count; i++) { maxDepth = Mathf.Max(maxDepth, Depth(p, p.nodes[i])); maxRow = Mathf.Max(maxRow, Mathf.Clamp(p.nodes[i].row, 0, MaxTreeRow)); }
        float viewW = nodeView.rect.width, areaH = nodeView.rect.height;
        const float rowGap = 8f;
        float nodeH = Mathf.Max(40f, Mathf.Min(nodeSize.y, (areaH - rowGap * maxRow) / (maxRow + 1)));
        Vector2 nodeDims = new Vector2(nodeSize.x, nodeH);
        float colStep = maxDepth > 0 ? Mathf.Clamp((viewW - nodeSize.x) / maxDepth, nodeSize.x + 20f, nodeSize.x + 220f) : 0f;
        float rowStep = Mathf.Max(nodeH + rowGap, (areaH - nodeH) / maxRow);
        float usedW = maxDepth * colStep + nodeSize.x;
        const float pad = 20f;
        float areaW = Mathf.Max(viewW, usedW + pad * 2f);   // wider than the view = the tree scrolls sideways
        nodeArea.sizeDelta = new Vector2(areaW, areaH);
        float offX = usedW + pad * 2f > viewW ? pad : (viewW - usedW) * 0.5f;

        Vector2[] pos = new Vector2[count];
        for (int i = 0; i < count; i++)
        {
            TreeNode n = p.nodes[i];
            pos[i] = new Vector2(offX + Depth(p, n) * colStep, Mathf.Clamp(n.row, 0, MaxTreeRow) * rowStep);
        }
        int line = 0;
        for (int i = 0; i < nodeButtons.Count; i++)
        {
            bool used = i < count;
            nodeButtons[i].gameObject.SetActive(used);
            if (!used) continue;
            TreeNode n = p.nodes[i];
            RectTransform r = nodeButtons[i].GetComponent<RectTransform>();
            r.sizeDelta = nodeDims;
            r.anchoredPosition = new Vector2(pos[i].x, -pos[i].y);
            bool owned = NodeUnlocked(p, n), can = CanUnlock(p, n);
            Color c = owned ? new Color(0.2f, 0.5f, 0.3f, 1f) : can ? new Color(0.25f, 0.38f, 0.62f, 1f) : cardColor;
            if (i == selectedNode) c = Color.Lerp(c, Color.white, 0.22f);
            nodeImages[i].color = c;
            PixelUIKit.SetText(nodeLabels[i], n.displayName + "\n<size=70%>" + (owned ? "OWNED" : NeedsLevel(p, n) ? "Level " + n.minLevel : n.cost + (n.cost == 1 ? " point" : " points")) + "</size>");

            // Connector from each parent: right edge -> a vertical step -> this node's left edge.
            foreach (TreeNode parent in ParentsOf(p, n))
            {
                int pi = System.Array.IndexOf(p.nodes, parent);
                if (pi < 0 || pi >= count) continue;
                Color lc = NodeUnlocked(p, parent) ? perkUnlockedColor : new Color(1f, 1f, 1f, 0.3f);
                float x0 = pos[pi].x + nodeSize.x, y0 = pos[pi].y + nodeH * 0.5f;
                float x1 = pos[i].x, y1 = pos[i].y + nodeH * 0.5f;
                float mid = (x0 + x1) * 0.5f;
                if (line + 3 <= treeLines.Count)
                {
                    SetLine(treeLines[line++], x0, y0, mid, y0, lc);
                    SetLine(treeLines[line++], mid, y0, mid, y1, lc);
                    SetLine(treeLines[line++], mid, y1, x1, y1, lc);
                }
            }
        }
        for (int i = line; i < treeLines.Count; i++) treeLines[i].gameObject.SetActive(false);

        if (count == 0) { PixelUIKit.SetText(nodeInfoLabel, ""); unlockButton.gameObject.SetActive(false); return; }
        TreeNode sel = p.nodes[selectedNode];
        bool own = NodeUnlocked(p, sel);
        string missing = MissingParents(p, sel);
        string soon = sel.implemented ? "" : "  <color=#ffffff80>(coming soon)</color>";
        string guest = string.IsNullOrEmpty(sel.guestType) ? "" : "\n<color=#9be08c>Unlocks " + sel.guestType + " as a toggle for every rotation (Toggles window).</color>";
        PixelUIKit.SetText(nodeInfoLabel, "<b>" + sel.displayName + "</b>" + soon + "\n" + sel.description + guest);
        unlockButton.gameObject.SetActive(true);
        bool canUnlock = CanUnlock(p, sel);
        unlockButton.interactable = canUnlock;
        PixelUIKit.SetText(unlockLabel, own ? "Unlocked" : canUnlock ? "Unlock (" + sel.cost + " pt)"
            : NeedsLevel(p, sel) ? "Needs " + ShownName(p) + " level " + sel.minLevel
            : (missing.Length > 0 ? "Needs " + missing : "Not enough points"));
    }

    private static void SetLine(Image img, float x0, float y0, float x1, float y1, Color color)
    {
        const float t = 5f;
        float minX = Mathf.Min(x0, x1), maxX = Mathf.Max(x0, x1), minY = Mathf.Min(y0, y1), maxY = Mathf.Max(y0, y1);
        img.gameObject.SetActive(true);
        img.color = color;
        RectTransform r = img.rectTransform;
        r.anchoredPosition = new Vector2(minX - (maxX - minX < t ? t * 0.5f : 0f), -(minY - (maxY - minY < t ? t * 0.5f : 0f)));
        r.sizeDelta = new Vector2(Mathf.Max(t, maxX - minX), Mathf.Max(t, maxY - minY));
    }

    // ---- The orange '!' tooltip on the skill cards ----

    private void BuildTip()
    {
        tipRect = PixelUIKit.CreateTipBox(Font, canvasRoot.transform, "Skill Tip", textColor, out tipText);
    }

    private string tipMeasured;
    private RectTransform tipCanvasRect;

    private void UpdateTip()
    {
        if (tipRect == null) return;
        string text = (WindowOpen || trackerOn) && hoverTip != null ? hoverTip() : null;
        bool show = !string.IsNullOrEmpty(text);
        if (tipRect.gameObject.activeSelf != show) tipRect.gameObject.SetActive(show);
        if (!show) return;
        if (text != tipMeasured)   // (measured only when the text changed, not every frame while hovering)
        {
            tipMeasured = text;
            PixelUIKit.SetText(tipText, text);
            float wrap = Mathf.Min(460f, tipText.GetPreferredValues(text).x + 4f);   // (short tips like the XP box fit their text; long ones wrap at 460)
            Vector2 pref = tipText.GetPreferredValues(text, wrap, 0f);
            tipText.rectTransform.sizeDelta = new Vector2(wrap, pref.y);
            tipRect.sizeDelta = new Vector2(wrap + 28f, pref.y + 20f);
        }
        if (tipCanvasRect == null) tipCanvasRect = canvasRoot.GetComponent<RectTransform>();
        RectTransform canvasRect = tipCanvasRect;
        RectTransformUtility.ScreenPointToLocalPointInRectangle(canvasRect, PixelInput.PointerPosition(), null, out Vector2 local);
        PixelUIKit.PlaceTooltip(tipRect, canvasRect, local);
        tipRect.SetAsLastSibling();
    }

    /// <summary>The text of a card's '!' tooltip: what the skill is, what it replaces / spawns and where its XP comes from.</summary>
    private string PackTip(SkillPack p)
    {
        if (!IsAvailable(p)) return p.unlockHint;
        if (p.id == StandardId && StandardHidden) return MysteryHover;   // (the mystery bar: its description would spoil the name)
        string tip = p.description;
        if (p.id != StandardId) tip += "\n\n<b>Replaces:</b> " + p.replaces + "\n<b>Spawns:</b> " + p.spawns + "\n<b>XP from:</b> " + p.xpFrom;
        return tip;
    }

    /// <summary>
    /// The XP hover box (same layout everywhere: skill cards' bars, the header bar, the pinned tracker's bar):
    /// 'Woodcutting: 12/12', 'Current XP: 53,218' (the running total), 'Next level: 57,563' (the total the next level needs), 'Remainder: 4,345'.
    /// </summary>
    private string XpTip(SkillPack p)
    {
        if (p == null) return null;
        int level = LevelOf(p, out double into, out double need);
        double total = Xp(p);
        string N(double v) => System.Math.Floor(v).ToString("N0", System.Globalization.CultureInfo.InvariantCulture);
        if (p.id == StandardId && StandardHidden) return MysteryHover + "\nXP: " + N(total) + " / " + N(total - into + need);   // the mystery bar: no name, no level
        string text = p.displayName + ": " + level + "/" + level + "\nCurrent XP: " + N(total);
        if (level >= CapOf(p)) return text + "\nNext level: -\nRemainder: 0";
        return text + "\nNext level: " + N(total - into + need) + "\nRemainder: " + N(need - into);
    }

    /// <summary>Hovering 'target' shows the XP box for the skill 'pack()' returns (through the window's shared tooltip).</summary>
    private void AddXpTip(GameObject target, System.Func<SkillPack> pack)
    {
        Image img = target.GetComponent<Image>();
        if (img != null) img.raycastTarget = true;   // (clicks / drags still go to the button / panel behind it)
        PixelHoverTip tip = target.AddComponent<PixelHoverTip>();
        System.Func<string> source = () => XpTip(pack());
        tip.onEnter = () => hoverTip = source;
        tip.onExit = () => { if (hoverTip == source) hoverTip = null; };
    }

    private RectTransform CreateInfoBox(Transform parent, float size, System.Func<string> source) =>
        PixelUIKit.CreateInfoBadge(Font, parent, size, () => hoverTip = source, () => { if (hoverTip == source) hoverTip = null; });   // (the shared orange '!')

    private static void Place(RectTransform r, float minX, float minY, float maxX, float maxY, Vector2 offsetMin, Vector2 offsetMax)
    {
        r.anchorMin = new Vector2(minX, minY);
        r.anchorMax = new Vector2(maxX, maxY);
        r.offsetMin = offsetMin;
        r.offsetMax = offsetMax;
    }

    private int lastCardClick = -1;
    private float lastCardClickTime;

    private Card BuildCard(int index)
    {
        Card c = new Card { pack = packs[index] };
        c.button = PixelUIKit.CreateButton(Font, listContent, "Card " + index, "", new Vector2(10f, 100f), ButtonRole.Neutral, 30f);
        c.background = c.button.GetComponent<Image>();
        RectTransform rt = c.button.GetComponent<RectTransform>();
        rt.anchorMin = new Vector2(0f, 1f);
        rt.anchorMax = new Vector2(1f, 1f);
        rt.pivot = new Vector2(0.5f, 1f);
        rt.sizeDelta = new Vector2(-14f, 100f);
        rt.anchoredPosition = new Vector2(0f, -index * 108f);

        TMP_Text built0 = c.button.GetComponentInChildren<TMP_Text>();
        if (built0 != null) built0.text = "";   // the card draws its own texts

        c.nameLabel = PixelUIKit.CreateText(Font, c.button.transform, "Name", "", 32f, TextAlignmentOptions.MidlineLeft, FontStyles.Bold, textColor);
        c.nameLabel.raycastTarget = false;
        PixelUIKit.Caps(c.nameLabel);
        c.nameLabel.enableAutoSizing = true;   // shrinks to fit (two lines at most) instead of breaking inside a word
        c.nameLabel.fontSizeMax = 30f;
        c.nameLabel.fontSizeMin = 12f;
        c.nameLabel.overflowMode = TextOverflowModes.Truncate;
        Place(c.nameLabel.rectTransform, 0f, 1f, 1f, 1f, new Vector2(56f, -52f), new Vector2(-84f, -6f));
        RectTransform infoBox = CreateInfoBox(c.button.transform, 34f, () => PackTip(c.pack));   // the description is a tooltip on this orange '!' box
        infoBox.anchorMin = infoBox.anchorMax = infoBox.pivot = new Vector2(0f, 1f);
        infoBox.anchoredPosition = new Vector2(10f, -8f);
        infoBox.sizeDelta = new Vector2(30f, 30f);

        // A green 'skill tree' square under the '!': selects the skill and opens its tree.
        GameObject treeSquare = PixelUIKit.CreateButton(Font, c.button.transform, "Tree Button", "", new Vector2(30f, 30f), new Color(0.2f, 0.62f, 0.3f, 1f), Color.white, 16f).gameObject;   // (role Custom: the tree icon's own green)
        RectTransform tsr = treeSquare.GetComponent<RectTransform>();
        tsr.anchorMin = tsr.anchorMax = tsr.pivot = new Vector2(0f, 1f);
        tsr.sizeDelta = new Vector2(30f, 30f);
        tsr.anchoredPosition = new Vector2(10f, -44f);
        // The glyph: a root node on top joined to two nodes below.
        void Dot(float x, float y, float w, float h)
        {
            GameObject d = new GameObject("Dot", typeof(RectTransform), typeof(Image));
            d.transform.SetParent(treeSquare.transform, false);
            d.GetComponent<Image>().color = Color.white;
            d.GetComponent<Image>().raycastTarget = false;
            RectTransform r = d.GetComponent<RectTransform>();
            r.anchorMin = r.anchorMax = r.pivot = new Vector2(0.5f, 0.5f);
            r.sizeDelta = new Vector2(w, h);
            r.anchoredPosition = new Vector2(x, y);
        }
        Dot(0f, 8f, 8f, 7f); Dot(0f, 2f, 2f, 5f); Dot(0f, -1f, 14f, 2f); Dot(-7f, -6f, 7f, 7f); Dot(7f, -6f, 7f, 7f);
        PixelHoverTip treeTip = treeSquare.AddComponent<PixelHoverTip>();
        System.Func<string> treeSource = () => "Open the skill tree";
        treeTip.onEnter = () => hoverTip = treeSource;
        treeTip.onExit = () => { if (hoverTip == treeSource) hoverTip = null; };
        c.treeButton = treeSquare.GetComponent<Button>();
        int treeIndex = index;
        c.treeButton.onClick.AddListener(() =>
        {
            selected = treeIndex;
            selectedNode = 0;
            RefreshWindow();
            SkillPack sp = packs[Mathf.Clamp(selected, 0, packs.Count - 1)];
            if (IsAvailable(sp) && sp.nodes != null && sp.nodes.Length > 0)
            {
                PixelPop.Show(treeWindow);
                RefreshWindow();
            }
        });
        c.levelLabel = PixelUIKit.CreateText(Font, c.button.transform, "Level", "", 26f, TextAlignmentOptions.MidlineRight, FontStyles.Bold, dimTextColor);
        c.levelLabel.raycastTarget = false;
        Place(c.levelLabel.rectTransform, 1f, 1f, 1f, 1f, new Vector2(-82f, -52f), new Vector2(-10f, -6f));
        c.levelLabel.enableAutoSizing = true;
        c.levelLabel.fontSizeMax = 24f;
        c.levelLabel.fontSizeMin = 12f;
        c.badge = PixelUIKit.CreateText(Font, c.button.transform, "Badge", activeBadgeText, 20f, TextAlignmentOptions.MidlineLeft, FontStyles.Bold, perkUnlockedColor);
        c.badge.raycastTarget = false;
        Place(c.badge.rectTransform, 0f, 0f, 0f, 0f, new Vector2(50f, 12f), new Vector2(130f, 40f));
        c.badge.enableAutoSizing = true;
        c.badge.fontSizeMax = 20f;
        c.badge.fontSizeMin = 10f;

        GameObject track = new GameObject("Bar", typeof(RectTransform), typeof(Image));
        track.transform.SetParent(c.button.transform, false);
        track.GetComponent<Image>().color = new Color(0.05f, 0.05f, 0.08f, 1f);
        SkillPack cardPack = packs[index];
        AddXpTip(track, () => cardPack);   // hover the card's XP bar: the XP box
        Place(track.GetComponent<RectTransform>(), 0f, 0f, 1f, 0f, new Vector2(136f, 18f), new Vector2(-16f, 32f));
        GameObject fill = new GameObject("Fill", typeof(RectTransform), typeof(Image));
        fill.transform.SetParent(track.transform, false);
        c.barFill = fill.GetComponent<Image>();
        c.barFill.raycastTarget = false;
        PixelUIKit.StyleProgress(track.GetComponent<Image>(), c.barFill);
        RectTransform fr = fill.GetComponent<RectTransform>();
        fr.anchorMin = Vector2.zero;
        fr.anchorMax = new Vector2(0f, 1f);
        fr.offsetMin = fr.offsetMax = Vector2.zero;
        fr.pivot = new Vector2(0f, 0.5f);

        int captured = index;
        c.button.onClick.AddListener(() =>
        {
            // A second click on the same card within a moment chooses that skill (same as the Train button).
            bool doubleClick = lastCardClick == captured && Time.unscaledTime - lastCardClickTime < 0.4f;
            lastCardClick = doubleClick ? -1 : captured;
            lastCardClickTime = Time.unscaledTime;
            selected = captured;
            selectedNode = 0;
            if (doubleClick && captured >= 0 && captured < packs.Count) SetActive(packs[captured].id);
            RefreshWindow();
            if (captured >= 0 && captured < packs.Count) MaybeAskGuide(packs[captured]);   // first time on Woodcutting: 'want a tutorial?' (PixelSkillsGuide)
        });
        return c;
    }

    private void Toggle()
    {
        if (PixelTutorialDim.Active) return;   // the Skills tab is locked until the tutorial is over
        if (WindowOpen) PixelPop.Hide(windowObject);
        else OpenWindow();
    }

    private void OpenWindow()
    {
        PixelUI.SetInventoryOpen(false);   // the Skills window replaces the Inventory, the Log and the Bank window (and they replace it)
        PixelLog.SetLogOpen(false);
        PixelBank.CloseWindowIfOpen();
        selected = Mathf.Max(0, packs.FindIndex(p => p.id == TrainingId));
        PixelPop.Show(windowObject);
        RefreshWindow();
    }

    /// <summary>
    /// The tree window sits right of the Skills window and stretches to the right screen edge. When the Skills window had to shrink to fit
    /// the screen (high UI scale), both share that scale: the tree window keeps the same design height and is made wider by 1 / scale to still reach the edge.
    /// </summary>
    private void UpdateTreeLayout()
    {
        if (treeExpanded && (treeWindow == null || !TreeOpen)) { treeExpanded = false; ApplyTreeExpandGlyph(); }
        if (treeRect == null || windowObject == null || treeWindow == null || !treeWindow.activeSelf) return;
        PixelPop pop = windowObject.GetComponent<PixelPop>();
        float s = pop != null ? Mathf.Max(0.3f, pop.Fit) : 1f;
        RectTransform parent = treeRect.parent as RectTransform;
        if (parent == null) return;
        PixelHud hud = PixelHud.Ensure(gameObject);
        float parentW = parent.rect.width;
        float leftVisual = treeExpanded ? windowRect.anchoredPosition.x : windowRect.anchoredPosition.x + windowSize.x * s + 14f;   // expanded: it covers the Skills window
        float rightVisual = gapToButton + hud.SideShownInset;
        float designW = Mathf.Max(300f, (parentW - leftVisual - rightVisual) / s);
        treeRect.offsetMin = new Vector2(leftVisual, -windowSize.y * 0.5f);
        treeRect.offsetMax = new Vector2(leftVisual + designW - parentW, windowSize.y * 0.5f);
        // The window changed width (expanded, collapsed, screen resized): lay the nodes out for the new width at once instead of at the next timed refresh.
        float viewW = nodeView != null ? nodeView.rect.width : 0f;
        if (Mathf.Abs(viewW - lastTreeViewW) > 1f)
        {
            lastTreeViewW = viewW;
            if (built && WindowOpen) RefreshWindow();
        }
    }

    private float lastTreeViewW = -1f;

    private void Update()
    {
        UpdateTracker();
        UpdateXpPopups();
        CheckFarmBundle();
        UpdatePerkNotices();
        UpdateTreeLayout();
        if (!built) return;

        bool available = SkillsTabUnlocked;
        if (tabObject.activeSelf != available) tabObject.SetActive(available);

        // The tab tucks away while the window is up and fades back in afterwards, like the Bank tabs.
        bool open = WindowOpen;
        // (The tab now stays where it is while the window is up, so it can be clicked again to close it.)
        if (tabDock != null) tabDock.ForceHidden = false;
        tabGroup.alpha = 1f;
        tabGroup.blocksRaycasts = true;

        // The first time a skill pack becomes available Cubie walks through the window (the screen dims and the game pauses meanwhile).
        UpdateTutorialStart(available, open);

        UpdateTip();
        if (!open && TreeOpen) PixelPop.Hide(treeWindow);   // the tree belongs to the Skills window
        if (!open) return;
        refreshTimer -= Time.unscaledDeltaTime;
        if (refreshTimer <= 0f) { refreshTimer = 0.4f; RefreshWindow(); }
    }

    private void RefreshWindow()
    {
        if (!built) return;
        refreshTimer = 0.4f;

        SkillPack active = Find(TrainingId);
        double into, need;
        int level = LevelOf(active, out into, out need);
        string trainingFormat = "Training: {0}   Lv {1}";
        string header = string.Format(trainingFormat, ShownName(active), level);
        if (active.id == OfflineId) header += "   (pixels: " + ShownName(Find(ActiveId)) + ")";
        PixelUIKit.SetText(headerLabel, header);
        int minigames = EnabledMinigames;
        float multiplier = MinigameXpMultiplier;
        PixelUIKit.SetText(minigameBonusLabel, multiplier > 1.0001f ? "Minigames: x" + multiplier.ToString("0.##") + " XP (" + minigames + " on)" : "");
        RefreshMastery();
        headerFill.anchorMax = new Vector2(Mathf.Clamp01((float)(into / need)), 1f);
        headerFill.offsetMax = new Vector2(-3f, -3f);

        RefreshCards();

        // Detail of the selected card.
        selected = Mathf.Clamp(selected, 0, packs.Count - 1);
        SkillPack p = packs[selected];
        bool available = IsAvailable(p);
        PixelUIKit.SetText(detailName, available ? ShownName(p) : lockedName);
        PixelUIKit.SetText(detailInfo, available && p.id == OfflineId ? "<b>While you're away, your character does:</b>" : "");

        // The skill tree has its own window; the button only shows for a skill that has one.
        bool hasNodes = available && p.nodes != null && p.nodes.Length > 0;
        treeToggle.gameObject.SetActive(hasNodes);
        RefreshGuideBook(p, available);   // (after the tree button, so the book sits left of it)
        PixelUIKit.SetText(treeToggleLabel, treeButtonText);
        if (!hasNodes && TreeOpen) PixelPop.Hide(treeWindow);
        if (hasNodes && TreeOpen) RefreshTree(p);
        bool showTree = false;

        RefreshOfflineTaskButtons(p, available, showTree);
        RefreshPerks(p, available, showTree);

        bool isActiveSel = p.id == TrainingId;
        bool passive = p.id == OfflineId;   // (trains only from offline progress)
        trainButton.interactable = available && !isActiveSel && !passive;
        PixelUIKit.SetText(trainLabel, passive ? passiveText : isActiveSel ? trainingText : (p.id == StandardId ? useStandardText : trainText));
        trainButton.gameObject.SetActive(available);
    }

    // RefreshWindow step: the skill cards in the list (name, level, bar, ACTIVE badge, tree button).
    private void RefreshCards()
    {
        for (int i = 0; i < cards.Count; i++)
        {
            Card c = cards[i];
            bool open = IsAvailable(c.pack);
            bool isActive = c.pack.id == TrainingId;
            PixelUIKit.SetText(c.badge, activeBadgeText);
            double ci, cn;
            int cl = LevelOf(c.pack, out ci, out cn);
            PixelUIKit.SetRole(c.background, i == selected ? ButtonRole.Selected : ButtonRole.Neutral);
            PixelUIKit.SetText(c.nameLabel, open ? ShownName(c.pack) : lockedName);
            PixelUIKit.SetText(c.levelLabel, open ? "Lv " + cl : "");
            c.badge.gameObject.SetActive(isActive);
            c.treeButton.gameObject.SetActive(open && c.pack.nodes != null && c.pack.nodes.Length > 0);
            c.barFill.color = open ? c.pack.accent : new Color(0.3f, 0.3f, 0.35f, 1f);
            RectTransform fr = c.barFill.rectTransform;
            fr.anchorMax = new Vector2(open ? Mathf.Clamp01((float)(ci / cn)) : 0f, 1f);
            fr.offsetMax = Vector2.zero;
        }
        PixelUIKit.UpdateScrollView(listScroll, listBar, cards.Count * 108f, listScroll.GetComponent<RectTransform>().rect.height);
    }

    // RefreshWindow step: on Offline Progression, one button per playable pack (what your character does while you are away).
    private void RefreshOfflineTaskButtons(SkillPack p, bool available, bool showTree)
    {
        // Offline Progression: one button per pack whose pixels you can play with (made as needed, so every pack gets one).
        if (available && p.id == OfflineId && !showTree)
        {
            int wanted = 0;
            foreach (SkillPack other in packs)
                if (other.id != OfflineId && IsAvailable(other)) wanted++;
            while (pixelPackButtons.Count < wanted) AddPixelPackButton();
            LayoutPixelPackButtons(wanted);
        }
        int slot = 0;
        foreach (SkillPack other in packs)
        {
            if (other.id == OfflineId || !IsAvailable(other)) continue;
            if (slot >= pixelPackButtons.Count) break;
            bool show = available && p.id == OfflineId && !showTree;   // Offline Progression: pick what your character does while you are away
            pixelPackButtons[slot].gameObject.SetActive(show);
            if (show)
            {
                bool current = other.id == OfflineTaskPack.id;
                PixelUIKit.SetText(pixelPackLabels[slot], ShownName(other) + (current ? "   (offline task)" : ""));
                PixelUIKit.SetRole(pixelPackButtons[slot], current ? ButtonRole.Selected : ButtonRole.Neutral);
            }
            slot++;
        }
        for (int i = slot; i < pixelPackButtons.Count; i++) pixelPackButtons[i].gameObject.SetActive(false);
    }

    // RefreshWindow step: the selected skill's perk list (each level's head, and its text while unfolded).
    private void RefreshPerks(SkillPack p, bool available, bool showTree)
    {
        int pl = LevelOf(p);
        bool showPerks = available && !showTree && p.id != OfflineId && p.perks != null;
        perkScroll.gameObject.SetActive(showPerks);
        float py = 0f;
        float bodyWidth = Mathf.Max(200f, perkContent.rect.width > 1f ? perkContent.rect.width - 40f : 360f);
        for (int i = 0; i < perkHeads.Count; i++)
        {
            bool used = showPerks && i < p.perks.Length;
            perkHeads[i].gameObject.SetActive(used);
            perkBodies[i].gameObject.SetActive(false);
            if (!used) continue;
            Perk perk = p.perks[i];
            bool got = pl >= perk.level && perk.implemented;
            bool open = perkOpen.Contains(p.id + ":" + perk.level);
            string status = got ? "unlocked" : (perk.implemented ? "locked" : "coming soon");
            string color = got ? "#8CFF99" : "#C8CCD8";
            PixelUIKit.SetText(perkHeadLabels[i], (open ? "-  " : "+  ") + "Level " + perk.level + "   <size=70%><color=" + color + ">" + status.ToUpperInvariant() + "</color></size>");
            RectTransform hr = perkHeads[i].GetComponent<RectTransform>();
            hr.anchorMin = new Vector2(0f, 1f);
            hr.anchorMax = new Vector2(1f, 1f);
            hr.pivot = new Vector2(0.5f, 1f);
            hr.sizeDelta = new Vector2(0f, 44f);
            hr.anchoredPosition = new Vector2(0f, -py);
            py += 48f;
            if (open)
            {
                TMP_Text body = perkBodies[i];
                body.gameObject.SetActive(true);
                PixelUIKit.SetText(body, perk.text);
                float h = body.GetPreferredValues(perk.text, bodyWidth, 0f).y + 14f;
                RectTransform br = body.rectTransform;
                br.anchorMin = new Vector2(0f, 1f);
                br.anchorMax = new Vector2(1f, 1f);
                br.pivot = new Vector2(0.5f, 1f);
                br.offsetMin = new Vector2(20f, 0f);
                br.offsetMax = new Vector2(-20f, 0f);
                br.sizeDelta = new Vector2(-40f, h);
                br.anchoredPosition = new Vector2(0f, -py - 4f);
                py += h + 10f;
            }
        }
        if (showPerks)
        {
            RectTransform sr = perkScroll.GetComponent<RectTransform>();
            PixelUIKit.UpdateScrollView(perkScroll, perkBar, py, sr.rect.height > 1f ? sr.rect.height : 260f);
        }
    }
}
