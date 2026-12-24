using System;
using System.IO;
using System.Reflection;
using BlackLab.Foundation;
using UnityEngine;
using UnityEngine.EventSystems;

/// <summary>Campaign-only refits from the ship name control.</summary>
public sealed class CustomCampaignRefit : MonoBehaviour, IPointerClickHandler
{
    private static readonly string OptionsPath = Path.Combine(Application.streamingAssetsPath, "deadlock-mechanics.txt");
    private static readonly bool RefitEnabled = ReadOption("campaign_refit on");
    private static readonly bool SelfTargetEnabled = !ReadOption("drone_self_targeting off");
    private static readonly bool MagazinePreviewEnabled = !ReadOption("magazine_loadout_display off");
    private static readonly int Downtime = ReadDowntime();
    // "FROM:TO,FROM:TO" ship type IDs, or "none"; without the line, the Mk II upgrades
    private static readonly string RefitPairs = ReadPairs();
    private const BindingFlags InstanceMembers = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
    private static readonly MethodInfo AllowEditing = typeof(ShipInfoWidget).GetMethod("get_AllowEditing", InstanceMembers);
    private static readonly MethodInfo GetFleet = typeof(ShipInfoWidget).GetMethod("get_Fleet", InstanceMembers);
    private static readonly MethodInfo GetShip = typeof(ShipInfoWidget).GetMethod("get_Ship", InstanceMembers);
    private static readonly MethodInfo SetShip = typeof(ShipInfoWidget).GetMethod("set_Ship", InstanceMembers);
    private static readonly MethodInfo GetCampaign = typeof(GameData).GetMethod("get_ActiveCampaign", InstanceMembers);
    private static readonly MethodInfo CopyShip = typeof(object).GetMethod("MemberwiseClone", InstanceMembers);
    private static readonly FieldInfo QueuedShip = typeof(BuildShipQueueItem).GetField("DeadlockRefitShip", InstanceMembers);
    private ShipInfoWidget widget;
    private FleetShip pendingShip;
    private CampaignState pendingCampaign;

    private static bool ReadOption(string line)
    {
        try { return File.Exists(OptionsPath) && Array.IndexOf(File.ReadAllLines(OptionsPath), line) >= 0; }
        catch (IOException) { return false; }
        catch (UnauthorizedAccessException) { return false; }
    }

    private static int ReadDowntime()
    {
        const string key = "campaign_refit_turns ";
        try
        {
            if (File.Exists(OptionsPath))
                foreach (string line in File.ReadAllLines(OptionsPath))
                {
                    string option = line.Trim();
                    int turns;
                    if (option.StartsWith(key, StringComparison.Ordinal) &&
                        int.TryParse(option.Substring(key.Length), out turns) && turns >= 0 && turns <= 99)
                        return turns;
                }
        }
        catch (IOException) {}
        catch (UnauthorizedAccessException) {}
        return 2;
    }

    private static string ReadPairs()
    {
        const string key = "campaign_refit_pairs ";
        try
        {
            if (File.Exists(OptionsPath))
                foreach (string line in File.ReadAllLines(OptionsPath))
                    if (line.StartsWith(key, StringComparison.Ordinal)) return line.Substring(key.Length).Trim();
        }
        catch (IOException) {}
        catch (UnauthorizedAccessException) {}
        return "0:24,29:206";
    }

    /// <summary>The ship type ID a ship type refits to, or -1 when it has no refit.</summary>
    public static int TargetType(int shipType)
    {
        foreach (string pair in RefitPairs.Split(','))
        {
            int colon = pair.IndexOf(':'), from, to;
            if (colon > 0 && int.TryParse(pair.Substring(0, colon), out from) && from == shipType &&
                int.TryParse(pair.Substring(colon + 1), out to) && to >= 0 && to != from) return to;
        }
        return -1;
    }

    private static CampaignState.CampaignFleetGroups ColonialGroups(CampaignState campaign)
    {
        if (campaign == null || campaign.FactionFleetGroups == null) return null;
        foreach (var groups in campaign.FactionFleetGroups)
            if (groups.Faction == HNJPANPFAEO.Colonial) return groups;
        return null;
    }

    public static bool IsQueuedRefit(int shipId)
    {
        if (shipId < 0) return false;
        var game = RefMan.GetBehaviour<GameData>(false, false, false);
        var groups = ColonialGroups(game == null ? null : (CampaignState)GetCampaign.Invoke(game, null));
        if (groups == null || groups.BuildShipQueue == null) return false;
        foreach (var entry in groups.BuildShipQueue)
            if (entry.ShipID == shipId && QueuedShip.GetValue(entry) != null) return true;
        return false;
    }

