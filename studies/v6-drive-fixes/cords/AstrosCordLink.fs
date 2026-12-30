FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros V6 cord links. Put this AFTER "Astros V5 cable and pin routing", with the legs stowed.
// Each cord leaves the hub on a tangent through a new hole in the arm, hooks onto a short weak
// link in a groove on the inside face of the arm, and is clamped by one M2 screw. The screw sets
// the length. Also adds a gate to each fairlead and lips to the drum.
// Plain numbers are mm. Everything is drawn for leg 01 (x outward, z up) and turned about Z.
// Sizes match design.md and link_size.py: line 0.12, link 8.5, hook Z22.5, set at 93 deg, fly to 94.5 deg.

const HINGE = vector(28, 0, 10.5);       // hinge axis of leg 01
const FACE = 25.5;                       // inside face of the stowed arm
const HUB = 4.5;                         // bare hub radius
const DIAG = 0.70710678;                 // the cord leaves the hub 45 degrees above the hinge
const POST = vector(18.068, 1.45, 0);    // fairlead axis
const CORD_LEVEL = 5.8;                  // height of the cords on the drum

const HOLE_D = { (millimeter) : [0.8, 1.3, 1.8] } as LengthBoundSpec;
const HOLE_R = { (millimeter) : [3.9, 4.35, 4.7] } as LengthBoundSpec;
const GROOVE_W = { (millimeter) : [1, 1.6, 2.4] } as LengthBoundSpec;
const GROOVE_D = { (millimeter) : [0.6, 1.2, 1.8] } as LengthBoundSpec;
const HOOK_Z = { (millimeter) : [21, 22.5, 26] } as LengthBoundSpec;
const LINK_L = { (millimeter) : [5, 8.5, 10] } as LengthBoundSpec;
const LINE_D = { (millimeter) : [0.06, 0.12, 0.3] } as LengthBoundSpec;
const BRAID_D = { (millimeter) : [0.1, 0.2, 0.4] } as LengthBoundSpec;
const SCREW_Z = { (millimeter) : [28, 33.9, 34] } as LengthBoundSpec;
const PILOT_D = { (millimeter) : [1.2, 1.6, 2] } as LengthBoundSpec;
const PILOT_L = { (millimeter) : [2, 4, 4.2] } as LengthBoundSpec;
const HEAD_D = { (millimeter) : [3, 4, 5] } as LengthBoundSpec;
const HEAD_H = { (millimeter) : [0.8, 1.6, 1.9] } as LengthBoundSpec;
const GATE_GAP = { (millimeter) : [0.6, 0.9, 1.4] } as LengthBoundSpec;
const LIP_R = { (millimeter) : [7.6, 8, 8.4] } as LengthBoundSpec;
const SET_A = { (degree) : [80, 93, 120] } as AngleBoundSpec;
const FLY_A = { (degree) : [80, 94.5, 120] } as AngleBoundSpec;

// ---------- small helpers ----------
function rodMm(context is Context, id is Id, a, b, r) returns Query
{
    fCylinder(context, id, { "bottomCenter" : a * millimeter, "topCenter" : b * millimeter, "radius" : r * millimeter });
    return qCreatedBy(id, EntityType.BODY);
}
function blockMm(context is Context, id is Id, a, b) returns Query
{
    fCuboid(context, id, { "corner1" : a * millimeter, "corner2" : b * millimeter });
    return qCreatedBy(id, EntityType.BODY);
}
function ballMm(context is Context, id is Id, c, r) returns Query
{
    opSphere(context, id, { "center" : c * millimeter, "radius" : r * millimeter });
    return qCreatedBy(id, EntityType.BODY);
}
function uniteAll(context is Context, id is Id, parts is array)
{
    opBoolean(context, id, { "tools" : qUnion(parts), "operationType" : BooleanOperationType.UNION });
}
function cutFrom(context is Context, id is Id, target is Query, tool is Query)
{
    opBoolean(context, id, { "targets" : target, "tools" : tool, "operationType" : BooleanOperationType.SUBTRACTION });
}
function nameBody(context is Context, q is Query, title is string, tint is Color)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : title });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : tint });
}
function aboutZ(angle) returns Transform
{
    return rotationAround(line(vector(0, 0, 0) * millimeter, vector(0, 0, 1)), angle);
}
// Opening swing of leg k about its own hinge. Positive opens the leg outward and down.
function swing(k, angle) returns Transform
{
    const a = k * 120 * degree;
    const hinge = vector(HINGE[0] * cos(a), HINGE[0] * sin(a), HINGE[2]);
    return rotationAround(line(hinge * millimeter, vector(-sin(a), cos(a), 0)), angle);
}
function toStation(context is Context, id is Id, k, q is Query)
{
    opTransform(context, id, { "bodies" : q, "transform" : aboutZ(k * 120 * degree) });
}
function show(value, places) returns string
{
    return "" ~ roundToPrecision(value, places);
}
function volumeMm(context is Context, q is Query) returns number
{
    return evVolume(context, { "entities" : q }) / (millimeter * millimeter * millimeter);
}

