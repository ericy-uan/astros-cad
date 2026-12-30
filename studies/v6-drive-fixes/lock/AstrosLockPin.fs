FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros V6 lock pin. Put this after the V5 cable and pin routing feature, with the legs stowed.
// One plain steel pin and one light spring per leg, both in a blind hole printed into the shell.
// The pin rubs on the solid side of the leg hub and drops into a socket when the leg is open.
// A thin rod pushed in from the other side of the can pushes the pin back to reset it.
// Plain numbers are mm in the frame of leg 01: x outward, y along the hinge, z up from the outside floor.

const PIN_X = 26;            // lock pin axis, the same as the old pin
const PIN_Z = 12.5;
const HINGE_X = 28;
const HINGE_Z = 10.5;
const ARM_FACE = -3;         // side of the arm that the pin rubs on
const CHEEK_FACE = -3.3;     // shell cheek, side facing the arm
const CHEEK_BACK = -6;       // shell cheek, far side
const CHEEK_EDGE = 24.5;     // shell cheek, edge facing the can axis
const FLOOR = 2.5;           // inside of the shell floor
const SHELL_R = 32;          // outside of the shell
const FULL = 135;            // leg travel in degrees
const PETG = 1.27;           // g per cm3, assumed
const STEEL = 7.85;          // g per cm3

const PIN_D = { (millimeter) : [1.5, 2, 2.5] } as LengthBoundSpec;
const PIN_L = { (millimeter) : [6, 10, 12] } as LengthBoundSpec;
const GUIDE_D = { (millimeter) : [1.55, 2.1, 3] } as LengthBoundSpec;
const SOCKET_D = { (millimeter) : [1.6, 2.3, 3] } as LengthBoundSpec;
const SOCKET_T = { (millimeter) : [2, 4.5, 5.2] } as LengthBoundSpec;
const EARLY = { (degree) : [0, 1.5, 5] } as AngleBoundSpec;
const LEAD = { (millimeter) : [0.05, 0.3, 0.6] } as LengthBoundSpec;
const ROOM = { (millimeter) : [1, 2.4, 5] } as LengthBoundSpec;
const WEB = { (millimeter) : [0.8, 1.35, 3] } as LengthBoundSpec;
const BOSS_WEB = { (millimeter) : [0.6, 1.15, 1.5] } as LengthBoundSpec;
const BOSS_W = { (millimeter) : [0.5, 2.1, 2.3] } as LengthBoundSpec;
const ROD_D = { (millimeter) : [0.8, 1.3, 1.8] } as LengthBoundSpec;
const ENTRY_D = { (millimeter) : [1.6, 2.2, 3] } as LengthBoundSpec;
const COIL_D = { (millimeter) : [1, 1.85, 2.9] } as LengthBoundSpec;
const WIRE_D = { (millimeter) : [0.08, 0.15, 0.4] } as LengthBoundSpec;
const SOLID_L = { (millimeter) : [0.3, 1.95, 5] } as LengthBoundSpec;
const FREE_L = { (millimeter) : [3, 8, 20] } as LengthBoundSpec;