    public static bool CompleteQueuedRefit(BuildShipQueueItem entry, FleetGroup destination)
    {
        var ship = (FleetShip)QueuedShip.GetValue(entry);
        if (ship == null) return false;
        ship.Name = entry.Name;
        var ships = RefMan.GetBehaviour<ShipDataTable>(false, false, false);
        destination.AAAHADENEAN(ship, ships);
        return true;
    }

    private string BlockReason(FleetShip ship, ShipDataTableObject target, CampaignState campaign, ShipDataTable ships)
    {
        if (Downtime == 0)
        {
            // An in-place change between the support slot and the capital slots could overfill the fleet.
            bool support = ships.Find(ship.ShipType).SupportSlotPriority > 0;
            return support == target.SupportSlotPriority > 0 ? null :
                "Refits between a support ship and a combat ship need a refit downtime of at least 1 turn.";
        }
        var fleet = (FleetGroup)GetFleet.Invoke(widget, null);
        var groups = ColonialGroups(campaign);
        if (fleet.FleetShips.Count <= 1 || ship.PreventTransferring || ship.AlwaysFlagship)
            return "A timed refit needs a transferable ship and at least one other ship in the fleet.";
        if (groups == null || groups.BuildShipQueue == null || groups.BuildShipQueue.Count >= 3)
            return "All shipyard construction slots are occupied.";
        return null;
    }

    public static bool DroneSelfTargeting()
    {
        return SelfTargetEnabled;
    }

    public static bool MagazineLoadoutDisplay()
    {
        return MagazinePreviewEnabled;
    }

    public static void Attach(ShipInfoWidget owner, GameObject nameButton)
    {
        if (!RefitEnabled || nameButton == null) return;
        var control = nameButton.GetComponent<CustomCampaignRefit>();
        if (control == null) control = nameButton.AddComponent<CustomCampaignRefit>();
        control.widget = owner;
    }

    private ShipDataTableObject GetTarget(FleetShip ship, CampaignState campaign, ShipDataTable ships)
    {
        if (ship == null || campaign == null || ships == null || !(bool)AllowEditing.Invoke(widget, null))
            return null;
        var fleet = (FleetGroup)GetFleet.Invoke(widget, null);
        var fleets = campaign.FGKEIHENBAP(HNJPANPFAEO.Colonial);
        if (fleet == null || fleets == null || !fleets.Contains(fleet) ||
            fleet.FleetShips == null || !fleet.FleetShips.Contains(ship) || ships.Find(ship.ShipType) == null)
            return null;

        int targetType = TargetType((int)ship.ShipType);
        if (targetType < 0) return null;
        var target = (NDBFKAOICBG)targetType;
        if (!Enum.IsDefined(typeof(NDBFKAOICBG), target) || campaign.UnlockedShips == null ||
            Array.IndexOf(campaign.UnlockedShips, target) < 0) return null;
        var data = ships.Find(target);
        var drm = RefMan.GetBehaviour<DRMManager>(false, false, false);
        if (data == null || data.Faction != HNJPANPFAEO.Colonial || data.AlwaysFlagship ||
            data.ShipClass == PGHFLKNAJDF.Squadron || drm == null || !drm.IsDLCAuthorised(data.DLCRequired)) return null;
        return data;
    }

    public void OnPointerClick(PointerEventData eventData)
    {
        if (eventData.button != PointerEventData.InputButton.Right || widget == null) return;
        var game = RefMan.GetBehaviour<GameData>(false, false, false);
        var campaign = game == null ? null : (CampaignState)GetCampaign.Invoke(game, null);
        var ships = RefMan.GetBehaviour<ShipDataTable>(false, false, false);
        var ship = (FleetShip)GetShip.Invoke(widget, null);
        var target = GetTarget(ship, campaign, ships);
        if (target == null) return;

        var dialog = RefMan.GetBehaviour<DialogPanel>(false, false, false);
        if (dialog == null) return;
        int cost = Mathf.Max(0, target.BuildCost - ships.Find(ship.ShipType).BuildCost);
        string variant = target.Description;
        if (string.IsNullOrEmpty(variant)) variant = "a new hull";
        if (campaign.Tylium < cost)
        {
            dialog.ShowConfirmationDialog("Refit to " + variant, "Requires " + cost + " Tylium.");
            return;
        }
        if (!FitsFleet(ship, target, ships))
        {
            dialog.ShowConfirmationDialog("Refit to " + variant, "This upgrade would exceed the fleet's point limit.");
            return;
        }
        string blocked = BlockReason(ship, target, campaign, ships);
        if (blocked != null)
        {
            dialog.ShowConfirmationDialog("Refit to " + variant, blocked);
            return;
        }
        string schedule = Downtime == 0 ? " The upgrade is immediate." :
            " The ship will be unavailable for " + Downtime + " campaign turn(s) and return through the shipyard.";
        pendingShip = ship;
        pendingCampaign = campaign;
        dialog.ShowConfirmationDialog("Refit to " + variant,
            "Upgrade " + ship.Name + " for " + cost + " Tylium?" + schedule, ConfirmRefit, true, "Refit", "Cancel");
    }

