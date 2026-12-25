// ---- System notes ----
// PixelConveyor.cs
//   HEIGHT / RAMPS: belt ends (a, b) are full 3D points - the y is the belt's underside. While placing, the scroll wheel raises / lowers the point being placed (PixelFeatureTester.UpdateLine, steps of half a cube,
//   ClampEnd keeps the slope under about 37 degrees; NO OVERLAPS (2026-10-24, PlaceProblem / OverlapProblem): a new piece may not lie over or cross a belt at the same height - meeting end to end, at corners and at a Combiner inlet is fine, a bridge a cube higher is fine); posts (BuildSupports) stand on the floor (FloorY) under a raised belt. Riders measure their place along the GROUND (Length = horizontal length), PointAt gives the
//   sloped height, RunSpeed / LiftFactor adjust speed and rest height for the slope. Snap() matches belt ends and elevator tops by SCREEN distance, so raised ends can be snapped to; FindNext only chains belts
//   whose heights match. The Conveyor Elevator (PixelElevator.cs) lifts pixels between heights.
//   CORNERS: where belts chain at an angle the outside of the turn is filled with a ROUNDED corner (an arc, a curved rail and a turntable plate; PixelConveyorJoint.cs).
//   COUPLING SHROUDS (2026-10-19): a belt end on a coupling's port gets a solid box round it reaching into the machine (RefreshShrouds), tinted like the machine;
//   the coupling's flange is hidden under it, so the belt runs seamlessly into the machine.
//   CONTROL LEVER (2026-10-20, PixelControlLever): a lever switched OFF beside a belt halts its SECTION (CollectSection: the whole joined line - CollectLine -
//   while it has fewer than two Belt Sorters, else only the part between the sorters' joints) by calling HoldHalt every few frames; Speed is 0 while
//   Halted, so riders wait, the chevrons stop and nothing is carried. JOINTS: a Belt Sorter placed mid-belt splits the belt there (SplitAt).
//   NO FADING ON A BELT (2026-10-19): a rider's lifetime is paused every physics step (OldPixelDespawn.KeepAlive), so husks on belts never despawn; it runs on once they leave.
//   MATERIALS (2026-10-20): every belt part, highlight, shroud and the placing ghost use PixelFactoryKit's SHARED materials (rebuilt belts no longer leak).
//   PLACING TINT (2026-10-20): the ghost's free end shows a green disc when it will join a belt start / In coupling, red when something is there but it won't.
//   LOOK (2026-10-19): rubber belt with moving chevrons and slat seams, steel rails with bolts on a dark frame with a yellow trim line, rollers with end caps.
//   SHOP: the Conveyor Belt Kit (PixelConsumables DeviceKind.ConveyorBelt) is sold in Utilities for everyone since 2026-10-19 (monochrome price).
//   WIDTH: PixelConveyor.LaneCount = 1 cube wide, 2 at Electrician level 10, 3 at level 20 (every belt, PixelConveyorSystem.Update rebuilds them when it changes);
//   the belt panel's SIZE stepper (2026-10-20) sets a belt's own lane count up to that maximum (SetLanes / WantedLanes, saved with the belt). Each rider travels in a LANE (belt-local x, PixelConveyor.LaneOffset / NearestLane): a pixel is
//   captured into the lane it landed in, riders keep their gap per lane, and a hand-on to the next belt picks the nearest lane there.
//   CONVEYOR BELT (a Dev Hub > Tester feature, PixelFeatureTester 'Conveyor Belt'). Placing: click a point, then click another: a belt is built between the two (the second point
//   starts the next belt, so a series of short straight pieces makes a curve; a right click stops placing; the pieces already laid stay). Clicks near the end of an existing belt
//   snap to it. RIGHT CLICK a placed belt (not while placing) to reverse its direction (PixelConveyorSystem). A belt is a low solid slab with side rails and moving chevrons that show
//   the way. LOCKED RIDING (no physics): an old pixel that lands on a belt (not held, not glued into a build, not flying, and there is room: riders keep a gap of 1.1 cube widths)
//   is CAPTURED by PixelConveyorSystem - made kinematic, centred on the line and carried along it at beltSpeedCubes (0 = 1.6 cube widths per second) by position, like the Storage Crate
//   locks pixels in. At the end of a belt it is handed on to a belt that STARTS there (a chained piece, ends within 0.45 cube widths and not head-on); when there is no belt to hand it
//   to, the end is detected: an In COUPLING whose port is there (PixelSockets.cs / PixelCoupling.cs, docs/systems/PixelCouplings.md) hands the pixel to its device - when that device refuses it (full, busy) the pixel WAITS at the end and the queue behind it stops (2026-10-20; it used to be thrown off); with nothing there it is EJECTED: physics back on, thrown on a little along the belt's direction (so it can fly into a Kiln mouth or onto the floor). END STATUS: the belt panel says what happens at the end (EndStatus) and a red ring floats over an end that spilled husks in the last few seconds. Riders queue
//   when the one ahead is stopped. Flipping a belt flips its riders; grabbing a rider with Pixel Grabbing frees it. Things spat out of a machine or dropped by the player simply land on a
//   belt and get captured. Belts are saved with the tester save (shape incl. heights, riders). Built with PixelFactoryKit. SPEED: each belt can have its own speed - in FIRST PERSON a right click on a belt opens a small window (PixelConveyorSystem
//   speed editor: a number box in cube widths per second, Set / Reverse / Close; the mouse is freed while it is open). In the normal view a right CLICK opens the
//   shared device panel on the belt's SECTION (2026-10-20, PixelConveyorPanel: speed stepper, Reverse, remove the piece or the section; the section glows).
// ---------------------------------------------------
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

public class PixelConveyor : MonoBehaviour
{
    private static readonly List<PixelConveyor> all = new List<PixelConveyor>();

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetStatics() { all.Clear(); }

    [Min(0f)]
    [Tooltip("How fast the belt carries things, in cube widths per second. 0 = the coded default (1.6).")]
    [SerializeField] private float beltSpeedCubes = 0f;

    /// <summary>How many cubes wide every belt is: 1, 2 at Electrician level 10, 3 at level 20 (each belt rebuilds itself when this changes).</summary>
    public static int LaneCount
    {
        get
        {
            int level = PixelSkills.LevelOfId(PixelSkills.ElectricianId);
            return 1 + (level >= 10 ? 1 : 0) + (level >= 20 ? 1 : 0);
        }
    }

    private int lanesBuilt = 1;
    private int customLanes;   // set in the belt panel (PixelConveyorPanel): this belt's width in lanes; 0 = as wide as the Electrician level allows

    /// <summary>The lanes this belt should have: its own choice (belt panel), never more than the Electrician level allows.</summary>
    public int WantedLanes => customLanes > 0 ? Mathf.Min(customLanes, LaneCount) : LaneCount;

    /// <summary>The belt panel's SIZE: this belt's width in lanes (1..LaneCount; it is built again at once). Riders in a lane that went away move inwards.</summary>
    public void SetLanes(int lanes)
    {
        customLanes = Mathf.Clamp(lanes, 1, 3);
        if (!ghostMode && WantedLanes != lanesBuilt && a != b) Rebuild(a, b);
    }
    /// <summary>The number of lanes this belt was built with (a pixel rides in the middle of one lane).</summary>
    public int Lanes => lanesBuilt;
    private float LanePitch => 1.1f * unit;
    /// <summary>The sideways place of a lane (belt-local x, so it does not change when the belt is reversed).</summary>
    public float LaneOffset(int lane) => (lane - (lanesBuilt - 1) * 0.5f) * LanePitch;
    /// <summary>The lane nearest a world point.</summary>
    public int NearestLane(Vector3 world)
    {
        float x = Vector3.Dot(world - transform.position, transform.right);
        return Mathf.Clamp(Mathf.RoundToInt(x / LanePitch + (lanesBuilt - 1) * 0.5f), 0, lanesBuilt - 1);
    }
    /// <summary>The point of a lane at distance s from the belt's start (at the belt's ground height).</summary>
    public Vector3 LanePointAt(int lane, float s) => PointAt(s) + transform.right * LaneOffset(lane);
    /// <summary>The electrician's upgrade changed the width: build the belt again at the new width (nothing else about it changes).</summary>
    public void RefreshLanes()
    {
        if (ghostMode || WantedLanes == lanesBuilt || a == b) return;
        Rebuild(a, b);
    }

    private PixelClicker clicker;
    private Vector3 a, b;
    private bool reversed;
    private float length, hLength, width, height, unit;   // length = the belt's true length (slope included), hLength = its length along the ground (what riders measure)
    private Transform ribsRoot;
    private readonly List<Transform> ribs = new List<Transform>();
    private float ribOffset, ribSpacing;

    /// <summary>The belt's length along the ground (riders measure their place along it from 0 to this).</summary>
    public float Length => hLength;
    /// <summary>Rise per metre travelled along the ground in the direction of travel (positive = the belt climbs).</summary>
    public float SlopeUp => hLength > 0.0001f ? (ExitPoint.y - StartPoint.y) / hLength : 0f;
    /// <summary>Ground speed of things riding the belt (the belt's own speed shortened by the slope, so they move at the belt's real speed).</summary>
    public float RunSpeed => Speed / Mathf.Sqrt(1f + SlopeUp * SlopeUp);
    /// <summary>1 / cos of the slope: a pixel resting on the belt sits this much higher than the slab (straight up) to keep its distance from the surface.</summary>
    public float LiftFactor => Mathf.Sqrt(1f + SlopeUp * SlopeUp);
    /// <summary>The highest point of the floor under the belt ends (the supports stand on it).</summary>
    public static float FloorY(PixelClicker c) { PixelFloor f = PixelFloor.Instance; return f != null && f.FloorRenderer != null ? f.FloorRenderer.bounds.max.y : 0f; }
    /// <summary>The belt whose exit is nearest the mouse: within groundReach of the ground point, or within about 80 screen pixels of the mouse (so raised ends can be picked). Null if none.</summary>
    public static PixelConveyor NearestExit(PixelClicker c, Vector3 groundPoint, float groundReach)
    {
        Camera cam = c.ViewCamera;
        Vector2 mouse = PixelInput.PointerPosition();
        PixelConveyor best = null;
        float bestScore = float.MaxValue;
        foreach (PixelConveyor belt in all)
        {
            if (belt == null || belt.ghostMode) continue;
            Vector3 e = belt.ExitPoint;
            float score = float.MaxValue;
            float flat = (new Vector3(e.x, groundPoint.y, e.z) - groundPoint).magnitude;
            if (flat < groundReach) score = flat / groundReach;
            if (cam != null)
            {
                Vector3 sp = cam.WorldToScreenPoint(e);
                if (sp.z > 0f) { float px = (new Vector2(sp.x, sp.y) - mouse).magnitude; if (px < 80f) score = Mathf.Min(score, px / 80f); }
            }
            if (score < bestScore) { bestScore = score; best = belt; }
        }
        return best;
    }