// ---------- small helpers ----------
// Leg 01 frame to the frame of leg k.
function spot(k, x, y, z) returns Vector
{
    const a = k * 120 * degree;
    return vector(x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z);
}
function rodMm(context is Context, id is Id, a, b, r) returns Query
{
    fCylinder(context, id, { "bottomCenter" : a * millimeter, "topCenter" : b * millimeter, "radius" : r * millimeter });
    return qCreatedBy(id, EntityType.BODY);
}
// Round bar along the hinge direction of leg k, from y0 to y1.
function sideRod(context is Context, id is Id, k, x, z, y0, y1, r) returns Query
{
    return rodMm(context, id, spot(k, x, y0, z), spot(k, x, y1, z), r);
}
function blockMm(context is Context, id is Id, a, b) returns Query
{
    fCuboid(context, id, { "corner1" : a * millimeter, "corner2" : b * millimeter });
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
    return rotationAround(line(spot(k, HINGE_X, 0, HINGE_Z) * millimeter, vector(-sin(a), cos(a), 0)), angle);
}
function show(value, places) returns string
{
    return "" ~ roundToPrecision(value, places);
}
function volumeOf(context is Context, q is Query) returns number
{
    return evVolume(context, { "entities" : q }) / (millimeter ^ 3);
}
function copyBody(context is Context, id is Id, source is Query, move is Transform) returns Query
{
    opPattern(context, id, { "entities" : source, "transforms" : [move], "instanceNames" : ["posed"] });
    return qCreatedBy(id, EntityType.BODY);
}
// Cone with its axis along y, built at station 01 and turned to leg k. Used for the lead-in.
function coneMm(context is Context, id is Id, k, x, z, y0, r0, y1, r1) returns Query
{
    var sk = newSketchOnPlane(context, id + "profile", { "sketchPlane" : plane(vector(x, 0, z) * millimeter, vector(0, 0, 1), vector(1, 0, 0)) });
    skLineSegment(sk, "a", { "start" : vector(0, y0) * millimeter, "end" : vector(r0, y0) * millimeter });
    skLineSegment(sk, "b", { "start" : vector(r0, y0) * millimeter, "end" : vector(r1, y1) * millimeter });
    skLineSegment(sk, "c", { "start" : vector(r1, y1) * millimeter, "end" : vector(0, y1) * millimeter });
    skLineSegment(sk, "d", { "start" : vector(0, y1) * millimeter, "end" : vector(0, y0) * millimeter });
    skSolve(sk);
    opRevolve(context, id + "body", { "entities" : qCreatedBy(id + "profile", EntityType.FACE), "axis" : line(vector(x, 0, z) * millimeter, vector(0, 1, 0)), "angleForward" : 360 * degree, "angleBack" : 0 * degree });
    opDeleteBodies(context, id + "clean", { "entities" : qCreatedBy(id + "profile", EntityType.BODY) });
    const cone = qCreatedBy(id + "body", EntityType.BODY);
    opTransform(context, id + "place", { "bodies" : cone, "transform" : aboutZ(k * 120 * degree) });
    return cone;
}

// ---------- finding the present parts ----------
// The point is given in the frame of leg k. Returns an array with no more than one body.
function bodyAt(context is Context, k, x, y, z) returns array
{
    const hits = evaluateQuery(context, qContainsPoint(qAllModifiableSolidBodies(), spot(k, x, y, z) * millimeter));
    if (size(hits) == 0)
    {
        return [];
    }
    return [hits[0]];
}
function mustFind(context is Context, k, x, y, z, title is string, advice is string) returns Query
{
    const hit = bodyAt(context, k, x, y, z);
    if (size(hit) == 0)
    {
        throw regenError(title ~ " not found at X" ~ x ~ ", Y" ~ y ~ ", Z" ~ z ~ " in the frame of leg 0" ~ (k + 1) ~ ". " ~ advice);
    }
    return hit[0];
}
function shellBody(context is Context) returns Query
{
    return mustFind(context, 0, -31.1, 0, 49, "Shell", "Put this feature after the shell.");
}
function armBody(context is Context, k) returns Query
{
    return mustFind(context, k, 28, 0, 25, "Arm 0" ~ (k + 1), "Put this feature after the stowed legs and before any feature that poses them.");
}
// Cross keeper, its spring and its bushing: small bodies centred on the old keeper line.
// The size limit leaves out the pin capture (11.8 across corners), which is found by its own point.
function keeperParts(context is Context, k) returns array
{
    const a = k * 120 * degree;
    var found = [];
    for (var body in evaluateQuery(context, qAllModifiableSolidBodies()))
    {
        const b = evBox3d(context, { "topology" : body, "tight" : true });
        const c = (b.minCorner + b.maxCorner) / 2 / millimeter;
        const span = norm(b.maxCorner - b.minCorner) / millimeter;
        const outward = c[0] * cos(a) + c[1] * sin(a);
        const across = -c[0] * sin(a) + c[1] * cos(a);
        if (span < 11 && outward > 16.5 && outward < 24.9 && across > -9.5 && across < -6.7 && c[2] > 10.9 && c[2] < 14.1)
        {
            found = append(found, body);
        }
    }
    return found;
}

