FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros V6 stow catch. Apply after the cable and pin routing feature, with the legs folded.
// Each leg gets a printed U bracket glued to the shell bore behind the arm. A 4 x 2 magnet in the
// bracket pulls a 3 x 1 magnet in the arm. The two never touch: a printed skin, the arm magnet's
// recess and some trim tape sit between them, and that total gap sets the pull.
// Print brackets with skins of 1.2, 1.4, 1.6, 1.8 and 2.0, then trim each leg with tape. Sizes match
// design.md and stow_sizing.py.
// Local dimensions are plain numbers in mm. Shell axis Z, Z0 = outside floor.
// Leg frame: x outward, y along the hinge, z up. Leg k is the frame turned by 0, 120 or 240 degrees.
// Read line by line and checked against the V5 STL export. Not yet compiled in Onshape.

const CATCH_Z = { (millimeter) : [36, 40, 60] } as LengthBoundSpec;
const CATCH_H = { (millimeter) : [5, 6.4, 20] } as LengthBoundSpec;
const SKIN_T = { (millimeter) : [0.4, 1.6, 4] } as LengthBoundSpec;
const TAPE_T = { (millimeter) : [0, 0.1, 1] } as LengthBoundSpec;
const RECESS_T = { (millimeter) : [0, 0.2, 1] } as LengthBoundSpec;
const RIM_T = { (millimeter) : [0, 0.4, 3] } as LengthBoundSpec;
const SIDE_GAP = { (millimeter) : [0.3, 0.6, 2] } as LengthBoundSpec;
const CHEEK_W = { (millimeter) : [1.6, 3.4, 8] } as LengthBoundSpec;
const CORNER = { (millimeter) : [0.2, 3.5, 3.8] } as LengthBoundSpec;
const GLUE_T = { (millimeter) : [0, 0.3, 0.8] } as LengthBoundSpec;
const SHELL_MAG_D = { (millimeter) : [2, 4, 8] } as LengthBoundSpec;
const SHELL_MAG_T = { (millimeter) : [0.5, 2, 5] } as LengthBoundSpec;
const ARM_MAG_D = { (millimeter) : [1, 3, 4] } as LengthBoundSpec;
const ARM_MAG_T = { (millimeter) : [0.5, 1, 3] } as LengthBoundSpec;
const SHELL_FIT = { (millimeter) : [0, 0.4, 0.8] } as LengthBoundSpec;
const ARM_FIT = { (millimeter) : [0, 0.3, 0.4] } as LengthBoundSpec;
const ARM_FACE = { (millimeter) : [15, 25.5, 40] } as LengthBoundSpec;
const ARM_WIDE = { (millimeter) : [2, 6, 12] } as LengthBoundSpec;
const BORE_R = { (millimeter) : [20, 30.2, 50] } as LengthBoundSpec;
const HINGE_X = { (millimeter) : [20, 28, 40] } as LengthBoundSpec;
const HINGE_Z = { (millimeter) : [5, 10.5, 40] } as LengthBoundSpec;
const AXLE_D = { (millimeter) : [1, 2, 3] } as LengthBoundSpec;
const ARM_BORE = { (millimeter) : [1, 2.1, 3.2] } as LengthBoundSpec;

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
function volumeMm(context is Context, body is Query) returns number
{
    return evVolume(context, { "entities" : body }) / (millimeter * millimeter * millimeter);
}
function middle(context is Context, body is Query) returns Vector
{
    const b = evBox3d(context, { "topology" : body, "tight" : true });
    return (b.minCorner + b.maxCorner) / 2 / millimeter;
}
// Copy of a body with leg k swung open by an angle.
function posed(context is Context, id is Id, d is map, k, body is Query, angle) returns Query
{
    opPattern(context, id, { "entities" : body, "transforms" : [swing(d, k, angle)], "instanceNames" : ["posed"] });
    return qCreatedBy(id, EntityType.BODY);
}