    /// <summary>The belt nearest to a ground point, with the distance along it: true when the point is within the belt's half width plus 'slackCubes' (default 0.5 cube widths) of it.</summary>
    public static bool NearestOn(PixelClicker c, Vector3 point, out PixelConveyor best, out float s, float slackCubes = 0.5f)
    {
        best = null; s = 0f;
        float u = Mathf.Max(0.05f, c.OldPixelWorldSize), bestD = float.MaxValue;
        foreach (PixelConveyor belt in all)
        {
            if (belt == null || belt.ghostMode) continue;
            float along = Mathf.Clamp(belt.Along(point), 0f, belt.hLength);
            Vector3 p = belt.PointAt(along);
            float d = new Vector3(p.x - point.x, 0f, p.z - point.z).magnitude;
            if (d < belt.width * 0.5f + slackCubes * u && d < bestD) { bestD = d; best = belt; s = along; }
        }
        return best != null;
    }

    /// <summary>Keeps a belt from being steeper than about 37 degrees: returns 'to' with its height pulled in if needed.</summary>
    public static Vector3 ClampEnd(Vector3 from, Vector3 to)
    {
        Vector3 d = to - from; d.y = 0f;
        float limit = d.magnitude * 0.75f;
        to.y = from.y + Mathf.Clamp(to.y - from.y, -limit, limit);
        return to;
    }
    public float Unit => unit;
    public float SurfaceHeight => height;
    /// <summary>The belt slab's width (all lanes).</summary>
    public float Width => width;
    /// <summary>The end things enter at / leave from (in the direction of travel).</summary>
    public Vector3 StartPoint => reversed ? b : a;
    public Vector3 ExitPoint => reversed ? a : b;
    /// <summary>How far along the belt (from its start, in the direction of travel) this world point is.</summary>
    public float Along(Vector3 world) { Vector3 d = Direction; Vector3 v = world - StartPoint; return v.x * d.x + v.z * d.z; }
    /// <summary>The point on the belt line (at the belt's ground height) at distance s from its start.</summary>
    public Vector3 PointAt(float s) { Vector3 p = StartPoint + Direction * s; p.y = StartPoint.y + SlopeUp * s; return p; }

    /// <summary>The belt that carries on from the end of this one: its start is at this end and it does not run back towards it. Null = this is an end.</summary>
    public PixelConveyor FindNext()
    {
        PixelConveyor best = null;
        float bestD = (unit * 0.45f) * (unit * 0.45f);
        Vector3 exit = ExitPoint;
        foreach (PixelConveyor c in all)
        {
            if (c == null || c == this || c.ghostMode) continue;
            Vector3 sp = c.StartPoint;
            float d = (new Vector3(sp.x, exit.y, sp.z) - exit).sqrMagnitude;
            if (d >= bestD || Mathf.Abs(sp.y - exit.y) > unit * 0.45f) continue;   // (a belt at another height is not a continuation)
            if (Vector3.Dot(c.Direction, Direction) < -0.5f) continue;   // head-on: that is an end, not a continuation
            bestD = d; best = c;
        }
        return best;
    }

    public Vector3 EndA => a;
    public Vector3 EndB => b;
    private float customSpeedCubes = -1f;   // set by the player (first person right click); negative = the default
    /// <summary>The belt's speed in cube widths per second.</summary>
    public float SpeedCubes => customSpeedCubes >= 0f ? customSpeedCubes : (beltSpeedCubes > 0f ? beltSpeedCubes : 1.6f);
    public float Speed => Halted ? 0f : unit * SpeedCubes;

    private float haltedUntil = -1f;
    /// <summary>A Control Lever switched OFF on this belt's line keeps calling this: the belt stands still (riders wait, the chevrons stop) until the calls stop.</summary>
    public void HoldHalt() { haltedUntil = Time.time + 0.4f; }
    /// <summary>Stopped by a Control Lever (PixelControlLever) right now?</summary>
    public bool Halted => Time.time < haltedUntil;

    /// <summary>
    /// Every belt joined to this one end to end, in either direction and round corners (ends within half a cube at the same height): the whole LINE
    /// (a Control Lever switches it off). Filled into 'line' (this belt included).
    /// </summary>
    public void CollectLine(List<PixelConveyor> line)
    {
        line.Clear();
        line.Add(this);
        float reach = unit * 0.6f;
        for (int i = 0; i < line.Count; i++)
        {
            PixelConveyor b = line[i];
            foreach (PixelConveyor c in all)
            {
                if (c == null || c.ghostMode || line.Contains(c)) continue;
                if (Touch(b.a, c.a, reach) || Touch(b.a, c.b, reach) || Touch(b.b, c.a, reach) || Touch(b.b, c.b, reach)) line.Add(c);
            }
        }
    }

    /// <summary>
    /// The SECTION of this belt's line a Control Lever switches: the whole line while fewer than two Belt Sorters stand on it (ONE is enough when both
    /// ends of the line are connected to something: a coupling, an elevator - 2026-10-20); with two or more, the sorters' JOINTS (the belt end each sorter sits on: placing a sorter mid-belt splits the belt there, SplitAt) cut the line into sections and only
    /// the belts on this belt's side of them count.
    /// </summary>
    public void CollectSection(List<PixelConveyor> section)
    {
        CollectLine(section);
        sectionJoints.Clear();
        PixelBeltSorter.JointsOn(section, sectionJoints);
        if (sectionJoints.Count == 0 || (sectionJoints.Count == 1 && !BothEndsConnected(section))) return;   // (no sorter, or one on a line that is not connected at both ends: the lever switches the whole line)
        float reach = unit * 0.6f;
        bool AtJoint(Vector3 end) { foreach (Vector3 j in sectionJoints) if (Touch(end, j, reach)) return true; return false; }
        section.Clear();
        section.Add(this);
        for (int i = 0; i < section.Count; i++)
        {
            PixelConveyor b = section[i];
            foreach (PixelConveyor c in all)
            {
                if (c == null || c.ghostMode || section.Contains(c)) continue;
                foreach (Vector3 e in new[] { b.a, b.b })
                {
                    if (AtJoint(e)) continue;   // a sorter's joint: the section ends here
                    if (Touch(e, c.a, reach) || Touch(e, c.b, reach)) { section.Add(c); break; }
                }
            }
        }
    }

    private static readonly List<Vector3> sectionJoints = new List<Vector3>();

    /// <summary>
    /// Splits this belt in two at 's' (along the direction of travel) - a JOINT (a Belt Sorter placed mid-belt does this, so sections of the line can be
    /// switched apart). The two pieces keep its direction and speed and take its place in the tester's list; its riders drop onto the new pieces. Returns
    /// the second piece (starting at the joint), or null when 's' is too close to an end.
    /// </summary>
    public PixelConveyor SplitAt(float s)
    {
        if (ghostMode || s < unit * 0.8f || s > Length - unit * 0.8f) return null;
        Vector3 joint = PointAt(s);
        Vector3 start = StartPoint, exit = ExitPoint;
        GameObject first = Place(clicker, start, joint), second = Place(clicker, joint, exit);
        if (first == null || second == null) { if (first != null) Destroy(first); if (second != null) Destroy(second); return null; }
        foreach (GameObject g in new[] { first, second })
        {
            PixelConveyor piece = g.GetComponent<PixelConveyor>();
            piece.customSpeedCubes = customSpeedCubes;
            if (customLanes > 0) piece.SetLanes(customLanes);
        }
        PixelFeatureTester.ReplacePlaced(gameObject, first, second);
        gameObject.SetActive(false);   // (out of the belt list at once)
        Destroy(gameObject);
        return second.GetComponent<PixelConveyor>();
    }

    /// <summary>
    /// HEALS a sorter's joint (2026-10-20): the belt ENDING where 'second' starts and 'second' become one belt again - only when they run straight on
    /// (same direction and slope) with the same speed and size. Returns the joined belt, or null (left as two pieces). The removed sorter calls it.
    /// </summary>
    public static PixelConveyor JoinAt(PixelConveyor second)
    {
        if (second == null || second.ghostMode) return null;
        float reach = second.unit * 0.6f;
        PixelConveyor first = null;
        foreach (PixelConveyor c in all)
            if (c != null && c != second && !c.ghostMode && Touch(c.ExitPoint, second.StartPoint, reach)) { first = c; break; }
        if (first == null) return null;
        if (Vector3.Dot(first.Direction, second.Direction) < 0.999f || Mathf.Abs(first.SlopeUp - second.SlopeUp) > 0.01f) return null;   // (a corner or a ramp change: keep the seam)
        if (Mathf.Abs(first.customSpeedCubes - second.customSpeedCubes) > 0.001f || first.customLanes != second.customLanes) return null;
        GameObject joined = Place(first.clicker, first.StartPoint, second.ExitPoint);
        if (joined == null) return null;
        PixelConveyor belt = joined.GetComponent<PixelConveyor>();
        belt.customSpeedCubes = first.customSpeedCubes;
        if (first.customLanes > 0) belt.SetLanes(first.customLanes);
        PixelFeatureTester.ReplacePlaced(first.gameObject, joined);
        first.gameObject.SetActive(false);   // (out of the belt list at once: a second joint healed this frame never joins it again)
        Destroy(first.gameObject);
        PixelFeatureTester.RemovePlaced(second.gameObject);
        return belt;
    }

    /// <summary>Does something take or give husks at this free end of a line (a coupling's port, an elevator's base)? (Sections: CollectSection.)</summary>
    private static bool EndConnected(Vector3 end, float u)
    {
        foreach (PixelCoupling c in PixelCoupling.All)
        {
            if (c == null) continue;
            Vector3 d = c.PortWorld - end;
            if (new Vector2(d.x, d.z).magnitude <= 1.3f * u && Mathf.Abs(d.y) <= 1.2f * u) return true;
        }
        return PixelElevator.AnyBaseNear(end);
    }

    /// <summary>Are BOTH free ends of this line connected to something (EndConnected)? Then a single sorter already cuts it into two sections.</summary>
    private static bool BothEndsConnected(List<PixelConveyor> line)
    {
        int free = 0, connected = 0;
        float reach = line.Count > 0 ? line[0].unit * 0.6f : 0.3f;
        foreach (PixelConveyor b in line)
            foreach (Vector3 e in new[] { b.a, b.b })
            {
                bool joined = false;
                foreach (PixelConveyor o in line) if (o != b && (Touch(e, o.a, reach) || Touch(e, o.b, reach))) { joined = true; break; }
                if (joined) continue;
                free++;
                if (EndConnected(e, b.unit)) connected++;
            }
        return free >= 2 && connected == free;
    }

    private static bool Touch(Vector3 p, Vector3 q, float reach) => new Vector2(p.x - q.x, p.z - q.z).sqrMagnitude <= reach * reach && Mathf.Abs(p.y - q.y) <= reach;
    public void SetSpeedCubes(float cubesPerSecond) { customSpeedCubes = Mathf.Clamp(cubesPerSecond, 0f, 30f); }
    public void FlipPublic() { Flip(); }

