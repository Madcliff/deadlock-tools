using System.Reflection;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Events;
using BlackLab.Foundation;

/// <summary>Per-ability unlock-rank overrides for the commander specialisation tree.</summary>
public static class CustomCommanderAbilityLevels
{
    public const int ComponentBoostLevels = 30;

    /// <summary>Returns a configured 1-based commander rank, or zero when the game default should apply.</summary>
    public static int GetAssignedRank(int abilityId)
    {
        switch (abilityId)
        {
            // GENERATED_RANK_CASES
            default: return 0;
        }
    }

    /// <summary>
    /// The vanilla DLL stores only three rank gates and indexes them by the choice's position.
    /// Use a per-ability override when assigned; otherwise preserve those original gates and
    /// reuse the final vanilla gate for choices beyond the original three.
    /// </summary>
    public static int GetUnlockRank(int abilityId, int choiceIndex, int[] vanillaRanks)
    {
        int assigned = GetAssignedRank(abilityId);
        if (assigned > 0) return assigned + 1; // game compares CommanderData.Rank + 1
        if (vanillaRanks == null || vanillaRanks.Length == 0) return 1;
        if (choiceIndex < 0) choiceIndex = 0;
        if (choiceIndex >= vanillaRanks.Length) choiceIndex = vanillaRanks.Length - 1;
        return vanillaRanks[choiceIndex];
    }
    public static bool CicOffersCharismatic()
    {
        var tables = RefMan.GetBehaviour<DataTables>(false, false, false);
        if (tables == null) return false;
        var branch = tables.GetCommanderSpecialisationsBySubsystem((NCICOBNCMNO)0);
        return branch.Specialisations != null && System.Array.IndexOf(branch.Specialisations, (EAMANNMIMLO)0) >= 0;
    }

    public static int GetAssignedTreeRow(int abilityId)
    {
        switch (abilityId)
        {
            // GENERATED_TREE_ROW_CASES
            default: return 0;
        }
    }

    // ---- Skill-tree rules: prerequisites, exclusions, branch depth, free choice ----

    /// <summary>True when any Captain node may be bought once its rank and rules are met.
    /// The game's own promotion screen only offers the first unowned Captain node in list order.</summary>
    public static bool FreeCaptainChoice()
    {
        return false; // GENERATED_FREE_CHOICE
    }

    public static bool HasTreeRules()
    {
        return false; // GENERATED_HAS_RULES
    }

    static bool Owns(List<EAMANNMIMLO> owned, int abilityId)
    {
        for (int i = 0; i < owned.Count; i++)
            if ((int)owned[i] == abilityId) return true;
        return false;
    }

    /// <summary>Whether an officer who owns these Captain abilities may take this one.</summary>
    public static bool MeetsTreeRules(List<EAMANNMIMLO> owned, int abilityId)
    {
        if (owned == null) owned = new List<EAMANNMIMLO>();
        switch (abilityId)
        {
            // GENERATED_RULE_CASES
            default: return true;
        }
    }

    /// <summary>Removes Captain offers whose rules are not met (promotion AI and Academy respec).</summary>
    public static List<EAMANNMIMLO> FilterOffers(List<EAMANNMIMLO> offers, CommanderData commander)
    {
        if (offers == null || commander == null || !HasTreeRules()) return offers;
        for (int i = offers.Count - 1; i >= 0; i--)
            if (!MeetsTreeRules(commander.Specialisations, (int)offers[i])) offers.RemoveAt(i);
        return offers;
    }

    private static readonly MethodInfo SkillState = typeof(BJNEBLFPIBA).GetMethod("GEPGGBJHLFM");
    private static readonly MethodInfo SetSkillState = typeof(BJNEBLFPIBA).GetMethod("LEPLBAFABII");