// ---------- building ----------
// Corner block between the cheek and the wall, with a pad on the edge of each cheek.
// The far pad only gives the reset hole more than one line of plastic at that edge.
function addGuide(context is Context, id is Id, d is map, k)
{
    const low = d.x0;
    const top = PIN_Z + d.guide / 2 + d.web;
    const block = blockMm(context, id + "block", vector(low, -19.5, FLOOR - 0.1), vector(31, CHEEK_BACK, top));
    const ring = rodMm(context, id + "ring", vector(0, 0, 0), vector(0, 0, top + 5), 50);
    const inner = rodMm(context, id + "inner", vector(0, 0, -1), vector(0, 0, top + 6), 31);
    cutFrom(context, id + "ringCut", ring, inner);
    cutFrom(context, id + "trim", block, ring);
    const pad = blockMm(context, id + "pad", vector(low, CHEEK_BACK - 0.05, FLOOR - 0.1), vector(CHEEK_EDGE + 0.1, CHEEK_FACE, top));
    uniteAll(context, id + "blockJoin", [block, pad]);
    opTransform(context, id + "place", { "bodies" : block, "transform" : aboutZ(k * 120 * degree) });
    const farPad = blockMm(context, id + "farPad", vector(low, -CHEEK_FACE, FLOOR - 0.1), vector(CHEEK_EDGE + 0.1, -CHEEK_BACK, top));
    opTransform(context, id + "placeFar", { "bodies" : farPad, "transform" : aboutZ(k * 120 * degree) });
    // The shell is listed first to keep its identity and name.
    uniteAll(context, id + "shellJoin", [shellBody(context), block, farPad]);
}
// Fill the old magnet and plug pockets, thicken the hub round the socket, then cut the socket.
function reworkArm(context is Context, id is Id, d is map, k, boss is boolean)
{
    var parts = [armBody(context, k),
            sideRod(context, id + "fillA", k, HINGE_X, HINGE_Z - 2.8284, ARM_FACE, 3, 1.15),
            sideRod(context, id + "fillB", k, PIN_X, PIN_Z, -0.25, 3, 1.15)];
    if (boss)
    {
        const lump = sideRod(context, id + "lump", k, d.socketX, d.socketZ, ARM_FACE, ARM_FACE + d.bossW, d.socket / 2 + d.bossWeb);
        const core = sideRod(context, id + "core", k, HINGE_X, HINGE_Z, ARM_FACE - 1, ARM_FACE + d.bossW + 1, 2.2);
        cutFrom(context, id + "lumpCut", lump, core);
        parts = append(parts, lump);
    }
    uniteAll(context, id + "armJoin", parts);
    const socket = sideRod(context, id + "socket", k, d.socketX, d.socketZ, ARM_FACE - 0.1, ARM_FACE + d.depth, d.socket / 2);
    const rodHole = sideRod(context, id + "rodHole", k, d.socketX, d.socketZ, ARM_FACE + d.depth - 0.1, 3.1, d.rod / 2);
    const mouth = coneMm(context, id + "mouth", k, d.socketX, d.socketZ, ARM_FACE - 0.1, d.socket / 2 + d.lead + 0.1, ARM_FACE + d.lead, d.socket / 2);
    cutFrom(context, id + "armCut", armBody(context, k), qUnion([socket, rodHole, mouth]));
}

