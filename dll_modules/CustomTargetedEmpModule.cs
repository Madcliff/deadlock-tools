using System.Collections.Generic;
using BlackLab.Foundation;
using FullSerializer;
using UnityEngine;

/// <summary>Configurable EMP with one independently targeted charge per use.</summary>
[fsObject(MemberSerialization = fsMemberSerialization.OptIn)]
public sealed class CustomTargetedEmpModule : CustomEmpPulseModule, ADEMJMJBKOI
{
    [SerializeField, fsIgnore] public int chargesPerCooldown = 4;
    [SerializeField, fsIgnore] public float targetRange = 4000f;
    [SerializeField, fsIgnore] public int burstIntervalTicks = 10;

    [fsProperty] private List<Vector3> queuedLocations = new List<Vector3>();
    private readonly HashSet<int> processedSalvoMissiles = new HashSet<int>();
    private ShipInfo targetedSource;
    private BattleManager targetedBattle;
    [fsProperty] private int targetedDelayTicksLeft;
    [fsProperty] private int burstIntervalTicksLeft;
    [fsProperty] private int salvoBurstIndex;
    [fsProperty] private int salvoAffected;
    [fsProperty] private int salvoMissilesDestroyed;
    [fsProperty] private int salvoFightersStunned;
    [fsProperty] private int salvoFightersJammed;
    [fsProperty] private int chargesUsedThisTurn;
    private ShipInfo selectingSource;
    private BattleManager selectingBattle;
    private bool selectingPoint;
    [fsProperty] private bool awaitingTurnStart;
    [fsProperty] private bool salvoStarted;

    protected override string AbilityLabel => "Targeted EMP";
    protected override bool HasAdditionalPendingTicks => targetedDelayTicksLeft > 0 ||
        burstIntervalTicksLeft > 0 || salvoStarted;

    public bool SalvoPending => queuedLocations.Count > 0 || awaitingTurnStart ||
        targetedDelayTicksLeft > 0 || salvoStarted;
    public bool CanCancelSalvo => awaitingTurnStart;
    public bool SelectionPending => selectingPoint;
    public bool DetonationInProgress => targetedDelayTicksLeft > 0 || salvoStarted;
    public int QueuedPointCount => queuedLocations.Count;
    public int ChargesRemaining => Mathf.Max(0, Mathf.Clamp(chargesPerCooldown, 1, 16) - chargesUsedThisTurn);

    protected override int RadiusStat => CustomModuleSubsystems.TargetedEmpRadius;
    protected override int DamageStat => CustomModuleSubsystems.TargetedEmpDamage;

    private float EffectiveTargetRange => CustomModuleSubsystems.Scale(targetRange, this, CustomModuleSubsystems.TargetedEmpRange);

    /// <summary>A battle loaded from a save keeps the queued points and an unfinished salvo.</summary>
    public override void OnResumeMission()
    {
        base.OnResumeMission();
        if (queuedLocations == null) queuedLocations = new List<Vector3>();
        if (queuedLocations.Count == 0)
        {
            ClearSalvo();
            return;
        }
        targetedSource = GetComponent<ShipInfo>();
        targetedBattle = RefMan.GetBehaviour<BattleManager>(false, false, false);
        if ((targetedDelayTicksLeft > 0 || burstIntervalTicksLeft > 0) && !EnsureTickSubscription()) ClearSalvo();
    }

    public bool BeginPointSelection(ShipInfo source, BattleManager battle)
    {
        if (source == null || battle == null || selectingPoint || ChargesRemaining <= 0 || salvoStarted)
            return false;
        selectingSource = source;
        selectingBattle = battle;
        selectingPoint = true;
        source.ShowPCMVisualisers(true);
        float targetRange = Mathf.Max(0f, EffectiveTargetRange);
        if (!battle.StartSelectPCMLocation(source.transform, this, targetRange,
            targetRange, LJPOLGLDKBA.ColonialPCM))
        {
            source.ShowPCMVisualisers(false);
            ClearPointSelection();
            return false;
        }
        Notify("Targeted EMP: choose one 3D point. " + Mathf.Max(0, ChargesRemaining - 1) +
            " charge(s) will remain after this selection.");
        return true;
    }

    public void LocationSelected(Vector3 location)
    {
        ShipInfo source = selectingSource;
        BattleManager battle = selectingBattle;
        if (source != null) source.ShowPCMVisualisers(false);
        if (!selectingPoint) return;
        if (!ResetTargetingContext())
        {
            ClearPointSelection();
            Notify("Targeted EMP could not close the point selector; no charge was used.");
            return;
        }
        ClearPointSelection();
        if (source == null || battle == null || !source.LGGHLAEAKEP || ChargesRemaining <= 0)
        {
            Notify("Targeted EMP could not queue that point; no charge was used.");
            return;
        }
        queuedLocations.Add(location);
        targetedSource = source;
        targetedBattle = battle;
        chargesUsedThisTurn++;
        awaitingTurnStart = true;
        Notify("Targeted EMP point queued (" + queuedLocations.Count + "). " + ChargesRemaining +
            " charge(s) remain this turn; queued points fire when the turn starts.");
    }

    public void LocationCancelled()
    {
        if (selectingSource != null) selectingSource.ShowPCMVisualisers(false);
        ResetTargetingContext();
        ClearPointSelection();
        Notify("Targeted EMP point selection cancelled; no charge was used.");
    }

    public bool LocationChanged(Vector3 location) => true;

    private void ClearPointSelection()
    {
        selectingPoint = false;
        selectingSource = null;
        selectingBattle = null;
    }

