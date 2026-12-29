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
// Spring and transverse keeper are part of the local captive-pin cartridge.
// w is radial travel of the keeper, in mm. Resting contact with the Ø3 head is w=0.
function keeperSpring(context is Context,id is Id,o,x,y,z,w)
{
    const pathBegin = o+(18.65*x)+0.82*y;
    const span = 2.45+w;
    const helixPitch = span/8;
    opHelix(context,id+"helix",{
        "direction":x,"axisStart":(o+18.65*x)*millimeter,
        "startPoint":pathBegin*millimeter,"interval":[0,8],
        "helicalPitch":helixPitch*millimeter,"spiralPitch":0*millimeter,
        "clockwise":false});
    const path=qCreatedBy(id+"helix",EntityType.EDGE);
    const tangent=evEdgeTangentLine(context,{"edge":qNthElement(path,0),"parameter":0});
    var sk=newSketchOnPlane(context,id+"wire",{"sketchPlane":plane(tangent.origin,tangent.direction)});
    skCircle(sk,"circle",{"center":vector(0,0)*millimeter,"radius":0.05*millimeter});
    skSolve(sk);
    opSweep(context,id+"coil",{"profiles":qCreatedBy(id+"wire",EntityType.FACE),"path":path});
    opDeleteBodies(context,id+"cleanup",{"entities":qUnion([qCreatedBy(id+"helix",EntityType.BODY),qCreatedBy(id+"wire",EntityType.BODY)])});
    return qCreatedBy(id+"coil",EntityType.BODY);
}
function keeperV5(context is Context,id is Id, cup, o,x,y,z,w,code)
{
    // Main Ø1.5 pin runs on y. Poppet on x rides the head until the full stroke.
    var boss=bar(context,id+"barrel",o+18*x,o+24.25*x,1.55);
    opBoolean(context,id+"weld",{"tools":qUnion([cup,boss]),"operationType":BooleanOperationType.UNION});
    var chamber=bar(context,id+"chamber",o+17*x,o+22.60*x,1.13);
    var tipway=bar(context,id+"tipway",o+22.4*x,o+25.55*x,0.8);
    opBoolean(context,id+"guide",{"targets":cup,"tools":qUnion([chamber,tipway]),"operationType":BooleanOperationType.SUBTRACTION});
    // Insert from the inner end, close with the bonded bushing, then attach pull bead.
    var bush=hollow(context,id+"bush",o+18*x,o+18.6*x,1.10,0.43);
    label(context,bush,"Keeper bushing"~code,color(0.76,0.57,0.19));
    const p=o+w*x;
    var nose=bar(context,id+"nose",p+21.9*x,p+24.5*x,0.7);
    var shoulder=bar(context,id+"shoulder",p+21.15*x,p+21.95*x,1.0);
    var stem=bar(context,id+"stem",p+16.05*x,p+21.25*x,0.32);
    var bead=bar(context,id+"bead",p+16.05*x,p+16.65*x,0.75);
    opBoolean(context,id+"joined",{"tools":qUnion([nose,shoulder,stem,bead]),"operationType":BooleanOperationType.UNION});
    label(context,nose,"Cross keeper"~code,color(0.95,0.38,0.08));
    var wire=keeperSpring(context,id+"return",o,x,y,z,w);
    label(context,wire,"Keeper spring"~code,color(0.53,0.58,0.63));
}
function checkFit(context is Context,u,v,title is string)
{
    var result="";
    for (var item in evCollision(context,{"tools":u,"targets":v}))
        result=result~" "~item["type"];
    println(title~" = "~result);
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
    // Scallop the seat for the end of the adjacent hinge axle.
    var axle=28*x+10.5*z;
    var relief=bar(context,id+"axleRelief",axle-7*y,axle-5*y,1.15);
    opBoolean(context,id+"seatCut",{"targets":thrust,"tools":relief,"operationType":BooleanOperationType.SUBTRACTION});
    label(context,thrust,"Pin seat"~code,gold);
    var cup=bar(context,id+"cup",pin-10.30*y,pin-6.50*y,2.25);
    var pocket=bar(context,id+"pocket",pin-9.50*y,pin-6.3*y,1.72);
    var reset=bar(context,id+"reset",pin-10.6*y,pin-9.25*y,0.88);
    opBoolean(context,id+"relieve",{"targets":cup,"tools":qUnion([pocket,reset]),"operationType":BooleanOperationType.SUBTRACTION});
    keeperV5(context,id+"safety",cup,-8.10*y+12.5*z,x,y,z,0.65,code);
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
        bar(context,id+"testRotor",vector(0,0,4.2),vector(0,0,7.4),7.3);
        for(var j=0;j<3;j+=1)
        {
            var a=j*120*degree;
            var h=vector(28*cos(a),28*sin(a),10.5);
            var y=vector(-sin(a),cos(a),0);
            bar(context,id+("ref"~j),h-3*y,h+3*y,4.5);
        }
        for(var k=0;k<3;k+=1)
            stationV5(context,id+("leg"~k),k,definition.ports,definition.cords);
        var head=bar(context,id+"dummyHead",vector(26,-7.30000,12.5),vector(26,-6.50000,12.5),1.5);
        var pinBody=bar(context,id+"dummyPin",vector(26,-6.50000,12.5),vector(26,-1.00000,12.5),0.75);
        var ss=id+"leg0";
        var barrel=qCreatedBy(ss+"cup",EntityType.BODY);
        var guide=qCreatedBy(ss+"safety"+"bush"+"stock",EntityType.BODY);
        var nose=qCreatedBy(ss+"safety"+"nose",EntityType.BODY);
        var wire=qCreatedBy(ss+"safety"+"return"+"coil",EntityType.BODY);
        var washer=qCreatedBy(ss+"thrust"+"stock",EntityType.BODY);
        for (var b in [barrel,guide,nose,wire,washer])
        {
            println(evVolume(context,{"entities":b})/millimeter^3);
            println(evBox3d(context,{"topology":b,"tight":true}));
        }
        checkFit(context,nose,head,"nose/head");
        checkFit(context,nose,barrel,"nose/barrel");
        checkFit(context,nose,guide,"nose/guide");
        checkFit(context,nose,wire,"nose/wire");
        checkFit(context,head,barrel,"head/barrel");
        checkFit(context,head,washer,"head/washer");
        checkFit(context,wire,barrel,"wire/barrel");
        checkFit(context,wire,guide,"wire/guide");
        checkFit(context,barrel,guide,"barrel/guide");
        checkFit(context,washer,barrel,"washer/barrel");
        checkFit(context,pinBody,washer,"pinBody/washer");
        checkFit(context,pinBody,barrel,"pinBody/barrel");
        checkFit(context,nose,pinBody,"nose/pinBody");
        checkFit(context,nose,washer,"nose/washer");
        var result=qAllModifiableSolidBodies();
        println(size(evaluateQuery(context,result)));
        println(evVolume(context,{"entities":result})/millimeter^3);
        println(evBox3d(context,{"topology":result}));
    },{"ports":true,"cords":true});