// ---------- checking ----------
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
function gapOf(context is Context, a is Query, b is Query) returns string
{
    return show(evDistance(context, { "side0" : a, "side1" : b }).distance / millimeter, 3) ~ " mm";
}
// Prints one line and returns 1 for an overlap, 0 otherwise.
function judge(context is Context, title is string, a is Query, b is Query) returns number
{
    const kind = clashKind(context, a, b);
    println(title ~ ": " ~ kind ~ ", gap " ~ gapOf(context, a, b));
    return kind == "OVERLAP" ? 1 : 0;
}
function checkAll(context is Context, id is Id, d is map, pins is array, springs is array) returns map
{
    println("--- Lock clearance ---");
    println("Ignored on purpose: pin tip rubbing on its own arm, spring touching the pin and the end of its hole,");
    println("arm resting on the floor stop at 135 deg (tested at 134 instead). Arms against hinge pins and cords are not tested here.");
    var overlaps = 0;
    var missing = "";
    const shell = shellBody(context);
    var arms = [];
    for (var k = 0; k < 3; k += 1)
    {
        arms = append(arms, armBody(context, k));
    }
    const added = concatenateArrays([pins, springs]);

    // Fixed parts.
    const servo = bodyAt(context, 0, -5, 0, 25);
    const drum = bodyAt(context, 0, 6, 0, 5.8);
    for (var part in [{ "title" : "servo", "body" : servo }, { "title" : "drum", "body" : drum }])
    {
        if (size(part.body) == 0)
        {
            missing = missing ~ " The " ~ part.title ~ " was not found, so it was not checked.";
            continue;
        }
        overlaps += judge(context, "Shell with corner blocks x " ~ part.title, shell, part.body[0]);
        if (size(added) > 0)
        {
            overlaps += judge(context, "Lock pins and springs x " ~ part.title, qUnion(added), part.body[0]);
        }
    }
    for (var k = 0; k < size(pins); k += 1)
    {
        overlaps += judge(context, "Lock pin 0" ~ (k + 1) ~ " x shell", pins[k], shell);
    }
    for (var k = 0; k < size(springs); k += 1)
    {
        const kind = clashKind(context, springs[k], shell);
        println("Lock spring 0" ~ (k + 1) ~ " x shell: " ~ kind ~ " (touching at the hole end is intended)");
        overlaps += (kind == "OVERLAP" ? 1 : 0);
    }
    // Anything else in the studio that the shell, pins or springs now run into.
    const known = concatenateArrays([[shell], arms, added, servo, drum]);
    const others = qSubtraction(qAllModifiableSolidBodies(), qUnion(known));
    var met = 0;
    if (size(evaluateQuery(context, others)) > 0)
    {
        for (var hit in evCollision(context, { "tools" : qUnion(concatenateArrays([[shell], added])), "targets" : others }))
        {
            const t = hit["type"];
            if (t == ClashType.INTERFERE || t == ClashType.TARGET_IN_TOOL || t == ClashType.TOOL_IN_TARGET)
            {
                const b = evBox3d(context, { "topology" : hit.targetBody, "tight" : true });
                const c = (b.minCorner + b.maxCorner) / 2 / millimeter;
                println("Please look: shell or lock part overlaps the body centred at " ~ show(c[0], 1) ~ ", " ~ show(c[1], 1) ~ ", " ~ show(c[2], 1));
                met += 1;
            }
        }
        if (met > 0)
        {
            missing = missing ~ " Another part overlaps the shell or lock, see the notices.";
        }
    }

    // Arms, swung.
    for (var theta in [0, 45, 90, FULL])
    {
        for (var k = 0; k < 3; k += 1)
        {
            const step = id + ("pose" ~ theta ~ "leg" ~ k);
            const code = "Arm 0" ~ (k + 1) ~ " at " ~ theta ~ " deg";
            const posed = copyBody(context, step + "copy", arms[k], swing(k, theta * degree));
            var trash = [posed];
            if (theta == FULL)
            {
                const short = copyBody(context, step + "short", arms[k], swing(k, (FULL - 1) * degree));
                trash = append(trash, short);
                println("Skipped, intended: " ~ code ~ " x shell (floor stop).");
                overlaps += judge(context, "Arm 0" ~ (k + 1) ~ " at 134 deg x shell", short, shell);
            }
            else
            {
                overlaps += judge(context, code ~ " x shell", posed, shell);
            }
            if (size(pins) == 3)
            {
                const kind = clashKind(context, posed, pins[k]);
                println(code ~ " x its own pin, pushed back: " ~ kind ~ (kind == "touching" ? " (intended rubbing contact)" : ""));
                overlaps += (kind == "OVERLAP" ? 1 : 0);
                const rest = qSubtraction(qUnion(added), pins[k]);
                overlaps += judge(context, code ~ " x all springs and the other pins", posed, rest);
                if (theta == FULL)
                {
                    // The same pin after it has dropped in, against the leg on its stop and the leg part folded.
                    const a = k * 120 * degree;
                    const drop = copyBody(context, step + "drop", pins[k], transform(vector(-sin(a), cos(a), 0) * d.depth * millimeter));
                    const folded = copyBody(context, step + "fold", arms[k], swing(k, 125 * degree));
                    trash = concatenateArrays([trash, [drop, folded]]);
                    overlaps += judge(context, code ~ " x its own pin, dropped in", posed, drop);
                    const holds = clashKind(context, folded, drop) == "OVERLAP";
                    println("Lock test: with the pin in, folding back to 125 deg is " ~ (holds ? "blocked, as wanted." : "NOT BLOCKED."));
                    if (!holds)
                    {
                        missing = missing ~ " Pin 0" ~ (k + 1) ~ " does not block folding.";
                    }
                }
            }
            opDeleteBodies(context, step + "clean", { "entities" : qUnion(trash) });
        }
    }
    println("Lock overlaps found: " ~ overlaps);
    return { "overlaps" : overlaps, "note" : missing };
}

