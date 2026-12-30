FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros V6 parametric base. Dimensions in mm, shell axis Z, Z0 = outside floor.
// Case numbers match shapes.json in the base shape study. "Custom" exposes every dimension.
export enum BaseCase
{
    annotation { "Name" : "Custom" } CUSTOM,
    annotation { "Name" : "B0 flat (current)" } B0,
    annotation { "Name" : "K1 rounded edge 3" } K1,
    annotation { "Name" : "K2 rounded edge 8" } K2,
    annotation { "Name" : "K3 convex cone 4" } K3,
    annotation { "Name" : "C1 conical dish 4" } C1,
    annotation { "Name" : "C2 spherical dish 4" } C2,
    annotation { "Name" : "C3 cup 4" } C3,
    annotation { "Name" : "C4 cup 8" } C4,
    annotation { "Name" : "C5 cup 16 (bound)" } C5,
    annotation { "Name" : "C6 spherical cup 28 (bound)" } C6,
    annotation { "Name" : "C7 three grooves" } C7,
    annotation { "Name" : "D1 cup, six ribs" } D1,
    annotation { "Name" : "D2 cup, 12 notches" } D2
}
export enum BaseForm
{
    annotation { "Name" : "Flat" } FLAT,
    annotation { "Name" : "Rounded edge" } ROUND,
    annotation { "Name" : "Convex cone" } CONE,
    annotation { "Name" : "Conical dish" } DISH,
    annotation { "Name" : "Spherical dish" } SPHERE,
    annotation { "Name" : "Cup" } CUP
}
export enum BaseUse
{
    annotation { "Name" : "Bare body for simulation" } BARE,
    annotation { "Name" : "Apply to the shell" } SHELL
}
const DEPTH = { (millimeter) : [0.1, 4, 31] } as LengthBoundSpec;
const DROP = { (millimeter) : [0, 4, 4] } as LengthBoundSpec;
const SKIRT = { (millimeter) : [0.4, 1.8, 20] } as LengthBoundSpec;
const EDGE = { (millimeter) : [0.2, 3, 20] } as LengthBoundSpec;
const RIB = { (millimeter) : [0.4, 1.6, 10] } as LengthBoundSpec;
const NOTCH = { (millimeter) : [0.4, 4, 20] } as LengthBoundSpec;
const COUNT = { (unitless) : [0, 0, 24] } as IntegerBoundSpec;
const RINGS = { (unitless) : [1, 1, 6] } as IntegerBoundSpec;

function solidCyl(context is Context, id is Id, r, a, b) returns Query
{
    fCylinder(context, id, { "bottomCenter" : vector(0, 0, a) * millimeter, "topCenter" : vector(0, 0, b) * millimeter, "radius" : r * millimeter });
    return qCreatedBy(id, EntityType.BODY);
}
// Box on a ray from the axis: r0 to r1, width w, z from a to b.
function ray(context is Context, id is Id, angle, r0, r1, w, a, b) returns Query
{
    fCuboid(context, id, { "corner1" : vector(r0, -w / 2, a) * millimeter, "corner2" : vector(r1, w / 2, b) * millimeter });
    const q = qCreatedBy(id, EntityType.BODY);
    opTransform(context, id + "turn", { "bodies" : q, "transform" : rotationAround(line(vector(0, 0, 0) * millimeter, vector(0, 0, 1)), angle) });
    return q;
}
function preset(definition is map) returns map
{
    const c = definition.shape;
    if (c == BaseCase.CUSTOM)
        return definition;
    var d = mergeMaps(definition, { "form" : BaseForm.CUP, "depth" : 4 * millimeter, "drop" : 4 * millimeter, "skirt" : 1.8 * millimeter,
            "edge" : 3 * millimeter, "rings" : 1, "ribs" : 0, "ribWidth" : 1.6 * millimeter, "notches" : 0, "notchWidth" : 4 * millimeter });
    const change = {
            BaseCase.B0 : { "form" : BaseForm.FLAT },
            BaseCase.K1 : { "form" : BaseForm.ROUND },
            BaseCase.K2 : { "form" : BaseForm.ROUND, "edge" : 8 * millimeter },
            BaseCase.K3 : { "form" : BaseForm.CONE },
            BaseCase.C1 : { "form" : BaseForm.DISH },
            BaseCase.C2 : { "form" : BaseForm.SPHERE },
            BaseCase.C3 : {},
            BaseCase.C4 : { "depth" : 8 * millimeter },
            BaseCase.C5 : { "depth" : 16 * millimeter },
            BaseCase.C6 : { "form" : BaseForm.SPHERE, "depth" : 28 * millimeter },
            BaseCase.C7 : { "rings" : 3 },
            BaseCase.D1 : { "ribs" : 6 },
            BaseCase.D2 : { "notches" : 12 }
        }[c];
    return mergeMaps(d, change);
}