    /// <summary>The way things move along the belt (flat, world space).</summary>
    public Vector3 Direction
    {
        get
        {
            Vector3 d = b - a; d.y = 0f;
            if (d.sqrMagnitude < 1e-6f) return Vector3.forward;
            return (reversed ? -d : d).normalized;
        }
    }

    private void OnEnable() { if (!all.Contains(this)) all.Add(this); }
    private void OnDisable() { all.Remove(this); ShowCoupling(shroudA, true); ShowCoupling(shroudB, true); }

    // ---------------- placing ----------------

    /// <summary>A small marker disc that follows the mouse while the first point is chosen.</summary>
    public static GameObject CreateMarker(PixelClicker c)
    {
        PixelFactoryKit k = new PixelFactoryKit(c, true, true);   // (shared materials)
        float u = c.OldPixelWorldSize;
        GameObject root = new GameObject("Conveyor Marker");
        k.Cyl("Disc", root.transform, new Vector3(0f, 0.05f * u, 0f), 0.45f * u, 0.1f * u, new Color(0.4f, 0.9f, 1f, 1f));
        k.Cyl("Dot", root.transform, new Vector3(0f, 0.12f * u, 0f), 0.12f * u, 0.12f * u, Color.white);
        return root;
    }

    /// <summary>The see-through belt that stretches from the first point to the mouse.</summary>
    public static GameObject CreatePreview(PixelClicker c)
    {
        GameObject root = new GameObject("Conveyor Preview");
        PixelConveyor belt = root.AddComponent<PixelConveyor>();
        belt.clicker = c;
        belt.unit = c.OldPixelWorldSize;
        belt.ghostMode = true;
        belt.Rebuild(Vector3.zero, Vector3.forward * belt.unit);
        return root;
    }

    private bool ghostMode;
    public bool IsGhost => ghostMode;

    /// <summary>Re-shapes a preview belt between two points.</summary>
    public static void UpdatePreview(GameObject preview, Vector3 from, Vector3 to)
    {
        if (preview == null) return;
        PixelConveyor belt = preview.GetComponent<PixelConveyor>();
        if (belt == null) return;
        Vector3 d = to - from; d.y = 0f;
        if (d.magnitude < 0.2f * belt.unit) { preview.SetActive(false); return; }
        preview.SetActive(true);
        if ((belt.a - from).sqrMagnitude > 1e-4f || (belt.b - to).sqrMagnitude > 1e-4f) { belt.Rebuild(from, to); belt.TintPreviewEnd(from, to); }
    }

    /// <summary>
    /// Placing (2026-10-20): the ghost's FREE end shows whether it will join up - a green disc when it lands on a belt start or an In coupling it chains to,
    /// a red one when something is there but it won't chain (another height, head-on, too sharp a turn), nothing when the end is free.
    /// </summary>
    private void TintPreviewEnd(Vector3 from, Vector3 to)
    {
        int state = 0;   // 0 = free end, 1 = joins, 2 = won't join
        if (TurnProblem(from, to) != null) state = 2;
        else
        {
            Vector3 dir = to - from; dir.y = 0f; dir = dir.sqrMagnitude > 1e-6f ? dir.normalized : Vector3.forward;
            foreach (PixelConveyor c in all)
            {
                if (c == null || c.ghostMode) continue;
                Vector3 sp = c.StartPoint;
                if (Flat(sp - to) > unit * 1.2f) continue;
                bool joins = Flat(sp - to) < unit * 0.45f && Mathf.Abs(sp.y - to.y) <= unit * 0.45f && Vector3.Dot(c.Direction, dir) >= -0.5f;
                state = joins ? 1 : Mathf.Max(state, 2);
                if (joins) break;
            }
            if (state != 1 && (PixelCouplings.IntakeAt(to, unit) != null || PixelCouplings.FreeSocketAt(to, true, out _, out _))) state = 1;   // (a free socket gets its coupling when the belt is placed)
        }
        if (state == 0) return;
        PixelFactoryKit k = new PixelFactoryKit(clicker, true, true);
        k.alpha = 0.7f;
        Vector3 local = transform.InverseTransformPoint(to) + Vector3.up * (height + 0.02f * unit);
        k.Cyl("End Tint", transform, local, 0.42f * unit, 0.02f * unit, state == 1 ? new Color(0.3f, 1f, 0.4f, 1f) : new Color(1f, 0.3f, 0.25f, 1f));
    }

    /// <summary>A working belt between two ground points.</summary>
    public static GameObject Place(PixelClicker c, Vector3 from, Vector3 to)
    {
        Vector3 d = to - from; d.y = 0f;
        float unit = c.OldPixelWorldSize;
        if (d.magnitude < 0.5f * unit) return null;
        GameObject root = new GameObject("Conveyor Belt");
        PixelConveyor belt = root.AddComponent<PixelConveyor>();
        belt.clicker = c;
        belt.unit = unit;
        belt.Rebuild(from, to);
        PixelConveyorSystem.Ensure(c);
        PixelCouplings.AutoFitAll();   // a free socket at either end gets its coupling now (In where the belt ends, Out where it starts)
        PixelAudio.Play("device_place");
        return root;
    }

    /// <summary>
    /// If the mouse is close (on screen) to the end of a placed belt or to an elevator's top output, returns that end - at ITS height - so belts chain neatly (also at different heights).
    /// 'p' = the mouse's point on the ground (plus the player's chosen height); 'snapped' says whether it latched.
    /// </summary>
    public static Vector3 Snap(PixelClicker c, Vector3 p, out bool snapped)
    {
        bool found = false;
        Camera cam = c.ViewCamera;
        Vector2 mouse = PixelInput.PointerPosition();
        float best = 70f * 70f;                       // screen pixels
        float groundReach = c.OldPixelWorldSize * 1.5f;   // (an end this close on the ground always magnetizes: a piece started near a belt's end chains onto it - a smooth corner, never a loose overlap)
        Vector3 result = p;
        void Try(Vector3 end)
        {
            float score = float.MaxValue;
            if (cam != null)
            {
                Vector3 sp = cam.WorldToScreenPoint(end);
                if (sp.z > 0f) score = (new Vector2(sp.x, sp.y) - mouse).sqrMagnitude;
            }
            float flat = (new Vector3(end.x, p.y, end.z) - p).sqrMagnitude;
            if (flat < groundReach * groundReach) score = Mathf.Min(score, 0f + flat);   // (an end right under the pointer on the ground)
            if (score < best) { best = score; result = end; found = true; }
        }
        foreach (PixelConveyor belt in all)
        {
            if (belt == null || belt.ghostMode) continue;
            Try(belt.a); Try(belt.b);
        }
        PixelCouplings.Ports(Try);   // couplings and free sockets on devices: a belt ends at an In one or starts at an Out one
        foreach (PixelElevator e in PixelElevator.All) if (e != null && !e.IsGhost) e.SnapPoints(Try);
        foreach (PixelBeltJump j in PixelBeltJump.All) if (j != null && !j.IsGhost) j.SnapPoints(Try);
        foreach (PixelConveyorCombiner m in PixelConveyorCombiner.All) if (m != null && !m.IsGhost) m.SnapPoints(Try);   // a Conveyor Combiner's two side inlets: a feeding belt ends there   // a Belt Jump's landing ramp end: a belt started there carries on after the jump   // a Conveyor Elevator: just off each side of its base and its top, at their heights
        snapped = found;
        return result;
    }

    // ---------------- building ----------------

    private void Rebuild(Vector3 from, Vector3 to)
    {
        PixelDeviceModels.ClearParts(transform);
        ribs.Clear();
        arrowRenderers.Clear();
        jointKey = null; joint = null;   // (the corner filler was a child: gone with the rest)
        a = from; b = to;
        Vector3 d = b - a; d.y = 0f;
        hLength = d.magnitude;
        length = (b - a).magnitude;
        lanesBuilt = WantedLanes;
        width = (1.35f + (lanesBuilt - 1) * 1.1f) * unit;   // one cube wide, plus a cube for every upgrade (Electrician levels 10 and 20)
        height = 0.16f * unit;
        transform.SetPositionAndRotation((a + b) * 0.5f, Quaternion.LookRotation((b - a).normalized, Vector3.up));

        PixelFactoryKit k = new PixelFactoryKit(clicker, ghostMode, true);   // (shared materials: a belt is rebuilt on every mouse move while it is placed - each rebuild used to make ~8 new ones)
        Color rubber = new Color(0.16f, 0.17f, 0.2f, 1f), steel = new Color(0.55f, 0.58f, 0.64f, 1f), accent = new Color(1f, 0.78f, 0.15f, 1f);
        // The belt slab (its top is the surface things stand on) and the side rails.
        k.Box("Belt", transform, new Vector3(0f, height * 0.5f, 0f), new Vector3(width, height, length), rubber, default, true, 0.1f, 0.3f);
        float rail = 0.13f * unit, railH = 0.34f * unit;
        k.Box("Rail L", transform, new Vector3(-(width * 0.5f + rail * 0.5f), railH * 0.5f, 0f), new Vector3(rail, railH, length + rail * 2f), steel, default, false, 0.7f, 0.5f);   // (no collider: the player can walk on and off)
        k.Box("Rail R", transform, new Vector3(width * 0.5f + rail * 0.5f, railH * 0.5f, 0f), new Vector3(rail, railH, length + rail * 2f), steel, default, false, 0.7f, 0.5f);
        // Rollers at both ends, with round end caps on the frame.
        k.Cyl("Roller A", transform, new Vector3(0f, height * 0.5f, -length * 0.5f), height * 0.6f, width * 1.02f, steel, new Vector3(0f, 0f, 90f), 0.8f, 0.5f);
        k.Cyl("Roller B", transform, new Vector3(0f, height * 0.5f, length * 0.5f), height * 0.6f, width * 1.02f, steel, new Vector3(0f, 0f, 90f), 0.8f, 0.5f);
        // DETAIL (2026-10-19): a dark steel frame under each rail with a yellow trim line along its outside, round caps where the rollers meet the frame,
        // and bolts along the rails (every ~1.2 cube widths; few objects per piece).
        Color frame = new Color(0.26f, 0.28f, 0.32f, 1f), dark = new Color(0.12f, 0.13f, 0.15f, 1f);
        for (int s = -1; s <= 1; s += 2)
        {
            float fx = s * (width * 0.5f + rail * 0.5f);
            k.Box("Frame", transform, new Vector3(fx, -height * 0.35f, 0f), new Vector3(rail * 1.4f, height * 1.3f, length), frame, default, false, 0.5f, 0.45f);
            k.Box("Trim", transform, new Vector3(s * (width * 0.5f + rail * 1.22f), railH * 0.35f, 0f), new Vector3(0.012f * unit, 0.05f * unit, length * 0.96f), accent, default, false, 0.2f, 0.5f, accent * 0.25f);
            for (int e = -1; e <= 1; e += 2)
                k.Cyl("Roller Cap", transform, new Vector3(s * (width * 0.5f + rail * 1.15f), height * 0.5f, e * length * 0.5f), height * 0.85f, 0.04f * unit, dark, new Vector3(0f, 0f, 90f), 0.6f, 0.5f);
            int bolts = Mathf.Clamp(Mathf.FloorToInt(length / (1.2f * unit)), 1, 12);
            for (int i = 0; i < bolts; i++)
            {
                float z = -length * 0.5f + length * (i + 0.5f) / bolts;
                k.Cyl("Bolt", transform, new Vector3(fx, railH + 0.01f * unit, z), 0.035f * unit, 0.03f * unit, new Color(0.75f, 0.78f, 0.82f, 1f), default, 0.9f, 0.7f);
            }
        }

        // Chevrons that travel along the belt and show the direction.
        GameObject rr = new GameObject("Ribs");
        rr.transform.SetParent(transform, false);
        ribsRoot = rr.transform;
        ribSpacing = 0.55f * unit;
        int count = Mathf.Max(1, Mathf.CeilToInt(length / ribSpacing));
        for (int i = 0; i < count; i++)
        {
            GameObject chev = new GameObject("Chevron");
            chev.transform.SetParent(ribsRoot, false);
            float half = width * 0.5f * 0.8f;
            for (int s = -1; s <= 1; s += 2)
            {
                // A V that points the way the belt runs (+Z): two bars swept back from the middle.
                float bx = s * half * 0.5f;
                GameObject bar = k.Box("Bar", chev.transform, new Vector3(bx, height + 0.004f * unit, -Mathf.Abs(bx) * Mathf.Tan(35f * Mathf.Deg2Rad)), new Vector3(half * 1.05f, 0.012f * unit, 0.07f * unit), accent, new Vector3(0f, s * 35f, 0f), false, 0.1f, 0.3f);
                arrowRenderers.Add(bar.GetComponent<Renderer>());
            }
            // A dark seam across the belt between chevrons: the belt's slats, moving with it.
            k.Box("Seam", chev.transform, new Vector3(0f, height + 0.003f * unit, -ribSpacing * 0.5f), new Vector3(width * 0.96f, 0.008f * unit, 0.03f * unit), new Color(0.1f, 0.1f, 0.12f, 1f), default, false, 0.1f, 0.2f);
            ribs.Add(chev.transform);
        }
        BuildSupports(k, steel);
        arrowForward = k.Mat(accent, 0.1f, 0.3f);
        arrowReversed = k.Mat(ReversedArrowColor, 0.1f, 0.3f, ReversedArrowColor * 0.3f);
        PaintArrows();
        PixelDeviceModels.Dress(clicker, gameObject, "Conveyor", ghostMode, 0.35f, null, Vector3.one * (unit / 0.5f));   // (the Blender model on top of these parts)
        RecordTrimParts();
        ApplyTrims();
        ApplySelection();
        if (highlighted) { highlighted = false; SetHighlight(true, highlightRed); }   // (the panel's glow, rebuilt at the new size)
        PlaceRibs();
    }