function numbers(definition is map) returns map
{
    var d = { "pin" : definition.pinDiameter / millimeter, "pinL" : definition.pinLength / millimeter,
            "guide" : definition.guideDiameter / millimeter, "socket" : definition.socketDiameter / millimeter,
            "depth" : definition.socketDepth / millimeter, "lead" : definition.leadIn / millimeter,
            "room" : definition.springRoom / millimeter, "web" : definition.blockWall / millimeter,
            "bossWeb" : definition.bossWall / millimeter, "bossW" : definition.bossWidth / millimeter,
            "rod" : definition.rodHole / millimeter, "entry" : definition.entryHole / millimeter,
            "coil" : definition.springDiameter / millimeter, "wire" : definition.wireDiameter / millimeter,
            "solid" : definition.springSolid / millimeter, "free" : definition.springFree / millimeter };
    d.x0 = PIN_X - d.guide / 2 - d.web;
    d.rear = ARM_FACE - d.pinL;                   // back of the pin when pushed back
    d.deep = d.rear - d.room;                     // end of the blind hole
    // Socket position on the folded arm. It meets the pin a little before the stop.
    const turn = FULL * degree - definition.early;
    const dx = PIN_X - HINGE_X;
    const dz = PIN_Z - HINGE_Z;
    d.socketX = HINGE_X + dx * cos(turn) - dz * sin(turn);
    d.socketZ = HINGE_Z + dx * sin(turn) + dz * cos(turn);
    d.reach = sqrt(dx ^ 2 + dz ^ 2);
    return d;
}