// ---------- finding the present parts ----------
// The point is given in the leg 01 frame. Returns an array with no more than one body.
function lookFor(context is Context, k, point) returns array
{
    const at = aboutZ(k * 120 * degree) * (point * millimeter);
    const hits = evaluateQuery(context, qContainsPoint(qAllModifiableSolidBodies(), at));
    if (size(hits) == 0)
    {
        return [];
    }
    return [hits[0]];
}
function mustFind(context is Context, k, point, title is string) returns Query
{
    const found = lookFor(context, k, point);
    if (size(found) == 0)
    {
        throw regenError(title ~ " not found at " ~ show(point[0], 2) ~ ", " ~ show(point[1], 2) ~ ", " ~ show(point[2], 2)
                ~ " in the leg frame. Put this feature after the stowed legs and the cable routing.");
    }
    return found[0];
}
function armOf(context is Context, k) returns Query
{
    return mustFind(context, k, vector(28, 0, 25), "Arm 0" ~ (k + 1));
}
function fairleadOf(context is Context, k) returns Query
{
    return mustFind(context, k, vector(18.17, 2.12, 3.79), "Fairlead 0" ~ (k + 1));
}
function drumOf(context is Context) returns Query
{
    return mustFind(context, 0, vector(6, 0, 5.8), "Common shaft (drum)");
}

// ---------- where the cord runs inside the arm, leg 01 frame ----------
// Slides the axis of a fat loop inward if it would sink into the groove floor. A real loop rests on that floor.
function aboveFloor(p, r, floorX) returns Vector
{
    return vector(min(p[0], floorX - r - 0.05), p[1], p[2]);
}
function armPath(d is map) returns map
{
    const out = vector(DIAG, 0, DIAG);      // from the hinge to the point where the cord leaves the hub
    const along = vector(-DIAG, 0, DIAG);   // the way the cord leaves the hub
    // Corner where the outer wall of the hole meets the groove floor. The cord bears here.
    const floorX = FACE + d.grooveD;
    const wall = d.holeR + d.hole / 2;
    const reach = (HINGE[0] + wall * DIAG - floorX) / DIAG;
    const corner = vector(floorX, 0, HINGE[2] + (wall + reach) * DIAG);
    const lift = 0.6 * d.braid + 0.02;
    const bend = corner + lift * vector(-0.924, 0, -0.383);
    // From the corner the chain runs straight to a point just under the screw head.
    const underHead = vector(FACE + 0.25, 0, d.screwZ - d.headD / 2 + 0.1);
    const slope = (underHead[0] - bend[0]) / (underHead[2] - bend[2]);
    const hookA = vector(bend[0] + slope * (d.hookZ - bend[2]), 0, d.hookZ);
    const topZ = d.hookZ + d.link;
    const hookB = vector(bend[0] + slope * (topZ - bend[2]), 0, topZ);
    return { "out" : out, "along" : along, "corner" : corner, "bend" : bend, "underHead" : underHead, "hookA" : hookA, "hookB" : hookB, "floorX" : floorX,
            "leave" : HINGE + (HUB + d.braid / 2) * out };
}

