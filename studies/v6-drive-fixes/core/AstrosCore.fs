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
const HOLD_L = -16;         // X of the two screws that hold the spine to the plate
const HOLD_R = 15.95;
const LID_AT = [[9, -21], [-9, 21]];
const AERIAL = [-11, -19];  // radio antenna, up through the plate and lid
const BAR_LOW = 40;         // bottom of the steel strip, just above the servo
const BAR_SCREWS = [-5, 11];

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
const STRIP_H = { (millimeter) : [14, 25, 50] } as LengthBoundSpec;
const STRIP_T = { (millimeter) : [3, 5, 6.5] } as LengthBoundSpec;
const AERIAL_D = { (millimeter) : [2, 7.3, 8] } as LengthBoundSpec;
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

    // Collar that holds the radio antenna in the wire opening.
    const mast = vector(AERIAL[0], AERIAL[1], 0);
    const collar = rodMm(context, id + "collar", mast + vector(0, 0, low), mast + vector(0, 0, d.top), d.aerialD / 2 + 1.65);
    const arm = blockMm(context, id + "collarArm", vector(AERIAL[0] - 2.5, AERIAL[1] + d.aerialD / 2 + 0.6, low), vector(AERIAL[0] + 2.5, -13, d.top));
    uniteAll(context, id + "collarJoin", [plate, collar, arm]);
    cutFrom(context, id + "collarBore", plate, [rodMm(context, id + "bore", mast + vector(0, 0, low - 1), mast + vector(0, 0, d.top + 1), d.aerialD / 2)]);
    nameBody(context, plate, "Core | Parachute plate", color(0.86, 0.30, 0.24));
    return plate;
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
            [[SPINE_X, -7, high - 8.8], [-12, 7, high]],                        // two screw blocks
            [[11.7, -7, high - 8.8], [20.2, 7, high]],
            [[-10, -11.4, 13], [10, -8.9, 23.8]],                               // two lips over the servo cradle
            [[-10, 8.9, 13], [10, 11.4, 26]],
            [[-8, B_OUT - 0.5, d.batZ - 2], [18, 15.2, d.batZ]],                // battery shelf
            [[right, B_OUT - 0.5, lipLow], [right + 1.6, d.pocketY + 1.5, lipHigh]],
            [[right - 2.4, d.pocketY, lipLow], [right + 1.6, d.pocketY + 1.5, lipHigh]],
            [[left - 1.6, B_OUT - 0.5, lipLow], [left, d.pocketY + 1.5, lipHigh]],
            [[left - 1.6, d.pocketY, lipLow], [left + 2.4, d.pocketY + 1.5, lipHigh]],
            [[left - 1.6, d.pocketY, lipLow], [right + 1.6, d.pocketY + 1.5, lipHigh]], // sensor panel in front of the battery
            [[-12, A_OUT - 1, 32.5], [-6, A_IN - 1, 37.5]],                     // 1 mm pads that hold the flight PCB off the plate
            [[17, A_OUT - 1, 32.5], [24, A_IN - 1, 38.5]],
            [[1.5, A_OUT - 1, 92], [7.5, A_IN - 1, 97]],
            [[-19, A_OUT - 1, 86], [-13, A_IN - 1, 92]],
            [[-19, A_OUT - 1, 58], [-13, A_IN - 1, 64]],
            [[-9.5, B_IN - 1, 89], [-5, B_OUT - 0.5, 95.5]],                    // 1 mm pads for the data logger
            [[5, B_IN - 1, 89], [9.5, B_OUT - 0.5, 95.5]],
            [[-7, B_IN - 1, 45.5], [7, B_OUT - 0.5, 49]],
            [[SPINE_X - 0.3, -9.5, 30], [-17.1, -4.6, 35.6]],                   // feet for the 5 V board
            [[SPINE_X - 0.3, 4.6, 30], [-17.1, 9, 35.6]],
            [[SPINE_X - 0.3, -9.5, 53.5], [-17.1, -4.6, 59.5]],
            [[SPINE_X - 0.3, 4.6, 53.5], [-17.1, 9, 59.5]],
            [[-d.faceX, -8, d.swZ - 12], [SPINE_X + 0.5, 8, d.swZ + 12]]];      // switch box
    var parts = [];
    for (var i = 0; i < size(boxes); i += 1)
    {
        parts = append(parts, blockMm(context, id + ("box" ~ i), boxes[i][0] as Vector, boxes[i][1] as Vector));
    }
    // Two pegs hold the data logger. Melt their tips over once it is on.
    parts = append(parts, rodMm(context, id + "pegL", vector(-9.04, 7, 93.26), vector(-9.04, 3.4, 93.26), 1.15));
    parts = append(parts, rodMm(context, id + "pegR", vector(8.74, 7, 93.26), vector(8.74, 3.4, 93.26), 1.15));
    const spine = parts[0];
    uniteAll(context, id + "join", parts);

    var tools = [
            blockMm(context, id + "swRoom", vector(-d.faceX + 1.5, -6.5, d.swZ - 10), vector(SPINE_X + 3.5, 6.5, d.swZ + 10)),
            blockMm(context, id + "swHole", vector(-d.faceX - 1, -d.swW / 2, d.swZ - d.swL / 2), vector(-d.faceX + 2, d.swW / 2, d.swZ + d.swL / 2)),
            blockMm(context, id + "leadGap", vector(-9, B_IN - 0.5, high - 8), vector(9, B_OUT + 1, high + 1)),
            rodMm(context, id + "insertL", vector(HOLD_L, 0, high - 7.5), vector(HOLD_L, 0, high + 1), d.insertD / 2),
            rodMm(context, id + "insertR", vector(HOLD_R, 0, high - 7.5), vector(HOLD_R, 0, high + 1), d.insertD / 2)];
    for (var i = 0; i < 2; i += 1)
    {
        tools = concatenateArrays([tools, sinkTools(context, id + ("barSink" ~ i), vector(BAR_SCREWS[i], A_OUT, BAR_LOW + 8), vector(0, 1, 0), 4)]);
    }
    // Ways through for wires.
    const ways = [
            [[18.5, A_OUT - 2, 47], [25, A_IN + 1, 68]],                    // flight PCB to the sensors
            [[-17, A_OUT - 2, 41], [-12.3, A_IN + 1, 45.2]],                // battery and switch wires to the flight PCB
            [[SPINE_X - 1, A_OUT - 2, 35.9], [-16.5, A_IN + 1, 39]],        // servo lead
            [[-17.7, B_IN - 1, 84.4], [-14.9, B_OUT + 0.3, 87.6]],          // battery wires into the channel
            [[right + 0.05, 12, 54], [26, 17.5, 63]],                       // sensor wires past the battery
            [[20.4, d.pocketY - 0.3, 54], [26, 17.5, 63]]];
    for (var i = 0; i < size(ways); i += 1)
    {
        tools = append(tools, blockMm(context, id + ("way" ~ i), ways[i][0] as Vector, ways[i][1] as Vector));
    }
    // Pockets, 1.5 deep, behind the solder joints of the flight PCB. Each is [X, Z] to [X, Z].
    const pockets = [
            [[1.6, 61], [4.7, 91.9]], [[21.9, 67.9], [24, 92]],             // Feather
            [[-21, 69], [0.3, 71.9]], [[-21, 94.4], [-9.9, 98]],            // radio
            [[-17.8, 64], [-4.6, 66.6]],                                    // CO2 sensor
            [[-12.5, 37.5], [-6.3, 45.2]], [[-6, 33.5], [1.2, 36]], [[6, 37.3], [8.2, 43.3]]]; // power wires, servo, capacitor
    for (var i = 0; i < size(pockets); i += 1)
    {
        const q = pockets[i];
        tools = append(tools, blockMm(context, id + ("pocket" ~ i), vector(q[0][0], A_OUT - 0.05, q[0][1]), vector(q[1][0], A_OUT + 1.5, q[1][1])));
    }
    // Pilot holes for M2.5 screws: flight PCB, 5 V board, motion sensor.
    const pilots = [
            [[-9, -11, 35.5], [-9, -7, 35.5]], [[21.8, -11, 35.5], [21.8, -7, 35.5]], [[4.44, -11, 94.16], [4.44, -6, 94.16]],
            [[-21, -7, 32.54], [-16, -7, 32.54]], [[-21, 7, 32.54], [-16, 7, 32.54]], [[-21, -7, 56.67], [-14, -7, 56.67]], [[-21, 7, 56.67], [-14, 7, 56.67]],
            [[-8.96, -6, 81.24], [-8.96, -9, 81.24]], [[11.36, -6, 81.24], [11.36, -9, 81.24]]];
    for (var i = 0; i < size(pilots); i += 1)
    {
        tools = append(tools, rodMm(context, id + ("pilot" ~ i), pilots[i][0] as Vector, pilots[i][1] as Vector, 1.05));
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
    cutFrom(context, id + "mastCut", mustFind(context, vector(15, 0, 109.5), "Lid after the slot"),
            [rodMm(context, id + "mast", vector(AERIAL[0], AERIAL[1], 103), vector(AERIAL[0], AERIAL[1], 113), d.aerialD / 2 + 0.6)]);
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
            annotation { "Name" : "Antenna collar hole" }
            isLength(definition.aerialHole, AERIAL_D);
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
            annotation { "Name" : "Steel strip height" }
            isLength(definition.stripHigh, STRIP_H);
            annotation { "Name" : "Steel strip thickness" }
            isLength(definition.stripThick, STRIP_T);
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
                "batZ" : definition.batteryZ / millimeter, "batX" : 4, "pocketY" : 15.4, "bar" : definition.stripHigh / millimeter, "barT" : definition.stripThick / millimeter, "aerialD" : definition.aerialHole / millimeter,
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

            // The strip sits inside the spine. Its screws come from outside, flush under the flight PCB.
            if (d.bar > 25.2)
            {
                warnings = append(warnings, "The steel strip reaches the motion sensor. Make it thicker instead of taller.");
            }
            const bar = blockMm(context, id + "bar", vector(-12, A_IN, BAR_LOW), vector(18, A_IN + d.barT, BAR_LOW + d.bar));
            var drills = [];
            for (var i = 0; i < 2; i += 1)
            {
                const at = vector(BAR_SCREWS[i], 0, BAR_LOW + 8);
                drills = append(drills, rodMm(context, id + ("barDrill" ~ i), at + vector(0, A_IN - 1, 0), at + vector(0, A_IN + 8, 0), 1.6));
                riding = append(riding, screwMm(context, id + ("barScrew" ~ i), at + vector(0, A_OUT + 0.05, 0), vector(0, 1, 0), 7.8, "M3 x 8 countersunk | ballast " ~ (i + 1)));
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
