FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros V5 brake release. All local dimensions are in mm.
// The restraint cord round the packed brake ends in an eye on a pin fixed in Arm 01.
// Swinging the arm out draws the pin through a fixed bridge, which strips the eye off.
// The brake film, fins and fold ribs stay as native sketches; this is only the retainer.
function rod(context is Context, id is Id, a, b, r)
{
    fCylinder(context, id, { "bottomCenter" : a * millimeter, "topCenter" : b * millimeter, "radius" : r * millimeter });
    return qCreatedBy(id, EntityType.BODY);
}
function block(context is Context, id is Id, a, b)
{
    fCuboid(context, id, { "corner1" : a * millimeter, "corner2" : b * millimeter });
    return qCreatedBy(id, EntityType.BODY);
}
function tag(context is Context, q is Query, name is string, tint is Color)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : name });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : tint });
}
function subtract(context is Context, id is Id, target is Query, tool is Query, keep is boolean)
{
    opBoolean(context, id, { "targets" : target, "tools" : tool, "operationType" : BooleanOperationType.SUBTRACTION, "keepTools" : keep });
}

annotation { "Feature Type Name" : "Astros V5 brake release" }
export const astrosV5BrakeRelease = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Show packed cord inside the shell", "Default" : true }
        definition.cord is boolean;
    }
    {
        const zp = 40;      // pin axis height
        const web = 24.2;   // inner face of the bridge; outer face 25.2, arm face 25.5
        const grip = 2;     // pin length past the bridge
        const shell = qContainsPoint(qAllModifiableSolidBodies(), vector(-31.1, 0, 49) * millimeter);
        const arm = qContainsPoint(qAllModifiableSolidBodies(), vector(28, 0, 25) * millimeter);
        if (size(evaluateQuery(context, shell)) != 1 || size(evaluateQuery(context, arm)) != 1)
            throw regenError("Shell or Arm 01 not found at the expected position.");

        // Bridge behind the arm, open to the full 6.8 mm leg slot.
        const bridge = block(context, id + "bridge", vector(web, -5, 38), vector(31, 5, 42));
        const slot = block(context, id + "slot", vector(web + 1, -3.4, 37.9), vector(33, 3.4, 42.1));
        subtract(context, id + "open", bridge, slot, false);
        // Upright slot 1.1 x 1.8: the pin tip climbs 0.33 before the ring is free at 4 deg.
        const window = block(context, id + "window", vector(web - 1, -0.55, zp - 0.7), vector(web + 2, 0.55, zp + 1.1));
        subtract(context, id + "pinWindow", bridge, window, false);

        // Tongue above the slot leads the cord over the arm tip. Rounded nose, R0.75.
        const tongue = block(context, id + "tongue", vector(24.15, -2.5, 48.3), vector(31, 2.5, 49.8));
        const nose = rod(context, id + "nose", vector(24.15, -2.5, 49.05), vector(24.15, 2.5, 49.05), 0.75);
        opBoolean(context, id + "unite", { "tools" : qUnion([shell, bridge, tongue, nose]), "operationType" : BooleanOperationType.UNION });

        // Two Ø0.8 cord holes: y0 for the running end, y2 for the knotted end.
        const run = rod(context, id + "run", vector(29, 0, 50.2), vector(33, 0, 50.2), 0.4);
        const knot = rod(context, id + "knot", vector(29, 2, 50.2), vector(33, 2, 50.2), 0.4);
        subtract(context, id + "holes", shell, qUnion([run, knot]), false);

        // Ø0.8 steel pin, bonded 3 mm into the arm.
        const pin = rod(context, id + "pin", vector(web - grip, 0, zp), vector(28.5, 0, zp), 0.4);
        subtract(context, id + "seat", arm, pin, true);
        tag(context, pin, "Brake release pin | Arm 01", color(0.75, 0.78, 0.82));
        setProperty(context, { "entities" : pin, "propertyType" : PropertyType.MATERIAL, "value" : material("Steel", 7850 * kilogram / meter ^ 3) });

        if (definition.cord)
        {
            const x = 23.2;
            const eye = rod(context, id + "eye", vector(x - 0.15, 0, zp), vector(x + 0.15, 0, zp), 1.2); // ring too wide for the slot
            const bore = rod(context, id + "bore", vector(x - 1, 0, zp), vector(x + 1, 0, zp), 0.5);
            subtract(context, id + "eyeBore", eye, bore, false);
            const up = rod(context, id + "up", vector(x, 0, zp + 1.1), vector(x, 0, 49.05), 0.1);
            const out = rod(context, id + "out", vector(24.15, 0, 50), vector(32, 0, 50), 0.1);
            var sk = newSketchOnPlane(context, id + "section", { "sketchPlane" : plane(vector(x, 0, 49.05) * millimeter, vector(0, 0, 1)) });
            skCircle(sk, "c", { "center" : vector(0, 0) * millimeter, "radius" : 0.1 * millimeter });
            skSolve(sk);
            opRevolve(context, id + "turn", { "entities" : qCreatedBy(id + "section", EntityType.FACE),
                        "axis" : line(vector(24.15, 0, 49.05) * millimeter, vector(0, 1, 0)), "angleForward" : 90 * degree, "angleBack" : 0 * degree });
            opDeleteBodies(context, id + "clean", { "entities" : qCreatedBy(id + "section", EntityType.BODY) });
            opBoolean(context, id + "join", { "tools" : qUnion([eye, up, out, qCreatedBy(id + "turn", EntityType.BODY)]), "operationType" : BooleanOperationType.UNION });
            tag(context, eye, "Brake cord | packed, inside", color(0.95, 0.55, 0.10));
        }
    }, { "cord" : true });