    // ---------------- coupling shrouds (2026-10-19) ----------------
    // Where a belt end sits on a COUPLING's port, a solid box (roof, two sides, a framed mouth and a dark tunnel back) is built round the belt end and the
    // coupling, reaching into the machine's wall, tinted like the machine (SocketTint): the belt looks like it runs straight into the machine. The coupling's
    // own flange / collar are hidden meanwhile (its flow arrow stays, over the roof); they come back when the belt or the shroud goes.

    private struct Shroud { public GameObject root; public PixelCoupling coupling; public string key; }
    private Shroud shroudA, shroudB;

    private void RefreshShrouds()
    {
        if (ghostMode) return;
        UpdateShroud(ref shroudA, a);
        UpdateShroud(ref shroudB, b);
    }

    private void UpdateShroud(ref Shroud sh, Vector3 end)
    {
        PixelCoupling found = null;
        float best = (0.6f * unit) * (0.6f * unit);
        foreach (PixelCoupling c in PixelCoupling.All)
        {
            if (c == null || c.Device == null || (c.Device is Object o && o == null)) continue;
            Vector3 d = c.PortWorld - end;
            if (Mathf.Abs(d.y) > 0.6f * unit) continue;
            d.y = 0f;
            if (d.sqrMagnitude < best) { best = d.sqrMagnitude; found = c; }
        }
        string key = found == null ? null : found.PortWorld.ToString("F2") + found.FacingWorld.ToString("F2") + width.ToString("F2") + lanesBuilt;
        if (key == sh.key && (found == null || sh.root != null)) return;
        if (sh.root != null) Destroy(sh.root);
        ShowCoupling(sh, true);
        sh = new Shroud { key = key, coupling = found };
        if (found == null) return;
        sh.root = BuildShroud(found);
        ShowCoupling(sh, false);
    }

    /// <summary>Shows / hides a coupling's flange and collar (not its flow arrow) while a shroud covers it.</summary>
    private static void ShowCoupling(Shroud sh, bool show)
    {
        if (sh.coupling == null) return;
        foreach (Renderer r in sh.coupling.GetComponentsInChildren<Renderer>(true))
            if (r != null && !r.name.StartsWith("Coupling Arrow")) r.enabled = show;
    }

    private GameObject BuildShroud(PixelCoupling c)
    {
        Vector3 p = c.PortWorld, f = c.FacingWorld;
        f.y = 0f; f = f.sqrMagnitude > 1e-6f ? f.normalized : Vector3.forward;
        Color steel = new Color(0.55f, 0.58f, 0.64f, 1f), dark = new Color(0.06f, 0.06f, 0.07f, 1f);
        Color body = Color.Lerp(steel, c.Device.SocketTint, 0.6f), trim = Color.Lerp(body, Color.black, 0.35f);
        float back = 0.45f * unit, front = 0.7f * unit, len = back + front;   // (from inside the machine's wall out over the belt end)
        float inner = width + 2f * 0.13f * unit + 0.1f * unit, t = 0.12f * unit, hgt = 1.25f * unit;
        GameObject root = new GameObject("Coupling Shroud");
        root.transform.SetParent(transform, false);
        root.transform.SetPositionAndRotation(p + f * ((front - back) * 0.5f), Quaternion.LookRotation(f, Vector3.up));   // (its +z points out of the machine)
        PixelFactoryKit k = new PixelFactoryKit(clicker, false, true);   // (shared materials)
        Transform r = root.transform;
        k.Box("Shroud Roof", r, new Vector3(0f, hgt + t * 0.5f, 0f), new Vector3(inner + 2f * t, t, len), body, default, false, 0.4f, 0.5f);
        for (int s = -1; s <= 1; s += 2)
            k.Box("Shroud Side", r, new Vector3(s * (inner + t) * 0.5f, hgt * 0.5f, 0f), new Vector3(t, hgt + t, len), body, default, false, 0.4f, 0.5f);
        // The framed mouth over the belt (a thicker darker rim) and a dark tunnel back where the belt goes into the machine.
        float z = len * 0.5f;
        k.Box("Shroud Lip Top", r, new Vector3(0f, hgt + t * 0.5f, z - t), new Vector3(inner + 2.6f * t, t * 1.6f, t * 2f), trim, default, false, 0.6f, 0.5f);
        for (int s = -1; s <= 1; s += 2)
            k.Box("Shroud Lip Side", r, new Vector3(s * (inner + t) * 0.5f, hgt * 0.5f, z - t), new Vector3(t * 1.6f, hgt + t * 1.6f, t * 2f), trim, default, false, 0.6f, 0.5f);
        k.Box("Shroud Tunnel", r, new Vector3(0f, hgt * 0.5f, -len * 0.5f + t * 0.5f), new Vector3(inner, hgt, t), dark, default, false, 0f, 0.1f);
        k.Box("Shroud Floor", r, new Vector3(0f, 0.02f * unit, -back * 0.5f), new Vector3(inner, 0.04f * unit, len * 0.6f), dark, default, false, 0.1f, 0.2f);
        PixelDeviceModels.Dress(clicker, root, "ConveyorShroud", false, 1f, body, Vector3.one * (unit / 0.5f));
        return root;
    }

    // ---------------- arrow colour (2026-10-19): yellow running the way it was laid, light blue once reversed ----------------

    private static readonly Color ReversedArrowColor = new Color(0.35f, 0.85f, 1f, 1f);
    private readonly List<Renderer> arrowRenderers = new List<Renderer>();
    private Material arrowForward, arrowReversed;

    private void PaintArrows()
    {
        Material m = reversed ? arrowReversed : arrowForward;
        if (m == null) return;
        foreach (Renderer r in arrowRenderers) if (r != null) r.sharedMaterial = m;
    }

    // ---------------- corner trims (2026-10-19) ----------------
    // At a corner the two belts overlap on the INSIDE of the turn: the inner rail / frame / trim of each would run across the other belt. The corner
    // joint (PixelConveyorJoint) tells each belt how far to cut them back at that end (SetTrim) and the end roller there is hidden; the chevrons stop short.

    private float trimMin, trimMax;          // how far the inner side is cut back at the a end (belt-local -z) / the b end (+z)
    private int trimMinSide, trimMaxSide;    // which side is the inner one at that end (belt-local x sign; 0 = no trim)
    private struct TrimPart { public Transform t; public Vector3 pos, scale; public int side, end; public bool stretch; }   // end: -1 a end, +1 b end, 0 along
    private readonly List<TrimPart> trimParts = new List<TrimPart>();

    /// <summary>The belt this one's b-end corner trimmed, and whether at its b end (cleared again when the corner goes).</summary>
    public PixelConveyor TrimmedPartner { get; set; }
    public bool TrimmedPartnerAtB { get; set; }

    /// <summary>
    /// The belt this one meets at its b END (geometry, not flow: a reversed piece keeps its corners): another belt with an end at the same point and
    /// height. The corner belongs to this belt when the partner meets it with its a end (or, two b ends, to the older one). Null = none / not ours.
    /// </summary>
    public PixelConveyor CornerPartner(out bool partnerAtB)
    {
        partnerAtB = false;
        if (ghostMode) return null;
        PixelConveyor best = null;
        float bestD = (unit * 0.45f) * (unit * 0.45f);
        foreach (PixelConveyor c in all)
        {
            if (c == null || c == this || c.ghostMode) continue;
            for (int e = 0; e < 2; e++)
            {
                Vector3 p = e == 0 ? c.a : c.b;
                float d = (new Vector3(p.x, b.y, p.z) - b).sqrMagnitude;
                if (d >= bestD || Mathf.Abs(p.y - b.y) > unit * 0.45f) continue;
                if (e == 1 && PixelObjectId.Of(c) > PixelObjectId.Of(this)) continue;   // (two b ends meeting: the corner is the other belt's)
                bestD = d; best = c; partnerAtB = e == 1;
            }
        }
        return best;
    }

