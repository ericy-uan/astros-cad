FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros V6 core: parachute plate, spine, lid fixing and switch opening. Put it after the dish ring, legs folded.
// Parachute line -> top plate -> four M3 screws -> can wall. The lid carries no parachute load.
// The spine hangs from the plate, so everything lifts out of the top as one unit.
// Local dimensions are plain numbers in mm. Can axis Z, Z0 = outside floor, leg 01 along +X.
const BORE = 30.2;          // inside radius of the can
const WALL = 32;            // outside radius of the can
const LID_LOW = 108;        // underside of the lid disc
const LID_TOP = 111;
const A_OUT = -9.5;         // ballast plate, outer and inner face
const A_IN = -6.5;
const B_IN = 6.5;           // battery plate, inner and outer face
const B_OUT = 9;
const SPINE_X = -20;        // web side of the spine
const WIDE_X = 23.5;        // open side, above the catch brackets
const NARROW_X = 20;        // open side, below them
const STEP_Z = 46;          // the spine is wider above this height
const FOOT_Z = 21;          // bottom of the two plates
const HOLD_L = -15.75;      // X of the two screws that hold the spine to the plate
const HOLD_R = 13.75;
const LID_AT = [[9, -21], [-9, 21]];

const PLATE_TOP = { (millimeter) : [90, 103.8, 103.9] } as LengthBoundSpec;
const PLATE_T = { (millimeter) : [4, 6, 8] } as LengthBoundSpec;
const PLATE_GAP = { (millimeter) : [0.1, 0.3, 1] } as LengthBoundSpec;
const LINE_HOLE = { (millimeter) : [3, 5, 6] } as LengthBoundSpec;
const LINE_SPAN = { (millimeter) : [8, 10, 12] } as LengthBoundSpec;
const INSERT_D = { (millimeter) : [3.5, 4, 4.6] } as LengthBoundSpec;
const BAT_W = { (millimeter) : [20, 35, 36] } as LengthBoundSpec;
const BAT_T = { (millimeter) : [3, 5, 5.6] } as LengthBoundSpec;
const BAT_L = { (millimeter) : [30, 62, 64] } as LengthBoundSpec;
const BAT_Z = { (millimeter) : [30, 34, 60] } as LengthBoundSpec;
const BAR_L = { (millimeter) : [31, 31, 70] } as LengthBoundSpec;
const SW_L = { (millimeter) : [8, 13.7, 16] } as LengthBoundSpec;
const SW_W = { (millimeter) : [5, 8.7, 11] } as LengthBoundSpec;
const SW_FACE = { (millimeter) : [22, 24.2, 27] } as LengthBoundSpec;
const SW_Z = { (millimeter) : [60, 72, 76] } as LengthBoundSpec;
const SW_OUT = { (millimeter) : [1, 5, 8] } as LengthBoundSpec;
const WIN_H = { (millimeter) : [10, 18, 24] } as LengthBoundSpec;
const WIN_W = { (millimeter) : [8, 13, 18] } as LengthBoundSpec;