// ---------- changes to present parts ----------
function changeArm(context is Context, id is Id, k, d is map, way is map)
{
    // Fill the old radial cord port so the cord lies on a whole hub. The arm is listed first to keep its identity.
    const filler = rodMm(context, id + "filler", HINGE + 2.4 * way.out, HINGE + 4.45 * way.out, 0.52);
    toStation(context, id + "fillerTurn", k, filler);
    uniteAll(context, id + "fill", [armOf(context, k), filler]);
    // Hole on the tangent, from the hub surface through to the inside face.
    const start = HINGE + d.holeR * way.out;
    const run = (start[0] - FACE + d.hole / 2 * DIAG + 0.3) / DIAG;
    const hole = rodMm(context, id + "hole", start, start + run * way.along, d.hole / 2);
    const groove = blockMm(context, id + "groove", vector(FACE - 1, -d.grooveW / 2, 18.5), vector(FACE + d.grooveD, d.grooveW / 2, d.screwZ - d.pilot / 2 - 0.6));
    const pilot = rodMm(context, id + "pilot", vector(FACE - 1, 0, d.screwZ), vector(FACE + d.pilotL, 0, d.screwZ), d.pilot / 2);
    const tools = qUnion([hole, groove, pilot]);
    toStation(context, id + "toolTurn", k, tools);
    cutFrom(context, id + "cut", armOf(context, k), tools);
}
// Takes the old buried tail off the folded cord drawing. Skipped if that drawing is switched off.
function trimCord(context is Context, id is Id, k, way is map)
{
    const cord = lookFor(context, k, vector(23, 0, CORD_LEVEL));
    if (size(cord) == 0)
    {
        println("Folded cord 0" ~ (k + 1) ~ " is not drawn, nothing to trim.");
        return;
    }
    const tool = rodMm(context, id + "tool", HINGE + 2 * way.out, HINGE + 4.45 * way.out, 0.4);
    toStation(context, id + "turn", k, tool);
    cutFrom(context, id + "cut", cord[0], tool);
}
// A second post beside the cord, tied to the fairlead above and below, makes a closed eye.
function gateFairlead(context is Context, id is Id, k, d is map)
{
    const x = POST[0];
    const y = -d.gateGap - 0.6;
    const parts = [rodMm(context, id + "post", vector(x, y, 2.5), vector(x, y, 7.35), 0.6),
            blockMm(context, id + "low", vector(x - 0.6, y, 2.5), vector(x + 0.6, POST[1], 5.1)),
            blockMm(context, id + "high", vector(x - 0.6, y, 6.5), vector(x + 0.6, POST[1], 7.35))];
    toStation(context, id + "turn", k, qUnion(parts));
    uniteAll(context, id + "unite", concatenateArrays([[fairleadOf(context, k)], parts]));
}
function ringMm(context is Context, id is Id, z0, z1, inside, outside) returns Query
{
    const ring = rodMm(context, id + "disc", vector(0, 0, z0), vector(0, 0, z1), outside);
    const core = rodMm(context, id + "core", vector(0, 0, z0 - 1), vector(0, 0, z1 + 1), inside);
    cutFrom(context, id + "open", ring, core);
    return ring;
}
function lipDrum(context is Context, id is Id, d is map)
{
    const lower = ringMm(context, id + "lower", 4.2, 5.1, 7, d.lipR);
    const upper = ringMm(context, id + "upper", 6.5, 7.4, 7, d.lipR);
    uniteAll(context, id + "unite", [drumOf(context), lower, upper]);
}