annotation { "Feature Type Name" : "Astros base form" }
export const astrosBaseForm = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Use" }
        definition.use is BaseUse;
        annotation { "Name" : "Study case" }
        definition.shape is BaseCase;
        if (definition.shape == BaseCase.CUSTOM)
        {
            annotation { "Name" : "Form" }
            definition.form is BaseForm;
            if (definition.form == BaseForm.ROUND)
            {
                annotation { "Name" : "Edge radius" }
                isLength(definition.edge, EDGE);
            }
            if (definition.form != BaseForm.FLAT && definition.form != BaseForm.ROUND)
            {
                annotation { "Name" : "Depth" }
                isLength(definition.depth, DEPTH);
            }
            if (definition.form == BaseForm.DISH || definition.form == BaseForm.SPHERE || definition.form == BaseForm.CUP)
            {
                annotation { "Name" : "Rim drop below floor (max 4)" }
                isLength(definition.drop, DROP);
            }
            if (definition.form == BaseForm.CUP)
            {
                annotation { "Name" : "Skirt thickness" }
                isLength(definition.skirt, SKIRT);
                annotation { "Name" : "Rings, outer skirt included" }
                isInteger(definition.rings, RINGS);
                annotation { "Name" : "Radial ribs" }
                isInteger(definition.ribs, COUNT);
                annotation { "Name" : "Rib width" }
                isLength(definition.ribWidth, RIB);
                annotation { "Name" : "Rim notches" }
                isInteger(definition.notches, COUNT);
                annotation { "Name" : "Notch width" }
                isLength(definition.notchWidth, NOTCH);
            }
        }
        if (definition.use == BaseUse.SHELL)
        {
            annotation { "Name" : "Cut three 6.8 mm leg notches in the rim", "Default" : false }
            definition.legs is boolean;
        }
    }
    {
        const d = preset(definition);
        const R = 32;
        const top = 111;
        const deep = d.depth / millimeter;
        const hollow = d.form == BaseForm.DISH || d.form == BaseForm.SPHERE || d.form == BaseForm.CUP;
        const rim = hollow ? -d.drop / millimeter : 0;
        const crown = hollow ? rim + deep : (d.form == BaseForm.CONE ? -deep : 0);
        const low = min(rim, crown);

        // Profile on the XZ plane, axis to wall, then revolve.
        var sk = newSketchOnPlane(context, id + "profile", { "sketchPlane" : plane(vector(0, 0, 0) * millimeter, vector(0, -1, 0), vector(1, 0, 0)) });
        const at = function(r, z) { return vector(r, z) * millimeter; };
        var points = [[0, top], [0, crown]];
        var joint = crown;
        if (d.form == BaseForm.SPHERE)
        {
            const s = (R * R + deep * deep) / (2 * deep);
            const half = asin(R / s) / 2;
            skArc(sk, "bowl", { "start" : at(0, crown), "mid" : at(s * sin(half), crown - s * (1 - cos(half))), "end" : at(R, rim) });
        }
        else if (d.form == BaseForm.ROUND)
        {
            const e = d.edge / millimeter;
            points = append(points, [R - e, 0]);
            skArc(sk, "edge", { "start" : at(R - e, 0), "mid" : at(R - e + e * sin(45 * degree), e - e * cos(45 * degree)), "end" : at(R, e) });
            joint = e;
        }
        else if (d.form == BaseForm.CUP)
        {
            const t = d.skirt / millimeter;
            for (var i = 1; i < d.rings; i += 1)
            {
                const m = 31 - 33 / d.rings * (d.rings - i);
                points = concatenateArrays([points, [[m - 1, crown], [m - 1, rim], [m + 1, rim], [m + 1, crown]]]);
            }
            points = concatenateArrays([points, [[R - t, crown], [R - t, rim], [R, rim]]]);
            joint = rim;
        }
        else
        {
            points = append(points, [R, rim]);
            joint = rim;
        }
        if (d.form == BaseForm.SPHERE)
            joint = rim;
        for (var i = 1; i < size(points); i += 1)
            skLineSegment(sk, "p" ~ i, { "start" : at(points[i - 1][0], points[i - 1][1]), "end" : at(points[i][0], points[i][1]) });
        skLineSegment(sk, "wall", { "start" : at(R, joint), "end" : at(R, top) });
        skLineSegment(sk, "lid", { "start" : at(R, top), "end" : at(0, top) });
        skSolve(sk);
        opRevolve(context, id + "body", { "entities" : qSketchRegion(id + "profile"), "axis" : line(vector(0, 0, 0) * millimeter, vector(0, 0, 1)), "angleForward" : 360 * degree });
        opDeleteBodies(context, id + "clean", { "entities" : qCreatedBy(id + "profile", EntityType.BODY) });
        const body = qCreatedBy(id + "body", EntityType.BODY);

        if (d.form == BaseForm.CUP)
        {
            for (var i = 0; i < d.ribs; i += 1)
            {
                const rib = ray(context, id + ("rib" ~ i), i * 360 * degree / d.ribs, 0, R - 0.5, d.ribWidth / millimeter, rim, crown + 1);
                opBoolean(context, id + ("ribJoin" ~ i), { "tools" : qUnion([body, rib]), "operationType" : BooleanOperationType.UNION });
            }
            for (var i = 0; i < d.notches; i += 1)
            {
                const gap = ray(context, id + ("notch" ~ i), i * 360 * degree / d.notches, R - d.skirt / millimeter - 0.5, R + 1, d.notchWidth / millimeter, rim - 1, crown);
                opBoolean(context, id + ("notchCut" ~ i), { "targets" : body, "tools" : gap, "operationType" : BooleanOperationType.SUBTRACTION });
            }
        }
        if (definition.use == BaseUse.BARE)
        {
            setProperty(context, { "entities" : body, "propertyType" : PropertyType.NAME, "value" : "Bare body | simulation" });
            const bounds = evBox3d(context, { "topology" : body, "tight" : true });
            const cm3 = evVolume(context, { "entities" : body }) / (centimeter ^ 3);
            const text = "Height " ~ roundToPrecision((bounds.maxCorner[2] - bounds.minCorner[2]) / millimeter, 2) ~ " mm, diameter "
                ~ roundToPrecision((bounds.maxCorner[0] - bounds.minCorner[0]) / millimeter, 2) ~ " mm, solid volume " ~ roundToPrecision(cm3, 3) ~ " cm3.";
            if (bounds.maxCorner[2] - bounds.minCorner[2] > 115.001 * millimeter)
                reportFeatureWarning(context, id, "Taller than the 115 mm limit. " ~ text);
            else
                reportFeatureInfo(context, id, text);
        }
        else
        {
            // Add stock under the floor, then remove everything the profile leaves open.
            const shell = qContainsPoint(qSubtraction(qAllModifiableSolidBodies(), body), vector(-31.1, 0, 60) * millimeter);
            if (size(evaluateQuery(context, shell)) != 1)
                throw regenError("Astros unibody not found.");
            const before = evVolume(context, { "entities" : shell });
            if (low < 0)
            {
                const stock = solidCyl(context, id + "stock", R, low, 0);
                opBoolean(context, id + "add", { "tools" : qUnion([shell, stock]), "operationType" : BooleanOperationType.UNION });
            }
            const reach = max([crown, joint, 0.5]);
            const open = solidCyl(context, id + "open", R + 1, low - 1, reach);
            opBoolean(context, id + "negative", { "targets" : open, "tools" : body, "operationType" : BooleanOperationType.SUBTRACTION });
            const negative = qCreatedBy(id + "open", EntityType.BODY);
            opBoolean(context, id + "cut", { "targets" : shell, "tools" : negative, "operationType" : BooleanOperationType.SUBTRACTION });
            if (definition.legs && rim < 0 && hollow)
                for (var i = 0; i < 3; i += 1)
                {
                    const leg = ray(context, id + ("leg" ~ i), i * 120 * degree, 20, R + 1, 6.8, low - 1, 0);
                    opBoolean(context, id + ("legCut" ~ i), { "targets" : shell, "tools" : leg, "operationType" : BooleanOperationType.SUBTRACTION });
                }
            const grams = (evVolume(context, { "entities" : shell }) - before) / (centimeter ^ 3) * 1.27;
            const text = "Shell mass change " ~ roundToPrecision(grams, 2) ~ " g in solid PETG. Floor left " ~ roundToPrecision(2.5 - max(crown, 0), 2) ~ " mm.";
            if (crown > 1)
                reportFeatureWarning(context, id, "Cuts into the 2.5 mm floor. " ~ text);
            else
                reportFeatureInfo(context, id, text);
        }
    }, { "use" : BaseUse.BARE, "shape" : BaseCase.B0, "form" : BaseForm.CUP, "edge" : 3 * millimeter, "depth" : 4 * millimeter, "drop" : 4 * millimeter,
            "skirt" : 1.8 * millimeter, "rings" : 1, "ribs" : 0, "ribWidth" : 1.6 * millimeter, "notches" : 0, "notchWidth" : 4 * millimeter, "legs" : false });

