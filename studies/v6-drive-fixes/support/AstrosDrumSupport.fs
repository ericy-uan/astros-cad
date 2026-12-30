FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros V6 drum support and servo joint. Put this AFTER the cable and pin routing feature.
// No lower bearing: one screw clamps drum, servo horn and servo together from under the can.
// Fallback, off by default: a floor bush round a short tube under the drum. Use it only if the side pull test fails.
// Sizes match design.md and support_sizing.py.
// Local dimensions are plain numbers in mm. Can axis Z, Z0 = outside floor, leg 01 along +X.
const FLOOR = 2.5;          // inside face of the floor
const DRUM_FACE = 7.4;      // drum face that the horn lies on
const FRAME_LOW = 10.4;     // underside of the cradle frame
const FRAME_TOP = 20.4;     // top of the cradle frame
const FRAME_X = 13;         // +X end of the cradle frame, outside
const FRAME_Y = 8.5;        // half width of the cradle frame, outside
const POCKET_Y = 6.5;       // half width of the cradle pocket
const DOOR = [-4.5, 7];     // X range of the doorway in the +Y cradle wall
const CASE_X = 11.5;        // half length of the SG92R case
const CASE_Y = 6.1;         // half width of the SG92R case
const EAR_X = 16.25;        // half length over the SG92R ears
const CASE_Z = 22.7;        // case height above the gear side
const BOSS_H = 4.5;         // gear boss height
const TUBE_LOW = 2.6;       // fallback: bottom of the tube under the drum
const TUBE_R = 3.15;        // fallback: outside of that tube
const BUSH_IN = 3.25;       // fallback: bush bore radius
const BUSH_OUT = 5;         // fallback: bush outside radius
const BUSH_TOP = 4;         // fallback: 0.2 below the drum
const HINGE_AT = 28;
const HINGE_UP = 10.5;

const HORN_DROP = { (millimeter) : [2.5, 3.8, 5] } as LengthBoundSpec;
const EAR_DROP = { (millimeter) : [6, 8.8, 12] } as LengthBoundSpec;
const HOLE_SPAN = { (millimeter) : [25, 28, 31] } as LengthBoundSpec;
const CASE_ROOM = { (millimeter) : [22, 23.6, 25] } as LengthBoundSpec;
const EAR_ROOM = { (millimeter) : [32, 33.8, 35] } as LengthBoundSpec;
const PILOT_D = { (millimeter) : [1, 1.6, 2.5] } as LengthBoundSpec;
const LEDGE_T = { (millimeter) : [3, 6, 9] } as LengthBoundSpec;
const OUTPUT_OFF = { (millimeter) : [4, 5.5, 7] } as LengthBoundSpec;
const HEAD_D = { (millimeter) : [3, 4.4, 5] } as LengthBoundSpec;
const SCREW_D = { (millimeter) : [1.6, 2.2, 2.9] } as LengthBoundSpec;
const WEB_T = { (millimeter) : [0.8, 1.5, 2.2] } as LengthBoundSpec;
const HOLE_D = { (millimeter) : [3, 6, 9] } as LengthBoundSpec;
const FOOT_X = { (millimeter) : [2, 3, 3.5] } as LengthBoundSpec;
const DOOR_H = { (millimeter) : [0.5, 2, 3] } as LengthBoundSpec;
const FOOT_Y = { (millimeter) : [3, 5.5, 6] } as LengthBoundSpec;
const HORN_HUB = { (millimeter) : [5.8, 7, 9.4] } as LengthBoundSpec;
const HORN_L = { (millimeter) : [11, 15.6, 16] } as LengthBoundSpec;
const HORN_W = { (millimeter) : [3, 4.6, 4.9] } as LengthBoundSpec;
const HORN_T = { (millimeter) : [1, 1.5, 2.4] } as LengthBoundSpec;