// Repeatable clearance check. It leaves no geometry; results go to the FeatureScript notices.
function name(context is Context, body is Query, known is array) returns string
{
    for (var k in known)
        if (size(evaluateQuery(context, qIntersection([body, k[1]]))) > 0)
            return k[0];
    const b = evBox3d(context, { "topology" : body, "tight" : false });
    const c = (b.minCorner + b.maxCorner) / 2 / millimeter;
    return "body at " ~ roundToPrecision(c[0], 1) ~ ", " ~ roundToPrecision(c[1], 1) ~ ", " ~ roundToPrecision(c[2], 1);
}
function clashes(context is Context, a is Query, b is Query, known is array, lead is string) returns number
{
    var n = 0;
    for (var hit in evCollision(context, { "tools" : a, "targets" : b }))
        if (hit["type"] == ClashType.INTERFERE || hit["type"] == ClashType.TARGET_IN_TOOL || hit["type"] == ClashType.TOOL_IN_TARGET)
        {
            println(lead ~ ": " ~ name(context, hit.toolBody, known) ~ " x " ~ name(context, hit.targetBody, known));
            n += 1;
        }
    return n;
}
function gap(context is Context, a is Query, b is Query)
{
    return roundToPrecision(evDistance(context, { "side0" : a, "side1" : b }).distance / millimeter, 3);
}
annotation { "Feature Type Name" : "Astros V5 clearance check" }
export const astrosV5ClearanceCheck = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Last swing angle" }
        isInteger(definition.last, { (unitless) : [1, 135, 135] } as IntegerBoundSpec);
    }
    {
        const all = qAllModifiableSolidBodies();
        const at = function(x, y, z) { return qContainsPoint(all, vector(x, y, z) * millimeter); };
        const shell = at(-31.1, 0, 49);
        const arm = at(28, 0, 25);
        const pad = at(29.5, 0, 44.5);
        const pin = at(24.7, 0, 40);
        const cord = at(23.2, 0, 45);
        var ribs = [];
        var stays = [];
        for (var i = 0; i < 6; i += 1)
        {
            const a = (30 + 60 * i) * degree;
            ribs = append(ribs, at(32.04 * cos(a), 32.04 * sin(a), 38));
            for (var h in [-1, 1])
            {
                const f = 60 * i * degree;
                const low = vector(32.6 * cos(f + h * 12 * degree), 32.6 * sin(f + h * 12 * degree), 5);
                const beam = vector(cos(f), sin(f), 0);
                const high = 79 * beam + vector(0, 0, 76.5) + h * 0.5 * vector(-sin(f), cos(f), 0) + 0.3 * normalize(beam - vector(0, 0, 2));
                const m = (low + high) / 2;
                stays = append(stays, at(m[0], m[1], m[2]));
            }
        }
        const rib = qUnion(ribs);
        const stay = qUnion(stays);
        const film = at(60, 0, 72);
        const known = [["shell", shell], ["Arm 01", arm], ["pad 01", pad], ["pin", pin], ["cord", cord], ["rib", rib], ["stay", stay], ["film", film]];
        for (var k in known)
            println(k[0] ~ " bodies: " ~ size(evaluateQuery(context, k[1])));
        const bodies = evaluateQuery(context, all);
        println("total bodies: " ~ size(bodies));

        // 1. New parts and the edited shell against everything, as drawn.
        var total = 0;
        const fresh = qUnion([rib, pin, cord]);
        total += clashes(context, fresh, qSubtraction(all, fresh), known, "deployed");
        total += clashes(context, shell, qSubtraction(all, qUnion([shell, fresh])), known, "shell");
        println("gap rib-film " ~ gap(context, rib, film) ~ " | rib-stay " ~ gap(context, rib, stay) ~ " | rib-shell " ~ gap(context, rib, shell));
        println("gap pin-shell " ~ gap(context, pin, shell) ~ " | arm-shell " ~ gap(context, arm, shell) ~ " | cord-arm " ~ gap(context, cord, arm));

        // 2. Arm 01, its pad and the pin through the swing, against the shell, brake, ribs and stays.
        const moving = qUnion([arm, pad, pin]);
        const fixed = qUnion([shell, film, rib, stay]);
        var step = 0;
        var nearest = 99;
        for (var d = 0; d <= definition.last; d += (d < 10 ? 1 : 5))
        {
            const sub = id + ("swing" ~ step);
            step += 1;
            opPattern(context, sub, { "entities" : moving, "instanceNames" : ["a"],
                        "transforms" : [rotationAround(line(vector(28, 0, 10.5) * millimeter, vector(0, 1, 0)), d * degree)] });
            const copy = qCreatedBy(sub, EntityType.BODY);
            const c = evCollision(context, { "tools" : copy, "targets" : fixed });
            for (var hit in c)
                if (hit["type"] == ClashType.INTERFERE)
                {
                    println("swing " ~ d ~ " deg: hits " ~ name(context, hit.targetBody, known));
                    total += 1;
                }
            const g = gap(context, copy, qUnion([film, rib, stay]));
            if (g < nearest)
            {
                nearest = g;
                println("swing " ~ d ~ " deg: nearest brake part so far " ~ g ~ " mm");
            }
            opDeleteBodies(context, id + ("clear" ~ step), { "entities" : copy });
        }
        println("clashes found: " ~ total);
        reportFeatureInfo(context, id, "Clashes found: " ~ total ~ ". Nearest brake part during swing: " ~ nearest ~ " mm.");
    });