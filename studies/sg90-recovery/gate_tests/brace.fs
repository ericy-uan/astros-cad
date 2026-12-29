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
    keeperV5(context,id+"safety",cup,-8.10*y+12.5*z,x,y,z,0,code);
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
// Local power and control only. Fan the three leads through a split saddle on the
// top of the motor keep-out. Use the opposite exit if the actual module differs.
function wireRunV5(context is Context,id is Id,positive)
{
    const out = positive ? vector(1,0,0) : vector(-1,0,0);
    const rise = vector(0,0,1);
    const across = vector(0,1,0);
    const side = positive ? 11 : 22;
    const reach = positive ? 6.5 : 5;
    const x = side+reach;
    const col = [color(0.26,0.12,0.06),color(0.82,0.08,0.13),color(1,0.55,0.07)];
    const tag = ["SG90 lead | return","SG90 lead | 4.8 V","SG90 lead | control"];
    for(var j=0;j<3;j+=1)
    {
        var wId=id+("wire"~j);
        var start=side*out+(j-1)*1.2*across+34.4*rise;
        var p=start+(reach-4)*out;
        var top=p+4*rise;
        var end=top+4*out;
        var a=bar(context,wId+"stub",start,p,0.55);
        var b=bend(context,wId+"curve",p,out,top,0.55,90*degree);
        var c=bar(context,wId+"vertical",end,end+9.1*rise,0.55);
        opBoolean(context,wId+"one",{"tools":qUnion([a,b,c]),"operationType":BooleanOperationType.UNION});
        label(context,a,tag[j],col[j]);
    }
    const pad=side-9;
    var support=bar(context,id+"saddleBase",pad*out+38.4*rise,pad*out+41.4*rise,2.7);
    fCuboid(context,id+"saddleTop",{"corner1":((pad-2.7)*out-3.6*across+41.2*rise)*millimeter,
                                    "corner2":((x+2.3)*out+3.6*across+43.2*rise)*millimeter});
    opBoolean(context,id+"saddle",{"tools":qUnion([support,qCreatedBy(id+"saddleTop",EntityType.BODY)]),"operationType":BooleanOperationType.UNION});
    fCuboid(context,id+"window",{"corner1":((x-1.1)*out-2.3*across+41*rise)*millimeter,
                                  "corner2":((x+1.1)*out+2.3*across+44*rise)*millimeter});
    fCuboid(context,id+"slit",{"corner1":((x+0.8)*out-0.675*across+41*rise)*millimeter,
                                "corner2":((x+3)*out+0.675*across+44*rise)*millimeter});
    opBoolean(context,id+"open",{"targets":support,"tools":qUnion([qCreatedBy(id+"window",EntityType.BODY),qCreatedBy(id+"slit",EntityType.BODY)]),"operationType":BooleanOperationType.SUBTRACTION});
    label(context,support,"SG90 lead | split saddle",color(0.21,0.53,0.57));
}
// Cable stays only. The brake film and six fins remain native sketch features.
// Each line has an integral bonded end at the shell and a small potted ferrule
// against the underside of the membrane. These are deployed reference paths.
function braceV5(context is Context,id is Id,i,hand)
{
    const az=i*60*degree;
    const beam=vector(cos(az),sin(az),0);
    const across=vector(-sin(az),cos(az),0);
    const z=vector(0,0,1);
    const a=az+hand*12*degree;
    const normal=vector(cos(a),sin(a),0);
    const low=32.6*normal+5*z;
    const n=normalize(beam-2*z);
    const surface=79*beam+76.5*z+hand*0.50*across;
    const high=surface+0.30*n;
    var cord=bar(context,id+"tension",low,high,0.20);
    var tab=bar(context,id+"foot",low-0.8*normal,low+0.04*normal,1.20);
    var trim=bar(context,id+"OD",0*z,8*z,32);
    opBoolean(context,id+"saddle",{"targets":tab,"tools":trim,"operationType":BooleanOperationType.SUBTRACTION});
    var tip=bar(context,id+"end",surface+0.05*n,surface+0.36*n,0.36);
    opSphere(context,id+"low",{"center":low*millimeter,"radius":0.20*millimeter});
    opSphere(context,id+"high",{"center":high*millimeter,"radius":0.20*millimeter});
    opBoolean(context,id+"unite",{"tools":qUnion([cord,tab,tip,qCreatedBy(id+"low",EntityType.BODY),qCreatedBy(id+"high",EntityType.BODY)]),"operationType":BooleanOperationType.UNION});
    const tag = hand==1 ? " R" : " L";
    label(context,cord,"Flare stay 0"~(i+1)~tag~" | deployed",color(0.08,0.47,0.47));
}
annotation { "Feature Type Name" : "Astros V5 cable and pin routing" }
export const astrosV5Route = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation {"Name":"Drill cable ports in V5 drum and hubs","Default":true}
        definition.ports is boolean;
        annotation {"Name":"Show folded cord paths","Default":true}
        definition.cords is boolean;
        annotation {"Name":"Route local servo lead from positive X end","Default":true}
        definition.positiveEnd is boolean;
        annotation {"Name":"Show deployed brake tension lines","Default":true}
        definition.stays is boolean;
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
        wireRunV5(context,id+"servoLead",definition.positiveEnd);
        if (definition.stays)
        {
            for(var i=0;i<6;i+=1)
            {
                braceV5(context,id+("left"~i),i,-1);
                braceV5(context,id+("right"~i),i,1);
            }
        }
        var left=qCreatedBy(id+"left0"+"tension",EntityType.BODY);
        var right=qCreatedBy(id+"right0"+"tension",EntityType.BODY);
        var rest=qSubtraction(qAllModifiableSolidBodies(),qUnion([left,right]));
        println("Single stay volume mm3");
        println(evVolume(context,{"entities":left})/millimeter^3);
        println("Pair minimum gap mm");
        println(evDistance(context,{"side0":left,"side1":right}).distance/millimeter);
        println("Minimum gap to other fixture parts mm");
        println(evDistance(context,{"side0":qUnion([left,right]),"side1":rest}).distance/millimeter);
        var result=qAllModifiableSolidBodies();
        println(size(evaluateQuery(context,result)));
        println(evVolume(context,{"entities":result})/millimeter^3);
        println(evBox3d(context,{"topology":result}));
    },{"ports":true,"cords":true,"positiveEnd":true,"stays":true});
