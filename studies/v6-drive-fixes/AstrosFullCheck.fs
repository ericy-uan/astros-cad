FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros V6 full overlap check. Put this last, with the legs folded.
// Tests every part against every other part, then swings each leg and tests again.
// It changes nothing in the model. Results are in the FeatureScript notices.
// Plain numbers are mm in the frame of leg 01: x outward, y along the hinge, z up from the outside floor.

function aboutZ(angle) returns Transform
{
    return rotationAround(line(vector(0, 0, 0) * millimeter, vector(0, 0, 1)), angle);
}
function swing(k, angle) returns Transform
{
    const a = k * 120 * degree;
    return rotationAround(line(vector(28 * cos(a), 28 * sin(a), 10.5) * millimeter, vector(-sin(a), cos(a), 0)), angle);
}
function show(value, places) returns string
{
    return "" ~ roundToPrecision(value, places);
}
// Middle of the bounding box of a part, in the frame of leg k.
function middle(context is Context, body is Query, k) returns Vector
{
    const hull = evBox3d(context, { "topology" : body, "tight" : true, "cSys" : coordSystem(vector(0, 0, 0) * millimeter,
                    vector(cos(k * 120 * degree), sin(k * 120 * degree), 0), vector(0, 0, 1)) });
    return (hull.minCorner + hull.maxCorner) / 2 / millimeter;
}
function label(context is Context, body is Query, index) returns string
{
    var title = undefined;
    try silent
    {
        title = getProperty(context, { "entity" : body, "propertyType" : PropertyType.NAME });
    }
    const m = middle(context, body, 0);
    const where = "(" ~ show(m[0], 1) ~ ", " ~ show(m[1], 1) ~ ", " ~ show(m[2], 1) ~ ")";
    if (title == undefined)
    {
        return "#" ~ index ~ " " ~ where ~ " " ~ show(evVolume(context, { "entities" : body }) / millimeter ^ 3, 1) ~ " mm3";
    }
    return title ~ " " ~ where;
}
function isDeep(hit) returns boolean
{
    const t = hit["type"];
    return t == ClashType.INTERFERE || t == ClashType.TARGET_IN_TOOL || t == ClashType.TOOL_IN_TARGET;
}
// Volume two parts share, in mm3. Returns -1 if it could not be worked out.
function shared(context is Context, id is Id, a is Query, b is Query) returns number
{
    var v = -1;
    try silent
    {
        opPattern(context, id + "copy", { "entities" : qUnion([a, b]), "transforms" : [identityTransform()], "instanceNames" : ["c"] });
        opBoolean(context, id + "both", { "tools" : qCreatedBy(id + "copy", EntityType.BODY), "operationType" : BooleanOperationType.INTERSECTION });
        v = evVolume(context, { "entities" : qUnion([qCreatedBy(id + "copy", EntityType.BODY), qCreatedBy(id + "both", EntityType.BODY)]) }) / millimeter ^ 3;
    }
    try silent
    {
        opDeleteBodies(context, id + "clean", { "entities" : qUnion([qCreatedBy(id + "copy", EntityType.BODY), qCreatedBy(id + "both", EntityType.BODY)]) });
    }
    return v;
}