// ---------- finding the present parts ----------
// Point (x, y, z) in the frame of leg k. Stops the feature with a plain message if nothing is there.
function mustFind(context is Context, k, x, y, z, label is string, advice is string) returns Query
{
    const a = k * 120 * degree;
    const at = vector(x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z);
    const hits = evaluateQuery(context, qContainsPoint(qAllModifiableSolidBodies(), at * millimeter));
    if (size(hits) == 0)
    {
        throw regenError(label ~ " not found at X" ~ show(at[0], 2) ~ ", Y" ~ show(at[1], 2) ~ ", Z" ~ show(at[2], 2) ~ ". " ~ advice);
    }
    if (size(hits) > 1)
    {
        println("More than one body at the point for " ~ label ~ ". Using the first.");
    }
    return hits[0];
}
function findArm(context is Context, k) returns Query
{
    return mustFind(context, k, 28, 0, 25, "Arm 0" ~ (k + 1), "Put this feature after the routing feature, with the legs folded.");
}
function findSole(context is Context, k) returns Query
{
    return mustFind(context, k, 29.5, 0, 44.5, "Sole 0" ~ (k + 1), "The clearance check needs it. Put the feature after the soles or switch the check off.");
}

// The cords job clamps each cord with an M2 screw just below the bracket. Empty array if it is not there.
function findScrew(context is Context, k) returns array
{
    const at = aboutZ(k * 120 * degree) * (vector(24.7, 0, 33.9) * millimeter);
    const hits = evaluateQuery(context, qContainsPoint(qAllModifiableSolidBodies(), at));
    if (size(hits) == 0)
    {
        return [];
    }
    return [hits[0]];
}