    private void RecordTrimParts()
    {
        trimParts.Clear();
        for (int i = 0; i < transform.childCount; i++)
        {
            Transform c = transform.GetChild(i);
            string n = c.name;
            bool stretch = n == "Rail L" || n == "Rail R" || n == "Frame" || n == "Trim";
            bool bolt = n == "Bolt", roller = n == "Roller A" || n == "Roller B" || n == "Roller Cap";
            if (!stretch && !bolt && !roller) continue;
            int side = Mathf.Abs(c.localPosition.x) < 0.001f ? 0 : (c.localPosition.x > 0f ? 1 : -1);
            int end = roller ? (c.localPosition.z > 0f ? 1 : -1) : 0;
            trimParts.Add(new TrimPart { t = c, pos = c.localPosition, scale = c.localScale, side = side, end = end, stretch = stretch });
        }
    }

    /// <summary>Cuts the inner side back at the b end (atB) or the a end: 'innerWorld' = the inside of the turn (world, flat), 'amount' = how far. 0 clears it.</summary>
    public void SetTrim(bool atB, Vector3 innerWorld, float amount)
    {
        bool maxEnd = atB;   // (the b end is belt-local +z, whichever way the belt runs)
        int side = amount <= 0f ? 0 : (Vector3.Dot(innerWorld, transform.right) >= 0f ? 1 : -1);
        amount = Mathf.Clamp(amount, 0f, length * 0.9f);
        if (maxEnd) { if (trimMax == amount && trimMaxSide == side) return; trimMax = amount; trimMaxSide = side; }
        else { if (trimMin == amount && trimMinSide == side) return; trimMin = amount; trimMinSide = side; }
        ApplyTrims();
        PlaceRibs();
    }

    private void ApplyTrims()
    {
        foreach (TrimPart p in trimParts)
        {
            if (p.t == null) continue;
            if (p.end != 0)   // a roller (or its caps) at a cut end: hidden, it would sit across the other belt
            {
                bool cut = p.end < 0 ? trimMinSide != 0 : trimMaxSide != 0;
                if (p.t.gameObject.activeSelf == cut) p.t.gameObject.SetActive(!cut);
                continue;
            }
            float lo = -length * 0.5f - 1f, hi = length * 0.5f + 1f;   // (where this side may reach)
            if (p.side != 0 && trimMinSide == p.side) lo = -length * 0.5f + trimMin;
            if (p.side != 0 && trimMaxSide == p.side) hi = length * 0.5f - trimMax;
            if (p.stretch)
            {
                float z0 = Mathf.Max(p.pos.z - p.scale.z * 0.5f, lo), z1 = Mathf.Min(p.pos.z + p.scale.z * 0.5f, hi);
                bool show = z1 - z0 > 0.01f * unit;
                if (p.t.gameObject.activeSelf != show) p.t.gameObject.SetActive(show);
                if (!show) continue;
                p.t.localScale = new Vector3(p.scale.x, p.scale.y, z1 - z0);
                p.t.localPosition = new Vector3(p.pos.x, p.pos.y, (z0 + z1) * 0.5f);
            }
            else
            {
                bool show = p.pos.z > lo && p.pos.z < hi;   // (a bolt past the cut is hidden)
                if (p.t.gameObject.activeSelf != show) p.t.gameObject.SetActive(show);
            }
        }
    }

    /// <summary>
    /// Placing: why a belt from 'from' to 'to' can't go there (null = it can): it would turn more sharply than MaxTurnDegrees against a belt ending at
    /// 'from' or a belt starting at 'to'.
    /// </summary>
    public static string TurnProblem(Vector3 from, Vector3 to)
    {
        Vector3 d = to - from; d.y = 0f;
        if (d.sqrMagnitude < 1e-6f) return null;
        d.Normalize();
        float max = PixelConveyorSystem.MaxTurnDegrees;
        foreach (PixelConveyor c in all)
        {
            if (c == null || c.ghostMode) continue;
            float r = Mathf.Max(c.unit * 0.45f, c.Width);   // (anything starting / ending this near a belt end counts as meeting it)
            Vector3 e = c.ExitPoint, s = c.StartPoint;
            if (Flat(e - from) < r && Mathf.Abs(e.y - from.y) < r && Vector3.Angle(c.Direction, d) > max) return "Too sharp a turn (more than " + Mathf.RoundToInt(max) + " degrees)";
            if (Flat(s - to) < r && Mathf.Abs(s.y - to.y) < r && Vector3.Angle(d, c.Direction) > max) return "Too sharp a turn (more than " + Mathf.RoundToInt(max) + " degrees)";
        }
        return null;
    }

    private static float Flat(Vector3 v) { v.y = 0f; return v.magnitude; }

    /// <summary>Why a new belt from 'from' to 'to' can't be placed (null = it can): too sharp a turn, or it would OVERLAP a belt already there.</summary>
    public static string PlaceProblem(Vector3 from, Vector3 to)
    {
        string turn = TurnProblem(from, to);
        if (turn != null) return turn + " - pick a gentler angle";
        return OverlapProblem(from, to);
    }

    /// <summary>
    /// (2026-10-24) A new belt may not lie over or cross a belt already there at the same height. Both belts are seen from above as strips (their
    /// widths); each strip's ends are trimmed by the two half widths so belts may still MEET end to end, at corners (the turn limit keeps those at
    /// 60 degrees or more) and at a Combiner's side inlet. A belt high enough above / below the other (a bridge) is fine.
    /// </summary>
    public static string OverlapProblem(Vector3 from, Vector3 to)
    {
        PixelClicker c = PixelFind.Cached<PixelClicker>();
        float unit = Mathf.Max(0.05f, c != null ? c.OldPixelWorldSize : 0.5f);
        float newWidth = (1.35f + (LaneCount - 1) * 1.1f) * unit;
        float clearance = 1.0f * unit;   // (how far apart in height two belts must be to pass over one another)
        foreach (PixelConveyor other in all)
        {
            if (other == null || other.ghostMode || !other.gameObject.activeInHierarchy) continue;
            float trim = (newWidth + other.Width) * 0.5f;
            if (!Trim(from, to, trim, out Vector3 p0, out Vector3 p1)) continue;           // (too short to cross anything)
            if (!Trim(other.a, other.b, trim, out Vector3 q0, out Vector3 q1)) continue;
            ClosestOnSegments(p0, p1, q0, q1, out float sp, out float sq);
            Vector3 pp = Vector3.Lerp(p0, p1, sp), qq = Vector3.Lerp(q0, q1, sq);
            if (Flat(pp - qq) >= trim - 0.05f * unit) continue;
            if (Mathf.Abs(pp.y - qq.y) >= clearance) continue;
            return "Belts can't overlap - leave a gap or join them end to end";
        }
        return null;
    }

    /// <summary>The segment a-b with 'by' taken off each end (seen from above); false when nothing is left.</summary>
    private static bool Trim(Vector3 a, Vector3 b, float by, out Vector3 t0, out Vector3 t1)
    {
        t0 = a; t1 = b;
        float len = Flat(b - a);
        if (len <= by * 2f) return false;
        float f = by / len;
        t0 = Vector3.Lerp(a, b, f);
        t1 = Vector3.Lerp(a, b, 1f - f);
        return true;
    }

    /// <summary>The closest points of two segments seen from above (XZ), as fractions along each.</summary>
    private static void ClosestOnSegments(Vector3 p0, Vector3 p1, Vector3 q0, Vector3 q1, out float s, out float t)
    {
        Vector2 P = new Vector2(p0.x, p0.z), d1 = new Vector2(p1.x - p0.x, p1.z - p0.z);
        Vector2 Q = new Vector2(q0.x, q0.z), d2 = new Vector2(q1.x - q0.x, q1.z - q0.z);
        Vector2 r = P - Q;
        float a = Vector2.Dot(d1, d1), e = Vector2.Dot(d2, d2), f = Vector2.Dot(d2, r);
        float cc = Vector2.Dot(d1, r), b = Vector2.Dot(d1, d2), denom = a * e - b * b;
        s = denom > 1e-8f ? Mathf.Clamp01((b * f - cc * e) / denom) : 0f;
        t = e > 1e-8f ? (b * s + f) / e : 0f;
        if (t < 0f) { t = 0f; s = a > 1e-8f ? Mathf.Clamp01(-cc / a) : 0f; }
        else if (t > 1f) { t = 1f; s = a > 1e-8f ? Mathf.Clamp01((b - cc) / a) : 0f; }
    }