    private bool FitsFleet(FleetShip ship, ShipDataTableObject target, ShipDataTable ships)
    {
        var fleet = (FleetGroup)GetFleet.Invoke(widget, null);
        var warRoom = RefMan.GetBehaviour<WarRoomDataTables>(false, false, false);
        var tables = RefMan.GetBehaviour<DataTables>(false, false, false);
        if (fleet == null || warRoom == null || tables == null) return false;
        int pointIncrease = target.FleetPointValue - ships.Find(ship.ShipType).FleetPointValue;
        return pointIncrease <= 0 || fleet.IKIMFLEMJBL(ships) + pointIncrease <= fleet.FFMAPOBJLPC(warRoom, tables);
    }

    /// <summary>Saved damage, reduced to the same share of a weaker target's points: the game subtracts it from the
    /// maximum, so the raw value could destroy the ship.</summary>
    public static float ScaleDamage(float damage, float oldMaximum, float newMaximum)
    {
        if (newMaximum >= oldMaximum) return damage;
        return newMaximum <= 0f ? 0f : damage * (newMaximum / oldMaximum);
    }

    private static void CarryDamage(FleetShip ship, FleetShip upgraded, ShipDataTableObject from, ShipDataTableObject to)
    {
        upgraded.HullDamage = ScaleDamage(ship.HullDamage, from.MaxHullPoints, to.MaxHullPoints);
        if (ship.ArmorDamageList != null)
        {
            upgraded.ArmorDamageList = (float[])ship.ArmorDamageList.Clone();
            for (int i = 0; i < upgraded.ArmorDamageList.Length && i < 6; i++)
                upgraded.ArmorDamageList[i] = ScaleDamage(ship.ArmorDamageList[i],
                    BDCIFOMGFOM.EGKCFCPHAFK(from, (PPMHACCLPHE)i), BDCIFOMGFOM.EGKCFCPHAFK(to, (PPMHACCLPHE)i));
        }
        // Damage marks are placed on the old hull's shape.
        upgraded.DamageDecalList = new System.Collections.Generic.List<FleetShipDamageDecal>();
    }

    private static float[] RefitSquadronHealth(FleetShip oldShip, FleetShip upgraded,
        ShipDataTable ships, SquadronDataTable squadrons)
    {
        var oldHealth = oldShip.SquadronHullHealths;
        var oldSlots = oldShip.ActiveSquadrons;
        var newSlots = upgraded.ActiveSquadrons;
        // The spawner appends one squadron proxy per configured carrier slot in slot order.
        if (oldHealth == null || oldSlots == null || oldHealth.Length != oldSlots.Length) return null;
        var health = new float[newSlots.Length];
        for (int i = 0; i < newSlots.Length; i++)
        {
            if (i < oldSlots.Length && oldSlots[i] == newSlots[i])
            {
                health[i] = oldHealth[i];
                continue;
            }
            if (newSlots[i] == MEAAHENKKPG.None) continue;
            var squadron = squadrons.Find(newSlots[i]);
            var data = squadron == null ? null : ships.Find(squadron.ShipType);
            if (data == null) return null;
            health[i] = data.MaxHullPoints;
        }
        return health;
    }