// ---------- new bodies on one leg ----------
function drawChain(context is Context, id is Id, k, d is map, way is map) returns array
{
    const code = " 0" ~ (k + 1);
    const r = d.braid / 2;
    const up = normalize(way.hookB - way.hookA);
    // Braid from the hub to its end loop. The fat piece stands for the loop and its knot.
    const cordParts = [rodMm(context, id + "inHole", way.leave, way.bend, r), ballMm(context, id + "bend", way.bend, r),
            rodMm(context, id + "toLoop", way.bend, way.hookA, r), rodMm(context, id + "loopA", aboveFloor(way.hookA - 1.6 * up, 0.4, way.floorX), aboveFloor(way.hookA, 0.4, way.floorX), 0.4)];
    uniteAll(context, id + "cordJoin", cordParts);
    // Link: one thin strand with a small knotted loop at each end.
    const linkParts = [rodMm(context, id + "strand", way.hookA, way.hookB, d.line / 2),
            ballMm(context, id + "knotA", way.hookA + 2.1 * up, 0.3), ballMm(context, id + "knotB", way.hookB - 2.1 * up, 0.3)];
    uniteAll(context, id + "linkJoin", linkParts);
    // Short braid tail from the link to the screw.
    const tailParts = [rodMm(context, id + "loopB", way.hookB, way.hookB + 0.7 * up, 0.4), rodMm(context, id + "toScrew", way.hookB, way.underHead, r)];
    uniteAll(context, id + "tailJoin", tailParts);
    const screwParts = [rodMm(context, id + "head", vector(FACE - d.headH, 0, d.screwZ), vector(FACE, 0, d.screwZ), d.headD / 2),
            rodMm(context, id + "shank", vector(FACE - 0.2, 0, d.screwZ), vector(FACE + d.pilotL - 0.3, 0, d.screwZ), d.pilot / 2)];
    uniteAll(context, id + "screwJoin", screwParts);
    toStation(context, id + "turn", k, qUnion([cordParts[0], linkParts[0], tailParts[0], screwParts[0]]));
    nameBody(context, cordParts[0], "Cord end in arm" ~ code, color(0.12, 0.78, 0.77));
    nameBody(context, linkParts[0], "Weak link" ~ code, color(0.90, 0.15, 0.55));
    nameBody(context, tailParts[0], "Setting tail" ~ code, color(0.12, 0.55, 0.77));
    nameBody(context, screwParts[0], "M2 clamp screw" ~ code, color(0.55, 0.58, 0.63));
    // "own" is true if the part should lie freely in the cuts of its own arm. The screw bites into the arm on purpose.
    return [{ "title" : "Cord end" ~ code, "body" : cordParts[0], "k" : k, "own" : true },
            { "title" : "Weak link" ~ code, "body" : linkParts[0], "k" : k, "own" : true },
            { "title" : "Setting tail" ~ code, "body" : tailParts[0], "k" : k, "own" : true },
            { "title" : "Clamp screw" ~ code, "body" : screwParts[0], "k" : k, "own" : false }];
}
// Board for tying links. Push two 1.0 mm pins (cut sewing pins) into the holes.
function drawJig(context is Context, id is Id, d is map) returns Query
{
    const mid = vector(62, 0, 0);
    const board = blockMm(context, id + "board", mid + vector(-15, -6, 0), mid + vector(15, 6, 5));
    const half = (d.link - 1) / 2;          // outside of pin to outside of pin equals the link length
    const holes = [rodMm(context, id + "pinA", mid + vector(-half, 0, 1), mid + vector(-half, 0, 6), 0.5),
            rodMm(context, id + "pinB", mid + vector(half, 0, 1), mid + vector(half, 0, 6), 0.5)];
    cutFrom(context, id + "drill", board, qUnion(holes));
    nameBody(context, board, "Jig | link tying board", color(0.85, 0.85, 0.55));
    return board;
}