// ---------- small helpers ----------
function rodMm(context is Context, id is Id, a, b, r) returns Query
{
    fCylinder(context, id, { "bottomCenter" : a * millimeter, "topCenter" : b * millimeter, "radius" : r * millimeter });
    return qCreatedBy(id, EntityType.BODY);
}
function coneMm(context is Context, id is Id, a, b, ra, rb) returns Query
{
    fCone(context, id, { "bottomCenter" : a * millimeter, "topCenter" : b * millimeter, "bottomRadius" : ra * millimeter, "topRadius" : rb * millimeter });
    return qCreatedBy(id, EntityType.BODY);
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
function cutFrom(context is Context, id is Id, target is Query, tools is array)
{
    opBoolean(context, id, { "targets" : target, "tools" : qUnion(tools), "operationType" : BooleanOperationType.SUBTRACTION });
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
function mustFind(context is Context, p, what is string) returns Query
{
    const found = evaluateQuery(context, qContainsPoint(qAllModifiableSolidBodies(), p * millimeter));
    if (size(found) == 0)
    {
        throw regenError(what ~ " not found at " ~ show(p[0], 1) ~ ", " ~ show(p[1], 1) ~ ", " ~ show(p[2], 1) ~ " mm.");
    }
    return found[0];
}
function volumeMm(context is Context, body is Query) returns number
{
    return evVolume(context, { "entities" : body }) / (millimeter * millimeter * millimeter);
}
// Round the edges that a cut has just made. Goes on without it if Onshape cannot.
function softEdges(context is Context, id is Id, cutId is Id, r, title is string)
{
    try
    {
        opFillet(context, id, { "entities" : qCreatedBy(cutId, EntityType.EDGE), "radius" : r * millimeter });
        println("Rounded edges on " ~ title ~ ".");
    }
    catch
    {
        println("PLEASE FIX: edges on " ~ title ~ " are still sharp.");
    }
}
// Countersunk M3 from a flush head at p, going along direction n.
function screwMm(context is Context, id is Id, p, n, long, title is string) returns Query
{
    const head = coneMm(context, id + "head", p, p + n * 1.35, 2.85, 1.5);
    const shank = rodMm(context, id + "shank", p + n * 1.3, p + n * long, 1.5);
    uniteAll(context, id + "join", [head, shank]);
    nameBody(context, head, title, color(0.55, 0.58, 0.63));
    return head;
}
// Countersunk clearance hole, starting just outside the surface at p.
function sinkTools(context is Context, id is Id, p, n, deep) returns array
{
    return [coneMm(context, id + "sink", p - n * 0.05, p + n * 1.5, 3.15, 1.6),
            rodMm(context, id + "clear", p - n * 0.5, p + n * deep, 1.7)];
}
function deepHits(context is Context, tools is Query, targets is Query) returns number
{
    var n = 0;
    for (var hit in evCollision(context, { "tools" : tools, "targets" : targets }))
    {
        const t = hit["type"];
        if (t == ClashType.INTERFERE || t == ClashType.TARGET_IN_TOOL || t == ClashType.TOOL_IN_TARGET)
        {
            n += 1;
        }
    }
    return n;
}
function wallDir(k) returns Vector
{
    return vector(cos(k * 90 * degree), sin(k * 90 * degree), 0);
}

// ---------- parts ----------
function buildPlate(context is Context, id is Id, d is map) returns Query
{
    const low = d.top - d.thick;
    const plate = rodMm(context, id + "disc", vector(0, 0, low), vector(0, 0, d.top), d.plateR);
    var parts = [plate];
    for (var k = 0; k < 4; k += 1)
    {
        // Two opposite corners are enough: the blocks line up with X or Y.
        const n = wallDir(k);
        const s = vector(-n[1], n[0], 0);
        const a = n * 22 - s * 5;
        const b = n * 31 + s * 5;
        parts = append(parts, blockMm(context, id + ("boss" ~ k), vector(a[0], a[1], d.top - 8.8), vector(b[0], b[1], d.top)));
    }
    uniteAll(context, id + "join", parts);
    const ring = rodMm(context, id + "ringOut", vector(0, 0, d.top - 12), vector(0, 0, d.top + 3), 46);
    const ringIn = rodMm(context, id + "ringIn", vector(0, 0, d.top - 13), vector(0, 0, d.top + 4), d.plateR);
    cutFrom(context, id + "ringCut", ring, [ringIn]);

    var tools = [ring];
    // Battery hatch, cable gap, and three openings for wires and antenna leads.
    tools = append(tools, blockMm(context, id + "hatch", vector(d.batX - d.batW / 2 - 0.75, B_OUT - 0.1, low - 1), vector(d.batX + d.batW / 2 + 0.75, d.pocketY + 0.7, d.top + 1)));
    tools = append(tools, blockMm(context, id + "cable", vector(-9, 5.5, low - 1), vector(9, B_OUT + 0.5, d.top + 1)));
    const holes = [[-31, 8, -17.5, 20], [-31, -31, -5.5, -13.5], [14, -31, 31, -13.5]];
    for (var i = 0; i < size(holes); i += 1)
    {
        const h = holes[i];
        const slab = blockMm(context, id + ("open" ~ i), vector(h[0], h[1], low - 1), vector(h[2], h[3], d.top + 1));
        const keep = rodMm(context, id + ("keep" ~ i), vector(0, 0, low - 1), vector(0, 0, d.top + 1), 26);
        opBoolean(context, id + ("clip" ~ i), { "tools" : qUnion([slab, keep]), "operationType" : BooleanOperationType.INTERSECTION });
        tools = append(tools, qUnion([slab, keep, qCreatedBy(id + ("clip" ~ i), EntityType.BODY)]));
    }
    for (var k = 0; k < 4; k += 1)
    {
        const n = wallDir(k);
        const c = vector(0, 0, d.top - 4.4);
        tools = append(tools, rodMm(context, id + ("wall" ~ k), c + n * 22.9, c + n * 32, d.insertD / 2));
    }
    for (var i = 0; i < 2; i += 1)
    {
        const at = LID_AT[i];
        tools = append(tools, rodMm(context, id + ("lid" ~ i), vector(at[0], at[1], low - 1), vector(at[0], at[1], d.top + 1), d.insertD / 2));
        tools = concatenateArrays([tools, sinkTools(context, id + ("hold" ~ i), vector(i == 0 ? HOLD_L : HOLD_R, 0, d.top), vector(0, 0, -1), d.thick + 1)]);
    }
    cutFrom(context, id + "trim", plate, tools);

    const lineA = rodMm(context, id + "lineA", vector(-d.span / 2, 0, low - 1), vector(-d.span / 2, 0, d.top + 1), d.lineD / 2);
    const lineB = rodMm(context, id + "lineB", vector(d.span / 2, 0, low - 1), vector(d.span / 2, 0, d.top + 1), d.lineD / 2);
    cutFrom(context, id + "lineCut", plate, [lineA, lineB]);
    softEdges(context, id + "lineSoft", id + "lineCut", 1, "the parachute line holes");
    nameBody(context, plate, "Core | Parachute plate", color(0.86, 0.30, 0.24));
    return plate;
}
function slotTools(context is Context, id is Id, z0, z1, r) returns array
{
    return [blockMm(context, id + "mid", vector(-r, A_OUT - 1, z0), vector(r, A_IN + 1, z1)),
            rodMm(context, id + "low", vector(0, A_OUT - 1, z0), vector(0, A_IN + 1, z0), r),
            rodMm(context, id + "high", vector(0, A_OUT - 1, z1), vector(0, A_IN + 1, z1), r)];
}
function buildSpine(context is Context, id is Id, d is map) returns Query
{
    const high = d.top - d.thick;
    const left = d.batX - d.batW / 2 - 0.4;
    const right = d.batX + d.batW / 2 + 0.4;
    const lipLow = max(STEP_Z, d.batZ);
    const lipHigh = high - 1.8;
    const boxes = [
            [[SPINE_X, A_OUT, FOOT_Z], [NARROW_X, A_IN, STEP_Z + 0.5]],         // ballast plate
            [[SPINE_X, A_OUT, STEP_Z], [WIDE_X, A_IN, high]],
            [[SPINE_X, B_IN, FOOT_Z], [NARROW_X, B_OUT, STEP_Z + 0.5]],         // battery plate
            [[SPINE_X, B_IN, STEP_Z], [WIDE_X, B_OUT, high]],
            [[SPINE_X, -7, 40], [SPINE_X + 3, 7, high]],                        // web, above the servo
            [[SPINE_X + 1, -7, high - 8.8], [-11.5, 7, high]],                  // two screw blocks
            [[9.5, -7, high - 8.8], [18, 7, high]],
            [[-10, -11.4, 13], [10, -8.9, 23.8]],                               // two lips over the servo cradle
            [[-10, 8.9, 13], [10, 11.4, 26]],
            [[-8, B_OUT - 0.5, d.batZ - 2], [18, 15.2, d.batZ]],                // battery shelf
            [[right, B_OUT - 0.5, lipLow], [right + 1.6, d.pocketY + 1.5, lipHigh]],
            [[right - 2.4, d.pocketY, lipLow], [right + 1.6, d.pocketY + 1.5, lipHigh]],
            [[left - 1.6, B_OUT - 0.5, lipLow], [left, d.pocketY + 1.5, lipHigh]],
            [[left - 1.6, d.pocketY, lipLow], [left + 2.4, d.pocketY + 1.5, lipHigh]],
            [[-d.faceX, -8, d.swZ - 12], [SPINE_X + 0.5, 8, d.swZ + 12]]];      // switch box
    var parts = [];
    for (var i = 0; i < size(boxes); i += 1)
    {
        parts = append(parts, blockMm(context, id + ("box" ~ i), boxes[i][0] as Vector, boxes[i][1] as Vector));
    }
    const spine = parts[0];
    uniteAll(context, id + "join", parts);

    var tools = [
            blockMm(context, id + "swRoom", vector(-d.faceX + 1.5, -6.5, d.swZ - 10), vector(SPINE_X + 3.5, 6.5, d.swZ + 10)),
            blockMm(context, id + "swHole", vector(-d.faceX - 1, -d.swW / 2, d.swZ - d.swL / 2), vector(-d.faceX + 2, d.swW / 2, d.swZ + d.swL / 2)),
            blockMm(context, id + "leadGap", vector(-9, B_IN - 0.5, high - 8), vector(9, B_OUT + 1, high + 1)),
            rodMm(context, id + "insertL", vector(HOLD_L, 0, high - 7.5), vector(HOLD_L, 0, high + 1), d.insertD / 2),
            rodMm(context, id + "insertR", vector(HOLD_R, 0, high - 7.5), vector(HOLD_R, 0, high + 1), d.insertD / 2)];
    tools = concatenateArrays([tools, slotTools(context, id + "slotA", 43, 60, 1.7), slotTools(context, id + "slotB", 66, 87, 1.7)]);
    // Cable tie slots for the circuit boards.
    for (var i = 0; i < 3; i += 1)
    {
        const z = 50 + 16 * i;
        tools = append(tools, blockMm(context, id + ("tieL" ~ i), vector(-15.5, A_OUT - 1, z), vector(-13.5, A_IN + 1, z + 5)));
        tools = append(tools, blockMm(context, id + ("tieR" ~ i), vector(17, A_OUT - 1, z), vector(19, A_IN + 1, z + 5)));
    }
    cutFrom(context, id + "trim", spine, tools);
    nameBody(context, spine, "Core | Spine", color(0.21, 0.53, 0.57));
    return spine;
}
function changeLid(context is Context, id is Id, d is map)
{
    const lid = mustFind(context, vector(15, 0, 109.5), "Lid");
    var parts = [lid];
    var tools = [];
    for (var i = 0; i < 2; i += 1)
    {
        const at = LID_AT[i];
        parts = append(parts, rodMm(context, id + ("post" ~ i), vector(at[0], at[1], d.top + 0.1), vector(at[0], at[1], LID_LOW + 0.5), 4.2));
        tools = concatenateArrays([tools, sinkTools(context, id + ("sink" ~ i), vector(at[0], at[1], LID_TOP), vector(0, 0, -1), 9)]);
    }
    uniteAll(context, id + "join", parts);
    cutFrom(context, id + "drill", mustFind(context, vector(15, 0, 109.5), "Lid after joining"), tools);
    const r = d.lineD / 2 + 2;
    const slot = [rodMm(context, id + "endA", vector(-d.span / 2, 0, 105), vector(-d.span / 2, 0, 113), r),
            rodMm(context, id + "endB", vector(d.span / 2, 0, 105), vector(d.span / 2, 0, 113), r),
            blockMm(context, id + "middle", vector(-d.span / 2, -r, 105), vector(d.span / 2, r, 113))];
    uniteAll(context, id + "slotJoin", slot);
    cutFrom(context, id + "slotCut", mustFind(context, vector(15, 0, 109.5), "Lid after drilling"), [slot[0]]);
    softEdges(context, id + "slotSoft", id + "slotCut", 1, "the lid slot");
}
function changeShell(context is Context, id is Id, d is map, makeWindow is boolean)
{
    const shell = mustFind(context, vector(-31.1, 0, 49), "Can body");
    var tools = [];
    for (var k = 0; k < 4; k += 1)
    {
        const n = wallDir(k);
        tools = concatenateArrays([tools, sinkTools(context, id + ("wall" ~ k), n * WALL + vector(0, 0, d.top - 4.4), -n, 2.1)]);
    }
    if (makeWindow)
    {
        const y = d.winW / 2;
        const z = d.winH / 2;
        const c = 3;
        tools = append(tools, blockMm(context, id + "tall", vector(-34, -y + c, d.swZ - z), vector(-29, y - c, d.swZ + z)));
        tools = append(tools, blockMm(context, id + "broad", vector(-34, -y, d.swZ - z + c), vector(-29, y, d.swZ + z - c)));
        for (var i = 0; i < 4; i += 1)
        {
            const at = vector(0, (i < 2 ? 1 : -1) * (y - c), d.swZ + (i % 2 == 0 ? 1 : -1) * (z - c));
            tools = append(tools, rodMm(context, id + ("corner" ~ i), at + vector(-34, 0, 0), at + vector(-29, 0, 0), c));
        }
    }
    cutFrom(context, id + "cut", shell, tools);
}

annotation { "Feature Type Name" : "Astros V6 core" }
export const astrosCore = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Switch opening in the can wall", "Default" : true }
        definition.makeWindow is boolean;
        annotation { "Name" : "Draw screws, battery, switch, ballast and line", "Default" : true }
        definition.drawBought is boolean;
        annotation { "Name" : "Check it slides in and the battery slides out", "Default" : true }
        definition.checkSlide is boolean;

        annotation { "Group Name" : "Parachute plate", "Collapsed By Default" : false }
        {
            annotation { "Name" : "Top of the plate Z" }
            isLength(definition.plateTop, PLATE_TOP);
            annotation { "Name" : "Plate thickness" }
            isLength(definition.plateThick, PLATE_T);
            annotation { "Name" : "Gap to the can wall" }
            isLength(definition.plateGap, PLATE_GAP);
            annotation { "Name" : "Line hole diameter" }
            isLength(definition.lineHole, LINE_HOLE);
            annotation { "Name" : "Line hole spacing" }
            isLength(definition.lineSpan, LINE_SPAN);
            annotation { "Name" : "Hole for M3 brass inserts" }
            isLength(definition.insertHole, INSERT_D);
        }
        annotation { "Group Name" : "Battery and ballast", "Collapsed By Default" : false }
        {
            annotation { "Name" : "Battery width" }
            isLength(definition.batteryWidth, BAT_W);
            annotation { "Name" : "Battery thickness" }
            isLength(definition.batteryThick, BAT_T);
            annotation { "Name" : "Battery length" }
            isLength(definition.batteryLong, BAT_L);
            annotation { "Name" : "Battery shelf Z" }
            isLength(definition.batteryZ, BAT_Z);
            annotation { "Name" : "Steel strip length" }
            isLength(definition.barLong, BAR_L);
        }
        annotation { "Group Name" : "Master switch (measure yours)", "Collapsed By Default" : false }
        {
            annotation { "Name" : "Panel hole length" }
            isLength(definition.switchLong, SW_L);
            annotation { "Name" : "Panel hole width" }
            isLength(definition.switchWide, SW_W);
            annotation { "Name" : "Height above the panel" }
            isLength(definition.switchOut, SW_OUT);
            annotation { "Name" : "Panel distance from the can axis" }
            isLength(definition.switchFace, SW_FACE);
            annotation { "Name" : "Switch height Z" }
            isLength(definition.switchZ, SW_Z);
            annotation { "Name" : "Wall opening height" }
            isLength(definition.windowHigh, WIN_H);
            annotation { "Name" : "Wall opening width" }
            isLength(definition.windowWide, WIN_W);
        }
    }
    {
        const d = { "top" : definition.plateTop / millimeter, "thick" : definition.plateThick / millimeter, "plateR" : BORE - definition.plateGap / millimeter,
                "lineD" : definition.lineHole / millimeter, "span" : definition.lineSpan / millimeter, "insertD" : definition.insertHole / millimeter,
                "batW" : definition.batteryWidth / millimeter, "batT" : definition.batteryThick / millimeter, "batL" : definition.batteryLong / millimeter,
                "batZ" : definition.batteryZ / millimeter, "batX" : 4, "pocketY" : 15.4, "bar" : definition.barLong / millimeter,
                "swL" : definition.switchLong / millimeter, "swW" : definition.switchWide / millimeter, "swOut" : definition.switchOut / millimeter,
                "faceX" : definition.switchFace / millimeter, "swZ" : definition.switchZ / millimeter,
                "winH" : definition.windowHigh / millimeter, "winW" : definition.windowWide / millimeter };
        const fixed = evaluateQuery(context, qAllModifiableSolidBodies());
        const lid = mustFind(context, vector(15, 0, 109.5), "Lid");
        const under = d.top - d.thick;
        const steel = color(0.55, 0.58, 0.63);
        var warnings = [];
        if (d.batZ + d.batL > LID_LOW - 5)
        {
            warnings = append(warnings, "The battery leaves less than 5 mm for foam and its leads under the lid.");
        }
        if (sqrt((d.faceX + d.swOut) ^ 2 + 16) > BORE - 0.2)
        {
            warnings = append(warnings, "The switch will scrape the can when the core slides in. Move its panel inwards.");
        }

        // 1. Build the two new parts, then change the lid and the can.
        const plate = buildPlate(context, id + "plate", d);
        const spine = buildSpine(context, id + "spine", d);
        changeLid(context, id + "lid", d);
        changeShell(context, id + "shell", d, definition.makeWindow);

        // 2. Bought parts, drawn as simple shapes.
        var riding = [plate, spine];
        var battery = [];
        if (definition.drawBought)
        {
            for (var k = 0; k < 4; k += 1)
            {
                const n = wallDir(k);
                screwMm(context, id + ("wallScrew" ~ k), n * (WALL - 0.1) + vector(0, 0, d.top - 4.4), -n, 8, "M3 x 8 countersunk | can wall " ~ (k + 1));
            }
            for (var i = 0; i < 2; i += 1)
            {
                screwMm(context, id + ("lidScrew" ~ i), vector(LID_AT[i][0], LID_AT[i][1], LID_TOP - 0.05), vector(0, 0, -1), 12, "M3 x 12 countersunk | lid " ~ (i + 1));
                riding = append(riding, screwMm(context, id + ("holdScrew" ~ i), vector(i == 0 ? HOLD_L : HOLD_R, 0, d.top - 0.05), vector(0, 0, -1), 12, "M3 x 12 countersunk | spine " ~ (i + 1)));
            }
            const cell = blockMm(context, id + "battery", vector(d.batX - d.batW / 2, 9.5, d.batZ), vector(d.batX + d.batW / 2, 9.5 + d.batT, d.batZ + d.batL));
            nameBody(context, cell, "Battery 1200 mAh (bought)", color(0.80, 0.80, 0.84));
            battery = [cell];

            // A short strip moves up so that its lower screw still clears the servo.
            const z0 = max(24.5, 63 - d.bar);
            const bar = blockMm(context, id + "bar", vector(-12.5, A_OUT - 5, z0), vector(12.5, A_OUT, z0 + d.bar));
            var drills = [];
            for (var i = 0; i < 2; i += 1)
            {
                const z = z0 + d.bar - (i == 0 ? 8 : 20);
                if (!((z >= 43 && z <= 60) || (z >= 66 && z <= 87)))
                {
                    warnings = append(warnings, "A ballast screw at Z" ~ show(z, 1) ~ " misses the slots. Drill the strip somewhere else.");
                }
                drills = append(drills, rodMm(context, id + ("barDrill" ~ i), vector(0, A_OUT - 6, z), vector(0, A_OUT + 1, z), 1.6));
                const bolt = rodMm(context, id + ("barBolt" ~ i), vector(0, A_OUT - 5.5, z), vector(0, A_OUT + 11, z), 1.5);
                const head = rodMm(context, id + ("barHead" ~ i), vector(0, A_OUT - 8, z), vector(0, A_OUT - 5, z), 2.75);
                const nut = rodMm(context, id + ("barNut" ~ i), vector(0, A_IN, z), vector(0, A_IN + 4, z), 3.2);
                uniteAll(context, id + ("barJoin" ~ i), [bolt, head, nut]);
                nameBody(context, bolt, "M3 x 16 and lock nut | ballast " ~ (i + 1), steel);
                riding = append(riding, bolt);
            }
            cutFrom(context, id + "barCut", bar, drills);
            nameBody(context, bar, "Steel ballast strip, cut after weighing", steel);

            const rocker = blockMm(context, id + "rocker", vector(-d.faceX - d.swOut, -3.5, d.swZ - 6), vector(-d.faceX - 1, 3.5, d.swZ + 6));
            const bezel = blockMm(context, id + "bezel", vector(-d.faceX - 1.8, -5.25, d.swZ - 7.5), vector(-d.faceX, 5.25, d.swZ + 7.5));
            const inner = blockMm(context, id + "swBody", vector(-d.faceX - 0.5, -d.swW / 2 + 0.1, d.swZ - d.swL / 2 + 0.1), vector(-d.faceX + 12.2, d.swW / 2 - 0.1, d.swZ + d.swL / 2 - 0.1));
            uniteAll(context, id + "swJoin", [bezel, rocker, inner]);
            nameBody(context, bezel, "Master switch, 3 A rocker (bought)", color(0.15, 0.15, 0.17));
            riding = concatenateArrays([riding, [bar, bezel]]);

            const zLow = under - 1.3;
            const cord = rodMm(context, id + "cordA", vector(-d.span / 2, 0, zLow - 1.25), vector(-d.span / 2, 0, LID_TOP), 1.25);
            const cordB = rodMm(context, id + "cordB", vector(d.span / 2, 0, zLow - 1.25), vector(d.span / 2, 0, LID_TOP), 1.25);
            const across = rodMm(context, id + "cordC", vector(-d.span / 2, 0, zLow), vector(d.span / 2, 0, zLow), 1.25);
            uniteAll(context, id + "cordJoin", [cord, cordB, across]);
            nameBody(context, cord, "Parachute loop, 2.5 mm cord (bought)", color(0.98, 0.45, 0.10));
        }

        // 3. Slide the core up out of the can in steps, then slide the battery out through the hatch.
        println("Core volumes in mm3: plate " ~ show(volumeMm(context, plate), 0) ~ ", spine " ~ show(volumeMm(context, spine), 0));
        println("New bodies, 16 expected with bought parts drawn, 2 without: " ~ (size(evaluateQuery(context, qAllModifiableSolidBodies())) - size(fixed)));
        var hits = 0;
        if (definition.checkSlide)
        {
            const others = qSubtraction(qUnion(fixed), lid);
            const load = qUnion(concatenateArrays([riding, battery]));
            for (var lift in [0, 2, 4, 6, 8, 11, 14, 18, 22, 26, 30, 35, 40, 50, 60, 70, 80, 90])
            {
                const step = id + ("lift" ~ lift);
                opPattern(context, step, { "entities" : load, "transforms" : [transform(vector(0, 0, lift) * millimeter)], "instanceNames" : ["up"] });
                const n = deepHits(context, qCreatedBy(step, EntityType.BODY), others);
                if (n > 0)
                {
                    println("Core lifted " ~ lift ~ " mm: hits " ~ n);
                }
                hits += n;
                opDeleteBodies(context, step + "gone", { "entities" : qCreatedBy(step, EntityType.BODY) });
            }
            if (size(battery) > 0)
            {
                for (var lift in [0, 5, 10, 15, 20, 30, 40, 55, 70])
                {
                    const step = id + ("cell" ~ lift);
                    opPattern(context, step, { "entities" : battery[0], "transforms" : [transform(vector(0, 0, lift) * millimeter)], "instanceNames" : ["up"] });
                    const n = deepHits(context, qCreatedBy(step, EntityType.BODY), qUnion(concatenateArrays([riding, [others]])));
                    if (n > 0)
                    {
                        println("Battery lifted " ~ lift ~ " mm: hits " ~ n);
                    }
                    hits += n;
                    opDeleteBodies(context, step + "gone", { "entities" : qCreatedBy(step, EntityType.BODY) });
                }
            }
            // Control: the same core pushed 6 mm sideways must hit the can, or the check proves nothing.
            opPattern(context, id + "control", { "entities" : load, "transforms" : [transform(vector(0, 6, 0) * millimeter)], "instanceNames" : ["side"] });
            const control = deepHits(context, qCreatedBy(id + "control", EntityType.BODY), others);
            opDeleteBodies(context, id + "controlGone", { "entities" : qCreatedBy(id + "control", EntityType.BODY) });
            println("Control, core pushed 6 mm sideways: hits " ~ control ~ " (must be more than 0).");
            if (control == 0)
            {
                warnings = append(warnings, "The slide check is not working.");
            }
            if (hits > 0)
            {
                warnings = append(warnings, "Slide check found " ~ hits ~ " clashes. See the notices.");
            }
        }
        const text = "Plate Z" ~ show(under, 1) ~ " to " ~ show(d.top, 1) ~ ". Printed: plate " ~ show(volumeMm(context, plate) * 0.00127, 1) ~ " g, spine "
            ~ show(volumeMm(context, spine) * 0.00127, 1) ~ " g if solid PETG. Slide check clashes: " ~ (definition.checkSlide ? show(hits, 0) : "not run") ~ ".";
        println(text);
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
    }, { "makeWindow" : true, "drawBought" : true, "checkSlide" : true });