// ---------- small helpers ----------
function rodMm(context is Context, id is Id, a, b, r) returns Query
{
    fCylinder(context, id, { "bottomCenter" : a * millimeter, "topCenter" : b * millimeter, "radius" : r * millimeter });
    return qCreatedBy(id, EntityType.BODY);
}
function axisRod(context is Context, id is Id, z0, z1, r) returns Query
{
    return rodMm(context, id, vector(0, 0, z0), vector(0, 0, z1), r);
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
function show(value, places) returns string
{
    return "" ~ roundToPrecision(value, places);
}
function countOf(context is Context, q is Query) returns number
{
    return size(evaluateQuery(context, q));
}
// Opening swing of leg k about its own hinge. Positive opens the leg outward and down.
function swing(k, angle) returns Transform
{
    const a = k * 120 * degree;
    const hinge = vector(HINGE_AT * cos(a), HINGE_AT * sin(a), HINGE_UP);
    return rotationAround(line(hinge * millimeter, vector(-sin(a), cos(a), 0)), angle);
}
// Point in the leg k frame: r outward, z up.
function legPoint(k, r, z) returns Vector
{
    const a = k * 120 * degree;
    return vector(r * cos(a), r * sin(a), z);
}
// The one solid that holds point p, or an empty array.
function bodiesAt(context is Context, p) returns array
{
    return evaluateQuery(context, qContainsPoint(qAllModifiableSolidBodies(), p * millimeter));
}
function mustFind(context is Context, p, what is string) returns Query
{
    const found = bodiesAt(context, p);
    if (size(found) == 0)
    {
        throw regenError(what ~ " not found at " ~ show(p[0], 1) ~ ", " ~ show(p[1], 1) ~ ", " ~ show(p[2], 1) ~ " mm. Put this feature after the V6 routing feature.");
    }
    if (size(found) > 1)
    {
        println("More than one body at the point for " ~ what ~ ". Using the first.");
    }
    return found[0];
}
function printVolume(context is Context, title is string, body is Query)
{
    println("Volume of " ~ title ~ ": " ~ show(evVolume(context, { "entities" : body }) / (millimeter * millimeter * millimeter), 1) ~ " mm3");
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
// wanted is a reason when contact is intended, or "" when it is not. Returns 1 for a problem.
function checkPair(context is Context, title is string, a is Query, b is Query, wanted is string) returns number
{
    const kind = clashKind(context, a, b);
    if (wanted != "")
    {
        // Touching is wanted here. A true overlap is still a fault.
        println((kind == "OVERLAP" ? "Too tight: " : "Ignored, intentional: ") ~ title ~ " (" ~ wanted ~ "): " ~ kind);
        return kind == "OVERLAP" ? 1 : 0;
    }
    const gap = evDistance(context, { "side0" : a, "side1" : b }).distance / millimeter;
    println(title ~ ": " ~ kind ~ ", gap " ~ show(gap, 3) ~ " mm");
    return kind == "clear" ? 0 : 1;
}
function middle(context is Context, body is Query) returns Vector
{
    const b = evBox3d(context, { "topology" : body, "tight" : true });
    return (b.minCorner + b.maxCorner) / 2 / millimeter;
}
// made: a map with the keys "drum", "horn", "servo", "cradle", and "bush" (an array, empty without the fallback).
function clearance(context is Context, id is Id, made is map, shell is Query) returns number
{
    println("--- Drum support clearance ---");
    var problems = 0;
    problems += checkPair(context, "horn x drum", made.horn, made.drum, "glued and screwed into the drum slot");
    problems += checkPair(context, "servo x horn", made.servo, made.horn, "spline joint");
    problems += checkPair(context, "servo x cradle", made.servo, made.cradle, "ears screwed onto the ledges");
    problems += checkPair(context, "cradle x shell", made.cradle, shell, "post and foot glued to the floor");
    problems += checkPair(context, "servo x drum", made.servo, made.drum, "");
    problems += checkPair(context, "horn x cradle", made.horn, made.cradle, "");
    problems += checkPair(context, "drum x cradle", made.drum, made.cradle, "");
    problems += checkPair(context, "drum x shell", made.drum, shell, "");
    problems += checkPair(context, "horn x shell", made.horn, shell, "");
    problems += checkPair(context, "servo x shell", made.servo, shell, "");

    var parts = [{ "title" : "drum", "body" : made.drum }, { "title" : "horn", "body" : made.horn },
            { "title" : "servo", "body" : made.servo }, { "title" : "cradle", "body" : made.cradle }];
    var known = [shell, made.drum, made.horn, made.servo, made.cradle];
    if (size(made.bush) > 0)
    {
        const bush = made.bush[0];
        problems += checkPair(context, "bush x shell", bush, shell, "glued into the floor");
        problems += checkPair(context, "bush x drum", bush, made.drum, "");
        problems += checkPair(context, "bush x cradle", bush, made.cradle, "");
        parts = append(parts, { "title" : "bush", "body" : bush });
        known = append(known, bush);
    }
    var cords = [];
    for (var k = 0; k < 3; k += 1)
    {
        const code = "arm 0" ~ (k + 1);
        const arm = mustFind(context, legPoint(k, 28, 25), code);
        var moving = [arm];
        const pad = bodiesAt(context, legPoint(k, 29.5, 44.5));
        if (size(pad) > 0)
        {
            moving = append(moving, pad[0]);
        }
        known = concatenateArrays([known, moving]);
        cords = concatenateArrays([cords, bodiesAt(context, legPoint(k, 23, 5.8))]);
        var step = 0;
        for (var angle in [0, 45, 90, 135])
        {
            const turned = id + ("swing" ~ k ~ "x" ~ step);
            step += 1;
            opPattern(context, turned, { "entities" : qUnion(moving), "transforms" : [swing(k, angle * degree)], "instanceNames" : ["posed"] });
            const posed = qCreatedBy(turned, EntityType.BODY);
            for (var part in parts)
            {
                problems += checkPair(context, part.title ~ " x " ~ code ~ " and sole at " ~ angle ~ " deg", part.body, posed, "");
            }
            opDeleteBodies(context, id + ("swingClean" ~ k ~ "x" ~ step), { "entities" : posed });
        }
    }
    println("Not checked here: arms against the shell. This feature does not change that.");

    // Everything else in the studio, for example fairleads, cords, lead saddle, lock parts.
    const others = qSubtraction(qAllModifiableSolidBodies(), qUnion(known));
    if (countOf(context, others) > 0)
    {
        for (var part in parts)
        {
            var seen = {};
            for (var hit in evCollision(context, { "tools" : part.body, "targets" : others }))
            {
                const c = middle(context, hit.targetBody);
                const where = "body centred at " ~ show(c[0], 1) ~ ", " ~ show(c[1], 1) ~ ", " ~ show(c[2], 1);
                if (seen[where] == true)
                {
                    continue;
                }
                seen[where] = true;
                if (part.title == "drum" && size(cords) > 0 && countOf(context, qIntersection([hit.targetBody, qUnion(cords)])) > 0)
                {
                    println("Ignored, intentional: drum x tendon, " ~ where);
                    continue;
                }
                const kind = clashKind(context, part.body, hit.targetBody);
                println("Please look: " ~ part.title ~ " x " ~ where ~ ": " ~ kind);
                if (kind == "OVERLAP")
                {
                    problems += 1;
                }
            }
        }
    }
    println("Problems found: " ~ problems);
    return problems;
}

annotation { "Feature Type Name" : "Astros V6 drum support and servo joint" }
export const astrosDrumSupport = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Screw seat in the drum", "Default" : true }
        definition.drumSeat is boolean;
        annotation { "Name" : "Real servo and horn in place of the block and fit sample", "Default" : true }
        definition.realServo is boolean;
        annotation { "Name" : "Ear ledges in the cradle", "Default" : true }
        definition.ledges is boolean;
        annotation { "Name" : "Front foot on the cradle", "Default" : true }
        definition.foot is boolean;
        annotation { "Name" : "Screwdriver hole in the floor", "Default" : true }
        definition.floorHole is boolean;
        annotation { "Name" : "Doorway in the cradle (only if the drum is too tall to slide in)", "Default" : false }
        definition.doorway is boolean;
        annotation { "Name" : "Fallback only: floor bush under the drum", "Default" : false }
        definition.floorBush is boolean;
        annotation { "Name" : "Clearance check (see FeatureScript notices)", "Default" : true }
        definition.checkGaps is boolean;

        annotation { "Group Name" : "Measure these on your servo", "Collapsed By Default" : false }
        {
            annotation { "Name" : "Boss face to flat face of the fitted horn" }
            isLength(definition.hornDrop, HORN_DROP);
            annotation { "Name" : "Boss face to underside of the ears" }
            isLength(definition.earDrop, EAR_DROP);
            annotation { "Name" : "Ear hole spacing" }
            isLength(definition.holeSpan, HOLE_SPAN);
            annotation { "Name" : "Case centre to output axis" }
            isLength(definition.outputOffset, OUTPUT_OFF);
            annotation { "Name" : "Horn hub diameter" }
            isLength(definition.hornHub, HORN_HUB);
            annotation { "Name" : "Horn arm thickness" }
            isLength(definition.hornThickness, HORN_T);
        }
        annotation { "Group Name" : "Drum, screw and trimmed horn", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Screw head bore" }
            isLength(definition.headBore, HEAD_D);
            annotation { "Name" : "Screw clearance hole" }
            isLength(definition.screwHole, SCREW_D);
            annotation { "Name" : "Drum thickness under the screw head" }
            isLength(definition.web, WEB_T);
            annotation { "Name" : "Horn length, tip to tip, after trimming" }
            isLength(definition.hornLength, HORN_L);
            annotation { "Name" : "Horn arm width after filing" }
            isLength(definition.hornWidth, HORN_W);
            annotation { "Name" : "Screwdriver hole in the floor, diameter" }
            isLength(definition.floorBore, HOLE_D);
        }
        annotation { "Group Name" : "Cradle", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Room for the case between the ledges" }
            isLength(definition.caseRoom, CASE_ROOM);
            annotation { "Name" : "Room for the length over the ears" }
            isLength(definition.earRoom, EAR_ROOM);
            annotation { "Name" : "Ledge depth" }
            isLength(definition.ledgeDepth, LEDGE_T);
            annotation { "Name" : "Pilot hole for the ear screws" }
            isLength(definition.pilot, PILOT_D);
            annotation { "Name" : "Doorway height" }
            isLength(definition.doorHeight, DOOR_H);
            annotation { "Name" : "Front foot size along X" }
            isLength(definition.footX, FOOT_X);
            annotation { "Name" : "Front foot size along Y" }
            isLength(definition.footY, FOOT_Y);
        }
    }
    {
        // 1. Numbers in mm. The horn lies on the drum, so the horn sets the height of the servo.
        const bossZ = DRUM_FACE + definition.hornDrop / millimeter;
        const ledgeZ = bossZ + definition.earDrop / millimeter;
        const mid = -definition.outputOffset / millimeter;
        const seatZ = DRUM_FACE - definition.web / millimeter;
        const headR = definition.headBore / millimeter / 2;
        const screwR = definition.screwHole / millimeter / 2;
        const hubTop = bossZ - 0.3;
        const splineTip = bossZ - 3.2;
        const caseHalf = definition.caseRoom / millimeter / 2;
        const ledgeLow = ledgeZ - definition.ledgeDepth / millimeter;
        const orange = color(0.94, 0.60, 0.16);
        const teal = color(0.21, 0.53, 0.57);

        if (definition.ledges && !definition.realServo)
        {
            throw regenError("The ear ledges only fit the real servo shape. Switch on the real servo and horn as well.");
        }
        if (definition.floorBush && !(definition.drumSeat && definition.floorHole && definition.doorway))
        {
            throw regenError("The fallback bush needs the screw seat, the floor hole and the doorway switched on as well.");
        }
        var warnings = [];
        if (definition.realServo && !definition.drumSeat)
        {
            warnings = append(warnings, "Without the screw seat the centre screw has no room for its head.");
        }
        if (headR > 2.2)
        {
            warnings = append(warnings, "The screw head bore is over 4.4 mm. Ask the cords job before going near the cord anchors at R3.4.");
        }
        if (headR < screwR + 0.5)
        {
            warnings = append(warnings, "The screw head has less than 0.5 mm of seat.");
        }
        if (definition.floorHole && definition.floorBore / millimeter < 2 * headR)
        {
            warnings = append(warnings, "The screw head will not pass through the floor hole.");
        }
        if (definition.realServo && splineTip < DRUM_FACE + 0.3)
        {
            warnings = append(warnings, "The spline tip is close to the drum. Check that the screw still clamps the horn.");
        }
        if (definition.realServo && bossZ + BOSS_H + CASE_Z > 38.41)
        {
            warnings = append(warnings, "The servo top is above Z38.4. Move the lead saddle up.");
        }

        // 2. Find the present parts before changing anything.
        var shell = mustFind(context, vector(8, 0, 1.25), "Shell floor");
        var drum = mustFind(context, vector(0, 5, 4.8), "Common shaft");
        var cradle = mustFind(context, vector(-24, 0, 5), "Floor cradle");
        var servo = mustFind(context, vector(-5, 0, 25), "Servo");
        var horn = mustFind(context, vector(3, 0, 8.7), "Horn insert");
        if (size(bodiesAt(context, vector(0, 0, -1.5))) > 0)
        {
            warnings = append(warnings, "Something covers the floor hole from below, perhaps a base ring rib. Use the dish ring, which is open to R12.");
        }

        // Fallback tube under the drum. It turns in the floor bush.
        if (definition.floorBush)
        {
            const tube = axisRod(context, id + "tube", TUBE_LOW, 4.7, TUBE_R);
            uniteAll(context, id + "tubeJoin", [drum, tube]);
            drum = mustFind(context, vector(0, 5, 4.8), "Common shaft after adding the tube");
        }
        // Read the real underside of the drum, in case another feature made it taller.
        const drumLow = evBox3d(context, { "topology" : drum, "tight" : true }).minCorner[2] / millimeter;
        const doorTop = FRAME_LOW + (definition.doorway ? definition.doorHeight / millimeter : 0);
        if (hubTop - drumLow > doorTop - FLOOR - 0.4)
        {
            warnings = append(warnings, "The drum with its horn is too tall to slide in under the cradle. Switch on the doorway or make it higher.");
        }

        // 3. Drum: fill the old 2.5 bore under the horn, then cut the head bore and screw hole.
        if (definition.drumSeat)
        {
            const plug = axisRod(context, id + "plug", seatZ, DRUM_FACE, headR);
            uniteAll(context, id + "plugJoin", [drum, plug]);
            drum = mustFind(context, vector(0, 5, 4.8), "Common shaft after filling");
            const headTool = axisRod(context, id + "headTool", drumLow - 1, seatZ, headR);
            const screwTool = axisRod(context, id + "screwTool", seatZ - 0.5, DRUM_FACE + 0.5, screwR);
            cutFrom(context, id + "seatCut", drum, qUnion([headTool, screwTool]));
            drum = mustFind(context, vector(0, 5, 4.8), "Common shaft after cutting");
            nameBody(context, drum, "SG90 - Common shaft, screw seat", orange);
            printVolume(context, "common shaft with screw seat", drum);
        }

        // 4. Horn and servo. Both are bought parts drawn as envelopes. Output points down. Measure yours.
        if (definition.realServo)
        {
            const halfL = definition.hornLength / millimeter / 2;
            const halfW = definition.hornWidth / millimeter / 2;
            opDeleteBodies(context, id + "oldHorn", { "entities" : horn });
            const hub = axisRod(context, id + "hub", DRUM_FACE, hubTop, definition.hornHub / millimeter / 2);
            const arms = blockMm(context, id + "arms", vector(-halfL, -halfW, DRUM_FACE), vector(halfL, halfW, DRUM_FACE + definition.hornThickness / millimeter));
            uniteAll(context, id + "hornJoin", [hub, arms]);
            const socket = axisRod(context, id + "socket", splineTip - 0.1, hubTop + 1, 2.45);
            const through = axisRod(context, id + "through", DRUM_FACE - 0.5, splineTip + 0.5, screwR);
            cutFrom(context, id + "hornCut", hub, qUnion([socket, through]));
            horn = hub;
            nameBody(context, horn, "Servo horn, trimmed and glued into the drum (bought)", color(0.92, 0.92, 0.88));
            printVolume(context, "trimmed horn", horn);

            const low = bossZ + BOSS_H;
            opDeleteBodies(context, id + "oldServo", { "entities" : servo });
            const body = blockMm(context, id + "case", vector(mid - CASE_X, -CASE_Y, low), vector(mid + CASE_X, CASE_Y, low + CASE_Z));
            const ears = blockMm(context, id + "ears", vector(mid - EAR_X, -CASE_Y, ledgeZ), vector(mid + EAR_X, CASE_Y, ledgeZ + 2.5));
            const boss = axisRod(context, id + "boss", bossZ, low + 0.5, 5.4);
            const spline = axisRod(context, id + "spline", splineTip, bossZ + 0.5, 2.4);
            uniteAll(context, id + "servoJoin", [body, ears, boss, spline]);
            servo = body;
            nameBody(context, servo, "SG92R envelope, real shape (bought)", color(0.11, 0.35, 0.70));
            printVolume(context, "SG92R envelope", servo);
        }

        // 5. Cradle: ledges under both servo ears, and one wide foot at the free end, away from cord 01.
        if (definition.ledges || definition.foot || definition.doorway)
        {
            var added = [cradle];
            if (definition.ledges)
            {
                added = append(added, blockMm(context, id + "ledgeA", vector(-22.5, -POCKET_Y - 0.5, ledgeLow), vector(mid - caseHalf, POCKET_Y + 0.5, ledgeZ)));
                added = append(added, blockMm(context, id + "ledgeB", vector(mid + caseHalf, -POCKET_Y - 0.5, ledgeLow), vector(11.5, POCKET_Y + 0.5, ledgeZ)));
            }
            if (definition.foot)
            {
                const inX = FRAME_X - definition.footX / millimeter;
                const inY = FRAME_Y - definition.footY / millimeter;
                added = append(added, blockMm(context, id + "foot", vector(inX, -FRAME_Y, FLOOR), vector(FRAME_X, -inY, FRAME_LOW + 0.5)));
            }
            if (size(added) > 1)
            {
                uniteAll(context, id + "cradleJoin", added);
                cradle = mustFind(context, vector(-24, 0, 5), "Floor cradle after joining");
            }
            if (definition.doorway)
            {
                const door = blockMm(context, id + "door", vector(DOOR[0], POCKET_Y - 0.5, FRAME_LOW - 1), vector(DOOR[1], FRAME_Y + 1, doorTop));
                cutFrom(context, id + "doorCut", cradle, door);
                cradle = mustFind(context, vector(-24, 0, 5), "Floor cradle after the doorway");
            }
            if (definition.ledges)
            {
                const halfHole = definition.holeSpan / millimeter / 2;
                const halfEar = definition.earRoom / millimeter / 2;
                const pilotR = definition.pilot / millimeter / 2;
                const holeA = rodMm(context, id + "holeA", vector(mid - halfHole, 0, ledgeLow - 1), vector(mid - halfHole, 0, ledgeZ + 1), pilotR);
                const holeB = rodMm(context, id + "holeB", vector(mid + halfHole, 0, ledgeLow - 1), vector(mid + halfHole, 0, ledgeZ + 1), pilotR);
                const room = blockMm(context, id + "earRoom", vector(mid - halfEar, -POCKET_Y, ledgeZ), vector(mid + halfEar, POCKET_Y, max(ledgeZ, FRAME_TOP) + 1));
                cutFrom(context, id + "cradleCut", cradle, qUnion([holeA, holeB, room]));
                cradle = mustFind(context, vector(-24, 0, 5), "Floor cradle after cutting");
            }
            nameBody(context, cradle, "SG90 - Floor cradle, ledges and front foot", teal);
            printVolume(context, "floor cradle", cradle);
        }

        // 6. Floor: one hole on the axis so a screwdriver reaches the screw from outside.
        var bush = [];
        if (definition.floorHole)
        {
            const boreR = definition.floorBush ? BUSH_OUT + 0.1 : definition.floorBore / millimeter / 2;
            const bore = axisRod(context, id + "floorTool", -1, FLOOR + 1, boreR);
            cutFrom(context, id + "floorCut", shell, bore);
            shell = mustFind(context, vector(8, 0, 1.25), "Shell floor after cutting");
            printVolume(context, "shell with floor hole", shell);
        }
        if (definition.floorBush)
        {
            const ring = axisRod(context, id + "bush", 0, BUSH_TOP, BUSH_OUT);
            const core = axisRod(context, id + "bushCore", -1, BUSH_TOP + 1, BUSH_IN);
            cutFrom(context, id + "bushCut", ring, core);
            nameBody(context, ring, "SG90 - Floor bush, fallback", orange);
            printVolume(context, "floor bush", ring);
            bush = [ring];
        }

        // 7. Report.
        const text = "Servo boss face Z" ~ show(bossZ, 2) ~ ", ear ledges Z" ~ show(ledgeZ, 2) ~ ", screw head seat Z" ~ show(seatZ, 2)
            ~ ". A 2.0 x 6 screw puts " ~ show(6 - (splineTip - seatZ), 1) ~ " mm of thread in the servo shaft.";
        println(text);
        if (definition.checkGaps)
        {
            const problems = clearance(context, id + "gaps", { "drum" : drum, "horn" : horn, "servo" : servo, "cradle" : cradle, "bush" : bush }, shell);
            if (problems > 0)
            {
                warnings = append(warnings, "Unwanted contacts found: " ~ problems ~ ". See the notices.");
            }
        }
        if (size(warnings) > 0)
        {
            var alert = "";
            for (var w in warnings)
            {
                alert = alert ~ w ~ " ";
            }
            reportFeatureWarning(context, id, alert ~ text);
        }
        else
        {
            reportFeatureInfo(context, id, text);
        }
    }, { "drumSeat" : true, "realServo" : true, "ledges" : true, "foot" : true, "floorHole" : true, "doorway" : false, "floorBush" : false, "checkGaps" : true,
            "hornDrop" : 3.8 * millimeter, "earDrop" : 8.8 * millimeter, "holeSpan" : 28 * millimeter, "outputOffset" : 5.5 * millimeter,
            "hornHub" : 7 * millimeter, "hornThickness" : 1.5 * millimeter,
            "headBore" : 4.4 * millimeter, "screwHole" : 2.2 * millimeter, "web" : 1.5 * millimeter,
            "hornLength" : 15.6 * millimeter, "hornWidth" : 4.6 * millimeter, "floorBore" : 6 * millimeter,
            "caseRoom" : 23.6 * millimeter, "earRoom" : 33.8 * millimeter, "ledgeDepth" : 6 * millimeter, "pilot" : 1.6 * millimeter,
            "doorHeight" : 2 * millimeter, "footX" : 3 * millimeter, "footY" : 5.5 * millimeter });