annotation { "Feature Type Name" : "Astros V6 full overlap check" }
export const astrosV6FullCheck = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Swing the legs as well", "Default" : true }
        definition.swingLegs is boolean;
    }
    {
        const all = evaluateQuery(context, qAllModifiableSolidBodies());
        const count = size(all);
        var names = [];
        for (var i = 0; i < count; i += 1)
        {
            names = append(names, label(context, all[i], i));
        }

        // 1. Which parts swing with each leg.
        var legOf = makeArray(count, -1);
        for (var k = 0; k < 3; k += 1)
        {
            const point = aboutZ(k * 120 * degree) * (vector(28, 0, 25) * millimeter);
            const arms = evaluateQuery(context, qContainsPoint(qAllModifiableSolidBodies(), point));
            if (size(arms) == 0)
            {
                throw regenError("Arm 0" ~ (k + 1) ~ " not found. The legs must be folded.");
            }
            for (var i = 0; i < count; i += 1)
            {
                const m = middle(context, all[i], k);
                const near = evDistance(context, { "side0" : all[i], "side1" : arms[0] }).distance / millimeter;
                // The catch bracket (about 418 mm3) reaches round the arm but is glued to the shell.
                const volume = evVolume(context, { "entities" : all[i] }) / millimeter ^ 3;
                const bracket = volume > 300 && volume < 600;
                if (!bracket && near < 0.6 && m[0] > 25.3 && abs(m[1]) < 1.5 && m[2] > 11.5)
                {
                    legOf[i] = k;
                    println("Leg 0" ~ (k + 1) ~ " carries " ~ names[i]);
                }
            }
        }

        // 2. Every pair, folded.
        var found = 0;
        println("--- Folded, every pair ---");
        for (var i = 0; i < count - 1; i += 1)
        {
            const hits = evCollision(context, { "tools" : all[i], "targets" : qUnion(subArray(all, i + 1)) });
            var seen = {};
            for (var hit in hits)
            {
                if (!isDeep(hit))
                {
                    continue;
                }
                for (var j = i + 1; j < count; j += 1)
                {
                    if (seen[j] != true && size(evaluateQuery(context, qIntersection([hit.targetBody, all[j]]))) > 0)
                    {
                        seen[j] = true;
                        found += 1;
                        println("  " ~ names[i] ~ "  x  " ~ names[j] ~ ": " ~ show(shared(context, id + ("f" ~ i ~ "x" ~ j), all[i], all[j]), 3) ~ " mm3");
                    }
                }
            }
        }

        // 3. Each leg on its own against everything that does not swing with it.
        var swung = 0;
        if (definition.swingLegs)
        {
            for (var angle in [15, 45, 90, 120, 134])
            {
                println("--- Legs at " ~ angle ~ " deg ---");
                for (var i = 0; i < count; i += 1)
                {
                    if (legOf[i] < 0)
                    {
                        continue;
                    }
                    const sub = id + ("s" ~ angle ~ "x" ~ i);
                    opPattern(context, sub, { "entities" : all[i], "transforms" : [swing(legOf[i], angle * degree)], "instanceNames" : ["posed"] });
                    const posed = qCreatedBy(sub, EntityType.BODY);
                    for (var j = 0; j < count; j += 1)
                    {
                        if (legOf[j] >= 0)
                        {
                            continue;
                        }
                        for (var hit in evCollision(context, { "tools" : posed, "targets" : all[j] }))
                        {
                            if (isDeep(hit))
                            {
                                swung += 1;
                                println("  " ~ names[i] ~ "  x  " ~ names[j] ~ ": " ~ show(shared(context, sub + ("v" ~ j), posed, all[j]), 3) ~ " mm3");
                                break;
                            }
                        }
                    }
                    opDeleteBodies(context, sub + "gone", { "entities" : posed });
                }
            }
        }

        // 4. School size limit, folded: nothing outside diameter 66.
        fCylinder(context, id + "wide", { "bottomCenter" : vector(0, 0, -30) * millimeter, "topCenter" : vector(0, 0, 150) * millimeter, "radius" : 80 * millimeter });
        fCylinder(context, id + "narrow", { "bottomCenter" : vector(0, 0, -40) * millimeter, "topCenter" : vector(0, 0, 160) * millimeter, "radius" : 33 * millimeter });
        opBoolean(context, id + "tube", { "targets" : qCreatedBy(id + "wide", EntityType.BODY), "tools" : qCreatedBy(id + "narrow", EntityType.BODY),
                    "operationType" : BooleanOperationType.SUBTRACTION });
        var outside = 0;
        for (var i = 0; i < count; i += 1)
        {
            for (var hit in evCollision(context, { "tools" : qCreatedBy(id + "wide", EntityType.BODY), "targets" : all[i] }))
            {
                if (isDeep(hit))
                {
                    outside += 1;
                    println("Outside diameter 66: " ~ names[i]);
                    break;
                }
            }
        }
        opDeleteBodies(context, id + "tubeGone", { "entities" : qCreatedBy(id + "wide", EntityType.BODY) });
        const hull = evBox3d(context, { "topology" : qUnion(all), "tight" : true });
        const text = count ~ " parts. Folded overlaps " ~ found ~ ", swinging overlaps " ~ swung ~ ", parts outside diameter 66: " ~ outside ~ ". Z "
            ~ show(hull.minCorner[2] / millimeter, 2) ~ " to " ~ show(hull.maxCorner[2] / millimeter, 2) ~ " mm.";
        println(text);
        reportFeatureInfo(context, id, text);
    }, { "swingLegs" : true });