    private void ConfirmRefit(EKJNDOPKAPA result)
    {
        var ship = pendingShip;
        var campaign = pendingCampaign;
        pendingShip = null;
        pendingCampaign = null;
        if (result != EKJNDOPKAPA.Confirmed || widget == null || (FleetShip)GetShip.Invoke(widget, null) != ship) return;
        var game = RefMan.GetBehaviour<GameData>(false, false, false);
        if (game == null || (CampaignState)GetCampaign.Invoke(game, null) != campaign) return;
        var ships = RefMan.GetBehaviour<ShipDataTable>(false, false, false);
        var target = GetTarget(ship, campaign, ships);
        if (target == null) return;
        int cost = Mathf.Max(0, target.BuildCost - ships.Find(ship.ShipType).BuildCost);
        var events = RefMan.GetBehaviour<GameEvents>(false, false, false);
        var missiles = RefMan.GetBehaviour<MissileDataTable>(false, false, false);
        var squadrons = RefMan.GetBehaviour<SquadronDataTable>(false, false, false);
        var drm = RefMan.GetBehaviour<DRMManager>(false, false, false);
        if (campaign.Tylium < cost || events == null || missiles == null || squadrons == null ||
            drm == null || !FitsFleet(ship, target, ships) || BlockReason(ship, target, campaign, ships) != null) return;

        // Native validation can resize or rewrite assignments. Prepare them before committing to the live ship.
        var upgraded = (FleetShip)CopyShip.Invoke(ship, null);
        upgraded.ShipType = (NDBFKAOICBG)TargetType((int)ship.ShipType);
        CarryDamage(ship, upgraded, ships.Find(ship.ShipType), target);
        upgraded.ActiveMunitions = ship.ActiveMunitions == null ? null : (LJPOLGLDKBA[])ship.ActiveMunitions.Clone();
        upgraded.ActiveSquadrons = ship.ActiveSquadrons == null ? null : (MEAAHENKKPG[])ship.ActiveSquadrons.Clone();
        upgraded.SquadronGroupNumbers = ship.SquadronGroupNumbers == null ? null : (int[])ship.SquadronGroupNumbers.Clone();
        upgraded.StockData = null;
        upgraded.PEDBAHFNIAC(ships, missiles, squadrons, drm, false, false);

        var remaining = ship.MunitionStockCounts;
        if (remaining != null)
        {
            remaining = new int[upgraded.ActiveMunitions.Length];
            for (int i = 0; i < remaining.Length && ship.ActiveMunitions != null &&
                i < ship.ActiveMunitions.Length && i < ship.MunitionStockCounts.Length; i++)
            {
                if (ship.ActiveMunitions[i] == upgraded.ActiveMunitions[i])
                    remaining[i] = ship.MunitionStockCounts[i];
            }
        }

        var squadronHealth = RefitSquadronHealth(ship, upgraded, ships, squadrons);
        if (Downtime > 0)
        {
            upgraded.SquadronHullHealths = squadronHealth;
            upgraded.MunitionStockCounts = remaining;
            upgraded.StockData = ship.StockData ?? upgraded.StockData;
            upgraded.PlayerAssignedFlagship = false;
            var entry = new BuildShipQueueItem
            {
                ShipType = upgraded.ShipType,
                ShipID = upgraded.ShipId,
                Name = upgraded.Name,
                BeingBuilt = true,
                TurnsLeft = Downtime
            };
            QueuedShip.SetValue(entry, upgraded);
            var fleet = (FleetGroup)GetFleet.Invoke(widget, null);
            ColonialGroups(campaign).BuildShipQueue.Add(entry);
            fleet.FleetShips.Remove(ship);
            if (cost > 0) campaign.OANDBLPPDLB(-cost, events);
            events.Publish(HMFMLKKCBDN.ShipStartedBuilding, entry);
            fleet.LNHDMLKAJEL(ships);
            events.BBBPGNONBLC((HMFMLKKCBDN)0x94, new DPJEMMILFGO
            {
                FGEBNOMICKK = ship,
                MMPOLHOAFML = fleet
            });
            return;
        }

        ship.ShipType = upgraded.ShipType;
        ship.HullDamage = upgraded.HullDamage;
        ship.ArmorDamageList = upgraded.ArmorDamageList;
        ship.DamageDecalList = upgraded.DamageDecalList;
        ship.ActiveMunitions = upgraded.ActiveMunitions;
        ship.ActiveSquadrons = upgraded.ActiveSquadrons;
        ship.SquadronGroupNumbers = upgraded.SquadronGroupNumbers;
        ship.SquadronHullHealths = squadronHealth;
        ship.MunitionStockCounts = remaining;
        ship.StockData = ship.StockData ?? upgraded.StockData;
        if (cost > 0) campaign.OANDBLPPDLB(-cost, events);
        SetShip.Invoke(widget, new object[] { ship });
    }
}