// ---------- solids ----------
// Everything is drawn in the frame of leg 01 and then turned to station k.
function buildBracket(context is Context, id is Id, d is map, k) returns Query
{
    const z0 = d.z - d.high / 2;
    const z1 = d.z + d.high / 2;
    const half = d.gapY + d.cheek;
    const reach = d.bore + 8;
    const bracket = blockMm(context, id + "stock", vector(d.back, -half, z0), vector(d.bore + 2, half, z1));
    // Ring that trims the two feet to the curve of the shell bore, less the glue line.
    const ring = rodMm(context, id + "ringOuter", vector(0, 0, z0 - 1), vector(0, 0, z1 + 1), reach);
    const core = rodMm(context, id + "ringInner", vector(0, 0, z0 - 2), vector(0, 0, z1 + 2), d.bore - d.glue);
    cutFrom(context, id + "ringCut", ring, core);
    const channel = blockMm(context, id + "channel", vector(d.face, -d.gapY, z0 - 1), vector(d.bore + 4, d.gapY, z1 + 1));
    const pocket = rodMm(context, id + "pocket", vector(d.back - 1, 0, d.z), vector(d.face - d.skin, 0, d.z), (d.shellMagD + d.shellFit) / 2);
    cutFrom(context, id + "trim", bracket, ring);
    cutFrom(context, id + "open", bracket, channel);
    cutFrom(context, id + "seat", bracket, pocket);
    // Slope off the two back corners. The battery passes close to bracket 02.
    for (var s in [1, -1])
    {
        const mid = vector(d.back + d.corner / 2, s * (half - d.corner / 2), 0);
        const wedgeId = id + ("wedge" ~ (s + 1));
        const wedge = blockMm(context, wedgeId + "block", mid + vector(-12, min(0, 12 * s), z0 - 1), mid + vector(12, max(0, 12 * s), z1 + 1));
        opTransform(context, wedgeId + "turn", { "bodies" : wedge, "transform" : rotationAround(line(mid * millimeter, vector(0, 0, 1)), 45 * s * degree) });
        cutFrom(context, wedgeId + "cut", bracket, wedge);
    }
    opTransform(context, id + "place", { "bodies" : bracket, "transform" : aboutZ(k * 120 * degree) });
    nameBody(context, bracket, "Stow bracket 0" ~ (k + 1), color(0.94, 0.60, 0.16));
    return bracket;
}
function buildDisc(context is Context, id is Id, d is map, k, x0, x1, dia, title is string) returns Query
{
    const disc = rodMm(context, id + "disc", vector(x0, 0, d.z), vector(x1, 0, d.z), dia / 2);
    opTransform(context, id + "place", { "bodies" : disc, "transform" : aboutZ(k * 120 * degree) });
    nameBody(context, disc, title, color(0.62, 0.66, 0.72));
    return disc;
}
function cutArmPocket(context is Context, id is Id, d is map, k)
{
    const tool = rodMm(context, id + "bit", vector(d.armFace - 0.5, 0, d.z), vector(d.armFace + d.recess + d.armMagT, 0, d.z), (d.armMagD + d.armFit) / 2);
    opTransform(context, id + "place", { "bodies" : tool, "transform" : aboutZ(k * 120 * degree) });
    cutFrom(context, id + "cut", findArm(context, k), tool);
}
// Take the elastomer spring sleeve out and fill the thin waist it left in the hinge pin.
function plainHinge(context is Context, id is Id, d is map, k, straight is boolean)
{
    const code = " 0" ~ (k + 1);
    const spring = mustFind(context, k, 27.2, -4, 10.5, "Hinge spring" ~ code, "If it is already gone, switch off Remove hinge springs.");
    opDeleteBodies(context, id + "spring", { "entities" : spring });
    println("Removed hinge spring" ~ code ~ ".");
    if (!straight)
    {
        return;
    }
    const pin = mustFind(context, k, 28, 4.5, 10.5, "Hinge pin" ~ code, "If it was replaced already, switch off Straight hinge pins.");
    const fill = rodMm(context, id + "fill", vector(d.hingeX, -5.9, d.hingeZ), vector(d.hingeX, 5.9, d.hingeZ), d.axleD / 2);
    opTransform(context, id + "fillPlace", { "bodies" : fill, "transform" : aboutZ(k * 120 * degree) });
    opBoolean(context, id + "join", { "tools" : qUnion([pin, fill]), "operationType" : BooleanOperationType.UNION });
    const drill = rodMm(context, id + "drill", vector(d.hingeX, -d.armW / 2 - 0.2, d.hingeZ), vector(d.hingeX, d.armW / 2 + 0.2, d.hingeZ), d.armBore / 2);
    opTransform(context, id + "drillPlace", { "bodies" : drill, "transform" : aboutZ(k * 120 * degree) });
    cutFrom(context, id + "ream", findArm(context, k), drill);
    const joined = mustFind(context, k, 28, 4.5, 10.5, "Straight hinge pin" ~ code, "The join failed. Switch off Straight hinge pins.");
    nameBody(context, joined, "Pin" ~ code ~ " | straight", color(0.55, 0.58, 0.63));
    println("Pin" ~ code ~ " | straight: volume " ~ show(volumeMm(context, joined), 2) ~ " mm3");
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
// Prints one pair and returns 1 for an overlap, 0 otherwise.
function judge(context is Context, title is string, a is Query, b is Query) returns number
{
    const kind = clashKind(context, a, b);
    const gap = evDistance(context, { "side0" : a, "side1" : b }).distance / millimeter;
    println(title ~ ": " ~ kind ~ ", gap " ~ show(gap, 3) ~ " mm");
    return kind == "OVERLAP" ? 1 : 0;
}
// parts: one map per leg with bracket, shellMag, armMag.
function checkAll(context is Context, id is Id, d is map, parts is array) returns number
{
    println("--- Stow catch clearance ---");
    println("Ignored, intended: bracket x shell (glued feet), shell magnet x its bracket, arm magnet x its own arm (both glued), hinge pin x arm and shell (bearing and press fit).");
    const shell = mustFind(context, 0, -31.1, 0, 49, "Shell", "Switch the clearance check off to go on without it.");
    const servo = mustFind(context, 0, -5, 0, 25, "Servo envelope", "Switch the clearance check off to go on without it.");
    const drum = mustFind(context, 0, 6, 0, 5.8, "Common shaft", "Switch the clearance check off to go on without it.");
    var bad = 0;
    var known = [shell, servo, drum];
    var fixedParts = [];
    for (var k = 0; k < 3; k += 1)
    {
        const code = " 0" ~ (k + 1);
        const p = parts[k];
        const arm = findArm(context, k);
        const sole = findSole(context, k);
        known = concatenateArrays([known, [arm, sole, p.bracket, p.shellMag, p.armMag]]);
        fixedParts = concatenateArrays([fixedParts, [p.bracket, p.shellMag]]);
        bad += judge(context, "Bracket" ~ code ~ " x servo", p.bracket, servo);
        bad += judge(context, "Bracket" ~ code ~ " x drum", p.bracket, drum);
        bad += judge(context, "Shell magnet" ~ code ~ " x shell", p.shellMag, shell);
        bad += judge(context, "Shell magnet" ~ code ~ " x servo", p.shellMag, servo);
        bad += judge(context, "Shell magnet" ~ code ~ " x drum", p.shellMag, drum);
        const screw = findScrew(context, k);
        if (size(screw) > 0)
        {
            known = append(known, screw[0]);
        }
        else
        {
            println("Cord clamp screw" ~ code ~ " not found, so it was not checked. Expected if the cord link feature comes later.");
        }
        // The clamp screw head passes closest to the bracket at about 3.5 degrees.
        var n = 0;
        for (var angle in [0, 3.5, 45, 90, 135])
        {
            const at = " at " ~ angle ~ " deg";
            const copyId = id + ("pose" ~ k ~ "x" ~ n);
            n += 1;
            var armNow = arm;
            var soleNow = sole;
            var magNow = p.armMag;
            var screwNow = screw;
            if (angle > 0)
            {
                armNow = posed(context, copyId + "arm", d, k, arm, angle * degree);
                soleNow = posed(context, copyId + "sole", d, k, sole, angle * degree);
                magNow = posed(context, copyId + "mag", d, k, p.armMag, angle * degree);
                if (size(screw) > 0)
                {
                    screwNow = [posed(context, copyId + "screw", d, k, screw[0], angle * degree)];
                }
            }
            bad += judge(context, "Bracket" ~ code ~ " x arm" ~ at, p.bracket, armNow);
            bad += judge(context, "Bracket" ~ code ~ " x sole" ~ at, p.bracket, soleNow);
            bad += judge(context, "Shell magnet" ~ code ~ " x arm" ~ at, p.shellMag, armNow);
            bad += judge(context, "Arm magnet" ~ code ~ " x bracket" ~ at, magNow, p.bracket);
            bad += judge(context, "Arm magnet" ~ code ~ " x shell" ~ at, magNow, shell);
            bad += judge(context, "Arm magnet" ~ code ~ " x servo" ~ at, magNow, servo);
            bad += judge(context, "Arm magnet" ~ code ~ " x drum" ~ at, magNow, drum);
            var made = [armNow, soleNow, magNow];
            if (size(screw) > 0)
            {
                bad += judge(context, "Bracket" ~ code ~ " x cord clamp screw" ~ at, p.bracket, screwNow[0]);
                made = append(made, screwNow[0]);
            }
            if (angle > 0)
            {
                opDeleteBodies(context, copyId + "clean", { "entities" : qUnion(made) });
            }
        }
    }
    // Anything else in the studio that meets a bracket: wires, plates, spine.
    const others = qSubtraction(qAllModifiableSolidBodies(), qUnion(known));
    if (size(evaluateQuery(context, others)) > 0)
    {
        for (var hit in evCollision(context, { "tools" : qUnion(fixedParts), "targets" : others }))
        {
            const c = middle(context, hit.targetBody);
            println("Please look: a bracket meets the body centred at " ~ show(c[0], 1) ~ ", " ~ show(c[1], 1) ~ ", " ~ show(c[2], 1));
            bad += 1;
        }
    }
    println("Problems found: " ~ bad);
    return bad;
}

function numbers(definition is map) returns map
{
    var d = {
            "z" : definition.catchHeight / millimeter, "high" : definition.bracketHeight / millimeter,
            "skin" : definition.skin / millimeter, "tape" : definition.tape / millimeter, "recess" : definition.recess / millimeter,
            "rim" : definition.rim / millimeter, "cheek" : definition.cheekWidth / millimeter, "glue" : definition.glue / millimeter, "corner" : definition.corner / millimeter,
            "shellMagD" : definition.shellMagnetDiameter / millimeter, "shellMagT" : definition.shellMagnetThickness / millimeter,
            "armMagD" : definition.armMagnetDiameter / millimeter, "armMagT" : definition.armMagnetThickness / millimeter,
            "shellFit" : definition.shellFit / millimeter, "armFit" : definition.armFit / millimeter, "armFace" : definition.armFace / millimeter, "armW" : definition.armWidth / millimeter,
            "bore" : definition.shellBore / millimeter, "hingeX" : definition.hingeX / millimeter, "hingeZ" : definition.hingeZ / millimeter,
            "axleD" : definition.axleDiameter / millimeter, "armBore" : definition.armBore / millimeter };
    d.gapY = d.armW / 2 + definition.sideGap / millimeter;     // half width of the channel
    d.face = d.armFace - d.tape;                               // bracket face the folded arm rests on, before tape
    d.back = d.face - d.skin - d.shellMagT - d.rim;            // inboard face of the bracket
    d.gap = d.skin + d.tape + d.recess;                        // magnet face to magnet face
    return d;
}

annotation { "Feature Type Name" : "Astros V6 stow catch" }
export const astrosStowCatch = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Brackets and shell magnets", "Default" : true }
        definition.makeBrackets is boolean;
        annotation { "Name" : "Arm magnets and their pockets", "Default" : true }
        definition.makeArmMagnets is boolean;
        annotation { "Name" : "Remove hinge springs", "Default" : true }
        definition.dropSprings is boolean;
        if (definition.dropSprings)
        {
            annotation { "Name" : "Straight hinge pins and drilled arm bore", "Default" : true }
            definition.straightPins is boolean;
        }
        annotation { "Name" : "Clearance check (see FeatureScript notices)", "Default" : true }
        definition.checkGaps is boolean;

        annotation { "Group Name" : "Magnet gap (sets the pull)", "Collapsed By Default" : false }
        {
            annotation { "Name" : "Bracket skin in front of the magnet" }
            isLength(definition.skin, SKIN_T);
            annotation { "Name" : "Trim tape on the bracket face" }
            isLength(definition.tape, TAPE_T);
            annotation { "Name" : "Arm magnet below the arm face" }
            isLength(definition.recess, RECESS_T);
        }
        annotation { "Group Name" : "Bracket", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Magnet height Z" }
            isLength(definition.catchHeight, CATCH_Z);
            annotation { "Name" : "Bracket height" }
            isLength(definition.bracketHeight, CATCH_H);
            annotation { "Name" : "Rim behind the magnet" }
            isLength(definition.rim, RIM_T);
            annotation { "Name" : "Gap each side of the arm" }
            isLength(definition.sideGap, SIDE_GAP);
            annotation { "Name" : "Width of each foot" }
            isLength(definition.cheekWidth, CHEEK_W);
            annotation { "Name" : "Slope on the back corners" }
            isLength(definition.corner, CORNER);
            annotation { "Name" : "Glue line at the shell" }
            isLength(definition.glue, GLUE_T);
        }
        annotation { "Group Name" : "Magnets", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Shell magnet diameter" }
            isLength(definition.shellMagnetDiameter, SHELL_MAG_D);
            annotation { "Name" : "Shell magnet thickness" }
            isLength(definition.shellMagnetThickness, SHELL_MAG_T);
            annotation { "Name" : "Arm magnet diameter" }
            isLength(definition.armMagnetDiameter, ARM_MAG_D);
            annotation { "Name" : "Arm magnet thickness" }
            isLength(definition.armMagnetThickness, ARM_MAG_T);
            annotation { "Name" : "Bracket pocket, extra diameter" }
            isLength(definition.shellFit, SHELL_FIT);
            annotation { "Name" : "Arm pocket, extra diameter" }
            isLength(definition.armFit, ARM_FIT);
        }
        annotation { "Group Name" : "Present leg and shell", "Collapsed By Default" : true }
        {
            annotation { "Name" : "Arm inner face X, folded" }
            isLength(definition.armFace, ARM_FACE);
            annotation { "Name" : "Arm width" }
            isLength(definition.armWidth, ARM_WIDE);
            annotation { "Name" : "Shell bore radius" }
            isLength(definition.shellBore, BORE_R);
            annotation { "Name" : "Hinge X" }
            isLength(definition.hingeX, HINGE_X);
            annotation { "Name" : "Hinge Z" }
            isLength(definition.hingeZ, HINGE_Z);
            annotation { "Name" : "Hinge pin diameter" }
            isLength(definition.axleDiameter, AXLE_D);
            annotation { "Name" : "Arm bore for the straight pin" }
            isLength(definition.armBore, ARM_BORE);
        }
    }
    {
        const d = numbers(definition);
        var warnings = [];
        if (d.z - d.high / 2 < 36.5)
        {
            warnings = append(warnings, "The bracket goes below Z36.5. The head of the cord clamp screw on the arm reaches about Z35.9.");
        }
        if (d.z + (d.armMagD + d.armFit) / 2 > 41.75)
        {
            warnings = append(warnings, "The arm magnet pocket is close to the sole key socket, which starts near Z42.2.");
        }
        if (d.high < d.shellMagD + d.shellFit + 1.6)
        {
            throw regenError("The bracket is too short for its magnet pocket. Raise Bracket height.");
        }
        if (d.back < 20.3)
        {
            warnings = append(warnings, "The back of the bracket is within 0.5 mm of the servo lead saddle at X19.8 on leg 01.");
        }

        // 1. Check every arm is there before anything is changed.
        for (var k = 0; k < 3; k += 1)
        {
            findArm(context, k);
        }

        // 2. Build and cut.
        var parts = [];
        for (var k = 0; k < 3; k += 1)
        {
            const code = " 0" ~ (k + 1);
            const legId = id + ("leg" ~ k);
            var made = {};
            if (definition.makeBrackets)
            {
                made.bracket = buildBracket(context, legId + "bracket", d, k);
                made.shellMag = buildDisc(context, legId + "shellMagnet", d, k, d.face - d.skin - d.shellMagT, d.face - d.skin, d.shellMagD, "Stow magnet" ~ code ~ " | shell");
                println("Stow bracket" ~ code ~ ": volume " ~ show(volumeMm(context, made.bracket), 1) ~ " mm3");
                println("Stow magnet" ~ code ~ " | shell: volume " ~ show(volumeMm(context, made.shellMag), 2) ~ " mm3");
            }
            if (definition.makeArmMagnets)
            {
                const before = volumeMm(context, findArm(context, k));
                cutArmPocket(context, legId + "armPocket", d, k);
                made.armMag = buildDisc(context, legId + "armMagnet", d, k, d.armFace + d.recess, d.armFace + d.recess + d.armMagT, d.armMagD, "Stow magnet" ~ code ~ " | arm");
                println("Stow magnet" ~ code ~ " | arm: volume " ~ show(volumeMm(context, made.armMag), 2) ~ " mm3. Arm pocket removed "
                    ~ show(before - volumeMm(context, findArm(context, k)), 2) ~ " mm3");
            }
            if (definition.dropSprings)
            {
                plainHinge(context, legId + "hinge", d, k, definition.straightPins);
            }
            parts = append(parts, made);
        }

        // 3. Clearance and report.
        if (definition.checkGaps)
        {
            if (definition.makeBrackets && definition.makeArmMagnets)
            {
                const bad = checkAll(context, id + "check", d, parts);
                if (bad > 0)
                {
                    warnings = append(warnings, "Clearance problems found: " ~ bad ~ ". See the notices.");
                }
            }
            else
            {
                warnings = append(warnings, "Clearance check skipped. It needs the brackets and the arm magnets.");
            }
        }
        var text = "Magnet gap " ~ show(d.gap, 2) ~ " mm.";
        if (abs(d.shellMagD - 4) + abs(d.shellMagT - 2) + abs(d.armMagD - 3) + abs(d.armMagT - 1) < 0.01 && d.gap > 1.19 && d.gap < 2.81)
        {
            // Curve fitted to stow_sizing.py. Good to about 20 percent until measured.
            const x = d.gap - 1.9;
            text = text ~ " Calculated pull " ~ show(0.428 * exp(-0.802 * x + 0.052 * x * x), 2) ~ " N.";
        }
        text = text ~ " Tune each leg to 0.41 to 0.45 N (42 to 46 g) at Z40, measured, with hinge and lock pin drag taken off.";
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
    }, { "makeBrackets" : true, "makeArmMagnets" : true, "dropSprings" : true, "straightPins" : true, "checkGaps" : true,
            "skin" : 1.6 * millimeter, "tape" : 0.1 * millimeter, "recess" : 0.2 * millimeter,
            "catchHeight" : 40 * millimeter, "bracketHeight" : 6.4 * millimeter, "rim" : 0.4 * millimeter, "sideGap" : 0.6 * millimeter,
            "cheekWidth" : 3.4 * millimeter, "glue" : 0.3 * millimeter, "corner" : 3.5 * millimeter,
            "shellMagnetDiameter" : 4 * millimeter, "shellMagnetThickness" : 2 * millimeter, "armMagnetDiameter" : 3 * millimeter,
            "armMagnetThickness" : 1 * millimeter, "shellFit" : 0.4 * millimeter, "armFit" : 0.3 * millimeter,
            "armFace" : 25.5 * millimeter, "armWidth" : 6 * millimeter, "shellBore" : 30.2 * millimeter,
            "hingeX" : 28 * millimeter, "hingeZ" : 10.5 * millimeter, "axleDiameter" : 2 * millimeter, "armBore" : 2.1 * millimeter });
