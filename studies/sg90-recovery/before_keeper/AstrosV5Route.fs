FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Astros V5, all local dimensions in mm. Only the cable ports remove parent stock.
function bar(context is Context, id is Id, a, b, r)
{
    fCylinder(context, id, {"bottomCenter":a*millimeter,"topCenter":b*millimeter,"radius":r*millimeter});
    return qCreatedBy(id, EntityType.BODY);
}
function label(context is Context, q is Query, s is string, tint is Color)
{
    setProperty(context, {"entities":q,"propertyType":PropertyType.NAME,"value":s});
    setProperty(context, {"entities":q,"propertyType":PropertyType.APPEARANCE,"value":tint});
}
function hollow(context is Context,id is Id, a,b,r,inside)
{
    var n=normalize(b-a);
    var tube=bar(context,id+"stock",a,b,r);
    var cut=bar(context,id+"bore",a-n,b+n,inside);
    opBoolean(context,id+"cut",{"targets":tube,"tools":cut,"operationType":BooleanOperationType.SUBTRACTION});
    return tube;
}
function bend(context is Context,id is Id,p,n,h,r,angle)
{
    // circular cable profile, swept on an exact circular arc from point p about axis h
    var sk=newSketchOnPlane(context,id+"section",{"sketchPlane":plane(p*millimeter,n)});
    skCircle(sk,"c",{"center":vector(0,0)*millimeter,"radius":r*millimeter});
    skSolve(sk);
    opRevolve(context,id+"wrap",{"entities":qCreatedBy(id+"section",EntityType.FACE),
         "axis":line(h*millimeter,normalize(cross(p-h,n))),"angleForward":angle,"angleBack":0*degree});
    opDeleteBodies(context,id+"delete",{"entities":qCreatedBy(id+"section",EntityType.BODY)});
    return qCreatedBy(id+"wrap",EntityType.BODY);
}
function drill(context is Context,id is Id,p,q,r,test)
{
    var stock=qContainsPoint(qAllModifiableSolidBodies(),test*millimeter);
    var target=evaluateQuery(context,stock);
    if (size(target)==1)
    {
        var tool=bar(context,id+"bit",p,q,r);
        opBoolean(context,id+"cut",{"targets":target[0],"tools":tool,"operationType":BooleanOperationType.SUBTRACTION});
    }
    else
        reportFeatureWarning(context,id,"Cable drilling skipped. Check V5 stock or station angle.");
}
function stationV5(context is Context,id is Id,k,cutPorts,showLine)
{
    const a=k*120*degree;
    const x=vector(cos(a),sin(a),0);
    const y=vector(-sin(a),cos(a),0);
    const z=vector(0,0,1);
    const code=" 0"~(k+1);
    const gold=color(0.94,0.60,0.16);
    const blue=color(0.11,0.46,0.61);
    const cyan=color(0.12,0.78,0.77);
    const pin=x*26+z*12.5;
    // Slip the shell over the head after loading the front annulus onto the shank.
    var thrust=hollow(context,id+"thrust",pin-6.50*y,pin-6*y,2.25,0.95);
    label(context,thrust,"Pin seat"~code,gold);
    var cup=bar(context,id+"cup",pin-10.30*y,pin-6.50*y,2.25);
    var pocket=bar(context,id+"pocket",pin-9.50*y,pin-6.3*y,1.72);
    var reset=bar(context,id+"reset",pin-10.6*y,pin-9.25*y,0.88);
    opBoolean(context,id+"relieve",{"targets":cup,"tools":qUnion([pocket,reset]),"operationType":BooleanOperationType.SUBTRACTION});
    label(context,cup,"Pin capture"~code,blue);

    const dz=z*5.8;
    const c=25*degree;
    const normal=sin(c)*x+cos(c)*y;
    const path=cos(c)*x-sin(c)*y;
    const re=1.45;
    const gx=(7.5+re-re*cos(c))/sin(c);
    const g=gx*x+re*y;
    var guide=bar(context,id+"post",g+2.5*z,g+7.35*z,1.25);
    var lower=bar(context,id+"foot",g+2.5*z,g+5.1*z,2.05);
    var upper=bar(context,id+"rim",g+6.5*z,g+7.35*z,2.05);
    opBoolean(context,id+"unite",{"tools":qUnion([guide,lower,upper]),"operationType":BooleanOperationType.UNION});
    label(context,guide,"Fairlead"~code,gold);
    const p=7.5*normal+dz;
    const q=g-re*normal+dz;
    const s=g-re*y+dz;
    const h=28*x+10.5*z;
    const t=h-4.7*z;
    const u=normalize(x+z);
    const hole=4*(cos(120*degree)*x+sin(120*degree)*y)+dz;
    if (cutPorts)
    {
        // Each chord intersects the next axial Ø1.2 anchor. Approach from the rim.
        drill(context,id+"cordPort",hole,p+normalize(p-hole)*1.2,0.6,6*x+dz);
        drill(context,id+"hubPort",h+2.45*u,h+5.3*u,0.50,h+3.5*u);
    }
    if (showLine)
    {
        const line1=bar(context,id+"feed",p,q,0.2);
        const line2=bend(context,id+"turn",q,path,g+dz,0.2,c);
        const line3=bar(context,id+"run",s,t,0.2);
        const line4=bend(context,id+"leg",t,x,h,0.2,135*degree);
        // Potted tails model the occupied volume. Radius the port lips on the bench.
        const end=h+4.7*u;
        const lead=bar(context,id+"lead",hole,p,0.2);
        const tail=bar(context,id+"tail",end,h+2.55*u,0.2);
        opSphere(context,id+"junction",{"center":p*millimeter,"radius":0.2*millimeter});
        opSphere(context,id+"tip",{"center":end*millimeter,"radius":0.2*millimeter});
        opBoolean(context,id+"join",{"tools":qUnion([line1,line2,line3,line4,lead,tail,qCreatedBy(id+"junction",EntityType.BODY),qCreatedBy(id+"tip",EntityType.BODY)]),"operationType":BooleanOperationType.UNION});
        label(context,line1,"Tendon folded"~code,cyan);
    }
}
annotation { "Feature Type Name" : "Astros V5 cable and pin routing" }
export const astrosV5Route = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation {"Name":"Drill cable ports in V5 drum and hubs","Default":true}
        definition.ports is boolean;
        annotation {"Name":"Show folded cord paths","Default":true}
        definition.cords is boolean;
    }
    {
        for(var k=0;k<3;k+=1)
            stationV5(context,id+("leg"~k),k,definition.ports,definition.cords);
    },{"ports":true,"cords":true});