// ---------- clearance ----------
function clashKind(context is Context, a is Query, b is Query) returns string
{
    var kind = "clear";
    for (var hit in evCollision(context, { "tools" : a, "targets" : b }))
    {
        const t = hit["type"];
        if (t == ClashType.INTERFERE || t == ClashType.TARGET_IN_TOOL || t == ClashType.TOOL_IN_TARGET)
        {
            kind = "OVERLAP";
        }
        else if (kind == "clear")
        {
            kind = "touching";
        }
    }
    return kind;
}
// Prints one pair and returns 1 for an overlap, 0 if not.
function judge(context is Context, title is string, a is Query, b is Query) returns number
{
    const kind = clashKind(context, a, b);
    const gap = evDistance(context, { "side0" : a, "side1" : b }).distance / millimeter;
    println("  " ~ title ~ ": " ~ kind ~ ", gap " ~ show(gap, 2) ~ " mm");
    return kind == "OVERLAP" ? 1 : 0;
}
function checkAll(context is Context, id is Id, movers is array, armsCut is boolean) returns number
{
    var obstacles = [];
    const shell = lookFor(context, 0, vector(-31.1, 0, 49));
    const servo = lookFor(context, 0, vector(-5, 0, 25));
    if (size(shell) > 0)
    {
        obstacles = append(obstacles, { "title" : "shell", "body" : shell[0] });
    }
    else
    {
        println("Shell not found at -31.1, 0, 49. Not checked.");
    }
    if (size(servo) > 0)
    {
        obstacles = append(obstacles, { "title" : "servo", "body" : servo[0] });
    }
    else
    {
        println("Servo not found at -5, 0, 25. Not checked.");
    }
    const drum = drumOf(context);
    obstacles = append(obstacles, { "title" : "drum", "body" : drum });
    println("Skipped, intended contacts: clamp screw in its own arm; cord end, link and tail with each other; old folded cord with hub, drum");
    println("  and fairlead; fairlead with the floor it is bonded to; drum with its horn; arm with the shell stop at 135 deg (134 is tested instead).");

    var overlaps = 0;
    println("--- Fixed parts ---");
    for (var k = 0; k < 3; k += 1)
    {
        overlaps += judge(context, "Fairlead 0" ~ (k + 1) ~ " x drum", fairleadOf(context, k), drum);
        if (size(servo) > 0)
        {
            overlaps += judge(context, "Fairlead 0" ~ (k + 1) ~ " x servo", fairleadOf(context, k), servo[0]);
        }
    }
    if (size(servo) > 0)
    {
        overlaps += judge(context, "Drum x servo", drum, servo[0]);
    }
    println("--- Cord parts in the cuts of their own arm (touching is fine where the cord leaves the hub) ---");
    if (armsCut)
    {
        for (var j = 0; j < size(movers); j += 1)
        {
            if (movers[j].own)
            {
                overlaps += judge(context, movers[j].title ~ " x own arm", movers[j].body, armOf(context, movers[j].k));
            }
        }
    }
    else
    {
        println("Arms are not cut, so this was skipped.");
    }
    // The clamp screw is closest to the slot walls at about 15 degrees.
    const poses = [0, 15, 45, 90, 134, 135];
    for (var i = 0; i < size(poses); i += 1)
    {
        println("--- Legs at " ~ poses[i] ~ " deg ---");
        for (var k = 0; k < 3; k += 1)
        {
            const move = swing(k, poses[i] * degree);
            const armId = id + ("arm" ~ i ~ "x" ~ k);
            opPattern(context, armId, { "entities" : armOf(context, k), "transforms" : [move], "instanceNames" : ["posed"] });
            const arm = qCreatedBy(armId, EntityType.BODY);
            const name = "Arm 0" ~ (k + 1);
            overlaps += judge(context, name ~ " x its fairlead", arm, fairleadOf(context, k));
            overlaps += judge(context, name ~ " x drum", arm, drum);
            if (size(shell) > 0 && poses[i] < 135)
            {
                overlaps += judge(context, name ~ " x shell", arm, shell[0]);
            }
            var made = [arm];
            for (var j = 0; j < size(movers); j += 1)
            {
                const m = movers[j];
                if (m.k != k)
                {
                    continue;
                }
                const partId = id + ("part" ~ i ~ "x" ~ j);
                opPattern(context, partId, { "entities" : m.body, "transforms" : [move], "instanceNames" : ["posed"] });
                const part = qCreatedBy(partId, EntityType.BODY);
                made = append(made, part);
                for (var o in obstacles)
                {
                    overlaps += judge(context, m.title ~ " x " ~ o.title, part, o.body);
                }
                overlaps += judge(context, m.title ~ " x its fairlead", part, fairleadOf(context, k));
            }
            opDeleteBodies(context, id + ("clean" ~ i ~ "x" ~ k), { "entities" : qUnion(made) });
        }
    }
    return overlaps;
}