    /// <summary>Recomputes the Captain column's Locked/Unlocked states of the promotion tree.</summary>
    public static List<BJNEBLFPIBA> ApplyTreeStates(List<BJNEBLFPIBA> nodes, CommanderData commander)
    {
        bool free = FreeCaptainChoice();
        if (nodes == null || commander == null || (!free && !HasTreeRules())) return nodes;
        var owned = commander.Specialisations ?? new List<EAMANNMIMLO>();
        int reach = commander.Rank + 1;
        bool offered = false;
        foreach (var node in nodes)
        {
            if ((int)(GODMLLCBJAN)SkillColumn.Invoke(node, null) != 2) continue;
            int state = System.Convert.ToInt32(SkillState.Invoke(node, null));
            int ability = (int)(EAMANNMIMLO)SkillAbility.Invoke(node, null);
            int next;
            // The game marks an owned node Locked when an earlier node is still open;
            // owned nodes are always shown as Purchased here.
            if (Owns(owned, ability)) next = 2;
            else
            {
                bool eligible = (int)SkillRank.Invoke(node, null) <= reach && MeetsTreeRules(owned, ability);
                next = eligible && (free || !offered) ? 1 : 0;
                if (eligible) offered = true;
            }
            if (next != state)
                SetSkillState.Invoke(node, new object[] { System.Enum.ToObject(SetSkillState.GetParameters()[0].ParameterType, next) });
        }
        return nodes;
    }

    private static readonly MethodInfo SkillAbility = typeof(BJNEBLFPIBA).GetMethod("BEMDNJAFEHN");
    private static readonly MethodInfo SkillRank = typeof(BJNEBLFPIBA).GetMethod("IOFKMKOBDJO");
    private static readonly MethodInfo SkillColumn = typeof(BJNEBLFPIBA).GetMethod("CIIPECNLJNN");

    public static int GetTreeRow(BJNEBLFPIBA skill)
    {
        int row = GetAssignedTreeRow((int)(EAMANNMIMLO)SkillAbility.Invoke(skill, null));
        return row > 0 ? row : (int)SkillRank.Invoke(skill, null);
    }

    public static List<BJNEBLFPIBA> OrderTreeRows(List<BJNEBLFPIBA> skills)
    {
        // Only the presentation list is reordered. Native offer priority stays intact.
        int first = skills.Count;
        bool hasOverrides = false;
        for (int i = 0; i < skills.Count; i++)
        {
            if ((int)(GODMLLCBJAN)SkillColumn.Invoke(skills[i], null) != 2) continue;
            if (first == skills.Count) first = i;
            if (GetAssignedTreeRow((int)(EAMANNMIMLO)SkillAbility.Invoke(skills[i], null)) > 0) hasOverrides = true;
        }
        if (!hasOverrides) return skills;

        for (int i = first + 1; i < skills.Count; i++)
        {
            var skill = skills[i];
            int row = GetTreeRow(skill);
            int j = i;
            while (j > first && GetTreeRow(skills[j - 1]) > row)
            {
                skills[j] = skills[j - 1];
                j--;
            }
            skills[j] = skill;
        }
        return skills;
    }

    /// <summary>Resolves the saved skill ID against the serialized skill records.</summary>
    public static CaptainSkill FindCaptainSkill(CaptainSkill[] skills, EAMANNMIMLO id)
    {
        if (skills != null)
        {
            int index = (int)id;
            if (index >= 0 && index < skills.Length && skills[index].Skill == id)
                return skills[index];
            foreach (var skill in skills)
                if (skill.Skill == id)
                    return skill;
        }
        return default(CaptainSkill);
    }

    public static CommandSkill GetCommandSkillDisplay(CommandSkill[] skills, int index)
    {
        if (skills == null || skills.Length == 0 || index < 0) return default(CommandSkill);
        return skills[Mathf.Min(index, skills.Length - 1)];
    }

