using System.Collections.Generic;
using System.Reflection;
using BlackLab.Foundation;
using FullSerializer;
using UnityEngine;

/// <summary>A finite interception plane attached to one side of a ship.</summary>
[fsObject(MemberSerialization = fsMemberSerialization.OptIn)]
public sealed class CustomMissileScreenModule : EventReceiverBehaviour, ADEMJMJBKOI, FNHOFNEHIPA
{
    [SerializeField, fsIgnore] public float width = 300f;
    [SerializeField, fsIgnore] public float height = 180f;
    [SerializeField, fsIgnore] public float offset = 150f;
    [SerializeField, fsIgnore] public int capacity = 8;
    [SerializeField, fsIgnore] public int durationTurns = 1;
    [SerializeField, fsIgnore] public int munitionType = -1;

    private static readonly List<CustomMissileScreenModule> Active = new List<CustomMissileScreenModule>();
    private static readonly BindingFlags Instance = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
    private static readonly MethodInfo TeamId = typeof(ShipInfo).GetMethod("get_TeamId", Instance);
    private static readonly MethodInfo HasPath = typeof(MovementAgent).GetMethod("get_HasPath", Instance);
    private static readonly MethodInfo EndPosition = typeof(ShipMovementAgent).GetMethod("get_EndPosition", Instance);
    private static readonly MethodInfo EndRotation = typeof(ShipMovementAgent).GetMethod("get_EndRotation", Instance);
    private ShipInfo source;
    private int sourceTeam;
    private ShipMovementAgent movement;
    private StartEndSimulationEventProxy events;
    private bool selecting;
    [fsProperty] private bool queued;
    [fsProperty] private Vector3 facing;
    [fsProperty] private int turnsLeft;
    [fsProperty] private int remaining;
    private LineRenderer startPreview;
    private LineRenderer endPreview;
    private Material previewMaterial;

    public bool IsQueued => queued;
    public static bool HasActive() => Active.Count != 0;

    protected override void Awake()
    {
        base.Awake();
        source = GetComponent<ShipInfo>();
        movement = GetComponent<ShipMovementAgent>();
        events = RefMan.GetBehaviour<StartEndSimulationEventProxy>(false, false, false);
        if (events != null) events.Subscribe(this);
    }

    protected override void OnDestroy()
    {
        Active.Remove(this);
        if (selecting) ClearSelection();
        if (events != null) events.UnSubscribe(this);
        if (startPreview != null) Destroy(startPreview.gameObject);
        if (endPreview != null) Destroy(endPreview.gameObject);
        if (previewMaterial != null) Destroy(previewMaterial);
        base.OnDestroy();
    }

    public bool CanSelect(BattleManager manager) =>
        source != null && source.LGGHLAEAKEP && manager != null && events != null &&
        !selecting && !queued && turnsLeft == 0 && width > 0f && height > 0f &&
        offset > 0f && capacity > 0 && durationTurns > 0;

    public bool BeginSelection(BattleManager manager)
    {
        if (!CanSelect(manager)) return false;
        selecting = true;
        facing = Vector3.right;
        float range = Mathf.Max(1000f, offset + width);
        if (manager.StartSelectPCMLocation(source.transform, this, range, range, LJPOLGLDKBA.ColonialPCM))
        {
            Notify("Select port, starboard, bow or stern for the missile screen.");
            return true;
        }
        ClearSelection();
        return false;
    }

    public bool LocationChanged(Vector3 location)
    {
        if (!selecting || source == null) return false;
        Vector3 local = Quaternion.Inverse(source.transform.rotation) * (location - source.transform.position);
        if (local.x * local.x + local.z * local.z < 1f) return false;
        facing = Mathf.Abs(local.x) > Mathf.Abs(local.z)
            ? (local.x < 0f ? Vector3.left : Vector3.right)
            : (local.z < 0f ? Vector3.back : Vector3.forward);
        return true;
    }

    public void LocationSelected(Vector3 location)
    {
        bool valid = LocationChanged(location);
        ClearSelection();
        if (!valid) return;
        queued = true;
        Notify("Missile screen queued. Interception capacity: " + capacity + ".");
    }

    public void LocationCancelled() => ClearSelection();

    private void ClearSelection()
    {
        selecting = false;
        var input = RefMan.GetBehaviour<InputManagerBattle>(false, false, false);
        if (input != null) input.SetInputContext((FEHMNJFCLOI)0);
    }

    public void CancelQueued() => queued = false;