    /// <summary>Posts under a raised belt, from the floor up to the belt's underside: at both ends and every few cube widths between (they stay upright however the belt slopes).</summary>
    private void BuildSupports(PixelFactoryKit k, Color steel)
    {
        float floorY = FloorY(clicker);
        Vector3 flat = b - a; flat.y = 0f;
        if (hLength < 0.01f) return;
        flat /= hLength;
        int posts = Mathf.Max(2, Mathf.CeilToInt(hLength / (5f * unit)) + 1);
        GameObject holder = new GameObject("Supports");
        holder.transform.SetParent(transform, false);
        holder.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);   // (so the posts below are placed in world coordinates)
        for (int i = 0; i < posts; i++)
        {
            float t = hLength * i / (posts - 1);
            Vector3 p = a + flat * t;
            float under = a.y + (b.y - a.y) * (t / hLength) - 0.02f * unit;   // the belt's underside
            float h = under - floorY;
            if (h < 0.3f * unit) continue;
            k.Box("Post", holder.transform, new Vector3(p.x, floorY + h * 0.5f, p.z), new Vector3(0.14f * unit, h, 0.14f * unit), steel, default, false, 0.7f, 0.5f);
            k.Box("Foot", holder.transform, new Vector3(p.x, floorY + 0.02f * unit, p.z), new Vector3(0.45f * unit, 0.04f * unit, 0.45f * unit), steel, default, false, 0.7f, 0.5f);
        }
    }

    private void PlaceRibs()
    {
        if (ribsRoot == null || ribs.Count == 0) return;
        ribsRoot.localRotation = reversed ? Quaternion.Euler(0f, 180f, 0f) : Quaternion.identity;
        for (int i = 0; i < ribs.Count; i++)
        {
            float t = Mathf.Repeat(ribOffset + i * ribSpacing, ribs.Count * ribSpacing);
            float z = -length * 0.5f + t;
            if (z > length * 0.5f) z -= ribs.Count * ribSpacing;
            float zb = reversed ? -z : z;   // (where it is along the BELT: the holder is turned round on a reversed belt, so its +z runs the belt's -z)
            bool visible = zb > -length * 0.5f + 0.05f * unit + (trimMinSide != 0 ? trimMin : 0f) && zb < length * 0.5f - 0.05f * unit - (trimMaxSide != 0 ? trimMax : 0f);   // (not over the next belt at a corner)
            ribs[i].gameObject.SetActive(visible);
            ribs[i].localPosition = new Vector3(0f, 0f, z);   // (2026-10-20: it used to be mirrored here too, so a reversed belt's chevrons still ran the old way)
        }
    }

    private string jointKey;
    private GameObject joint;
    private float nextJointCheck;

    private void Update()
    {
        if (ghostMode) return;
        ribOffset += Time.deltaTime * Speed;
        PlaceRibs();
        if (Time.time >= nextJointCheck) { nextJointCheck = Time.time + 0.5f + Random.value * 0.1f; PixelConveyorJoint.Refresh(this, clicker, ref jointKey, ref joint); RefreshShrouds(); RefreshSpillMarker(); }
    }

    // ---------------- end state (2026-10-20): why a line stops or spills ----------------
    // The rider system notes what happened at this belt's END (PixelConveyorSystem: NoteSpilled / NoteWaiting). The belt panel shows it as one status line
    // (EndStatus), and a small red ring floats over an end that has thrown husks off in the last few seconds (RefreshSpillMarker, every half second).

    private const float RecentSeconds = 4f;
    private float lastSpillTime = -100f, lastWaitTime = -100f, lastHandTime = -100f;
    private PixelWorldRing spillMarker;

    /// <summary>A rider was thrown off this belt's end (nothing there to take it).</summary>
    public void NoteSpilled() { lastSpillTime = Time.time; }
    /// <summary>A rider is waiting at this belt's end (the machine there is full or busy).</summary>
    public void NoteWaiting() { lastWaitTime = Time.time; }
    /// <summary>A rider was handed into a machine at this belt's end (a coupling, or a machine that catches husks near it like the Elevator).</summary>
    public void NoteHandedIn() { lastHandTime = Time.time; }

    private void RefreshSpillMarker()
    {
        bool show = Time.time - lastSpillTime < RecentSeconds && FindNext() == null;
        if (!show) { if (spillMarker != null) spillMarker.Set(-1f, Color.red); return; }
        Vector3 local = transform.InverseTransformPoint(ExitPoint) + Vector3.up * (height + 0.9f * unit);
        if (spillMarker == null) spillMarker = PixelWorldRing.Attach(transform, local, 0.22f * unit, SpillColor);
        else spillMarker.transform.localPosition = local;
        spillMarker.Set(1f, SpillColor);
    }

    private static readonly Color SpillColor = new Color(1f, 0.35f, 0.3f, 1f);

    /// <summary>
    /// What happens at this belt's END, in words (the belt panel), or null when it hands on to the next belt: stopped by a lever, waiting for a full or busy
    /// machine, feeding a machine, spilling (nothing attached), or a belt that looks joined but isn't (another height, head-on).
    /// </summary>
    public string EndStatus()
    {
        if (ghostMode) return null;
        if (Halted) return "Stopped by a Control Lever";
        if (FindNext() != null) return null;
        Vector3 exit = ExitPoint;
        if (Time.time - lastWaitTime < 1f) return "Waiting: the machine at its end is full or busy";
        if (Time.time - lastHandTime < RecentSeconds || PixelCouplings.IntakeAt(exit, unit) != null) return "Feeds the machine at its end";
        foreach (PixelConveyor c in all)
        {
            if (c == null || c == this || c.ghostMode) continue;
            Vector3 sp = c.StartPoint;
            if (Flat(sp - exit) > unit * 1.2f) continue;
            if (Mathf.Abs(sp.y - exit.y) > unit * 0.45f) return "End: the next belt is at another height - husks fall off here";
            if (Vector3.Dot(c.Direction, Direction) < -0.5f) return "End: the next belt runs head-on into this one - husks fall off here";
            return "End: not joined to the next belt (move the end closer) - husks fall off here";
        }
        return Time.time - lastSpillTime < RecentSeconds ? "End: spilling (nothing attached)" : "End: nothing attached - husks fall off here";
    }

    /// <summary>Right click: the belt runs the other way.</summary>
    public void Flip()
    {
        reversed = !reversed;
        PixelConveyorSystem.OnFlipped(this);   // riders turn round with it
        PaintArrows();   // (its corners stay: they follow where the belts meet, not which way they run)
        PlaceRibs();
        PixelAudio.Play("device_place", 1.3f);
    }

    // ---------------- carrying (called by PixelConveyorSystem.FixedUpdate) ----------------

    /// <summary>Is this world point standing on the belt (inside its footprint, just above the slab)?</summary>
    public bool Carries(Vector3 world)
    {
        Vector3 l = transform.InverseTransformPoint(world);
        return Mathf.Abs(l.x) < width * 0.5f && Mathf.Abs(l.z) < length * 0.5f + 0.1f * unit && l.y > height - 0.1f * unit && l.y < height + 1.1f * unit;
    }

    /// <summary>Is this world point (the player's feet) on the belt, with a little give at the sides (the rails)? 'lateral' = how far off the centre line it is (+ = to the right of the travel direction).</summary>
    public bool CarriesPlayer(Vector3 feet, out float lateral)
    {
        Vector3 l = transform.InverseTransformPoint(feet);
        lateral = Vector3.Dot(feet - transform.position, Vector3.Cross(Vector3.up, Direction));
        return Mathf.Abs(l.x) < width * 0.5f + 0.2f * unit && Mathf.Abs(l.z) < length * 0.5f && l.y > -0.05f * unit && l.y < height + 0.35f * unit;
    }

    // ---------------- saving (PixelFeatureTester) ----------------

    [System.Serializable]
    private class Save
    {
        public Vector3 a, b;
        public bool reversed;
        public float customSpeed = -1f;
        public int lanes;   // the belt panel's size choice (0 = as wide as allowed)
        public List<PixelConveyorSystem.RiderSave> riders = new List<PixelConveyorSystem.RiderSave>();
    }

    /// <summary>The belt's shape, direction, custom speed and the pixels riding it (where along the belt each is).</summary>
    public static string ExportState(GameObject root)
    {
        PixelConveyor belt = root != null ? root.GetComponent<PixelConveyor>() : null;
        if (belt == null) return null;
        Save s = new Save { a = belt.a, b = belt.b, reversed = belt.reversed, customSpeed = belt.customSpeedCubes, lanes = belt.customLanes };
        s.riders = PixelConveyorSystem.ExportRiders(belt);
        return JsonUtility.ToJson(s);
    }

    public static GameObject ImportState(PixelClicker c, string json)
    {
        Save s = JsonUtility.FromJson<Save>(json);
        if (s == null) return null;
        GameObject root = Place(c, s.a, s.b);
        if (root == null) return null;
        PixelConveyor belt = root.GetComponent<PixelConveyor>();
        if (s.reversed) { belt.reversed = true; belt.PlaceRibs(); belt.PaintArrows(); }   // (the arrows' reversed colour too)
        belt.customSpeedCubes = s.customSpeed;
        if (s.lanes > 0) belt.SetLanes(s.lanes);
        if (s.riders != null) foreach (PixelConveyorSystem.RiderSave r in s.riders) PixelConveyorSystem.ImportRider(belt, r);
        return root;
    }

    /// <summary>First person: where a carried cube would sit if put down on this belt (centred on the line, bottom on the belt). False if it is not over the belt.</summary>
    public bool TrySnapPlace(Vector3 held, float halfHeight, out Vector3 position, out float gap)
    {
        position = held; gap = float.MaxValue;
        if (ghostMode) return false;
        Vector3 l = transform.InverseTransformPoint(held);
        if (Mathf.Abs(l.x) > width * 0.5f + 0.2f * unit || Mathf.Abs(l.z) > length * 0.5f || l.y < height - 0.3f * unit || l.y > height + 3.2f * unit) return false;
        float targetY = height + halfHeight;
        position = transform.TransformPoint(new Vector3(0f, targetY, l.z));
        gap = Mathf.Abs(l.y - targetY);
        return true;
    }

    public static IReadOnlyList<PixelConveyor> All => all;

    // ---------------- selection (Dev Hub tester: several belts edited together) ----------------

    private bool selected;
    public bool Selected => selected;

    /// <summary>Shows or hides the teal selection glow round the belt.</summary>
    public void SetSelected(bool on)
    {
        selected = on;
        ApplySelection();
    }

    private bool highlighted, highlightRed;

    /// <summary>Shows or hides the warm glow round the belt: the section the belt panel is editing (PixelConveyorPanel); 'removing' = a RED glow instead
    /// (the piece a Remove button would take away, while the pointer is on it).</summary>
    public void SetHighlight(bool on, bool removing = false)
    {
        if (!on) removing = false;
        if (on == highlighted && removing == highlightRed) return;
        highlighted = on;
        highlightRed = removing;
        for (int i = transform.childCount - 1; i >= 0; i--)
        {
            Transform child = transform.GetChild(i);
            if (child.name == "Panel Highlight") { child.gameObject.SetActive(false); Destroy(child.gameObject); }
        }
        if (!on || ghostMode) return;
        PixelFactoryKit k = new PixelFactoryKit(clicker, true, true);
        k.alpha = 0.45f;
        k.Box("Panel Highlight", transform, new Vector3(0f, height * 0.5f + 0.1f * unit, 0f), new Vector3(width + 0.6f * unit, height + 0.55f * unit, length + 0.2f * unit), removing ? new Color(1f, 0.2f, 0.15f, 1f) : new Color(1f, 0.8f, 0.25f, 1f));
    }

    private void ApplySelection()
    {
        for (int i = transform.childCount - 1; i >= 0; i--)
        {
            Transform child = transform.GetChild(i);
            if (child.name == "Selection") { child.gameObject.SetActive(false); Destroy(child.gameObject); }
        }
        if (!selected || ghostMode) return;
        PixelFactoryKit k = new PixelFactoryKit(clicker, true, true);
        k.alpha = 0.4f;
        k.Box("Selection", transform, new Vector3(0f, height * 0.5f + 0.1f * unit, 0f), new Vector3(width + 0.5f * unit, height + 0.45f * unit, length + 0.3f * unit), new Color(0.2f, 0.9f, 1f, 1f));
    }
}

/// <summary>One place that captures, carries, hands on and ejects the pixels riding every belt (physics step), and turns a belt round when it is right-clicked.</summary>
public class PixelConveyorSystem : MonoBehaviour
{
    private sealed class Rider
    {
        public Rigidbody rb;
        public PixelConveyor belt;
        public float s;
        public float half;     // half the pixel's height (it rides with its bottom on the belt)
        public int lane;       // which lane of a wide belt it rides in
    }

    [Header("Player on a belt (first person)")]
    [Header("Placing")]
    [Range(30f, 180f)]
    [Tooltip("The sharpest turn allowed between two chained belts, in degrees (120 = the belts must meet at 60 degrees or more; 90 = square corners at most). A sharper piece can't be placed. Above 120 the belts no longer chain (FindNext treats it as head-on), so keep it at 120 or less.")]
    [SerializeField] private float maxTurnDegrees = 120f;

    /// <summary>The sharpest turn allowed between chained belts (degrees).</summary>
    public static float MaxTurnDegrees => Mathf.Min(120f, system != null ? system.maxTurnDegrees : 120f);   // (never above 120: sharper belts would not chain into a smooth corner)

    [Min(0f)]
    [Tooltip("How strongly a belt carries the player, as a fraction of the belt's speed (1 = the belt's own speed). 0 = the coded default (1).")]
    [SerializeField] private float playerPull = 0f;

    [Min(0f)]
    [Tooltip("The soft magnet that draws the player to the belt's middle line, in cube widths per second at most. Walking out is always stronger. 0 = the coded default (0.9).")]
    [SerializeField] private float playerMagnet = 0f;

