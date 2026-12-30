FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros single servo drive. One SG90 turns one common shaft, which pulls three equal cords.
// Local dimensions are plain numbers in mm. Shell axis Z, Z0 = outside floor.
// Everything for a leg is worked out in the frame of leg 01 (x outward, z up) and then
// turned about Z by 0, 120 or 240 degrees. The shaft winds anticlockwise seen from above.
export enum DriveMode
{
    annotation { "Name" : "Standalone layout" } STANDALONE,
    annotation { "Name" : "Pose existing legs" } EXISTING
}

const FULL = 135;           // leg travel in degrees
const FLOOR = 2.5;          // inside face of the shell floor
const ANCHOR_LEAD = 55;     // degrees from the drum tangent point to the buried cord anchor

const LEG_ANGLE = { (degree) : [0, 90, 135] } as AngleBoundSpec;
const HAND_ANGLE = { (degree) : [0, 84.6, 360] } as AngleBoundSpec;
const TURN = { (degree) : [-180, 0, 180] } as AngleBoundSpec;
const LIMIT = { (degree) : [10, 120, 360] } as AngleBoundSpec;
const HUB_WRAP = { (degree) : [30, 135, 300] } as AngleBoundSpec;
const DRUM_R = { (millimeter) : [5, 7.5, 15] } as LengthBoundSpec;
const DRUM_T = { (millimeter) : [1.6, 3.2, 12] } as LengthBoundSpec;
const DRUM_LIP = { (millimeter) : [0.1, 0.5, 4] } as LengthBoundSpec;
const CORD_Z = { (millimeter) : [4, 5.8, 20] } as LengthBoundSpec;
const CORD_D = { (millimeter) : [0.1, 0.4, 1] } as LengthBoundSpec;
const SLACK = { (millimeter) : [0, 0.55, 5] } as LengthBoundSpec;
const HUB_R = { (millimeter) : [2.5, 4.7, 9] } as LengthBoundSpec;
const HINGE_X = { (millimeter) : [20, 28, 40] } as LengthBoundSpec;
const HINGE_Z = { (millimeter) : [5, 10.5, 40] } as LengthBoundSpec;
const PIN_D = { (millimeter) : [0.8, 2, 3] } as LengthBoundSpec;
const ARM_L = { (millimeter) : [15, 36.6, 80] } as LengthBoundSpec;
const ARM_T = { (millimeter) : [1, 5, 9] } as LengthBoundSpec;
const ARM_W = { (millimeter) : [2, 6, 12] } as LengthBoundSpec;
const POST_X = { (millimeter) : [10, 18.068, 30] } as LengthBoundSpec;
const POST_Y = { (millimeter) : [-6, 1.45, 8] } as LengthBoundSpec;
const POST_R = { (millimeter) : [0.4, 1.25, 4] } as LengthBoundSpec;
const SERVO_L = { (millimeter) : [10, 22.2, 45] } as LengthBoundSpec;
const SERVO_W = { (millimeter) : [6, 11.8, 25] } as LengthBoundSpec;
const SERVO_H = { (millimeter) : [10, 22.7, 45] } as LengthBoundSpec;
const EAR_L = { (millimeter) : [10, 32.2, 60] } as LengthBoundSpec;
const EAR_Z = { (millimeter) : [0, 4.3, 30] } as LengthBoundSpec;
const SERVO_OFF = { (millimeter) : [0, 5.5, 15] } as LengthBoundSpec;
const SERVO_Z = { (millimeter) : [5, 10.4, 60] } as LengthBoundSpec;
const BOSS_H = { (millimeter) : [0.5, 4.5, 10] } as LengthBoundSpec;
const SPLINE_D = { (millimeter) : [2, 4.8, 8] } as LengthBoundSpec;
const SPLINE_L = { (millimeter) : [1, 3.2, 8] } as LengthBoundSpec;
const RADIAL_GAP = { (millimeter) : [0, 0.1, 1] } as LengthBoundSpec;
const AXIAL_GAP = { (millimeter) : [0, 0.6, 5] } as LengthBoundSpec;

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
// Round cord bent on an exact arc. Starts at p heading along n, turns about centre c.
function bendMm(context is Context, id is Id, p, n, c, r, sweepAngle) returns Query
{
    var sk = newSketchOnPlane(context, id + "section", { "sketchPlane" : plane(p * millimeter, n) });
    skCircle(sk, "c", { "center" : vector(0, 0) * millimeter, "radius" : r * millimeter });
    skSolve(sk);
    opRevolve(context, id + "wrap", { "entities" : qCreatedBy(id + "section", EntityType.FACE),
                "axis" : line(c * millimeter, normalize(cross(p - c, n))), "angleForward" : sweepAngle, "angleBack" : 0 * degree });
    opDeleteBodies(context, id + "clean", { "entities" : qCreatedBy(id + "section", EntityType.BODY) });
    return qCreatedBy(id + "wrap", EntityType.BODY);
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
function swing(d is map, k, angle) returns Transform
{
    const a = k * 120 * degree;
    const hinge = vector(d.hingeX * cos(a), d.hingeX * sin(a), d.hingeZ);
    return rotationAround(line(hinge * millimeter, vector(-sin(a), cos(a), 0)), angle);
}
function show(value, places) returns string
{
    return "" ~ roundToPrecision(value, places);
}
function countOf(context is Context, q is Query) returns number
{
    return size(evaluateQuery(context, q));
}

// ---------- cord geometry, plain mm and angles ----------
// Taut cord with the leg at theta: drum tangent p, fairlead contact q to s, hub contact e.
// "low" is the elevation of the hub contact and "anchorUp" that of the cord's fixed end on
// the hub, both measured from the outward x direction. Their difference is the wrap left.
// p, q and s stay put while the hub still has wrap, so all travel is hub arc for drum arc.
function tautRoute(d is map, theta) returns map
{
    const rf = d.post + d.cord / 2;
    const span = sqrt(d.postX ^ 2 + d.postY ^ 2);
    if (span <= d.drum + rf + 0.01)
    {
        return { "ok" : false, "why" : "The fairlead touches the drum. Move it outward." };
    }
    const nu = atan2(d.postY, d.postX) + acos((d.drum + rf) / span);
    const anchorUp = d.wrap - 90 * degree - theta;
    var ex = d.hingeX;
    var ez = d.hingeZ - d.hub;
    var sx = d.postX;
    var sy = d.postY - rf;
    var mu = 90 * degree;
    var low = -90 * degree;
    var left = 0 * degree;
    for (var i = 0; i < 40; i += 1)
    {
        // Plan view: leave the fairlead towards the hub contact.
        const wr = sqrt((d.postX - ex) ^ 2 + d.postY ^ 2);
        if (wr <= rf + 0.01 || ex <= d.postX)
        {
            return { "ok" : false, "why" : "The fairlead is too close to the leg hub." };
        }
        var back = atan2(d.postY, d.postX - ex);
        if (back < 0 * degree)
        {
            back += 360 * degree;
        }
        mu = back - acos(rf / wr);
        sx = d.postX - rf * cos(mu);
        sy = d.postY - rf * sin(mu);
        // Side view: lower tangent from the fairlead to the hub.
        const vr = sqrt((d.hingeX - sx) ^ 2 + (d.hingeZ - d.cordZ) ^ 2);
        if (vr <= d.hub + 0.01)
        {
            return { "ok" : false, "why" : "The cord leaves the fairlead inside the leg hub." };
        }
        low = atan2(d.hingeZ - d.cordZ, d.hingeX - sx) + acos(d.hub / vr) - 180 * degree;
        left = anchorUp - low;
        if (left < 0 * degree)
        {
            low = anchorUp;
        }
        ex = d.hingeX + d.hub * cos(low);
        ez = d.hingeZ + d.hub * sin(low);
    }
    const bearing = mu - nu;
    if (bearing <= 0.1 * degree)
    {
        return { "ok" : false, "why" : "The cord does not bear on the fairlead. Move it towards the drum side of the leg line." };
    }
    const p = vector(d.drum * cos(nu), d.drum * sin(nu), d.cordZ);
    const q = vector(d.postX - rf * cos(nu), d.postY - rf * sin(nu), d.cordZ);
    const s = vector(sx, sy, d.cordZ);
    const e = vector(ex, 0, ez);
    var outside = norm(q - p) + rf * (bearing / radian) + norm(e - s);
    if (left > 0 * degree)
    {
        outside += d.hub * (left / radian);
    }
    return { "ok" : true, "nu" : nu, "bearing" : bearing, "low" : low, "left" : left, "anchorUp" : anchorUp,
            "p" : p, "q" : q, "s" : s, "e" : e, "outside" : outside,
            "slope" : atan2(ez - d.cordZ, ex - sx), "fleet" : atan2(-sy, ex - sx) };
}
// Cord drawn onto the drum when the leg goes from stowed to theta, in mm.
function cordPull(d is map, theta) returns number
{
    const stowed = tautRoute(d, 0 * degree);
    const open = tautRoute(d, theta);
    if (!stowed.ok || !open.ok)
    {
        return d.hub * (theta / radian);
    }
    return stowed.outside - open.outside;
}
// Buried-to-buried cord length for a leg angle and a shaft angle.
function cordLength(d is map, theta, phi) returns number
{
    const r = tautRoute(d, theta);
    const a = ANCHOR_LEAD * degree;
    const lead = sqrt(d.drum ^ 2 + d.anchor ^ 2 - 2 * d.drum * d.anchor * cos(a));
    return lead + d.drum * (phi / radian) + r.outside + d.hub - d.tail;
}

// ---------- solids ----------
function buildCord(context is Context, id is Id, d is map, k, theta, phi, title is string) returns Query
{
    const r = tautRoute(d, theta);
    const c = d.cord / 2;
    const rise = vector(0, 0, 1);
    const post = vector(d.postX, d.postY, d.cordZ);
    const hinge = vector(d.hingeX, 0, d.hingeZ);
    const wound = r.nu + phi;
    const rim = vector(d.drum * cos(wound), d.drum * sin(wound), d.cordZ);
    const hole = vector(d.anchor * cos(wound + ANCHOR_LEAD * degree), d.anchor * sin(wound + ANCHOR_LEAD * degree), d.cordZ);
    const up = vector(cos(r.anchorUp), 0, sin(r.anchorUp));
    const tip = hinge + d.hub * up;

    var parts = [rodMm(context, id + "lead", hole, rim, c), ballMm(context, id + "rim", rim, c)];
    if (phi > 0.05 * degree)
    {
        parts = append(parts, bendMm(context, id + "drumWrap", r.p, vector(-sin(r.nu), cos(r.nu), 0), d.cordZ * rise, c, phi));
    }
    parts = append(parts, rodMm(context, id + "feed", r.p, r.q, c));
    parts = append(parts, bendMm(context, id + "turn", r.q, vector(sin(r.nu), -cos(r.nu), 0), post, c, r.bearing));
    parts = append(parts, rodMm(context, id + "run", r.s, r.e, c));
    // Balls close the small corner where the run is not quite level or square.
    if (abs(r.slope) > 0.01 * degree || abs(r.fleet) > 0.01 * degree)
    {
        parts = append(parts, ballMm(context, id + "cornerA", r.s, c));
        parts = append(parts, ballMm(context, id + "cornerB", r.e, c));
    }
    if (r.left > 0.05 * degree)
    {
        parts = append(parts, bendMm(context, id + "hubWrap", r.e, vector(-sin(r.low), 0, cos(r.low)), hinge, c, r.left));
    }
    parts = append(parts, rodMm(context, id + "tail", tip, hinge + d.tail * up, c));
    parts = append(parts, ballMm(context, id + "tip", tip, c));
    const cordBody = qUnion(parts);
    // If the kernel refuses the union, the pieces stay separate but share one name.
    try silent(uniteAll(context, id + "join", parts));
    opTransform(context, id + "place", { "bodies" : cordBody, "transform" : aboutZ(k * 120 * degree) });
    nameBody(context, cordBody, title, color(0.12, 0.78, 0.77));
    return cordBody;
}
function buildShaft(context is Context, id is Id, d is map, nu, phi) returns Query
{
    const z0 = d.cordZ - d.drumT / 2;
    const z1 = d.cordZ + d.drumT / 2;
    const top = d.servoZ - d.axialGap;
    const bore = d.splineD / 2 + d.radialGap;
    const groove = min(1.25 * d.cord, d.drumT / 4);
    var parts = [rodMm(context, id + "core", vector(0, 0, z0), vector(0, 0, z1), d.drum - d.cord / 2),
            rodMm(context, id + "lower", vector(0, 0, z0), vector(0, 0, d.cordZ - groove), d.drum + d.lip),
            rodMm(context, id + "upper", vector(0, 0, d.cordZ + groove), vector(0, 0, z1), d.drum + d.lip)];
    if (top > z1)
    {
        parts = append(parts, rodMm(context, id + "neck", vector(0, 0, z1 - 0.2), vector(0, 0, top), bore + 1.6));
    }
    uniteAll(context, id + "unite", parts);
    const shaft = parts[0];
    // Socket for the servo spline, 0.3 deeper than the spline reaches.
    const socket = rodMm(context, id + "socket", vector(0, 0, d.servoZ - d.splineL - 0.3), vector(0, 0, max(top, z1) + 1), bore);
    cutFrom(context, id + "socketCut", shaft, socket);
    // Three cord anchors: a port in from the rim meeting an axial pocket from below.
    for (var k = 0; k < 3; k += 1)
    {
        const a = nu + phi + k * 120 * degree;
        const b = a + ANCHOR_LEAD * degree;
        const rim = vector(d.drum * cos(a), d.drum * sin(a), d.cordZ);
        const hole = vector(d.anchor * cos(b), d.anchor * sin(b), d.cordZ);
        const port = rodMm(context, id + ("port" ~ k), hole, rim + 1.2 * normalize(rim - hole), 1.5 * d.cord);
        const pocket = rodMm(context, id + ("pocket" ~ k), vector(hole[0], hole[1], z0 - 1), hole, 1.5 * d.cord);
        cutFrom(context, id + ("anchorCut" ~ k), shaft, qUnion([port, pocket]));
    }
    nameBody(context, shaft, "Common shaft | " ~ show(phi / degree, 1) ~ " deg", color(0.94, 0.60, 0.16));
    return shaft;
}
function buildServo(context is Context, id is Id, d is map, turnAngle) returns Query
{
    const z = d.servoZ + d.bossH;
    const w = d.servoW / 2;
    const mid = -d.servoOff;
    const parts = [blockMm(context, id + "case", vector(mid - d.servoL / 2, -w, z), vector(mid + d.servoL / 2, w, z + d.servoH)),
            blockMm(context, id + "ears", vector(mid - d.earL / 2, -w, z + d.earZ), vector(mid + d.earL / 2, w, z + d.earZ + 2.5)),
            rodMm(context, id + "boss", vector(0, 0, d.servoZ), vector(0, 0, z + 0.5), w - 0.5),
            rodMm(context, id + "spline", vector(0, 0, d.servoZ - d.splineL), vector(0, 0, d.servoZ + 0.5), d.splineD / 2)];
    uniteAll(context, id + "unite", parts);
    opTransform(context, id + "turn", { "bodies" : parts[0], "transform" : aboutZ(turnAngle) });
    nameBody(context, parts[0], "SG90 envelope", color(0.11, 0.35, 0.70));
    return parts[0];
}
function buildFairlead(context is Context, id is Id, d is map, k) returns Query
{
    const foot = vector(d.postX, d.postY, FLOOR);
    const at = vector(d.postX, d.postY, d.cordZ);
    const rise = vector(0, 0, 1);
    const parts = [rodMm(context, id + "post", foot, at + 1.55 * rise, d.post),
            rodMm(context, id + "foot", foot, at - 0.7 * rise, d.post + 0.8),
            rodMm(context, id + "cap", at + 0.7 * rise, at + 1.55 * rise, d.post + 0.8)];
    uniteAll(context, id + "unite", parts);
    opTransform(context, id + "place", { "bodies" : parts[0], "transform" : aboutZ(k * 120 * degree) });
    nameBody(context, parts[0], "Fairlead 0" ~ (k + 1), color(0.94, 0.60, 0.16));
    return parts[0];
}
// Simple stowed leg in the leg 01 frame, then swung open and turned to its station.
function buildLeg(context is Context, id is Id, d is map, k, theta) returns map
{
    const h = vector(d.hingeX, 0, d.hingeZ);
    const w = d.armW / 2;
    const t = d.armT / 2;
    const side = vector(0, 1, 0);
    const hub = rodMm(context, id + "hub", h - w * side, h + w * side, d.hub - d.cord / 2);
    const beam = blockMm(context, id + "beam", h + vector(-t, -w, 0), h + vector(t, w, d.armL - 5.6));
    uniteAll(context, id + "unite", [hub, beam]);
    const bore = rodMm(context, id + "bore", h - (w + 1) * side, h + (w + 1) * side, d.pin / 2 + 0.1);
    const stowedUp = d.wrap - 90 * degree;
    const u = vector(cos(stowedUp), 0, sin(stowedUp));
    const port = rodMm(context, id + "port", h + (d.tail - 0.1) * u, h + (d.hub + 0.6) * u, 1.25 * d.cord);
    cutFrom(context, id + "holes", hub, qUnion([bore, port]));
    const pad = blockMm(context, id + "pad", h + vector(-2, -w, d.armL - 5.6), h + vector(3.6, w, d.armL));
    const pin = rodMm(context, id + "pin", h - (w + 3) * side, h + (w + 3) * side, d.pin / 2);
    opTransform(context, id + "open", { "bodies" : qUnion([hub, pad]), "transform" : aboutZ(k * 120 * degree) * swing(d, 0, theta) });
    opTransform(context, id + "place", { "bodies" : pin, "transform" : aboutZ(k * 120 * degree) });
    const code = " 0" ~ (k + 1);
    const note = " | " ~ show(theta / degree, 1) ~ " deg";
    nameBody(context, hub, "Arm" ~ code ~ note, color(0.80, 0.82, 0.85));
    nameBody(context, pad, "Pad" ~ code ~ note, color(0.20, 0.22, 0.25));
    nameBody(context, pin, "Hinge pin" ~ code, color(0.55, 0.58, 0.63));
    return { "arm" : hub, "pad" : pad, "pin" : pin };
}
function copyBody(context is Context, id is Id, source is Query, move is Transform, title is string, tint is Color) returns Query
{
    opPattern(context, id, { "entities" : source, "transforms" : [move], "instanceNames" : ["posed"] });
    const made = qCreatedBy(id, EntityType.BODY);
    nameBody(context, made, title, tint);
    return made;
}

// ---------- finding the present parts ----------
// Point given in the leg 01 frame. Returns an array with no more than one body.
function bodyAt(context is Context, among is Query, k, r, z, label is string) returns array
{
    const a = k * 120 * degree;
    const hits = evaluateQuery(context, qContainsPoint(among, vector(r * cos(a), r * sin(a), z) * millimeter));
    if (size(hits) == 0)
    {
        println("Not found: " ~ label ~ " at R" ~ r ~ ", Z" ~ z);
        return [];
    }
    if (size(hits) > 1)
    {
        println("More than one body at the point for " ~ label ~ ". Using the first.");
    }
    return [hits[0]];
}

// Position of a body about leg k's hinge: distance from the hinge axis and distance along it, in mm.
function aboutHinge(context is Context, d is map, k, body is Query) returns map
{
    const a = k * 120 * degree;
    const c = middle(context, body);
    const outward = c[0] * cos(a) + c[1] * sin(a) - d.hingeX;
    return { "radial" : sqrt(outward ^ 2 + (c[2] - d.hingeZ) ^ 2), "across" : -c[0] * sin(a) + c[1] * cos(a) };
}
// Plug and magnet set into the hub. They turn with the leg.
function hubInserts(context is Context, d is map, k, among is Query) returns array
{
    var found = [];
    for (var body in evaluateQuery(context, among))
    {
        const at = aboutHinge(context, d, k, body);
        if (at.radial > 1.5 && at.radial < d.hub && abs(at.across) < 3)
        {
            found = append(found, body);
        }
    }
    return found;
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
function belongs(context is Context, body is Query, group is array) returns boolean
{
    return size(group) > 0 && countOf(context, qIntersection([body, qUnion(group)])) > 0;
}
function middle(context is Context, body is Query) returns Vector
{
    const b = evBox3d(context, { "topology" : body, "tight" : true });
    return (b.minCorner + b.maxCorner) / 2 / millimeter;
}
// movers: maps of title, body, k, arm. obstacles: maps of title, body, shell.
// Results go to the FeatureScript notices. Returns counts and the smallest judged gap.
function clearance(context is Context, id is Id, d is map, theta, movers is array, obstacles is array, cords is array, ignore is array) returns map
{
    println("--- Clearance at " ~ show(theta / degree, 2) ~ " deg ---");
    var known = ignore;
    for (var m in movers)
    {
        known = append(known, m.body);
    }
    for (var o in obstacles)
    {
        known = append(known, o.body);
    }
    const others = qSubtraction(qAllModifiableSolidBodies(), qUnion(known));
    // Anything centred on a hinge axis is the axle or the spring round it.
    var axles = [];
    for (var body in evaluateQuery(context, others))
    {
        const c = middle(context, body);
        for (var k = 0; k < 3; k += 1)
        {
            const a = k * 120 * degree;
            const across = -c[0] * sin(a) + c[1] * cos(a);
            const outward = c[0] * cos(a) + c[1] * sin(a);
            if (abs(outward - d.hingeX) < 1 && abs(c[2] - d.hingeZ) < 1 && abs(across) < 8)
            {
                axles = append(axles, body);
            }
        }
    }

    var overlaps = 0;
    var touches = 0;
    var unjudged = 0;
    var nearest = 1e6;
    var nearestPair = "none";
    var n = 0;
    for (var m in movers)
    {
        for (var o in obstacles)
        {
            const pair = m.title ~ " x " ~ o.title;
            if (o.shell && m.arm && theta > (FULL - 0.5) * degree)
            {
                // Resting on the stop is wanted. Test the same arm 1 degree short of it instead.
                const back = id + ("back" ~ n);
                n += 1;
                opPattern(context, back, { "entities" : m.body, "transforms" : [swing(d, m.k, -1 * degree)], "instanceNames" : ["short"] });
                const short = qCreatedBy(back, EntityType.BODY);
                const kindShort = clashKind(context, short, o.body);
                println("Skipped, intentional: " ~ pair ~ " (" ~ FULL ~ " deg stop). 1 deg before it: " ~ kindShort);
                if (kindShort == "OVERLAP")
                {
                    overlaps += 1;
                }
                opDeleteBodies(context, id + ("backClean" ~ n), { "entities" : short });
                continue;
            }
            const kind = clashKind(context, m.body, o.body);
            const gap = evDistance(context, { "side0" : m.body, "side1" : o.body }).distance / millimeter;
            println(pair ~ ": " ~ kind ~ ", gap " ~ show(gap, 3) ~ " mm");
            if (kind == "OVERLAP")
            {
                overlaps += 1;
            }
            if (kind == "touching")
            {
                touches += 1;
            }
            if (gap < nearest)
            {
                nearest = gap;
                nearestPair = pair;
            }
        }
        if (countOf(context, others) > 0)
        {
            var seen = {};
            for (var hit in evCollision(context, { "tools" : m.body, "targets" : others }))
            {
                const c = middle(context, hit.targetBody);
                const where = "body centred at " ~ show(c[0], 1) ~ ", " ~ show(c[1], 1) ~ ", " ~ show(c[2], 1);
                if (seen[where] == true)
                {
                    continue;
                }
                seen[where] = true;
                if (belongs(context, hit.targetBody, cords))
                {
                    println("Skipped, intentional: " ~ m.title ~ " x tendon");
                }
                else if (belongs(context, hit.targetBody, axles))
                {
                    println("Skipped, intentional: " ~ m.title ~ " x hinge axle or spring");
                }
                else
                {
                    const at = aboutHinge(context, d, m.k, hit.targetBody);
                    const kindOther = clashKind(context, m.body, hit.targetBody);
                    const plunger = m.arm && at.radial > 1.5 && at.radial < d.hub && abs(at.across) >= 3 && abs(at.across) < 12;
                    println((plunger ? "Lock plunger: " : "Please look: ") ~ m.title ~ " x " ~ where ~ ": " ~ kindOther);
                    if (kindOther == "OVERLAP")
                    {
                        overlaps += 1;
                    }
                    else if (!plunger)
                    {
                        unjudged += 1;
                    }
                }
            }
        }
    }
    println("Overlaps " ~ overlaps ~ ", touching " ~ touches ~ ", not judged " ~ unjudged ~ ", smallest gap "
        ~ (nearest < 1e6 ? show(nearest, 3) ~ " mm (" ~ nearestPair ~ ")" : "not measured"));
    return { "overlaps" : overlaps, "touches" : touches, "unjudged" : unjudged, "nearest" : nearest, "pair" : nearestPair };
}

function numbers(definition is map) returns map
{
    var d = {
            "drum" : definition.drumRadius / millimeter, "drumT" : definition.drumThickness / millimeter, "lip" : definition.drumLip / millimeter,
            "cordZ" : definition.cordHeight / millimeter, "cord" : definition.cordDiameter / millimeter, "slack" : definition.slack / millimeter,
            "hub" : definition.hubRadius / millimeter, "wrap" : definition.hubWrap,
            "hingeX" : definition.hingeX / millimeter, "hingeZ" : definition.hingeZ / millimeter, "pin" : definition.pinDiameter / millimeter,
            "postX" : definition.postX / millimeter, "postY" : definition.postY / millimeter, "post" : definition.postRadius / millimeter,
            "armL" : definition.armLength / millimeter, "armT" : definition.armThickness / millimeter, "armW" : definition.armWidth / millimeter,
            "servoL" : definition.servoLength / millimeter, "servoW" : definition.servoWidth / millimeter, "servoH" : definition.servoHeight / millimeter,
            "earL" : definition.earLength / millimeter, "earZ" : definition.earHeight / millimeter, "servoOff" : definition.servoOffset / millimeter,
            "servoZ" : definition.servoZ / millimeter, "bossH" : definition.bossHeight / millimeter,
            "splineD" : definition.splineDiameter / millimeter, "splineL" : definition.splineLength / millimeter,
            "radialGap" : definition.radialGap / millimeter, "axialGap" : definition.axialGap / millimeter };
    d.anchor = d.drum * 4 / 7.5;                          // buried end in the drum, R4 at present
    d.tail = max(d.hub - 2.15, d.pin / 2 + 0.3);          // buried end in the hub, R2.55 at present
    return d;
}

annotation { "Feature Type Name" : "Astros single servo drive" }
export const astrosServoDrive = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Mode" }
        definition.mode is DriveMode;
        annotation { "Name" : "Deployment angle" }
        isAngle(definition.angle, LEG_ANGLE);
        annotation { "Name" : "Pose the legs at this angle", "Default" : true }
        definition.poseLegs is boolean;
        annotation { "Name" : "Show cords", "Default" : true }
        definition.showCords is boolean;
        if (definition.mode == DriveMode.EXISTING)
        {
            annotation { "Name" : "Show a turned copy of the common shaft", "Default" : false }
            definition.turnShaft is boolean;
        }
        annotation { "Name" : "Clearance check (see FeatureScript notices)", "Default" : false }
        definition.checkGaps is boolean;
        annotation { "Name" : "Set the servo angle by hand", "Default" : false }
        definition.manual is boolean;
        if (definition.manual)
        {
            annotation { "Name" : "Servo angle" }
            isAngle(definition.servoAngle, HAND_ANGLE);
        }
        annotation { "Name" : "Servo angle limit" }
        isAngle(definition.servoLimit, LIMIT);

        annotation { "Group Name" : "Drum and cord", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Drum radius to cord centre" }
            isLength(definition.drumRadius, DRUM_R);
            annotation { "Name" : "Drum thickness" }
            isLength(definition.drumThickness, DRUM_T);
            annotation { "Name" : "Drum lip beyond cord centre" }
            isLength(definition.drumLip, DRUM_LIP);
            annotation { "Name" : "Cord height Z (drum centre)" }
            isLength(definition.cordHeight, CORD_Z);
            annotation { "Name" : "Cord diameter" }
            isLength(definition.cordDiameter, CORD_D);
            annotation { "Name" : "Slack to allow for" }
            isLength(definition.slack, SLACK);
        }
        annotation { "Group Name" : "Leg and hinge", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Hub radius to cord centre" }
            isLength(definition.hubRadius, HUB_R);
            annotation { "Name" : "Cord anchor on hub, from its lowest point" }
            isAngle(definition.hubWrap, HUB_WRAP);
            annotation { "Name" : "Hinge X" }
            isLength(definition.hingeX, HINGE_X);
            annotation { "Name" : "Hinge Z" }
            isLength(definition.hingeZ, HINGE_Z);
            if (definition.mode == DriveMode.STANDALONE)
            {
                annotation { "Name" : "Hinge pin diameter" }
                isLength(definition.pinDiameter, PIN_D);
                annotation { "Name" : "Arm length, hinge to pad end" }
                isLength(definition.armLength, ARM_L);
                annotation { "Name" : "Arm thickness" }
                isLength(definition.armThickness, ARM_T);
                annotation { "Name" : "Arm width" }
                isLength(definition.armWidth, ARM_W);
            }
        }
        annotation { "Group Name" : "Fairlead", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Distance out along the leg" }
            isLength(definition.postX, POST_X);
            annotation { "Name" : "Offset to the side of the leg" }
            isLength(definition.postY, POST_Y);
            annotation { "Name" : "Post radius" }
            isLength(definition.postRadius, POST_R);
        }
        if (definition.mode == DriveMode.STANDALONE)
        {
            annotation { "Group Name" : "Servo and spline", "Collapsed By Default" : true }
            {
                annotation { "Name" : "Case length" }
                isLength(definition.servoLength, SERVO_L);
                annotation { "Name" : "Case width" }
                isLength(definition.servoWidth, SERVO_W);
                annotation { "Name" : "Case height" }
                isLength(definition.servoHeight, SERVO_H);
                annotation { "Name" : "Length over mounting ears" }
                isLength(definition.earLength, EAR_L);
                annotation { "Name" : "Ears above gear side of case" }
                isLength(definition.earHeight, EAR_Z);
                annotation { "Name" : "Case centre to output axis" }
                isLength(definition.servoOffset, SERVO_OFF);
                annotation { "Name" : "Lowest servo face Z" }
                isLength(definition.servoZ, SERVO_Z);
                annotation { "Name" : "Gear boss height" }
                isLength(definition.bossHeight, BOSS_H);
                annotation { "Name" : "Servo rotation about Z" }
                isAngle(definition.servoTurn, TURN);
                annotation { "Name" : "Spline diameter" }
                isLength(definition.splineDiameter, SPLINE_D);
                annotation { "Name" : "Spline length" }
                isLength(definition.splineLength, SPLINE_L);
                annotation { "Name" : "Spline radial clearance" }
                isLength(definition.radialGap, RADIAL_GAP);
                annotation { "Name" : "Shaft to servo end gap" }
                isLength(definition.axialGap, AXIAL_GAP);
            }
        }
    }
    {
        const d = numbers(definition);
        const alone = definition.mode == DriveMode.STANDALONE;
        const full = FULL * degree;

        // 1. Numbers.
        const stowed = tautRoute(d, 0 * degree);
        const now = tautRoute(d, definition.angle);
        const atStop = tautRoute(d, full);
        const routed = stowed.ok && now.ok && atStop.ok;
        const travel = cordPull(d, full);
        const pull = cordPull(d, definition.angle);
        const needed = travel / d.drum * radian;
        const neededSlack = (travel + d.slack) / d.drum * radian;
        const matched = pull / d.drum * radian;
        const servoNow = definition.manual ? definition.servoAngle : matched;
        var mismatch = d.drum * (servoNow / radian) - pull;
        if (routed)
        {
            mismatch = cordLength(d, definition.angle, servoNow) - cordLength(d, 0 * degree, 0 * degree);
        }
        if (abs(mismatch) < 0.001)
        {
            mismatch = 0;
        }
        const leftNow = routed ? now.left : d.wrap - definition.angle;
        const leftEnd = routed ? atStop.left : d.wrap - full;

        var warnings = [];
        if (!routed)
        {
            const bad = !stowed.ok ? stowed : (!now.ok ? now : atStop);
            warnings = append(warnings, bad.why ~ " Cords not drawn.");
        }
        if (neededSlack > definition.servoLimit)
        {
            warnings = append(warnings, "Full travel needs " ~ show(neededSlack / degree, 1) ~ " deg, over the " ~ show(definition.servoLimit / degree, 1) ~ " deg servo limit.");
        }
        if (servoNow > definition.servoLimit)
        {
            warnings = append(warnings, "This pose is over the servo limit.");
        }
        if (leftEnd < -0.01 * degree)
        {
            warnings = append(warnings, "The hub runs out of cord wrap at " ~ show((full + leftEnd) / degree, 1) ~ " deg.");
        }
        const spare = 120 * degree - neededSlack;
        if (spare <= 0 * degree || d.drum * (1 - cos(spare)) < d.cord)
        {
            warnings = append(warnings, "Neighbouring cords meet on the drum before full travel.");
        }
        if (abs(mismatch) > 0.05)
        {
            warnings = append(warnings, mismatch > 0 ? "Cords pulled " ~ show(mismatch, 2) ~ " mm too far for this leg angle." : "Cords " ~ show(-mismatch, 2) ~ " mm slack at this leg angle.");
        }
        if (routed && (abs(now.slope) > 3 * degree || abs(now.fleet) > 3 * degree))
        {
            warnings = append(warnings, "Cord meets the hub off line: " ~ show(now.slope / degree, 1) ~ " deg in height, " ~ show(now.fleet / degree, 1) ~ " deg sideways.");
        }
        if (d.cordZ - d.drumT / 2 < FLOOR + 0.2)
        {
            warnings = append(warnings, "The drum reaches the floor at Z2.5.");
        }
        if (alone && d.servoZ - d.axialGap < d.cordZ + d.drumT / 2)
        {
            warnings = append(warnings, "The servo sits too low for the drum and end gap.");
        }

        // 2. Geometry. With posing off everything is drawn stowed.
        const theta = definition.poseLegs ? definition.angle : 0 * degree;
        const phi = definition.poseLegs ? servoNow : 0 * degree;
        const note = " | " ~ show(theta / degree, 1) ~ " deg";
        var movers = [];
        var obstacles = [];
        var cords = [];
        var ignore = [];
        if (alone)
        {
            const nu = stowed.ok ? stowed.nu : 65 * degree;
            obstacles = append(obstacles, { "title" : "servo", "body" : buildServo(context, id + "servo", d, definition.servoTurn), "shell" : false });
            obstacles = append(obstacles, { "title" : "drum", "body" : buildShaft(context, id + "shaft", d, nu, phi), "shell" : false });
            for (var k = 0; k < 3; k += 1)
            {
                buildFairlead(context, id + ("fairlead" ~ k), d, k);
                const made = buildLeg(context, id + ("leg" ~ k), d, k, theta);
                movers = append(movers, { "title" : "Arm 0" ~ (k + 1), "body" : made.arm, "k" : k, "arm" : true });
                movers = append(movers, { "title" : "Pad 0" ~ (k + 1), "body" : made.pad, "k" : k, "arm" : false });
            }
        }
        else
        {
            // Fix the list of present bodies first, so nothing made below can be picked up.
            const present = qUnion(evaluateQuery(context, qAllModifiableSolidBodies()));
            for (var k = 0; k < 3; k += 1)
            {
                const code = " 0" ~ (k + 1);
                const arm = bodyAt(context, present, k, 28, 25, "Arm" ~ code);
                if (size(arm) == 0)
                {
                    throw regenError("Arm" ~ code ~ " not found at R28, Z25. Put this feature after the stowed legs.");
                }
                const pad = bodyAt(context, qSubtraction(present, arm[0]), k, 29.5, 44.5, "Pad" ~ code);
                if (size(pad) == 0)
                {
                    warnings = append(warnings, "Pad" ~ code ~ " not found at R29.5, Z44.5.");
                }
                var armBody = arm[0];
                if (definition.poseLegs)
                {
                    armBody = copyBody(context, id + ("arm" ~ k), arm[0], swing(d, k, theta), "Arm" ~ code ~ " posed" ~ note, color(0.95, 0.55, 0.10));
                    ignore = append(ignore, arm[0]);
                }
                const inserts = hubInserts(context, d, k, qSubtraction(present, qUnion(concatenateArrays([arm, pad]))));
                for (var j = 0; j < size(inserts); j += 1)
                {
                    ignore = append(ignore, inserts[j]);
                    if (definition.poseLegs)
                    {
                        ignore = append(ignore, copyBody(context, id + ("insert" ~ k ~ "x" ~ j), inserts[j], swing(d, k, theta), "Hub insert" ~ code ~ " " ~ (j + 1) ~ " posed" ~ note, color(0.55, 0.58, 0.63)));
                    }
                }
                movers = append(movers, { "title" : "Arm" ~ code, "body" : armBody, "k" : k, "arm" : true });
                if (size(pad) > 0)
                {
                    var padBody = pad[0];
                    if (definition.poseLegs)
                    {
                        padBody = copyBody(context, id + ("pad" ~ k), pad[0], swing(d, k, theta), "Pad" ~ code ~ " posed" ~ note, color(0.30, 0.32, 0.36));
                        ignore = append(ignore, pad[0]);
                    }
                    movers = append(movers, { "title" : "Pad" ~ code, "body" : padBody, "k" : k, "arm" : false });
                }
                // The folded tendon already in the studio, found half way from fairlead to hub.
                cords = concatenateArrays([cords, bodyAt(context, present, k, 23, 5.8, "folded tendon" ~ code)]);
            }
            const shell = bodyAt(context, present, 0, -31.1, 49, "shell");
            const servo = bodyAt(context, present, 0, -5, 25, "servo");
            const shaft = bodyAt(context, present, 0, 6, 5.8, "common shaft");
            if (size(shell) > 0)
            {
                obstacles = append(obstacles, { "title" : "shell", "body" : shell[0], "shell" : true });
            }
            if (size(servo) > 0)
            {
                obstacles = append(obstacles, { "title" : "servo", "body" : servo[0], "shell" : false });
            }
            if (size(shaft) > 0)
            {
                obstacles = append(obstacles, { "title" : "drum", "body" : shaft[0], "shell" : false });
                if (definition.turnShaft)
                {
                    ignore = append(ignore, copyBody(context, id + "shaftCopy", shaft[0], aboutZ(phi), "Common shaft posed | " ~ show(phi / degree, 1) ~ " deg", color(0.94, 0.60, 0.16)));
                }
            }
            if (definition.checkGaps && size(obstacles) < 3)
            {
                warnings = append(warnings, "Clearance check is incomplete: shell, servo or drum not found.");
            }
        }
        if (definition.showCords && routed)
        {
            for (var k = 0; k < 3; k += 1)
            {
                cords = append(cords, buildCord(context, id + ("cord" ~ k), d, k, theta, phi, "Tendon 0" ~ (k + 1) ~ note));
            }
        }

        // 3. Clearance and report.
        var gapText = "";
        if (definition.checkGaps)
        {
            const result = clearance(context, id + "gaps", d, theta, movers, obstacles, cords, ignore);
            if (result.overlaps > 0)
            {
                warnings = append(warnings, "Leg overlaps found: " ~ result.overlaps ~ ". See the notices.");
            }
            if (result.nearest < 1e6)
            {
                gapText = " Smallest leg gap " ~ show(result.nearest, 2) ~ " mm (" ~ result.pair ~ ").";
            }
            if (result.touches > 0)
            {
                gapText = gapText ~ " Touching pairs: " ~ result.touches ~ ".";
            }
            if (result.unjudged > 0)
            {
                gapText = gapText ~ " Other contacts to look at: " ~ result.unjudged ~ ".";
            }
        }
        const text = "Leg " ~ show(definition.angle / degree, 1) ~ " deg: servo " ~ show(servoNow / degree, 1) ~ " deg, cord pull " ~ show(pull, 2)
            ~ " mm, hub wrap left " ~ show(leftNow / degree, 1) ~ " deg, cord mismatch " ~ show(mismatch, 2) ~ " mm. Full " ~ FULL ~ " deg: pull "
            ~ show(travel, 2) ~ " mm, servo " ~ show(needed / degree, 1) ~ " deg, or " ~ show(neededSlack / degree, 1) ~ " with " ~ show(d.slack, 2) ~ " mm slack." ~ (definition.poseLegs ? "" : " Drawn stowed.") ~ gapText;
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
    }, { "mode" : DriveMode.STANDALONE, "angle" : 90 * degree, "poseLegs" : true, "showCords" : true, "turnShaft" : false, "checkGaps" : false,
            "manual" : false, "servoAngle" : 84.6 * degree, "servoLimit" : 120 * degree,
            "drumRadius" : 7.5 * millimeter, "drumThickness" : 3.2 * millimeter, "drumLip" : 0.5 * millimeter, "cordHeight" : 5.8 * millimeter,
            "cordDiameter" : 0.4 * millimeter, "slack" : 0.55 * millimeter,
            "hubRadius" : 4.7 * millimeter, "hubWrap" : 135 * degree, "hingeX" : 28 * millimeter, "hingeZ" : 10.5 * millimeter, "pinDiameter" : 2 * millimeter,
            "armLength" : 36.6 * millimeter, "armThickness" : 5 * millimeter, "armWidth" : 6 * millimeter,
            "postX" : 18.068 * millimeter, "postY" : 1.45 * millimeter, "postRadius" : 1.25 * millimeter,
            "servoLength" : 22.2 * millimeter, "servoWidth" : 11.8 * millimeter, "servoHeight" : 22.7 * millimeter, "earLength" : 32.2 * millimeter,
            "earHeight" : 4.3 * millimeter, "servoOffset" : 5.5 * millimeter, "servoZ" : 10.4 * millimeter, "bossHeight" : 4.5 * millimeter,
            "servoTurn" : 0 * degree, "splineDiameter" : 4.8 * millimeter, "splineLength" : 3.2 * millimeter,
            "radialGap" : 0.1 * millimeter, "axialGap" : 0.6 * millimeter });
