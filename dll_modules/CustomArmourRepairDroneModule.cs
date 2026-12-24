using System.Reflection;
using BlackLab.Foundation;
using FullSerializer;

/// <summary>An independently stocked armour-drone bank using native drone flight and launch timing.</summary>
[fsObject(MemberSerialization = fsMemberSerialization.OptIn)]
public sealed class CustomArmourRepairDroneModule : HullRepairModule, FNHOFNEHIPA
{
    private static readonly FieldInfo CurrentStock = typeof(HullRepairModule).GetField(
        "EFGOKLIAOEL", BindingFlags.Instance | BindingFlags.NonPublic);
    private ShipInfo queuedTarget;
    [fsProperty] private bool stockSaved;
    [fsProperty] private int savedStock;

    public int Stock => (int)CurrentStock.GetValue(this);

    public bool IsQueued => queuedTarget != null;

    protected override void Awake()
    {
        base.Awake();
        var simulation = RefMan.GetBehaviour<StartEndSimulationEventProxy>(false, false, false);
        if (simulation != null) simulation.Subscribe(this);
    }

    /// <summary>The base class saves its drones in flight but not how many are left in the bank.</summary>
    public override void PrepareSaveData()
    {
        base.PrepareSaveData();
        savedStock = Stock;
        stockSaved = true;
    }

    public override void OnResumeMission()
    {
        base.OnResumeMission();
        if (stockSaved) CurrentStock.SetValue(this, savedStock);
    }

    public void SelectTarget(ShipInfo target) => queuedTarget = target;
    public void CancelLaunch() => queuedTarget = null;

    public void OnStartSimulation()
    {
        ShipInfo target = queuedTarget;
        queuedTarget = null;
        if (target != null && CanTargetAlly(target))
            StartLaunchingDrones(target);
    }

    public void OnEndSimulation() { }
}