    /// <summary>Is there room to put a pixel on the start of this belt (no rider within a gap of the drop spot, no loose pixel lying there)? The Funnel waits when it is false.</summary>
    public static bool StartHasRoom(PixelConveyor belt)
    {
        if (system == null || belt == null) return true;
        float u = belt.Unit, oldSize = system.clicker != null ? system.clicker.OldPixelWorldSize : u;
        Vector3 over = belt.PointAt(0.6f * oldSize);
        int lane = belt.NearestLane(over);
        if (!system.RoomAt(belt, 0.6f * oldSize, lane)) return false;
        if (system.clicker != null)
        {
            Vector3 drop = new Vector3(over.x, over.y + belt.SurfaceHeight + oldSize * 0.7f, over.z);
            foreach (Rigidbody rb in system.clicker.OldPixels)
                if (rb != null && !rb.isKinematic && (rb.position - drop).sqrMagnitude < (0.9f * u) * (0.9f * u)) return false;
        }
        return true;
    }

    private PixelClicker clicker;
    private static PixelConveyorSystem system;
    private readonly List<Rider> riders = new List<Rider>();

    /// <summary>How many husks ride this belt right now (the belt panel).</summary>
    public static int RidersOn(PixelConveyor belt)
    {
        if (system == null || belt == null) return 0;
        int n = 0;
        foreach (Rider r in system.riders) if (r.belt == belt) n++;
        return n;
    }
    private readonly HashSet<Rigidbody> riding = new HashSet<Rigidbody>();

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void ResetSystem()
    {
        system = null; editorOpen = false;
        PixelStatics.ResetOnRestart(OnSceneUnloaded);   // restart-reset-not-progress: the belt speed window being open
    }

    // (Restart reloads the scene: a speed window left open would keep editorOpen on and stop belt clicks in the new game)
    private static void OnSceneUnloaded() { editorOpen = false; }

    public static void Ensure(PixelClicker c) { if (system == null) { GameObject go = new GameObject("Conveyor System"); system = go.AddComponent<PixelConveyorSystem>(); system.clicker = c; } }

    [System.Serializable]
    public class RiderSave { public string type; public double amount; public float s; public int lane; }

    /// <summary>Is this old pixel locked onto a belt right now (it is saved with the belt, not with the loose old pixels)?</summary>
    public static bool IsRiding(Rigidbody rb) => system != null && rb != null && system.riding.Contains(rb);

    public static List<RiderSave> ExportRiders(PixelConveyor belt)
    {
        List<RiderSave> list = new List<RiderSave>();
        if (system == null || system.clicker == null) return list;
        foreach (Rider r in system.riders)
        {
            if (r.belt != belt || r.rb == null) continue;
            OldPixelInfo info = PixelHuskQuery.Get(r.rb).info;
            if (info == null || !system.clicker.IsValidTierIndex(info.tierIndex)) continue;
            list.Add(new RiderSave { type = system.clicker.Tiers[info.tierIndex].type.ToString(), amount = info.amount, s = r.s, lane = r.lane });
        }
        return list;
    }

    /// <summary>
    /// MERGES a husk onto a belt at distance s (the Conveyor Combiner): locked on in the middle lane if there is room there (no rider within a gap).
    /// False = no room right now (try again later).
    /// </summary>
    public static bool TryMerge(PixelConveyor belt, Rigidbody rb, float s)
    {
        if (system == null || belt == null || rb == null || system.riding.Contains(rb)) return false;
        s = Mathf.Clamp(s, 0f, belt.Length);
        int lane = belt.Lanes / 2;
        if (!system.RoomAt(belt, s, lane)) return false;
        float half = system.clicker != null ? system.clicker.OldPixelWorldSize * 0.5f : belt.Unit * 0.5f;
        rb.isKinematic = false;
        rb.position = belt.LanePointAt(lane, s) + Vector3.up * (belt.SurfaceHeight + half);
        system.Capture(rb, belt, s, lane);
        return true;
    }

    /// <summary>A saved rider goes back on the belt at its place (the pixel is made again and locked on).</summary>
    public static void ImportRider(PixelConveyor belt, RiderSave save)
    {
        if (system == null || system.clicker == null || save == null || belt == null) return;
        PixelClicker c = system.clicker;
        if (!System.Enum.TryParse(save.type, out PixelClicker.PixelType type)) return;
        int tier = c.IndexOf(type);
        if (tier < 0) return;
        float s = Mathf.Clamp(save.s, 0f, belt.Length);
        int lane = Mathf.Clamp(save.lane, 0, belt.Lanes - 1);
        Vector3 p = belt.LanePointAt(lane, s) + Vector3.up * (belt.SurfaceHeight + belt.Unit * 0.5f);
        Rigidbody rb = c.SpawnStoredHusk(tier, save.amount, p, Vector3.zero);
        if (rb == null) return;
        OldPixelPopIn pop = rb.GetComponent<OldPixelPopIn>();
        if (pop != null) pop.Finish();
        system.Capture(rb, belt, s, lane);
    }

    /// <summary>A belt was reversed: its riders now travel the other way (their distance along it is mirrored).</summary>
    public static void OnFlipped(PixelConveyor belt)
    {
        if (system == null) return;
        foreach (Rider r in system.riders) if (r.belt == belt) r.s = Mathf.Clamp(belt.Length - r.s, 0f, belt.Length);
    }


    private bool Eligible(Rigidbody rb)
    {
        if (rb == null || rb.isKinematic || riding.Contains(rb) || PixelAttachment.IsAttached(rb) || clicker.IsFlyingPixel(rb)) return false;
        OldPixelInfo info = PixelHuskQuery.Get(rb).info;
        if (info != null && info.heldByPlayer) return false;
        OldPixelDespawn despawn = PixelHuskQuery.Get(rb).despawn;
        if (despawn != null && (despawn.IsDespawning || despawn.Held)) return false;
        return true;
    }

    /// <summary>Is there room for another pixel at distance s on this belt (no rider closer than a gap)?</summary>
    private bool RoomAt(PixelConveyor belt, float s, int lane, Rider ignore = null)
    {
        float gap = belt.Unit * 1.1f;
        foreach (Rider r in riders) if (r != ignore && r.belt == belt && r.lane == lane && Mathf.Abs(r.s - s) < gap) return false;
        return true;
    }

    private void Capture(Rigidbody rb, PixelConveyor belt, float s, int lane)
    {
        PixelBody.Steer(rb, Vector3.zero, true);
        rb.isKinematic = true;
        float half = PixelAttachment.HalfExtents(rb, belt.Unit).y;
        riders.Add(new Rider { rb = rb, belt = belt, s = Mathf.Clamp(s, 0f, belt.Length), half = half, lane = Mathf.Clamp(lane, 0, belt.Lanes - 1) });
        riding.Add(rb);
    }

    private void Release(Rider r, bool eject)
    {
        riding.Remove(r.rb);
        if (r.rb == null) return;
        r.rb.isKinematic = false;
        if (eject && r.belt != null) PixelBody.Steer(r.rb, r.belt.Direction * r.belt.Speed * 1.15f + Vector3.up * (r.belt.Unit * 0.5f + r.belt.SlopeUp * r.belt.Speed), true);
        else PixelBody.Steer(r.rb, Vector3.zero, true);
    }

    private void FixedUpdate()
    {
        if (clicker == null) return;
        IReadOnlyList<PixelConveyor> belts = PixelConveyor.All;

        // 1. Capture: a pixel that has landed on a belt (with room at its place) is locked onto it.
        if (belts.Count > 0)
        {
            var list = clicker.OldPixels;
            for (int i = 0; i < list.Count; i++)
            {
                Rigidbody rb = list[i];
                if (!Eligible(rb)) continue;
                Vector3 c = rb.worldCenterOfMass;
                for (int j = 0; j < belts.Count; j++)
                {
                    PixelConveyor belt = belts[j];
                    if (belt == null || belt.IsGhost || !belt.Carries(c)) continue;
                    float s = belt.Along(c);
                    int lane = belt.NearestLane(c);
                    if (RoomAt(belt, s, lane)) Capture(rb, belt, s, lane);
                    break;
                }
            }
        }

        // 2. Drop riders that went away (despawned, grabbed by the player, belt removed).
        for (int i = riders.Count - 1; i >= 0; i--)
        {
            Rider r = riders[i];
            bool gone = r.rb == null;
            OldPixelInfo info = gone ? null : PixelHuskQuery.Get(r.rb).info;
            if (gone || (info != null && info.heldByPlayer) || r.belt == null)
            {
                if (!gone && (info == null || !info.heldByPlayer)) Release(r, false);   // (a grabbed pixel is the grab's business now)
                riding.Remove(r.rb);
                riders.RemoveAt(i);
                continue;
            }
            OldPixelDespawn life = PixelHuskQuery.Get(r.rb).despawn;
            if (life != null && !life.IsDespawning) life.KeepAlive();   // a husk riding a belt never fades: its lifetime waits until it leaves the belt (2026-10-19)
        }

        // 3. Carry them: front rider first, each one keeps a gap behind the one ahead; at the end hand on or eject.
        float dt = Time.fixedDeltaTime;
        for (int i = riders.Count - 1; i >= 0; i--)
        {
            Rider r = riders[i];
            PixelConveyor belt = r.belt;
            if (r.lane >= belt.Lanes) r.lane = belt.Lanes - 1;   // (the belt was made narrower in its panel)
            float gap = belt.Unit * 1.1f;
            float limit = belt.Length;
            foreach (Rider o in riders) if (o != r && o.belt == belt && o.lane == r.lane && o.s > r.s) limit = Mathf.Min(limit, o.s - gap);
            float want = r.s + belt.RunSpeed * dt;
            if (PixelBeltSorter.TryDivert(clicker, belt, r.s, r.rb)) { riding.Remove(r.rb); riders.RemoveAt(i); continue; }   // a Belt Sorter kicked it off the side
            bool atEnd = !belt.Halted && want >= belt.Length - 0.001f && limit >= belt.Length - 0.001f;   // (a belt stopped by a Control Lever hands nothing on)
            r.s = Mathf.Clamp(Mathf.Min(want, limit), 0f, belt.Length);
            if (atEnd)
            {
                PixelConveyor next = belt.FindNext();
                if (next == null)
                {
                    // An end. An In COUPLING at the end (PixelSockets.cs) hands the pixel to its device's one hook; otherwise (none, or the device is full) it is ejected.
                    Rigidbody taken = r.rb;
                    if (PixelCouplings.HandIn(belt.ExitPoint, taken))
                    {
                        belt.NoteHandedIn();
                        riding.Remove(taken);
                        riders.RemoveAt(i);
                        continue;
                    }
                    // (2026-10-20) An In COUPLING is there but its machine refused it (full, busy, fading): the husk WAITS at the end and the ones behind
                    // queue up (riders never fade); it is handed in again next step. Only an end with nothing to hand into throws the husk off.
                    if (PixelCouplings.IntakeAt(belt.ExitPoint, belt.Unit) != null)
                    {
                        belt.NoteWaiting();
                        r.s = belt.Length;
                        Vector3 wait = belt.LanePointAt(r.lane, r.s);
                        wait.y += (belt.SurfaceHeight + r.half) * belt.LiftFactor;
                        r.rb.MovePosition(Vector3.Lerp(r.rb.position, wait, 0.55f));
                        continue;
                    }
                    riders.RemoveAt(i);
                    belt.NoteSpilled();
                    Release(r, true);      // an end: the pixel leaves the belt
                    continue;
                }
                int nextLane = next.NearestLane(belt.LanePointAt(r.lane, belt.Length));   // (the lane of the next belt nearest to where it leaves this one)
                if (RoomAt(next, 0f, nextLane, r)) { r.belt = next; r.s = 0f; r.lane = nextLane; belt = next; }
            }
            // Position: on the line, bottom on the belt surface; glides to it (a pixel that landed from above settles onto the belt).
            Vector3 p = belt.LanePointAt(r.lane, r.s);
            p.y += (belt.SurfaceHeight + r.half) * belt.LiftFactor;
            Vector3 current = r.rb.position;
            r.rb.MovePosition(Vector3.Lerp(current, p, 0.55f));
        }
    }