    private static bool ResetTargetingContext()
    {
        var input = RefMan.GetBehaviour<InputManagerBattle>(false, false, false);
        if (input == null) return false;
        input.SetInputContext((FEHMNJFCLOI)0);
        return true;
    }

    private static void Notify(string message)
    {
        var panel = RefMan.GetBehaviour<ShipInfoPanel>(false, false, false);
        if (panel != null) panel.DisplayNotification(message);
    }

    public bool CancelQueuedSalvo()
    {
        if (!CanCancelSalvo) return false;
        ClearSalvo();
        chargesUsedThisTurn = 0;
        FinishTickSubscriptionIfIdle();
        return true;
    }

    public override void OnGameEvent(HMFMLKKCBDN gameEvent, object payload)
    {
        base.OnGameEvent(gameEvent, payload);
        if (gameEvent == HMFMLKKCBDN.StartSimulation) BeginQueuedSalvo();
    }

    public override void OnStartSimulation()
    {
        base.OnStartSimulation();
        BeginQueuedSalvo();
    }

    public override void OnEndSimulation()
    {
        base.OnEndSimulation();
        chargesUsedThisTurn = 0;
    }

    private void BeginQueuedSalvo()
    {
        if (!awaitingTurnStart || queuedLocations.Count == 0) return;

        awaitingTurnStart = false;
        targetedDelayTicksLeft = Mathf.Clamp(detonationDelayTicks, 0, 99999);
        if (targetedDelayTicksLeft == 0)
        {
            StartSalvo();
            return;
        }
        if (!EnsureTickSubscription()) ClearSalvo();
    }

    public override void OnTick()
    {
        base.OnTick();
        if (targetedDelayTicksLeft > 0)
        {
            targetedDelayTicksLeft--;
            if (targetedDelayTicksLeft == 0) StartSalvo();
        }
        else if (burstIntervalTicksLeft > 0)
        {
            burstIntervalTicksLeft--;
            if (burstIntervalTicksLeft == 0) DetonateNextBurst();
        }
        FinishTickSubscriptionIfIdle();
    }

    private void StartSalvo()
    {
        ShipInfo source = targetedSource;
        BattleManager battle = targetedBattle;
        if (source == null || battle == null || !source.LGGHLAEAKEP)
        {
            ClearSalvo();
            FinishTickSubscriptionIfIdle();
            return;
        }

        salvoStarted = true;
        salvoBurstIndex = 0;
        salvoAffected = 0;
        salvoMissilesDestroyed = 0;
        processedSalvoMissiles.Clear();
        DetonateNextBurst();
    }

    private void DetonateNextBurst()
    {
        ShipInfo source = targetedSource;
        BattleManager battle = targetedBattle;
        if (!salvoStarted || source == null || battle == null || !source.LGGHLAEAKEP)
        {
            ClearSalvo();
            FinishTickSubscriptionIfIdle();
            return;
        }

        float blastRadius = EffectiveRadius;
        Vector3 location = queuedLocations[salvoBurstIndex];
        salvoAffected += ApplyPulseAt(source, battle, location, blastRadius,
            battle.PCFKLFGBAHP, false, false, Mathf.Max(EffectiveTargetRange, Vector3.Distance(source.transform.position, location)) + blastRadius, processedSalvoMissiles);
        salvoMissilesDestroyed += lastPulseMissilesDestroyed;
        salvoBurstIndex++;

        if (salvoBurstIndex < queuedLocations.Count)
        {
            // Separate pulse events in simulation time so each selected point
            // produces a distinct visible wave and independent detonation.
            burstIntervalTicksLeft = Mathf.Clamp(burstIntervalTicks, 1, 99999);
            if (!EnsureTickSubscription())
            {
                while (salvoBurstIndex < queuedLocations.Count)
                {
                    location = queuedLocations[salvoBurstIndex++];
                    salvoAffected += ApplyPulseAt(source, battle, location, blastRadius,
                        battle.PCFKLFGBAHP, false, false, Mathf.Max(EffectiveTargetRange, Vector3.Distance(source.transform.position, location)) + blastRadius, processedSalvoMissiles);
                    salvoMissilesDestroyed += lastPulseMissilesDestroyed;
                    salvoFightersStunned += lastPulseFightersStunned;
                    salvoFightersJammed += lastPulseFightersJammed;
                }
                FinishSalvo();
            }
            return;
        }

        FinishSalvo();
    }

    private void FinishSalvo()
    {
        int burstCount = salvoBurstIndex;
        int affected = salvoAffected;
        int missilesDestroyed = salvoMissilesDestroyed;
        int fightersStunned = salvoFightersStunned;
        int fightersJammed = salvoFightersJammed;
        ClearSalvo();
        var panel = RefMan.GetBehaviour<ShipInfoPanel>(false, false, false);
        if (panel != null)
            panel.DisplayNotification("Targeted EMP fired " + burstCount + " separate burst(s), affecting " +
                affected + " enemy target(s): stunned " + fightersStunned + " fighter squadron(s), applied evade debuff to " +
                fightersJammed + " fighter(s), destroyed " + missilesDestroyed + " enemy missile(s).");
        FinishTickSubscriptionIfIdle();
    }

    private void ClearSalvo()
    {
        awaitingTurnStart = false;
        targetedDelayTicksLeft = 0;
        burstIntervalTicksLeft = 0;
        targetedSource = null;
        targetedBattle = null;
        salvoStarted = false;
        salvoBurstIndex = 0;
        salvoAffected = 0;
        salvoMissilesDestroyed = 0;
        salvoFightersStunned = 0;
        salvoFightersJammed = 0;
        processedSalvoMissiles.Clear();
        queuedLocations.Clear();
    }

}