annotation { "Feature Type Name" : "Astros V6 cord links and length setting" }
export const astrosV6CordLink = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Cut the arms (cord hole, link groove, screw hole)", "Default" : true }
        definition.cutArms is boolean;
        annotation { "Name" : "Trim the old cord tail in the hub", "Default" : true }
        definition.trimTail is boolean;
        annotation { "Name" : "Add links, cord ends and clamp screws", "Default" : true }
        definition.addLinks is boolean;
        annotation { "Name" : "Close the fairleads with a gate", "Default" : true }
        definition.addGates is boolean;
        annotation { "Name" : "Add cord lips to the drum", "Default" : true }
        definition.addLips is boolean;
        annotation { "Name" : "Add the link tying board beside the can", "Default" : false }
        definition.addJig is boolean;
        annotation { "Name" : "Clearance check (see FeatureScript notices)", "Default" : true }
        definition.checkGaps is boolean;

        annotation { "Group Name" : "Link and cord", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Link length, hook to hook" }
            isLength(definition.linkLength, LINK_L);
            annotation { "Name" : "Link line diameter" }
            isLength(definition.lineDiameter, LINE_D);
            annotation { "Name" : "Height of the lower hook" }
            isLength(definition.hookHeight, HOOK_Z);
            annotation { "Name" : "Braid diameter" }
            isLength(definition.braidDiameter, BRAID_D);
        }
        annotation { "Group Name" : "Arm cuts", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Cord hole diameter" }
            isLength(definition.holeDiameter, HOLE_D);
            annotation { "Name" : "Cord hole distance from the hinge axis" }
            isLength(definition.holeRadius, HOLE_R);
            annotation { "Name" : "Groove width" }
            isLength(definition.grooveWidth, GROOVE_W);
            annotation { "Name" : "Groove depth" }
            isLength(definition.grooveDepth, GROOVE_D);
        }
        annotation { "Group Name" : "Clamp screw", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Screw height" }
            isLength(definition.screwHeight, SCREW_Z);
            annotation { "Name" : "Pilot hole diameter" }
            isLength(definition.pilotDiameter, PILOT_D);
            annotation { "Name" : "Pilot hole depth" }
            isLength(definition.pilotDepth, PILOT_L);
            annotation { "Name" : "Head diameter" }
            isLength(definition.headDiameter, HEAD_D);
            annotation { "Name" : "Head height" }
            isLength(definition.headHeight, HEAD_H);
        }
        annotation { "Group Name" : "Fairlead gate and drum lips", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Gate distance from the leg centre line" }
            isLength(definition.gateGap, GATE_GAP);
            annotation { "Name" : "Drum lip radius" }
            isLength(definition.lipRadius, LIP_R);
        }
        annotation { "Group Name" : "Servo angles, for the printed report only", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Servo angle while the lengths are set" }
            isAngle(definition.setAngle, SET_A);
            annotation { "Name" : "Servo angle in flight" }
            isAngle(definition.flyAngle, FLY_A);
        }
    }
    {
        const d = { "link" : definition.linkLength / millimeter, "line" : definition.lineDiameter / millimeter, "hookZ" : definition.hookHeight / millimeter,
                "braid" : definition.braidDiameter / millimeter, "hole" : definition.holeDiameter / millimeter, "holeR" : definition.holeRadius / millimeter,
                "grooveW" : definition.grooveWidth / millimeter, "grooveD" : definition.grooveDepth / millimeter,
                "screwZ" : definition.screwHeight / millimeter, "pilot" : definition.pilotDiameter / millimeter, "pilotL" : definition.pilotDepth / millimeter,
                "headD" : definition.headDiameter / millimeter, "headH" : definition.headHeight / millimeter,
                "gateGap" : definition.gateGap / millimeter, "lipR" : definition.lipRadius / millimeter };
        const way = armPath(d);

        // 1. Sense checks before anything is cut.
        var warnings = "";
        if (way.hookA[2] - 1.6 < way.corner[2] + 1.2)
        {
            warnings = warnings ~ "The lower hook is too close to the hole edge for the link to stretch. ";
        }
        if (way.hookB[2] + 0.9 > d.screwZ - d.headD / 2 + 0.05)
        {
            warnings = warnings ~ "The upper knot runs under the screw head. Shorten the link or raise the screw. ";
        }
        if (d.screwZ + d.headD / 2 > 36)
        {
            warnings = warnings ~ "The screw head is above Z36, which belongs to the folding catch. ";
        }
        if (d.hole < 1.2)
        {
            warnings = warnings ~ "A braid knot about 0.8 wide may jam in this hole after a link breaks. ";
        }
        if (d.holeR + d.hole / 2 < HUB + d.braid)
        {
            warnings = warnings ~ "The hole cuts across the cord line. Move it away from the hinge or make it wider. ";
        }

        const travel = (HUB + d.braid / 2) * (135 * degree / radian);
        const drumR = 7.3 + d.braid / 2;
        const spare = drumR * (definition.setAngle / radian) - travel;
        const extra = drumR * ((definition.flyAngle - definition.setAngle) / radian);
        if (spare < 0.8)
        {
            warnings = warnings ~ "The setting angle leaves too little cord for the links to stretch, so the cords may be tight when stowed. ";
        }
        if (extra < 0.1)
        {
            warnings = warnings ~ "The flight angle should be about 1.5 degrees more than the setting angle. ";
        }

        // 2. Make sure everything needed is there.
        for (var k = 0; k < 3; k += 1)
        {
            armOf(context, k);
            fairleadOf(context, k);
        }
        drumOf(context);

        // 3. Geometry.
        var movers = [];
        for (var k = 0; k < 3; k += 1)
        {
            const legId = id + ("leg" ~ k);
            if (definition.trimTail)
            {
                trimCord(context, legId + "trim", k, way);
            }
            if (definition.cutArms)
            {
                changeArm(context, legId + "arm", k, d, way);
            }
            if (definition.addGates)
            {
                gateFairlead(context, legId + "gate", k, d);
            }
            if (definition.addLinks)
            {
                movers = concatenateArrays([movers, drawChain(context, legId + "chain", k, d, way)]);
            }
        }
        if (definition.addLips)
        {
            lipDrum(context, id + "lips", d);
        }
        if (definition.addJig)
        {
            const board = drawJig(context, id + "jig", d);
            println("Jig, link tying board: " ~ show(volumeMm(context, board), 1) ~ " mm3");
        }

        // 4. Report.
        for (var m in movers)
        {
            println(m.title ~ ": " ~ show(volumeMm(context, m.body), 3) ~ " mm3");
        }
        for (var k = 0; k < 3; k += 1)
        {
            println("Changed: Arm 0" ~ (k + 1) ~ " " ~ show(volumeMm(context, armOf(context, k)), 1) ~ " mm3, Fairlead 0" ~ (k + 1) ~ " "
                ~ show(volumeMm(context, fairleadOf(context, k)), 1) ~ " mm3");
        }
        println("Changed: drum " ~ show(volumeMm(context, drumOf(context)), 1) ~ " mm3");

        var text = "Cord travel " ~ show(travel, 2) ~ " mm, taut servo angle " ~ show(travel / drumR * radian / degree, 1) ~ " deg. Setting winds "
            ~ show(spare, 2) ~ " mm past that, flight " ~ show(extra, 2) ~ " mm more. Room for the lower loop to move "
            ~ show(way.hookA[2] - 1.6 - way.corner[2], 2) ~ " mm.";
        if (definition.checkGaps)
        {
            const overlaps = checkAll(context, id + "gaps", movers, definition.cutArms);
            text = text ~ " Overlaps found: " ~ overlaps ~ ".";
            if (overlaps > 0)
            {
                warnings = warnings ~ "Overlaps found, see the notices. ";
            }
        }
        println(text);
        if (warnings != "")
        {
            reportFeatureWarning(context, id, warnings ~ text);
        }
        else
        {
            reportFeatureInfo(context, id, text);
        }
    }, { "cutArms" : true, "trimTail" : true, "addLinks" : true, "addGates" : true, "addLips" : true, "addJig" : false, "checkGaps" : true,
            "linkLength" : 8.5 * millimeter, "lineDiameter" : 0.12 * millimeter, "hookHeight" : 22.5 * millimeter, "braidDiameter" : 0.2 * millimeter,
            "holeDiameter" : 1.3 * millimeter, "holeRadius" : 4.35 * millimeter, "grooveWidth" : 1.6 * millimeter, "grooveDepth" : 1.2 * millimeter,
            "screwHeight" : 33.9 * millimeter, "pilotDiameter" : 1.6 * millimeter, "pilotDepth" : 4 * millimeter,
            "headDiameter" : 4 * millimeter, "headHeight" : 1.6 * millimeter, "gateGap" : 0.9 * millimeter, "lipRadius" : 8 * millimeter,
            "setAngle" : 93 * degree, "flyAngle" : 94.5 * degree });