    /// <summary>First person: a player standing on a belt is carried along it and softly drawn to its middle line (never locked - walking out is stronger).</summary>
    private void CarryPlayer()
    {
        if (!PixelFirstPerson.TryGetPlayerPosition(out Vector3 feet)) return;
        PixelConveyor best = null;
        float bestLateral = 0f;
        foreach (PixelConveyor belt in PixelConveyor.All)
        {
            if (belt == null || belt.IsGhost || !belt.CarriesPlayer(feet, out float lat)) continue;
            if (best == null || Mathf.Abs(lat) < Mathf.Abs(bestLateral)) { best = belt; bestLateral = lat; }
        }
        if (best == null) return;
        float u = best.Unit;
        Vector3 dir = best.Direction;
        Vector3 side = Vector3.Cross(Vector3.up, dir);
        float magnetMax = u * (playerMagnet > 0f ? playerMagnet : 0.9f);
        float pull = Mathf.Clamp(-bestLateral * 3f * u, -magnetMax, magnetMax);   // towards the middle, stronger the further off
        PixelFirstPerson.PushPlayer(dir * best.RunSpeed * (playerPull > 0f ? playerPull : 1f) + side * pull);
    }

    private void Update()
    {
        if (editorOpen && PixelKeys.KeyPressed(KeyCode.Escape)) { CloseEditor(); return; }   // Esc backs out (the number box swallows the key for itself, so it is checked here too)
        if (clicker != null && PixelConveyor.All.Count > 0) CarryPlayer();
        laneCheckTimer -= Time.unscaledDeltaTime;
        if (laneCheckTimer <= 0f)
        {
            laneCheckTimer = 1f;
            int wanted = PixelConveyor.LaneCount;
            if (wanted != lanesShown) { lanesShown = wanted; foreach (PixelConveyor each in PixelConveyor.All) if (each != null) each.RefreshLanes(); }   // the Electrician's width upgrade
        }
        if (clicker == null || PixelGameMode.PauseMenuOpen || editorOpen) return;
        bool fp = PixelFirstPerson.Active;
        if (PixelClicker.ExternalClickBlock && !fp) { flipTap.Update(null); return; }
        if (fp)
        {
            if (!PixelInput.RightPressed()) return;
            if (!PixelFirstPerson.TryGetViewRay(out Ray fpRay)) return;
            PixelConveyor fpBelt = BeltUnder(fpRay, clicker.OldPixelWorldSize * 16f);
            if (fpBelt != null) OpenEditor(fpBelt);    // first person: type a custom speed
            return;
        }
        // Normal view: a quick right CLICK opens the belt panel on its section (speed, reverse, remove; PixelConveyorPanel) - holding the button deletes
        // the belt piece instead (a tester object, see PixelFeatureTester).
        if (!(PixelInput.RightPressed() || PixelInput.RightHeld() || flipTap.Pending)) return;
        Camera cam = clicker.ViewCamera;
        PixelConveyor belt = cam != null && !PixelInput.PointerOverUI() ? BeltUnder(cam.ScreenPointToRay(PixelInput.PointerPosition()), 1000f) : null;
        if (flipTap.Update(belt) && belt != null) PixelConveyorPanel.Open(belt);
    }

    private float laneCheckTimer;
    private int lanesShown = 1;
    private readonly PixelRightTap flipTap = new PixelRightTap();

    /// <summary>The belt under a ray (the cube or an old pixel in front of it wins: then null).</summary>
    private PixelConveyor BeltUnder(Ray ray, float reach)
    {
        RaycastHit[] hits = Physics.RaycastAll(ray, reach, ~0, QueryTriggerInteraction.Ignore);
        System.Array.Sort(hits, (x, y) => x.distance.CompareTo(y.distance));
        foreach (RaycastHit h in hits)
        {
            if (clicker.PixelTransform != null && h.transform.IsChildOf(clicker.PixelTransform)) return null;   // the cube's own right click comes first
            if (h.collider.GetComponentInParent<OldPixelInfo>() != null) return null;
            PixelConveyor belt = h.collider.GetComponentInParent<PixelConveyor>();
            if (belt != null) return belt;
        }
        return null;
    }

    /// <summary>A pixel being grabbed by the player leaves its belt (or other lock) and gets its physics back.</summary>
    public static void FreeRider(Rigidbody rb)
    {
        if (rb == null || !rb.isKinematic) return;
        if (system != null)
        {
            system.riding.Remove(rb);
            system.riders.RemoveAll(r => r.rb == rb);
        }
        rb.isKinematic = false;
    }

    // ---- the speed editor (first person right click on a belt) ----

    private static bool editorOpen;
    /// <summary>True while the belt speed window is open (first person gives the mouse back).</summary>
    public static bool EditorOpen => editorOpen;

    private GameObject editorRoot;
    private TMP_InputField speedInput;
    private PixelConveyor editing;
    private bool windowRegistered;

    private void OpenEditor(PixelConveyor belt)
    {
        if (editorRoot == null) BuildEditor();
        if (editorRoot == null) return;
        editing = belt;
        speedInput.text = belt.SpeedCubes.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture);
        editorRoot.SetActive(true);
        editorOpen = true;
        if (!windowRegistered) { PixelWindows.Register(this, 215, () => editorOpen, CloseEditor); windowRegistered = true; }
        speedInput.Select();
        speedInput.ActivateInputField();
    }

    private void CloseEditor()
    {
        editorOpen = false;
        editing = null;
        if (editorRoot != null) editorRoot.SetActive(false);
        if (EventSystem.current != null) EventSystem.current.SetSelectedGameObject(null);
    }

    private void ApplySpeed()
    {
        if (editing != null && float.TryParse(speedInput.text.Replace(',', '.'), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float v))
        {
            editing.SetSpeedCubes(v);
            PixelAudio.Play("device_place");
            CloseEditor();
        }
    }

    private void BuildEditor()
    {
        TMP_FontAsset font = clicker.UIFont;
        if (font == null) return;
        PixelUIKit.EnsureEventSystem();
        editorRoot = PixelUIKit.CreateCanvas("Belt Speed", 330, new Vector2(1920f, 1080f), true);   // (clickable: the buttons need a GraphicRaycaster)
        // A standard dialog (PixelUIKit.CreateWindow, no X: its own Close button below), in the theme's window colour; no grow-in (as before).
        PixelWindowParts parts = PixelUIKit.CreateWindow(font, editorRoot.transform, "Panel", "Belt speed", new Vector2(520f, 300f),
                                                         PixelUIKit.WindowKind.Fixed, null, closeButton: false, pop: false);
        GameObject panel = parts.Root;

        TMP_Text hint = PixelUIKit.CreateText(font, panel.transform, "Hint", "cube widths per second (0 stops the belt)", 20f, TextAlignmentOptions.Center, FontStyles.Italic, new Color(0.75f, 0.82f, 0.95f, 1f));
        RectTransform hr = hint.rectTransform;
        hr.anchorMin = hr.anchorMax = hr.pivot = new Vector2(0.5f, 1f);
        hr.sizeDelta = new Vector2(480f, 30f); hr.anchoredPosition = new Vector2(0f, -70f);

        speedInput = PixelUIKit.CreateInputField(font, panel.transform, "Speed Input", new Vector2(300f, 56f), new Color(0.05f, 0.06f, 0.09f, 1f), Color.white, 30f, "1.6");
        RectTransform ir = speedInput.GetComponent<RectTransform>();
        ir.anchorMin = ir.anchorMax = ir.pivot = new Vector2(0.5f, 1f);
        ir.anchoredPosition = new Vector2(0f, -120f);
        speedInput.contentType = TMP_InputField.ContentType.DecimalNumber;
        speedInput.onSubmit.AddListener(_ => ApplySpeed());
        // The speed changes AS YOU TYPE (a valid number applies at once): no Enter needed.
        speedInput.onValueChanged.AddListener(text =>
        {
            if (editing != null && float.TryParse(text.Replace(',', '.'), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float v)) editing.SetSpeedCubes(v);
        });

        Button Make(string name, string label, Vector2 pos, ButtonRole role, UnityEngine.Events.UnityAction act)
        {
            Button b = PixelUIKit.CreateButton(font, panel.transform, name, label, new Vector2(150f, 52f), role, 24f);
            RectTransform r = b.GetComponent<RectTransform>();
            r.anchorMin = r.anchorMax = r.pivot = new Vector2(0.5f, 0f);
            r.anchoredPosition = pos;
            b.onClick.AddListener(act);
            return b;
        }
        Make("Set", "Set", new Vector2(-170f, 24f), ButtonRole.Success, ApplySpeed);
        Make("Reverse", "Reverse", new Vector2(0f, 24f), ButtonRole.Neutral, () => { if (editing != null) editing.FlipPublic(); });
        Make("Close", "Close", new Vector2(170f, 24f), ButtonRole.Neutral, CloseEditor);
        editorRoot.SetActive(false);
    }

    private void Awake() => PixelHuskPool.HuskReleasing += OnHuskReleasing;

    // (PixelHuskPool: the husk is going away and may be reused - let go of it, or the belt would grab the next husk made from its object)
    private void OnHuskReleasing(Rigidbody body)
    {
        if (body == null || !riding.Remove(body)) return;
        for (int i = riders.Count - 1; i >= 0; i--) if (riders[i].rb == body) riders.RemoveAt(i);
    }

    private void OnDestroy()
    {
        PixelHuskPool.HuskReleasing -= OnHuskReleasing;
        foreach (Rider r in riders) if (r.rb != null) { r.rb.isKinematic = false; }
        riders.Clear();
        riding.Clear();
        if (system == this) system = null;
        editorOpen = false;
        if (windowRegistered) PixelWindows.Unregister(this);
        if (editorRoot != null) Destroy(editorRoot);
    }
}