    public static void SetDeploymentCommanderTitle(Text label, string description)
    {
        const string scrollName = "Deployment Commander Skills Scroll";
        const float viewportHeight = 80f;
        var content = label.rectTransform;
        var parent = content.parent as RectTransform;
        var frame = parent == null ? null : parent.parent as RectTransform;
        var scroll = frame != null && frame.name == scrollName ? frame.GetComponent<ScrollRect>() : null;
        if (scroll == null && parent != null)
        {
            // Keep the original horizontal bounds and top edge. The text can grow
            // inside the mask without increasing the card's footprint.
            var min = content.anchorMin;
            var max = content.anchorMax;
            var lower = content.offsetMin;
            var upper = content.offsetMax;
            float width = Mathf.Max(0f, content.rect.width);
            scroll = CreateSkillsScroll(content, parent, scrollName);
            frame = (RectTransform)scroll.transform;
            frame.anchorMin = new Vector2(min.x, max.y);
            frame.anchorMax = max;
            frame.offsetMin = new Vector2(lower.x, upper.y - viewportHeight);
            frame.offsetMax = upper;

            var layout = frame.GetComponent<LayoutElement>();
            layout.minHeight = layout.preferredHeight = viewportHeight;
            layout.preferredWidth = width;
            layout.flexibleHeight = 0f;
            var previousLayout = content.GetComponent<LayoutElement>();
            if (previousLayout != null)
            {
                layout.minWidth = previousLayout.minWidth;
                if (previousLayout.preferredWidth >= 0f) layout.preferredWidth = previousLayout.preferredWidth;
                layout.flexibleWidth = previousLayout.flexibleWidth;
                layout.ignoreLayout = previousLayout.ignoreLayout;
                previousLayout.enabled = false;
            }

            // The deployment panel sits on a 2D canvas. Rect clipping preserves
            // text rendering without adding a stencil layer to the existing UI.
            var viewport = scroll.viewport;
            viewport.GetComponent<Mask>().enabled = false;
            viewport.GetComponent<Image>().color = Color.clear;
            viewport.gameObject.AddComponent<RectMask2D>();

            var fitter = content.GetComponent<ContentSizeFitter>();
            fitter.horizontalFit = ContentSizeFitter.FitMode.Unconstrained;
            label.horizontalOverflow = HorizontalWrapMode.Wrap;
            label.verticalOverflow = VerticalWrapMode.Overflow;
            label.raycastTarget = false;
        }

        if (scroll != null && label.text != description)
        {
            scroll.StopMovement();
            content.anchoredPosition = Vector2.zero;
        }
        label.text = description;
    }