// Every study case side by side, 80 mm apart, for checking and for export to simulations.
annotation { "Feature Type Name" : "Astros base gallery" }
export const astrosBaseGallery = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        const cases = [["B0", BaseCase.B0], ["K1", BaseCase.K1], ["K2", BaseCase.K2], ["K3", BaseCase.K3], ["C1", BaseCase.C1], ["C2", BaseCase.C2],
                ["C3", BaseCase.C3], ["C4", BaseCase.C4], ["C5", BaseCase.C5], ["C6", BaseCase.C6], ["C7", BaseCase.C7], ["D1", BaseCase.D1], ["D2", BaseCase.D2]];
        for (var i = 0; i < size(cases); i += 1)
        {
            const sub = id + ("case" ~ i);
            astrosBaseForm(context, sub, { "use" : BaseUse.BARE, "shape" : cases[i][1], "legs" : false });
            const body = qBodyType(qCreatedBy(sub, EntityType.BODY), BodyType.SOLID);
            const bounds = evBox3d(context, { "topology" : body, "tight" : true });
            println(cases[i][0] ~ " bodies " ~ size(evaluateQuery(context, body)) ~ " volume_mm3 " ~ roundToPrecision(evVolume(context, { "entities" : body }) / (millimeter ^ 3), 2)
                    ~ " z_min " ~ roundToPrecision(bounds.minCorner[2] / millimeter, 3) ~ " width " ~ roundToPrecision((bounds.maxCorner[0] - bounds.minCorner[0]) / millimeter, 3));
            setProperty(context, { "entities" : body, "propertyType" : PropertyType.NAME, "value" : cases[i][0] ~ " | bare body" });
            opTransform(context, id + ("place" ~ i), { "bodies" : body, "transform" : transform(vector(80 * (i % 7), -80 * floor(i / 7), 0) * millimeter) });
        }
    }, {});