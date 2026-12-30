FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Bonded dish ring for the bottom of the can (base form C2, cut down so it can be built).
// Separate printed part. Glue its flat top face to the outside of the floor (Z0).
// The hole in the middle avoids a feather edge and leaves the drum screw hole in the floor reachable.
// Print it with the flat glue face on the bed.

const CAN_R = 32 * millimeter;          // shell outside radius
const CAN_HEIGHT = 111 * millimeter;    // body 108 + lid 3
const MAX_HEIGHT = 115 * millimeter;    // school limit

export const DISH_DEPTH = { (millimeter) : [0.5, 3.6, 6] } as LengthBoundSpec;
export const DISH_HOLE = { (millimeter) : [8, 24, 56] } as LengthBoundSpec;
export const DISH_GLUE = { (millimeter) : [0.01, 0.1, 0.5] } as LengthBoundSpec;

annotation { "Feature Type Name" : "Astros V6 dish ring",
        "Feature Type Description" : "Separate dished ring glued under the floor for a little more drag" }
export const astrosDishRing = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Rim depth" }
        isLength(definition.depth, DISH_DEPTH);
        annotation { "Name" : "Centre hole diameter" }
        isLength(definition.hole, DISH_HOLE);
        annotation { "Name" : "Glue line" }
        isLength(definition.glue, DISH_GLUE);
    }
    {
        const h = definition.depth;
        const g = definition.glue;
        const r0 = definition.hole / 2;
        const total = CAN_HEIGHT + g + h;
        if (total > MAX_HEIGHT)
            throw regenError("Too tall: " ~ roundToPrecision(total / millimeter, 2) ~ " mm. The school limit is 115 mm.", ["depth"]);

        // Sphere that touches the floor plane at the centre and drops by the rim depth at the outside edge.
        const R = (CAN_R ^ 2 + h ^ 2) / (2 * h);
        const drop = function(r) { return R - sqrt(R ^ 2 - r ^ 2); };
        const inner = drop(r0);
        if (inner < 0.4 * millimeter)
            throw regenError("The inner edge would be thinner than 0.4 mm. Make the centre hole bigger.", ["hole"]);

        // Sketch in the XZ plane: sketch x = radius, sketch y = Z.
        const sk = newSketchOnPlane(context, id + "profile", {
                    "sketchPlane" : plane(vector(0, 0, 0) * meter, vector(0, -1, 0), vector(1, 0, 0)) });
        const rm = (r0 + CAN_R) / 2;
        const a = vector(r0, -g);
        const b = vector(CAN_R, -g);
        const c = vector(CAN_R, -g - h);
        const d = vector(r0, -g - inner);
        skLineSegment(sk, "top", { "start" : a, "end" : b });
        skLineSegment(sk, "side", { "start" : b, "end" : c });
        skArc(sk, "dish", { "start" : c, "mid" : vector(rm, -g - drop(rm)), "end" : d });
        skLineSegment(sk, "inner", { "start" : d, "end" : a });
        skSolve(sk);

        opRevolve(context, id + "ring", {
                    "entities" : qSketchRegion(id + "profile"),
                    "axis" : line(vector(0, 0, 0) * meter, vector(0, 0, 1)),
                    "angleForward" : 360 * degree });
        opDeleteBodies(context, id + "tidy", { "entities" : qCreatedBy(id + "profile", EntityType.BODY) });

        const ring = qBodyType(qCreatedBy(id + "ring", EntityType.BODY), BodyType.SOLID);
        setProperty(context, { "entities" : ring, "propertyType" : PropertyType.NAME, "value" : "Dish ring | bonded" });
        const v = evVolume(context, { "entities" : ring }) / millimeter ^ 3;
        reportFeatureInfo(context, id, "Can height " ~ roundToPrecision(total / millimeter, 2)
                ~ " mm. Inner edge " ~ roundToPrecision(inner / millimeter, 2)
                ~ " mm thick. About " ~ roundToPrecision(v * 0.00127, 2) ~ " g in solid PETG.");
    });
