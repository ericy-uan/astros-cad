FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros V6 flight PCB, bought boards and wires. Put it straight after "Astros V6 core", legs folded.
// Boards are simple blocks at the makers' sizes. Wires are tubes that show the route and the space needed.
// Numbers are mm. Can axis Z, Z0 = outside floor, leg 01 along +X.
//   Outside of the ballast plate (-Y): flight PCB with Feather, radio and CO2 sensor.
//   Between the plates: data logger and motion sensor.   In front of the battery (+Y): GPS, BME280, SGP30.
//   Behind the web (-X): charger and 5 V board.
const PCB_BACK = -10.5;
const LIMIT_TOP = 141;      // school rule: an antenna may stand 30 above the 111 lid
const AERIAL = [-11, -19];

const PCB_T = { (millimeter) : [0.8, 1.6, 2] } as LengthBoundSpec;
const STAND = { (millimeter) : [0.8, 1.5, 2.5] } as LengthBoundSpec;
const MAST_L = { (millimeter) : [10, 44.3, 44.5] } as LengthBoundSpec;
const MAST_D = { (millimeter) : [1, 7, 7.2] } as LengthBoundSpec;
const VENT_D = { (millimeter) : [2, 4, 6] } as LengthBoundSpec;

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
function uniteAll(context is Context, id is Id, parts is array)
{
    if (size(parts) > 1)
    {
        opBoolean(context, id, { "tools" : qUnion(parts), "operationType" : BooleanOperationType.UNION });
    }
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
// Scripts cannot read part names back, so parts are described by the middle of their bounding box.
function place(context is Context, body is Query, lift) returns string
{
    const hull = evBox3d(context, { "topology" : body, "tight" : false });
    const m = (hull.minCorner + hull.maxCorner) / 2 / millimeter;
    return "(" ~ show(m[0], 1) ~ ", " ~ show(m[1], 1) ~ ", " ~ show(m[2] - lift, 1) ~ ")";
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
// A board made of blocks [corner, corner]. The first block is the bare board, with its corners notched like the real rounded ones.
// flat is the thickness direction: 0 for X, 1 for Y.
function board(context is Context, id is Id, flat is number, blocks is array, holes is array, title is string, tint is Color) returns Query
{
    var parts = [];
    const c = 1.5;
    const side = 1 - flat;
    for (var i = 0; i < size(blocks); i += 1)
    {
        var a = blocks[i][0];
        var b = blocks[i][1];
        if (i == 0)
        {
            var a2 = a;
            var b2 = b;
            a[side] += c;
            b[side] -= c;
            a2[2] += c;
            b2[2] -= c;
            parts = append(parts, blockMm(context, id + "wide", a2 as Vector, b2 as Vector));
        }
        parts = append(parts, blockMm(context, id + ("b" ~ i), a as Vector, b as Vector));
    }
    uniteAll(context, id + "join", parts);
    var drills = [];
    for (var i = 0; i < size(holes); i += 1)
    {
        drills = append(drills, rodMm(context, id + ("hole" ~ i), holes[i][0] as Vector, holes[i][1] as Vector, 1.3));
    }
    if (size(drills) > 0)
    {
        cutFrom(context, id + "drill", parts[0], drills);
    }
    nameBody(context, parts[0], title, tint);
    return parts[0];
}
// A wire bundle through a list of points, with round corners.
function wire(context is Context, id is Id, pts is array, r, title is string, tint is Color) returns Query
{
    var parts = [];
    for (var i = 0; i < size(pts) - 1; i += 1)
    {
        parts = append(parts, rodMm(context, id + ("run" ~ i), pts[i] as Vector, pts[i + 1] as Vector, r));
        if (i > 0)
        {
            opSphere(context, id + ("bend" ~ i), { "center" : (pts[i] as Vector) * millimeter, "radius" : r * millimeter });
            parts = append(parts, qCreatedBy(id + ("bend" ~ i), EntityType.BODY));
        }
    }
    uniteAll(context, id + "join", parts);
    nameBody(context, parts[0], title, tint);
    return parts[0];
}
// Small pan head screw, head seat at p, going along n.
function panScrew(context is Context, id is Id, p, n, long, title is string) returns Query
{
    const head = rodMm(context, id + "head", p - n * 1.7, p, 2.25);
    const shank = rodMm(context, id + "shank", p - n * 0.5, p + n * long, 1);
    uniteAll(context, id + "join", [head, shank]);
    nameBody(context, head, title, color(0.55, 0.58, 0.63));
    return head;
}
function isDeep(hit) returns boolean
{
    const t = hit["type"];
    return t == ClashType.INTERFERE || t == ClashType.TARGET_IN_TOOL || t == ClashType.TOOL_IN_TARGET;
}
function deepHits(context is Context, tools is Query, targets is Query, prefix is string, lift) returns number
{
    var n = 0;
    var seen = {};
    for (var hit in evCollision(context, { "tools" : tools, "targets" : targets }))
    {
        if (isDeep(hit))
        {
            const pair = place(context, hit.toolBody, lift) ~ "  x  " ~ place(context, hit.targetBody, 0);
            if (seen[pair] != true)
            {
                seen[pair] = true;
                n += 1;
                if (prefix != "")
                {
                    println(prefix ~ pair);
                }
            }
        }
    }
    return n;
}

annotation { "Feature Type Name" : "Astros V6 boards" }
export const astrosBoards = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Draw wires", "Default" : true }
        definition.drawWires is boolean;
        annotation { "Name" : "Air holes in the can wall", "Default" : true }
        definition.makeVents is boolean;
        annotation { "Name" : "Check for clashes and that it all slides out", "Default" : true }
        definition.checkFit is boolean;
        annotation { "Name" : "Flight PCB thickness" }
        isLength(definition.pcbThick, PCB_T);
        annotation { "Name" : "Gap under soldered boards" }
        isLength(definition.standoff, STAND);
        annotation { "Name" : "Antenna length" }
        isLength(definition.mastLong, MAST_L);
        annotation { "Name" : "Antenna diameter" }
        isLength(definition.mastWide, MAST_D);
        annotation { "Name" : "Air hole diameter" }
        isLength(definition.ventWide, VENT_D);
    }
    {
        const before = evaluateQuery(context, qAllModifiableSolidBodies());
        const spine = mustFind(context, vector(-18.5, 0, 58), "Core | Spine");
        const lid = mustFind(context, vector(15, 0, 109.5), "Lid");
        const green = color(0.05, 0.36, 0.22);
        const blue = color(0.10, 0.22, 0.45);
        const black = color(0.13, 0.13, 0.15);
        const face = PCB_BACK - definition.pcbThick / millimeter;   // front of the flight PCB
        const s = face - definition.standoff / millimeter;          // back of the boards soldered to it
        var made = [];
        var warnings = [];

        // 1. Flight PCB, from the KiCad carrier board. CAD X = KiCad X - 24.2, CAD Z = 97.2 - KiCad Y.
        const wide = blockMm(context, id + "pcbWide", vector(-24.2, face, 44.6), vector(25, PCB_BACK, 97.2));
        const tab = blockMm(context, id + "pcbTab", vector(-11, face, 33), vector(24.5, PCB_BACK, 45));
        const cap = rodMm(context, id + "cap", vector(-6, face - 4.02, 40.3), vector(5.5, face - 4.02, 40.3), 4);
        const capBase = blockMm(context, id + "capBase", vector(-5.5, face - 3, 37.5), vector(7.9, face + 0.2, 43));
        var pcbParts = [wide, tab, cap, capBase];
        // Small parts [X, Z, half width, half height, how far they stand up]: Q1, Q2, R1, R2, R3, C2.
        const small = [[21.1, 41.8, 1.5, 1.5, 1.2], [14.5, 41.8, 1.5, 1.5, 1.2], [18, 41.8, 1, 1.6, 0.7], [11.4, 41.8, 1, 1.6, 0.7], [9.2, 34.8, 1.6, 1, 0.7], [4.2, 34.7, 1.6, 1, 0.9]];
        for (var i = 0; i < size(small); i += 1)
        {
            const p = small[i];
            pcbParts = append(pcbParts, blockMm(context, id + ("small" ~ i), vector(p[0] - p[2], face - p[4], p[1] - p[3]), vector(p[0] + p[2], face + 0.2, p[1] + p[3])));
        }
        // Solder joints, trimmed to 2 mm behind the PCB: Feather, radio, CO2 sensor, servo wires, capacitor.
        const rows = [[[2.3, 61.6], [4, 91.2]], [[22.65, 51.4], [24.35, 91.2]], [[-22.5, 69.6], [-0.4, 71.3]], [[-22.5, 95], [-10.6, 96.7]], [[-17.2, 64.3], [-5.3, 66]], [[-5.8, 33.9], [0.8, 35.5]], [[6.3, 37.7], [7.9, 42.9]]];
        for (var i = 0; i < size(rows); i += 1)
        {
            const q = rows[i];
            pcbParts = append(pcbParts, blockMm(context, id + ("row" ~ i), vector(q[0][0], PCB_BACK - 0.2, q[0][1]), vector(q[1][0], PCB_BACK + 2, q[1][1])));
        }
        uniteAll(context, id + "pcbJoin", pcbParts);
        const pcbHoles = [rodMm(context, id + "h1", vector(-9, face - 1, 35.5), vector(-9, PCB_BACK + 0.2, 35.5), 1.35),
                rodMm(context, id + "h2", vector(21.8, face - 1, 35.5), vector(21.8, PCB_BACK + 0.2, 35.5), 1.35),
                rodMm(context, id + "h3", vector(4.44, face - 1, 94.16), vector(4.44, PCB_BACK + 0.2, 94.16), 1.35)];
        cutFrom(context, id + "pcbDrill", wide, pcbHoles);
        nameBody(context, wide, "Flight PCB with servo switch and capacitor", green);
        made = append(made, wide);

        // 2. Boards soldered to the flight PCB, facing outwards.
        made = append(made, board(context, id + "feather", 1, [
                        [[1.9, s - 1.6, 45.9], [24.76, s, 96.7]],
                        [[8.86, s - 4.8, 44.7], [17.76, s - 1.5, 52]],              // USB-C, facing down
                        [[2.46, s - 7, 52.8], [9.96, s - 1.5, 60.8]],               // battery socket, not used
                        [[9.86, s - 2.6, 76.8], [16.86, s - 1.5, 83.8]],            // processor
                        [[13.36, s - 4.55, 91.9], [19.46, s - 1.5, 96.2]],          // Qwiic socket, spare
                        [[6.96, s - 3.6, 93.9], [11.96, s - 1.5, 97.5]]],           // button
                    [[[4.44, s - 9, 94.16], [4.44, s + 0.5, 94.16]], [[22.22, s - 9, 94.16], [22.22, s + 0.5, 94.16]]],
                    "Board | Feather RP2040 (Adafruit 4884)", black));
        made = append(made, board(context, id + "radio", 1, [
                        [[-23.9, s - 1.6, 67.9], [1.5, s, 97.1]],
                        [[-17.4, s - 4, 74.6], [-1.4, s - 1.5, 90.6]],              // radio module
                        [[-4.1, s - 2.9, 94.2], [-1, s - 1.5, 97]]], [],            // small antenna socket
                    "Board | RFM95W radio (Adafruit 3072)", blue));
        made = append(made, board(context, id + "co2", 1, [
                        [[-23.9, s - 1.6, 44.8], [1.6, s, 67.6]],
                        [[-16.2, s - 7.7, 51.2], [-6.1, s - 1.5, 61.3]],            // the sensor
                        [[-23.4, s - 4.55, 53.1], [-19.1, s - 1.5, 59.3]],
                        [[-3.2, s - 4.55, 53.1], [1.1, s - 1.5, 59.3]]], [],
                    "Board | SCD-40 CO2 (Adafruit 5187)", black));

        // 3. Boards between the spine plates.
        made = append(made, board(context, id + "logger", 1, [
                        [[-11.58, 3.9, 45], [11.28, 5.5, 95.8]],
                        [[-6.8, 0.4, 47.4], [9.1, 4, 62.9]],                        // coin cell holder
                        [[-7.3, 1.9, 78.8], [6.9, 4, 95.8]],                        // microSD
                        [[-2.5, 1.4, 66], [1.5, 4, 74.2]]],
                    [[[-9.04, 0, 93.26], [-9.04, 6, 93.26]], [[8.74, 0, 93.26], [8.74, 6, 93.26]]],
                    "Board | Adalogger, SD card and clock (Adafruit 2922)", black));
        made = append(made, board(context, id + "imu", 1, [
                        [[-11.5, -6.45, 66], [14.1, -4.85, 83.8]],
                        [[-11, -5, 71.8], [-6.7, -1.9, 78]], [[9.1, -5, 71.8], [13.4, -1.9, 78]], [[-1, -5, 73], [3, -3.8, 76.5]]],
                    [[[-8.96, -3, 81.24], [-8.96, -7, 81.24]], [[11.36, -3, 81.24], [11.36, -7, 81.24]]],
                    "Board | LSM6DSOX motion sensor (Adafruit 4438)", black));

        // 4. Boards on the panel in front of the battery, held by 0.5 mm foam tape.
        made = append(made, board(context, id + "gps", 1, [
                        [[-21.6, 17.4, 72.2], [3.8, 19, 97.6]],
                        [[-13.9, 18.9, 80.7], [-3.9, 25.6, 90.7]],                  // aerial and receiver, facing out
                        [[-12, 18.9, 72.7], [-5.9, 21.95, 77]], [[-12, 18.9, 92.8], [-5.9, 21.95, 97.1]]], [],
                    "Board | GPS PA1010D (Adafruit 4415)", black));
        made = append(made, board(context, id + "bme", 1, [
                        [[4.5, 17.4, 72.3], [22.5, 19, 97.5]],
                        [[12, 18.9, 83], [15, 20.2, 86]],                       // the sensor
                        [[10.5, 18.9, 72.8], [16.5, 21.95, 77.1]], [[10.5, 18.9, 92.7], [16.5, 21.95, 97]]], [],
                    "Board | BME280 pressure and temperature (Adafruit 2652)", black));
        const gas = blockMm(context, id + "gas", vector(-13.5, 17.4, 48), vector(10.5, 25.4, 72));
        nameBody(context, gas, "Board | SGP30 gas unit (M5Stack U088)", color(0.85, 0.85, 0.87));
        made = append(made, gas);

        // 5. Charger and 5 V board on its feet behind the web. USB faces down.
        made = append(made, board(context, id + "boost", 0, [
                        [[-21.9, -9.52, 30], [-20.3, 9.52, 59.2]],
                        [[-25.1, -4.5, 28.9], [-21.8, 4.5, 36.2]],                  // USB-C
                        [[-27.6, 1.5, 40], [-21.8, 9, 48]],                         // battery socket
                        [[-24.4, 3.9, 48.6], [-21.8, 9.3, 54.3]]],                  // coil
                    [[[-23, -7, 32.54], [-20, -7, 32.54]], [[-23, 7, 32.54], [-20, 7, 32.54]], [[-23, -7, 56.67], [-20, -7, 56.67]], [[-23, 7, 56.67], [-20, 7, 56.67]]],
                    "Board | bq25185 charger and 5 V (Adafruit 6106)", black));

        // 6. Antenna, held by the collar in the parachute plate.
        const mastTop = 96.4 + definition.mastLong / millimeter;
        const mast = rodMm(context, id + "mast", vector(AERIAL[0], AERIAL[1], 96.4), vector(AERIAL[0], AERIAL[1], mastTop), definition.mastWide / millimeter / 2);
        nameBody(context, mast, "868 MHz antenna (bought)", color(0.80, 0.55, 0.20));
        made = append(made, mast);
        if (mastTop > LIMIT_TOP)
        {
            warnings = append(warnings, "The antenna stands more than 30 mm above the lid.");
        }

        // 7. Screws. The data logger has none: its SD socket leaves no room for heads, so it sits on two printed pegs.
        const out = vector(0, 1, 0);
        made = append(made, panScrew(context, id + "s1", vector(-9, face, 35.5), out, 4, "M2.5 x 4 | PCB 1"));
        made = append(made, panScrew(context, id + "s2", vector(21.8, face, 35.5), out, 4, "M2.5 x 4 | PCB 2"));
        made = append(made, panScrew(context, id + "s3", vector(4.44, s - 1.6, 94.16), out, 8, "M2.5 x 8 | PCB 3, through the Feather"));
        made = append(made, panScrew(context, id + "s6", vector(-8.96, -4.85, 81.24), -out, 4, "M2.5 x 4 | motion sensor 1"));
        made = append(made, panScrew(context, id + "s7", vector(11.36, -4.85, 81.24), -out, 4, "M2.5 x 4 | motion sensor 2"));
        for (var i = 0; i < 4; i += 1)
        {
            made = append(made, panScrew(context, id + ("p" ~ i), vector(-21.9, i % 2 == 0 ? -7 : 7, i < 2 ? 32.54 : 56.67), vector(1, 0, 0), 4.4, "M2.5 x 5 | 5 V board " ~ (i + 1)));
        }

        // 8. Wires.
        var pack = undefined;
        var loose = [];     // stays in the can, or is unplugged before the core or battery comes out
        if (definition.drawWires)
        {
            const red = color(0.80, 0.12, 0.12);
            const grey = color(0.45, 0.47, 0.52);
            const yellow = color(0.93, 0.75, 0.15);
            made = append(made, wire(context, id + "wLog", [[20.1, -10.2, 51.2], [20.8, 1, 51.2], [13.2, 2.6, 52]], 1.6, "Wires | PCB to data logger, 8", grey));
            made = append(made, wire(context, id + "wImu", [[20.1, -10.2, 65.2], [20.1, -3.5, 66.5], [19.5, -3.5, 68], [15.2, -3.3, 72]], 0.9, "Wires | PCB to motion sensor, 4", yellow));
            made = append(made, wire(context, id + "wBme", [[20.1, -10.2, 61.2], [20.1, -6.5, 61.2], [22.4, -3.5, 60.6], [25.2, 0, 60.4], [25.2, 9, 60.4], [24, 15.2, 60.4], [21.6, 18.4, 60.4], [16, 20.4, 66], [13.5, 20.5, 71.3]], 0.9, "Wires | PCB to BME280, 4", yellow));
            made = append(made, wire(context, id + "wGas", [[20.1, -10.2, 57.2], [20.1, -6.5, 57.2], [22.4, -3.5, 56.6], [25.2, 0, 56.4], [25.2, 9, 56.4], [24, 15.2, 56.4], [21.6, 18.4, 56.4], [11.5, 20.5, 57]], 0.9, "Wires | PCB to SGP30, 4", yellow));
            made = append(made, wire(context, id + "wGps", [[8, 20, 75], [-2, 20, 75]], 0.9, "Wires | BME280 to GPS, 4", yellow));
            made = append(made, wire(context, id + "wSwitch", [[-13.3, 0, 64.2], [-13.3, 0, 42.2], [-13.3, -9.3, 42.2], [-9.8, -9.3, 41.5]], 0.85, "Wires | switch to PCB, 2", red));
            made = append(made, wire(context, id + "wPower", [[-23, -11, 39.5], [-19.5, -12.2, 40.4], [-12.4, -13.4, 40.4], [-8.8, -13.4, 40.4]], 1.1, "Wires | PCB to 5 V board, 3", red));
            made = append(made, wire(context, id + "wCoax", [[-2.6, s - 3.6, 95.6], [-6, -18, 95], [-10.5, -19, 95.6]], 0.6, "Antenna lead, thin coax", color(0.2, 0.2, 0.2)));
            pack = wire(context, id + "wBattery", [[-3, 12.5, 100], [-5, 12.5, 97], [-16.6, 12.5, 96.9], [-16.6, 12.5, 86], [-16, 5.45, 86], [-16, 5.45, 44.2], [-16, -9.3, 44.2], [-9.8, -9.3, 44.2]], 0.8, "Wires | battery to PCB, 2", red);
            const joint = blockMm(context, id + "plugPair", vector(-3, 10, 97.6), vector(12, 15, 103));
            uniteAll(context, id + "packJoin", [pack, joint]);
            made = append(made, pack);
            // The servo's own plug joins a short lead that is soldered to the PCB.
            const servo = wire(context, id + "wServo", [[-18.4, 0, 37.3], [-18.4, -10.8, 37.3], [-13.4, -13.9, 28.5], [16, -13.9, 28.5], [16, -14.4, 34.6], [1, -14.4, 34.6], [-2.5, -13.4, 34.6]], 1.2, "Wires | servo lead and plug, 3", color(0.85, 0.45, 0.10));
            uniteAll(context, id + "servoJoin", [servo, blockMm(context, id + "servoPlug", vector(-12, -15.2, 24.6), vector(14, -12.6, 32.3))]);
            loose = append(loose, servo);
        }

        // 9. Air holes beside the CO2 sensor, the SGP30 and the BME280.
        if (definition.makeVents)
        {
            const shell = mustFind(context, vector(-31.1, 0, 49), "Can body");
            var tools = [];
            var n = 0;
            for (var at in [[235, 53], [250, 53], [235, 61], [250, 61], [86, 56], [98, 56], [86, 64], [98, 64], [48, 80], [60, 80], [48, 88], [60, 88]])
            {
                const u = vector(cos(at[0] * degree), sin(at[0] * degree), 0);
                tools = append(tools, rodMm(context, id + ("vent" ~ n), u * 29 + vector(0, 0, at[1]), u * 34 + vector(0, 0, at[1]), definition.ventWide / millimeter / 2));
                n += 1;
            }
            cutFrom(context, id + "ventCut", shell, tools);
        }

        // 10. Checks.
        println("New parts: " ~ (size(evaluateQuery(context, qAllModifiableSolidBodies())) - size(before)) ~ " (expected 30 with wires, 20 without).");
        var text = "Check not run.";
        if (definition.checkFit)
        {
            const fresh = concatenateArrays([made, loose]);
            var still = 0;
            for (var i = 0; i < size(fresh); i += 1)
            {
                var rest = before;
                for (var j = i + 1; j < size(fresh); j += 1)
                {
                    rest = append(rest, fresh[j]);
                }
                still += deepHits(context, fresh[i], qUnion(rest), "  Clash: ", 0);
            }
            // Everything on the core rises together. What stays behind is the can, legs and drive.
            var core = [];
            for (var p in [[-18.5, 0, 58], [3, -18, 100], [3, -4, 50], [-5, -9, 48], [11, -9, 48], [-16, 0, 98], [15.95, 0, 98], [-20, 0, 72], [5, 0, 100]])
            {
                core = append(core, mustFind(context, p as Vector, "Core part"));
            }
            const battery = [mustFind(context, vector(4, 12, 60), "Battery")];
            // Taken off first: the lid, its screws and the four wall screws.
            var off = [lid];
            for (var p in [[9, -21, 105], [-9, 21, 105], [28, 0, 99.4], [0, 28, 99.4], [-28, 0, 99.4], [0, -28, 99.4]])
            {
                off = append(off, mustFind(context, p as Vector, "Screw"));
            }
            const stays = evaluateQuery(context, qSubtraction(qUnion(before), qUnion(concatenateArrays([core, battery, off]))));
            println("Parts that stay in the can: " ~ size(stays) ~ " (expected " ~ (size(before) - 17) ~ ").");
            core = append(core, battery[0]);
            const load = qUnion(concatenateArrays([core, made]));
            var slide = 0;
            for (var lift in [0.5, 2, 4, 6, 8, 11, 14, 18, 22, 26, 30, 35, 40, 50, 60, 70, 80, 90])
            {
                const step = id + ("lift" ~ (lift * 10));
                opPattern(context, step, { "entities" : load, "transforms" : [transform(vector(0, 0, lift) * millimeter)], "instanceNames" : ["up"] });
                slide += deepHits(context, qCreatedBy(step, EntityType.BODY), qUnion(stays), "  Lifted " ~ lift ~ ": ", lift);
                opDeleteBodies(context, step + "gone", { "entities" : qCreatedBy(step, EntityType.BODY) });
            }
            var cell = 0;
            var others = concatenateArrays([core, stays]);
            for (var part in made)
            {
                // The battery plug and lead are pulled aside first.
                if (pack == undefined || size(evaluateQuery(context, qIntersection([part, pack]))) == 0)
                {
                    others = append(others, part);
                }
            }
            for (var lift in [5, 10, 15, 20, 30, 40, 55, 70])
            {
                const step = id + ("cell" ~ lift);
                opPattern(context, step, { "entities" : qUnion(battery), "transforms" : [transform(vector(0, 0, lift) * millimeter)], "instanceNames" : ["up"] });
                cell += deepHits(context, qCreatedBy(step, EntityType.BODY), qSubtraction(qUnion(others), qUnion(battery)), "  Battery up " ~ lift ~ ": ", lift);
                opDeleteBodies(context, step + "gone", { "entities" : qCreatedBy(step, EntityType.BODY) });
            }
            // Control: pushed 4 mm sideways the boards must hit something, or the check proves nothing.
            opPattern(context, id + "control", { "entities" : qUnion(made), "transforms" : [transform(vector(0, 4, 0) * millimeter)], "instanceNames" : ["side"] });
            const control = deepHits(context, qCreatedBy(id + "control", EntityType.BODY), qUnion(before), "", 0);
            opDeleteBodies(context, id + "controlGone", { "entities" : qCreatedBy(id + "control", EntityType.BODY) });
            println("Control, boards pushed 4 mm sideways: hits " ~ control ~ " (must be more than 0).");
            // Which new core parts come within 0.5 mm of the 30.2 mm bore.
            const tube = rodMm(context, id + "tubeOut", vector(0, 0, 25), vector(0, 0, 150), 60);
            cutFrom(context, id + "tubeCut", tube, [rodMm(context, id + "tubeIn", vector(0, 0, 20), vector(0, 0, 160), 29.7)]);
            println("Parts within 0.5 mm of the can wall: " ~ deepHits(context, qUnion(made), tube, "  Close to the wall: ", 0));
            opDeleteBodies(context, id + "tubeGone", { "entities" : tube });
            text = "Clashes " ~ still ~ ", while sliding out " ~ slide ~ ", battery sliding out " ~ cell ~ ". Antenna top Z" ~ show(mastTop, 1) ~ ", limit " ~ LIMIT_TOP ~ ".";
            if (still + slide + cell > 0 || control == 0)
            {
                warnings = append(warnings, "Look at the notices.");
            }
        }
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
    }, { "drawWires" : true, "makeVents" : true, "checkFit" : true });