annotation { "Feature Type Name" : "Astros V6 lock pin" }
export const astrosLockPin = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Remove old lock parts", "Default" : true }
        definition.removeOld is boolean;
        annotation { "Name" : "Add pin guide blocks to the shell", "Default" : true }
        definition.addGuides is boolean;
        annotation { "Name" : "Cut reset rod holes in the shell", "Default" : true }
        definition.cutEntry is boolean;
        annotation { "Name" : "Cut lock sockets in the arms", "Default" : true }
        definition.cutSockets is boolean;
        annotation { "Name" : "Thicken the arm hub round the socket", "Default" : true }
        definition.addBoss is boolean;
        annotation { "Name" : "Add lock pins", "Default" : true }
        definition.addPins is boolean;
        annotation { "Name" : "Add lock springs (drawn as plain tubes)", "Default" : true }
        definition.addSprings is boolean;
        annotation { "Name" : "Cut hinge pin entry holes in the wall", "Default" : true }
        definition.cutAxle is boolean;
        annotation { "Name" : "Clearance check (see FeatureScript notices)", "Default" : true }
        definition.checkGaps is boolean;

        annotation { "Group Name" : "Pin and holes", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Pin diameter" }
            isLength(definition.pinDiameter, PIN_D);
            annotation { "Name" : "Pin length" }
            isLength(definition.pinLength, PIN_L);
            annotation { "Name" : "Hole diameter in the shell" }
            isLength(definition.guideDiameter, GUIDE_D);
            annotation { "Name" : "Socket diameter in the arm" }
            isLength(definition.socketDiameter, SOCKET_D);
            annotation { "Name" : "Socket depth" }
            isLength(definition.socketDepth, SOCKET_T);
            annotation { "Name" : "Socket lead-in" }
            isLength(definition.leadIn, LEAD);
            annotation { "Name" : "Socket lines up this much before the stop" }
            isAngle(definition.early, EARLY);
        }
        annotation { "Group Name" : "Walls and reset holes", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Wall round the shell hole" }
            isLength(definition.blockWall, WEB);
            annotation { "Name" : "Wall round the arm socket" }
            isLength(definition.bossWall, BOSS_WEB);
            annotation { "Name" : "Width of the thicker hub" }
            isLength(definition.bossWidth, BOSS_W);
            annotation { "Name" : "Reset rod hole through the arm" }
            isLength(definition.rodHole, ROD_D);
            annotation { "Name" : "Reset hole through the wall and far cheek" }
            isLength(definition.entryHole, ENTRY_D);
        }
        annotation { "Group Name" : "Spring", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Spring space behind the pushed back pin" }
            isLength(definition.springRoom, ROOM);
            annotation { "Name" : "Spring outside diameter" }
            isLength(definition.springDiameter, COIL_D);
            annotation { "Name" : "Wire diameter" }
            isLength(definition.wireDiameter, WIRE_D);
            annotation { "Name" : "Length squashed flat" }
            isLength(definition.springSolid, SOLID_L);
            annotation { "Name" : "Free length" }
            isLength(definition.springFree, FREE_L);
        }
    }
    {
        const d = numbers(definition);

        // 1. Sizes that cannot work.
        if (d.guide <= d.pin || d.socket <= d.pin)
        {
            throw regenError("The shell hole and the socket must both be wider than the pin.");
        }
        if (d.rod >= d.pin)
        {
            throw regenError("The reset rod hole must be narrower than the pin, or the pin falls through the arm.");
        }
        if (d.coil >= d.guide || d.coil <= 2 * d.wire)
        {
            throw regenError("The spring must fit inside the shell hole.");
        }
        var warnings = "";
        const left = SHELL_R - sqrt((PIN_X + d.guide / 2) ^ 2 + d.deep ^ 2);
        if (left < 0.3)
        {
            throw regenError("The spring hole breaks through the outside of the can. Shorten the pin or the spring space.");
        }
        if (left < 0.8)
        {
            warnings = warnings ~ "Only " ~ show(left, 2) ~ " mm of wall is left outside the spring hole. ";
        }
        const held = CHEEK_FACE - (d.rear + d.depth);
        if (held < 3)
        {
            warnings = warnings ~ "Only " ~ show(held, 2) ~ " mm of the dropped pin stays in the shell. ";
        }
        if (d.solid > d.room - 0.3)
        {
            warnings = warnings ~ "The spring may be squashed flat before the pin clears the arm. ";
        }
        if (d.free < d.room + d.depth + 1)
        {
            warnings = warnings ~ "The spring is too short to hold the pin in. It needs to be at least 1.1 mm longer than its space when locked. ";
        }
        const hingeWeb = d.reach - d.guide / 2 - 1;      // plastic between this hole and the 2.0 hinge pin hole
        if (hingeWeb < 0.75)
        {
            warnings = warnings ~ "Only " ~ show(hingeWeb, 2) ~ " mm of cheek is left between the lock hole and the hinge hole. ";
        }
        const hubWeb = d.reach - d.socket / 2 - 1.05;    // plastic between the socket and the 2.1 arm bore
        if (hubWeb < 0.6)
        {
            warnings = warnings ~ "Only " ~ show(hubWeb, 2) ~ " mm of arm is left between the socket and the hinge bore. ";
        }
        if (definition.addBoss && d.socket / 2 + d.bossWeb + d.reach > 5.5)
        {
            warnings = warnings ~ "The thicker hub comes close to the floor stop. ";
        }
        if (d.entry <= d.pin)
        {
            warnings = warnings ~ "The pin cannot be fitted through the reset hole. ";
        }
        if (definition.cutSockets && !definition.removeOld && size(bodyAt(context, 0, 28, 0.3, 7.67)) > 0 && size(bodyAt(context, 0, 28, 1.5, 7.67)) == 0)
        {
            warnings = warnings ~ "The old magnets are still in the arms and will overlap the filled pockets. ";
        }

        // 2. Find everything before changing anything.
        shellBody(context);
        for (var k = 0; k < 3; k += 1)
        {
            armBody(context, k);
        }
        if (definition.removeOld)
        {
            var old = [];
            const advice = "If the old lock parts are already gone, untick Remove old lock parts.";
            for (var k = 0; k < 3; k += 1)
            {
                const code = " 0" ~ (k + 1);
                old = append(old, mustFind(context, k, 26, -5, 12.5, "Lock plunger" ~ code, advice));
                old = append(old, mustFind(context, k, 27.4, -6.25, 12.5, "Pin seat" ~ code, advice));
                old = append(old, mustFind(context, k, 27.4, -9.9, 12.5, "Pin capture" ~ code, advice));
                old = append(old, mustFind(context, k, 28, 0.3, 7.67, "Magnet" ~ code, advice));
                old = append(old, mustFind(context, k, 26, 0.3, 12.5, "Plug" ~ code, advice));
                const keeper = keeperParts(context, k);
                println("Old cross keeper parts found on leg" ~ code ~ ": " ~ size(keeper) ~ " (3 expected: keeper, spring, bushing)");
                old = concatenateArrays([old, keeper]);
            }
            println("Removed old lock bodies: " ~ size(old));
            opDeleteBodies(context, id + "removeOld", { "entities" : qUnion(old) });
        }

        // 3. Shell.
        const shellBefore = volumeOf(context, shellBody(context));
        for (var k = 0; k < 3; k += 1)
        {
            const leg = id + ("shell" ~ k);
            if (definition.addGuides)
            {
                addGuide(context, leg + "guide", d, k);
                const hole = sideRod(context, leg + "hole", k, PIN_X, PIN_Z, d.deep, CHEEK_FACE + 0.2, d.guide / 2);
                cutFrom(context, leg + "holeCut", shellBody(context), hole);
            }
            if (definition.cutEntry)
            {
                const entry = sideRod(context, leg + "entry", k, PIN_X, PIN_Z, 3.1, 21, d.entry / 2);
                cutFrom(context, leg + "entryCut", shellBody(context), entry);
            }
            if (definition.cutAxle)
            {
                if (size(bodyAt(context, k, HINGE_X, 13.4, HINGE_Z)) > 0)
                {
                    const axle = sideRod(context, leg + "axle", k, HINGE_X, HINGE_Z, 7, 19, 1.05);
                    cutFrom(context, leg + "axleCut", shellBody(context), axle);
                }
                else
                {
                    println("Hinge pin entry hole 0" ~ (k + 1) ~ " is already open, so it was not cut again.");
                }
            }
        }
        const shellGain = volumeOf(context, shellBody(context)) - shellBefore;
        println("Shell volume change: " ~ show(shellGain, 1) ~ " mm3, about " ~ show(shellGain / 1000 * PETG, 2) ~ " g in solid PETG");

        // 4. Arms.
        if (definition.cutSockets)
        {
            for (var k = 0; k < 3; k += 1)
            {
                const armBefore = volumeOf(context, armBody(context, k));
                reworkArm(context, id + ("arm" ~ k), d, k, definition.addBoss);
                println("Arm 0" ~ (k + 1) ~ " volume change: " ~ show(volumeOf(context, armBody(context, k)) - armBefore, 1) ~ " mm3");
            }
        }

        // 5. Loose parts.
        var pins = [];
        var springs = [];
        for (var k = 0; k < 3; k += 1)
        {
            const code = " 0" ~ (k + 1);
            if (definition.addPins)
            {
                const pin = sideRod(context, id + ("pin" ~ k), k, PIN_X, PIN_Z, d.rear, ARM_FACE, d.pin / 2);
                nameBody(context, pin, "Lock pin" ~ code ~ " | steel " ~ show(d.pin, 2) ~ " x " ~ show(d.pinL, 1), color(0.55, 0.58, 0.63));
                println("Lock pin" ~ code ~ ": " ~ show(volumeOf(context, pin), 2) ~ " mm3, " ~ show(volumeOf(context, pin) / 1000 * STEEL, 3) ~ " g");
                pins = append(pins, pin);
            }
            if (definition.addSprings)
            {
                const coil = sideRod(context, id + ("coil" ~ k), k, PIN_X, PIN_Z, d.deep, d.rear, d.coil / 2);
                const inside = sideRod(context, id + ("coilBore" ~ k), k, PIN_X, PIN_Z, d.deep - 1, d.rear + 1, d.coil / 2 - d.wire);
                // Cut only the coil. The pin is not a target, so it stays whole.
                cutFrom(context, id + ("coilCut" ~ k), coil, inside);
                nameBody(context, coil, "Lock spring" ~ code ~ " | tube stands for coils", color(0.94, 0.60, 0.16));
                println("Lock spring" ~ code ~ ": envelope " ~ show(volumeOf(context, coil), 2) ~ " mm3 (the real wire is less)");
                springs = append(springs, coil);
            }
        }

        // 6. Check and report.
        if (definition.checkGaps)
        {
            const result = checkAll(context, id + "check", d, pins, springs);
            if (result.overlaps > 0)
            {
                warnings = warnings ~ "Overlaps found: " ~ result.overlaps ~ ". See the notices. ";
            }
            warnings = warnings ~ result.note;
        }
        println("Thin places to watch: cheek between lock hole and hinge hole " ~ show(hingeWeb, 2) ~ " mm, arm between socket and hinge bore " ~ show(hubWeb, 2) ~ " mm.");
        const slack = (d.guide - d.pin + d.socket - d.pin) / 2;
        const text = "Pin drops " ~ show(d.depth, 1) ~ " mm. Total side clearance " ~ show(slack, 2) ~ " mm = " ~ show(slack / d.reach * radian / degree, 1)
            ~ " deg of leg either way. Shell left outside the spring hole " ~ show(left, 2) ~ " mm. Pin held " ~ show(held, 2) ~ " mm in the shell when locked.";
        println(text);
        if (warnings != "")
        {
            reportFeatureWarning(context, id, warnings ~ text);
        }
        else
        {
            reportFeatureInfo(context, id, text);
        }
    }, { "removeOld" : true, "addGuides" : true, "cutEntry" : true, "cutSockets" : true, "addBoss" : true, "addPins" : true, "addSprings" : true,
            "cutAxle" : true, "checkGaps" : true,
            "pinDiameter" : 2 * millimeter, "pinLength" : 10 * millimeter, "guideDiameter" : 2.1 * millimeter, "socketDiameter" : 2.3 * millimeter,
            "socketDepth" : 4.5 * millimeter, "leadIn" : 0.3 * millimeter, "early" : 1.5 * degree,
            "blockWall" : 1.35 * millimeter, "bossWall" : 1.15 * millimeter, "bossWidth" : 2.1 * millimeter,
            "rodHole" : 1.3 * millimeter, "entryHole" : 2.2 * millimeter,
            "springRoom" : 2.4 * millimeter, "springDiameter" : 1.85 * millimeter, "wireDiameter" : 0.15 * millimeter,
            "springSolid" : 1.95 * millimeter, "springFree" : 8 * millimeter });