    public void OnStartSimulation()
    {
        if (selecting) ClearSelection();
        if (queued)
        {
            queued = false;
            turnsLeft = durationTurns;
            remaining = capacity;
        }
        if (turnsLeft > 0 && remaining > 0 && source != null && source.LGGHLAEAKEP && TeamId != null &&
            !Active.Contains(this))
        {
            sourceTeam = (int)TeamId.Invoke(source, null);
            Active.Add(this);
        }
    }

    public void OnEndSimulation()
    {
        Active.Remove(this);
        if (turnsLeft > 0) turnsLeft--;
        if (remaining <= 0) turnsLeft = 0;
    }

    public static bool Intercept(Missile missile, int type, int team, Vector3 before, Vector3 after)
    {
        CustomMissileScreenModule first = null;
        float earliest = 2f;
        foreach (var screen in Active)
        {
            if (screen.remaining <= 0 || screen.source == null || !screen.source.LGGHLAEAKEP ||
                screen.sourceTeam == team || (screen.munitionType >= 0 && screen.munitionType != type))
                continue;
            Transform ship = screen.source.transform;
            Quaternion inverse = Quaternion.Inverse(ship.rotation);
            Vector3 from = inverse * (before - ship.position);
            Vector3 to = inverse * (after - ship.position);
            float hit = screen.Crossing(from, to);
            if (hit < earliest)
            {
                first = screen;
                earliest = hit;
            }
        }
        if (first == null) return false;
        first.remaining--;
        missile.transform.position = Vector3.LerpUnclamped(before, after, earliest);
        return true;
    }

    private float Crossing(Vector3 from, Vector3 to)
    {
        float near = Vector3.Dot(from, facing) - offset;
        float far = Vector3.Dot(to, facing) - offset;
        if (!(near >= 0f && far < 0f)) return 2f;
        float t = near / (near - far);
        Vector3 hit = Vector3.LerpUnclamped(from, to, t);
        Vector3 across = Vector3.Cross(Vector3.up, facing);
        return Mathf.Abs(Vector3.Dot(hit, across)) <= width * 0.5f && Mathf.Abs(hit.y) <= height * 0.5f ? t : 2f;
    }

    private void LateUpdate()
    {
        bool show = (selecting || queued) && source != null && source.LGGHLAEAKEP;
        if (!show)
        {
            if (startPreview != null) startPreview.enabled = false;
            if (endPreview != null) endPreview.enabled = false;
            return;
        }
        if (startPreview == null)
        {
            Shader shader = Shader.Find("Sprites/Default");
            if (shader == null) return;
            previewMaterial = new Material(shader);
            startPreview = CreatePreview(new Color(0.2f, 0.9f, 1f, 0.9f));
            endPreview = CreatePreview(new Color(0.2f, 0.9f, 1f, 0.45f));
        }
        Transform ship = source.transform;
        DrawPreview(startPreview, ship.position, ship.rotation);
        endPreview.enabled = false;
        if (movement != null && EndPosition != null && EndRotation != null &&
            (bool)(HasPath?.Invoke(movement, null) ?? false))
        {
            Vector3 end = (Vector3)EndPosition.Invoke(movement, null);
            DrawPreview(endPreview, end, (Quaternion)EndRotation.Invoke(movement, null));
        }
    }

    private LineRenderer CreatePreview(Color color)
    {
        var visual = new GameObject("Missile screen preview");
        visual.transform.SetParent(transform, false);
        var line = visual.AddComponent<LineRenderer>();
        line.sharedMaterial = previewMaterial;
        line.useWorldSpace = true;
        line.loop = true;
        line.positionCount = 4;
        line.startWidth = 2f;
        line.endWidth = 2f;
        line.startColor = color;
        line.endColor = color;
        return line;
    }

    private void DrawPreview(LineRenderer line, Vector3 position, Quaternion rotation)
    {
        Vector3 centre = position + rotation * (facing * offset);
        Vector3 across = rotation * (Vector3.Cross(Vector3.up, facing) * (width * 0.5f));
        Vector3 up = rotation * (Vector3.up * (height * 0.5f));
        line.SetPosition(0, centre - across - up);
        line.SetPosition(1, centre + across - up);
        line.SetPosition(2, centre + across + up);
        line.SetPosition(3, centre - across + up);
        line.enabled = true;
    }

    private static void Notify(string message)
    {
        var panel = RefMan.GetBehaviour<ShipInfoPanel>(false, false, false);
        if (panel != null) panel.DisplayNotification(message);
    }
}