    public static void ConfigureSkillsScroll(Component list)
    {
        if (list == null) return;
        var content = list.transform as RectTransform;
        var parent = list.transform.parent as RectTransform;
        if (content == null || parent == null || parent.name != "Content") return;
        var scrollField = list.GetType().GetField("scrollRect",
            BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
        if (scrollField == null || scrollField.FieldType != typeof(ScrollRect)) return;

        var oldScroll = list.GetComponent<ScrollRect>();
        if (oldScroll != null)
        {
            oldScroll.enabled = false;
            oldScroll.verticalScrollbar = null;
            oldScroll.horizontalScrollbar = null;
        }

        scrollField.SetValue(list, CreateSkillsScroll(content, parent, "Commander Skills Scroll"));
    }

    public static void ConfigureRosterScroll(FleetGroupAcademyPanel academy)
    {
        if (academy == null) return;
        var roster = academy.transform.Find("root/ActiveComanders/Content/Panels");
        if (roster == null) return;

        foreach (Transform tab in roster)
        {
            var view = tab.Find("Scroll View");
            var scroll = view == null ? null : view.GetComponent<ScrollRect>();
            if (scroll == null || scroll.content == null || scroll.viewport == null) continue;
            scroll.horizontal = false;
            scroll.vertical = true;
            scroll.movementType = ScrollRect.MovementType.Clamped;
            var bar = scroll.verticalScrollbar;
            if (bar == null || !bar.transform.IsChildOf(view)) continue;
            var rect = (RectTransform)bar.transform;
            rect.SetSizeWithCurrentAnchors(RectTransform.Axis.Horizontal, 10f);
        }
    }

    public static void ConfigurePromotionScroll(PromotionSelectWidget tree)
    {
        if (tree == null) return;
        var parent = tree.transform.Find("Content") as RectTransform;
        var columns = parent == null ? null : parent.Find("Columns") as RectTransform;
        if (columns == null || parent.GetComponent<VerticalLayoutGroup>() == null) return;

        AddRespecControls(tree, parent, columns);
        ExtendRankRuler(columns);
        // Keep the headings fixed and move the rank ruler and skill columns together.
        CreateSkillsScroll(columns, parent, "Commander Tree Scroll");
        PlaceRespecButton(tree, (CommanderSelectWidget)TreeOfficer.GetValue(tree),
            (bool)IsPromoting.Invoke(tree, null));
    }

    private static PromotionSelectWidget respecTree;
    private static CommanderData originalCommander;
    private static CommanderData draftCommander;
    private static List<BJNEBLFPIBA> respecOffers;
    private static int selectedOffer;
    private static Text respecStatus;
    private static Button nextRespecChoice;
    private static Button acceptRespecChoice;
    private static Button cancelRespec;
    private static readonly MethodInfo SkillOffers = typeof(OPHEFGLELFC).GetMethod("NJDJOFENMNG");
    private static readonly FieldInfo TreeCommander = typeof(PromotionSelectWidget).GetField("ILENBJCNALF",
        BindingFlags.Instance | BindingFlags.NonPublic);
    private static readonly FieldInfo TreeOfficer = typeof(PromotionSelectWidget).GetField("PNBAILCMFDI",
        BindingFlags.Instance | BindingFlags.NonPublic);
    private static readonly MethodInfo GetOfficer = typeof(CommanderSelectWidget).GetMethod("get_Commander");
    private static readonly MethodInfo GetOfficerFleet = typeof(CommanderSelectWidget).GetMethod("get_Fleet");
    private static readonly MethodInfo IsPromoting = typeof(PromotionSelectWidget).GetMethod("get_PromoteMode");

    private static Button officerRespecButton;
    private const BindingFlags OfficerFields = BindingFlags.Instance | BindingFlags.NonPublic;
    private static readonly FieldInfo AssignButton = typeof(CommanderSelectWidget).GetField("assignButton", OfficerFields);
    private static readonly FieldInfo UnassignButton = typeof(CommanderSelectWidget).GetField("unassignButton", OfficerFields);
    private static readonly FieldInfo PromoteButton = typeof(CommanderSelectWidget).GetField("promoteButton", OfficerFields);

    public static void PlaceRespecButton(PromotionSelectWidget tree, CommanderSelectWidget widget, bool promote)
    {
        if (officerRespecButton != null)
        {
            officerRespecButton.gameObject.SetActive(false);
            Object.Destroy(officerRespecButton.gameObject);
            officerRespecButton = null;
        }
        if (tree != respecTree || widget == null || promote) return;
        var officer = (CommanderData)GetOfficer.Invoke(widget, null);
        if (officer == null || officer.Rank < 2) return;
        var assign = AssignButton.GetValue(widget) as GameObject;
        var unassign = UnassignButton.GetValue(widget) as GameObject;
        var promoteButton = PromoteButton.GetValue(widget) as GameObject;
        GameObject template = assign != null && assign.activeSelf ? assign : unassign;
        if (template == null || !template.activeSelf) template = promoteButton;
        if (template == null) return;
        var templateRect = template.transform as RectTransform;
        var sourceButton = template.GetComponentInChildren<Button>(true);
        if (templateRect == null || sourceButton == null) return;

        var parent = templateRect.parent;
        officerRespecButton = RespecButton(parent, "Respec", BeginRespec);
        var rect = (RectTransform)officerRespecButton.transform;
        var text = officerRespecButton.GetComponentInChildren<Text>();
        var originalText = template.GetComponentInChildren<Text>(true);
        if (originalText != null)
        {
            text.font = originalText.font;
            text.fontSize = originalText.fontSize;
            text.fontStyle = originalText.fontStyle;
            text.color = originalText.color;
        }
        var style = sourceButton.targetGraphic as Image;
        var image = (Image)officerRespecButton.targetGraphic;
        if (style != null)
        {
            image.sprite = style.sprite;
            image.type = style.type;
            image.color = style.color;
        }
        officerRespecButton.transition = sourceButton.transition;
        officerRespecButton.colors = sourceButton.colors;
        officerRespecButton.spriteState = sourceButton.spriteState;

        float width = templateRect.rect.width > 0f ? Mathf.Min(84f, templateRect.rect.width) : 72f;
        float height = templateRect.rect.height > 0f ? Mathf.Min(26f, templateRect.rect.height) : 22f;
        if (parent.GetComponent<HorizontalLayoutGroup>() != null)
        {
            var size = rect.gameObject.AddComponent<LayoutElement>();
            size.minWidth = size.preferredWidth = width;
            size.minHeight = size.preferredHeight = height;
            size.flexibleWidth = size.flexibleHeight = 0f;
            return;
        }
        // The fixed GOG officer card uses positioned actions. Use the outer edge of
        // the visible button cluster so the new control does not cover an existing action.
        rect.anchorMin = rect.anchorMax = templateRect.anchorMax;
        rect.pivot = new Vector2(0.5f, 0.5f);
        rect.sizeDelta = new Vector2(width, height);
        var corners = new Vector3[4];
        templateRect.GetWorldCorners(corners);
        var middle = parent.InverseTransformPoint((corners[0] + corners[2]) * 0.5f);
        bool placeLeft = templateRect.anchorMax.x > 0.5f;
        float edge = parent.InverseTransformPoint(corners[placeLeft ? 0 : 2]).x;
        foreach (var action in new[] { assign, unassign, promoteButton })
        {
            if (action == null || !action.activeSelf || action.transform.parent != parent) continue;
            var actionRect = action.transform as RectTransform;
            if (actionRect == null) continue;
            actionRect.GetWorldCorners(corners);
            float actionEdge = parent.InverseTransformPoint(corners[placeLeft ? 0 : 2]).x;
            edge = placeLeft ? Mathf.Min(edge, actionEdge) : Mathf.Max(edge, actionEdge);
        }
        rect.localPosition = new Vector3(edge + (placeLeft ? -1f : 1f) * (width * 0.5f + 4f), middle.y, middle.z);
    }

    private static Button RespecButton(Transform row, string title, UnityAction action)
    {
        var rect = CreateRect(title, row);
        var image = rect.gameObject.AddComponent<Image>();
        image.color = new Color(0.16f, 0.23f, 0.33f, 1f);
        var button = rect.gameObject.AddComponent<Button>();
        button.targetGraphic = image;
        button.onClick.AddListener(action);
        var label = CreateRect("Label", rect);
        label.anchorMax = Vector2.one;
        var text = label.gameObject.AddComponent<Text>();
        text.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
        text.fontSize = 14;
        text.alignment = TextAnchor.MiddleCenter;
        text.raycastTarget = false;
        text.text = title;
        return button;
    }

    private static void AddRespecControls(PromotionSelectWidget tree, RectTransform parent, RectTransform columns)
    {
        if (respecTree == tree && respecStatus != null) return;
        respecTree = tree;
        var row = CreateRect("Respec controls", parent);
        row.SetSiblingIndex(columns.GetSiblingIndex());
        row.gameObject.AddComponent<LayoutElement>().preferredHeight = 28f;
        var layout = row.gameObject.AddComponent<HorizontalLayoutGroup>();
        layout.spacing = 4f;
        layout.childForceExpandWidth = false;
        layout.childControlWidth = true;
        layout.childControlHeight = false;
        layout.childForceExpandHeight = false;
        nextRespecChoice = RespecButton(row, "Next choice", CycleRespecChoice);
        ((RectTransform)nextRespecChoice.transform).SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical, 24f);
        nextRespecChoice.gameObject.AddComponent<LayoutElement>().preferredWidth = 82f;
        acceptRespecChoice = RespecButton(row, "Choose", AcceptRespecChoice);
        ((RectTransform)acceptRespecChoice.transform).SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical, 24f);
        acceptRespecChoice.gameObject.AddComponent<LayoutElement>().preferredWidth = 70f;
        cancelRespec = RespecButton(row, "Cancel", ClearRespec);
        ((RectTransform)cancelRespec.transform).SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical, 24f);
        cancelRespec.gameObject.AddComponent<LayoutElement>().preferredWidth = 62f;
        var status = CreateRect("Respec status", parent);
        status.SetSiblingIndex(row.GetSiblingIndex() + 1);
        status.gameObject.AddComponent<LayoutElement>().preferredHeight = 40f;
        respecStatus = status.gameObject.AddComponent<Text>();
        respecStatus.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
        respecStatus.fontSize = 14;
        respecStatus.raycastTarget = false;
        ClearRespec();
    }

    private static void ClearRespec()
    {
        originalCommander = null;
        draftCommander = null;
        respecOffers = null;
        if (officerRespecButton != null) officerRespecButton.interactable = true;
        respecStatus.gameObject.SetActive(false);
        nextRespecChoice.gameObject.SetActive(false);
        acceptRespecChoice.gameObject.SetActive(false);
        cancelRespec.transform.parent.gameObject.SetActive(false);
    }

    public static void ClearRespecForTree(PromotionSelectWidget tree)
    {
        if (respecTree == tree && respecStatus != null) ClearRespec();
    }

    private static bool SameOfficer()
    {
        return respecTree != null && respecTree.isActiveAndEnabled &&
            !(bool)IsPromoting.Invoke(respecTree, null) &&
            ReferenceEquals(TreeCommander.GetValue(respecTree), originalCommander);
    }

    private static void BeginRespec()
    {
        var officer = (CommanderData)TreeCommander.GetValue(respecTree);
        if (officer == null || officer.Rank < 2 || (bool)IsPromoting.Invoke(respecTree, null)) return;
        if (respecStatus == null || !respecTree.isActiveAndEnabled) return;
        officerRespecButton.interactable = false;
        originalCommander = officer;
        draftCommander = new CommanderData(officer);
        draftCommander.Rank = 1;
        draftCommander.FleetSpecialisationRank = 1;
        draftCommander.CommandPointSpecialisationRank = 0;
        draftCommander.Specialisations.Clear();
        respecStatus.gameObject.SetActive(true);
        acceptRespecChoice.gameObject.SetActive(true);
        cancelRespec.transform.parent.gameObject.SetActive(true);
        UpdateRespecOffers();
    }

    private static void UpdateRespecOffers()
    {
        var tables = RefMan.GetBehaviour<DataTables>(false, false, false);
        if (tables == null) { ClearRespec(); return; }
        selectedOffer = 0;
        respecOffers = null;
        // Some configurations have no legal choice at a given promotion.
        while (draftCommander.Rank < originalCommander.Rank)
        {
            respecOffers = (List<BJNEBLFPIBA>)SkillOffers.Invoke(null, new object[] { draftCommander, tables });
            if (respecOffers.Count > 0) break;
            draftCommander.Rank++;
        }
        ShowRespecChoice();
    }

    private static void CycleRespecChoice()
    {
        if (!SameOfficer()) { ClearRespec(); return; }
        selectedOffer = (selectedOffer + 1) % respecOffers.Count;
        ShowRespecChoice();
    }

    private static void ShowRespecChoice()
    {
        bool complete = draftCommander.Rank >= originalCommander.Rank;
        nextRespecChoice.gameObject.SetActive(!complete && respecOffers.Count > 1);
        acceptRespecChoice.GetComponentInChildren<Text>().text = complete ? "Apply" : "Choose";
        string summary = "Command " + draftCommander.CommandPointSpecialisationRank +
            "   Fleet Strength " + draftCommander.FleetSpecialisationRank +
            "   Captain abilities " + draftCommander.Specialisations.Count;
        if (complete) { respecStatus.text = summary; return; }
        var option = respecOffers[selectedOffer];
        int column = (int)(GODMLLCBJAN)SkillColumn.Invoke(option, null);
        string title = column == 0 ? "Command" : "Fleet Strength";
        if (column == 2)
        {
            var id = (EAMANNMIMLO)SkillAbility.Invoke(option, null);
            var tables = RefMan.GetBehaviour<DataTables>(false, false, false);
            var skill = FindCaptainSkill(tables.OfficerSkills.CaptainSkills, id);
            var texts = TextRepositoryManager.Instance.DefaultRepository;
            title = texts == null || skill.TitleID <= 0 ? id.ToString() : texts.GetItem(skill.TitleID);
        }
        respecStatus.text = "Promotion to rank " + (draftCommander.Rank + 1) + ": " + title +
            " (" + (selectedOffer + 1) + "/" + respecOffers.Count + ")\n" + summary;
    }

    private static void AcceptRespecChoice()
    {
        if (!SameOfficer()) { ClearRespec(); return; }
        if (draftCommander.Rank >= originalCommander.Rank)
        {
            var dialog = RefMan.GetBehaviour<DialogPanel>(false, false, false);
            if (dialog != null)
                dialog.ShowConfirmationDialog("Respec Commander", "Apply these skills to " + originalCommander.Name +
                    "? Their rank and experience are kept.", ApplyRespec, true, "Apply", "Cancel");
            return;
        }
        var option = respecOffers[selectedOffer];
        int column = (int)(GODMLLCBJAN)SkillColumn.Invoke(option, null);
        if (column == 0) draftCommander.CommandPointSpecialisationRank++;
        else if (column == 1) draftCommander.FleetSpecialisationRank++;
        else draftCommander.Specialisations.Add((EAMANNMIMLO)SkillAbility.Invoke(option, null));
        draftCommander.Rank++;
        UpdateRespecOffers();
    }

    private static void ApplyRespec(EKJNDOPKAPA result)
    {
        if (result != EKJNDOPKAPA.Confirmed || !SameOfficer() || draftCommander == null ||
            draftCommander.Rank != originalCommander.Rank) return;
        var widget = (CommanderSelectWidget)TreeOfficer.GetValue(respecTree);
        if (widget == null || !ReferenceEquals(GetOfficer.Invoke(widget, null), originalCommander)) return;
        var fleet = (FleetGroup)GetOfficerFleet.Invoke(widget, null);
        if (fleet != null && draftCommander.CommandPointSpecialisationRank < originalCommander.CommandPointSpecialisationRank)
        {
            var ships = RefMan.GetBehaviour<ShipDataTable>(false, false, false);
            var warRoom = RefMan.GetBehaviour<WarRoomDataTables>(false, false, false);
            var tables = RefMan.GetBehaviour<DataTables>(false, false, false);
            if (ships == null || warRoom == null || tables == null) return;
            int oldRank = originalCommander.CommandPointSpecialisationRank;
            int newLimit;
            try
            {
                originalCommander.CommandPointSpecialisationRank = draftCommander.CommandPointSpecialisationRank;
                newLimit = fleet.FFMAPOBJLPC(warRoom, tables);
            }
            finally { originalCommander.CommandPointSpecialisationRank = oldRank; }
            if (fleet.IKIMFLEMJBL(ships) > newLimit)
            {
                respecStatus.text = "The new Command rank would put this fleet over its point limit. Restart the respec or reduce fleet size.";
                return;
            }
        }
        originalCommander.CommandPointSpecialisationRank = draftCommander.CommandPointSpecialisationRank;
        originalCommander.FleetSpecialisationRank = draftCommander.FleetSpecialisationRank;
        originalCommander.Specialisations = draftCommander.Specialisations;
        ClearRespec();
        var academy = respecTree.GetComponentInParent<FleetGroupAcademyPanel>();
        if (academy != null) academy.RefreshSelectedCommander();
        else respecTree.Configure(widget, false);
    }

    private static void ExtendRankRuler(RectTransform columns)
    {
        var ruler = columns.GetComponentInChildren<RankLineWidget>(true);
        if (ruler == null) return;
        var field = typeof(RankLineWidget).GetField("rankImages",
            BindingFlags.Instance | BindingFlags.NonPublic);
        var originals = field == null ? null : field.GetValue(ruler) as Image[];
        if (originals == null || originals.Length == 0 || originals.Length >= ComponentBoostLevels) return;

        var marker = originals[originals.Length - 1];
        if (marker == null || marker.transform.parent.parent != ruler.transform) return;
        var template = marker.transform.parent.gameObject;
        var markers = new Image[ComponentBoostLevels];
        System.Array.Copy(originals, markers, originals.Length);
        for (int i = originals.Length; i < markers.Length; i++)
        {
            var row = Object.Instantiate(template, ruler.transform, false);
            row.name = "Rank" + (i + 1);
            markers[i] = row.transform.Find(marker.name).GetComponent<Image>();
            markers[i].name = row.name + "Image";
            markers[i].enabled = false;
        }
        field.SetValue(ruler, markers);
    }

    private static ScrollRect CreateSkillsScroll(RectTransform content, RectTransform parent, string name)
    {
        var frame = CreateRect(name, parent);
        frame.SetSiblingIndex(content.GetSiblingIndex());
        var layout = frame.gameObject.AddComponent<LayoutElement>();
        layout.flexibleHeight = 1f;

        var viewport = CreateRect("Viewport", frame);
        viewport.anchorMax = Vector2.one;
        viewport.offsetMin = Vector2.zero;
        viewport.offsetMax = new Vector2(-15f, 0f);
        // The Academy sits on a world-space canvas. Match the native roster's stencil mask.
        viewport.gameObject.AddComponent<Image>();
        viewport.gameObject.AddComponent<Mask>().showMaskGraphic = false;

        content.SetParent(viewport, false);
        content.anchorMin = new Vector2(0f, 1f);
        content.anchorMax = Vector2.one;
        content.pivot = new Vector2(0.5f, 1f);
        content.anchoredPosition = Vector2.zero;
        content.sizeDelta = Vector2.zero;
        var fitter = content.GetComponent<ContentSizeFitter>();
        if (fitter == null) fitter = content.gameObject.AddComponent<ContentSizeFitter>();
        fitter.verticalFit = ContentSizeFitter.FitMode.PreferredSize;

        var track = CreateRect("Scrollbar", frame);
        track.anchorMin = new Vector2(1f, 0f);
        track.anchorMax = Vector2.one;
        track.pivot = new Vector2(1f, 0.5f);
        track.sizeDelta = new Vector2(10f, 0f);
        track.gameObject.AddComponent<Image>().color = new Color(0.34f, 0.16f, 0.11f, 0.8f);
        var sliding = CreateRect("Sliding Area", track);
        sliding.anchorMax = Vector2.one;
        sliding.offsetMin = Vector2.zero;
        sliding.offsetMax = Vector2.zero;
        var handle = CreateRect("Handle", sliding);
        handle.anchorMax = Vector2.one;
        handle.offsetMin = Vector2.zero;
        handle.offsetMax = Vector2.zero;
        var thumb = handle.gameObject.AddComponent<Image>();
        thumb.color = new Color(0.9f, 0.43f, 0.28f, 1f);
        var scrollbar = track.gameObject.AddComponent<Scrollbar>();
        scrollbar.direction = Scrollbar.Direction.BottomToTop;
        scrollbar.handleRect = handle;
        scrollbar.targetGraphic = thumb;

        var scroll = frame.gameObject.AddComponent<ScrollRect>();
        scroll.viewport = viewport;
        scroll.content = content;
        scroll.horizontal = false;
        scroll.vertical = true;
        scroll.movementType = ScrollRect.MovementType.Clamped;
        scroll.scrollSensitivity = 40f;
        scroll.verticalScrollbar = scrollbar;
        scroll.verticalScrollbarVisibility = ScrollRect.ScrollbarVisibility.AutoHide;
        scroll.verticalNormalizedPosition = 1f;
        return scroll;
    }

    private static RectTransform CreateRect(string name, Transform parent)
    {
        var rect = (RectTransform)new GameObject(name, typeof(RectTransform)).transform;
        rect.gameObject.layer = parent.gameObject.layer;
        rect.SetParent(parent, false);
        rect.anchorMin = Vector2.zero;
        rect.anchorMax = Vector2.zero;
        rect.anchoredPosition = Vector2.zero;
        rect.sizeDelta = Vector2.zero;
        return rect;
    }
}
