"""Create a self-contained local reading copy. Requires Python-Markdown."""
from pathlib import Path
import markdown, csv, json, base64
p=Path(__file__).resolve().parent
article=markdown.markdown((p/'README.md').read_text(encoding='utf-8-sig'),extensions=['tables'])
for name in ['assembly','geometry','performance']:
    data=base64.b64encode((p/(name+'.png')).read_bytes()).decode('ascii')
    article=article.replace(name+('.png' if name=='assembly' else '.svg'),'data:image/png;base64,'+data)
rows=[r for r in csv.DictReader((p/'candidates.csv').open()) if r['fin']=='1' and r['base_slope_deg']=='0' and r['cut_x_mm']!='0']
head="""<!doctype html>
<html lang="en-GB"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Astros · Passive descent study</title>
<style>
*{box-sizing:border-box}body{font:17px/1.6 system-ui,sans-serif;color:#19364c;background:#f3f7f8;margin:0}
main{max-width:1080px;padding:4vw 5vw;margin:auto;background:white;border-top:7px solid #087d79}h1,h2,h3{line-height:1.16;letter-spacing:-.025em}
h1{font-size:clamp(32px,5vw,52px);margin:0 0 24px}h2{font-size:29px;margin-top:52px;border-top:1px solid #ccdbe2;padding-top:27px}h3{font-size:22px;margin-top:32px}
p,li{max-width:84ch}li{margin:.7em 0}a,h3{color:#066966}code{overflow-wrap:anywhere;font-size:.9em}
p:has(img){max-width:none;margin:32px -2vw}img{width:100%;display:block}table{border-collapse:collapse;font-size:.87em;width:100%;display:block;overflow:auto}td,th{padding:9px 14px;text-align:left;border-bottom:1px solid #d6e1e6}th{background:#17384d;color:white}tr:nth-child(even){background:#eff6f8}
section{background:#113047;color:white;padding:26px;border-radius:10px;margin:30px 0}section h2{padding:0;border:0;margin:0 0 12px;font-size:25px}section p{color:#cae0ed;font-size:.89em}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px 28px}label,button,select{font:inherit;font-size:15px}input,select{display:block;margin:7px 0;width:100%;accent-color:#50d7cb}select,button{background:white;color:#163448;border:none;border-radius:4px;padding:6px;cursor:pointer}output{float:right;color:#81efe1}.nums{border-top:1px solid #4c6a7e;margin-top:22px;padding-top:17px;font-size:14px}.nums b{display:block;font-size:24px;color:#80f3e3}#verdict{color:#ffe1ac}button{padding:6px 16px} 
@media print{body,main{background:white;padding:0;font-size:11pt}section{display:none}img,table{break-inside:avoid}h2,h3{break-after:avoid}th{color:#102e41}}
</style><main>"""
widget="""<section><h2>Try a flat-base design</h2>
<p>Adjust the three identical panels. The mass slider represents weight saved elsewhere versus the solid build. The canopy stays unchanged within each comparison.</p>
<div class="grid">
<label>Panel size per leg<select id="shape"></select></label>
<label>Baseline speed <output id="ov"></output><input id="v" type="range" min="10" max="15" step=".1" value="12.5"></label>
<label>Drag exposure <output id="oe"></output><input id="e" type="range" min="40" max="100" step="1" value="100"></label>
<label>Normal coefficient <output id="oc"></output><input id="c" type="range" min=".8" max="1.6" step=".01" value="1.28"></label>
<label>Mass saved <output id="om"></output><input id="m" type="range" min="0" max="8" step=".01" value="0"></label>
<label>Tether lever <output id="ol"></output><input id="l" type="range" min="0" max="40" step="1" value="0"></label>
</div><div class="grid nums" aria-live="polite"><div>Predicted descent<b id="speed"></b></div><div>Change vs baseline<b id="change"></b></div><div>Total mass<b id="mass"></b></div><div>Extra axial force<b id="drag"></b></div><div>Opposing torque at 60 rpm<b id="spin"></b></div><div>Pitch torque at +5°<b id="pitch"></b></div></div>
<p id="verdict"></p><p>Pitch assumes a 55 mm centre of mass and 2.8 N vertical tension. Torque uses the selected baseline speed. The static charts below retain the study defaults.</p>
<button id="reset" type="button">Restore study defaults</button></section>
<script>
const rows=DATA, el=id=>document.getElementById(id), fmt=(x,n=3)=>(x>0?'+':'')+x.toFixed(n);
rows.forEach((r,i)=>el('shape').add(new Option(Number(r.span_mm).toFixed(2)+' × '+r.height_mm+' mm',i)));
function stats(r,v,e,c,m,l){
 const scale=e/100*c/1.28, k=r.extra_CdA_m2*scale, base=2*.32013*9.80665/(1.225*v*v), mass=Number(r.vehicle_g)-m;
 const speed=Math.sqrt(2*mass*.001*9.80665/(1.225*(base+k)));
 return {speed,mass,force:0.5*1.225*v*v*k*1000,spin:r.spin_resistance_mNm*scale*v/12.5,
 pitch:r.pitch_torque_at_5deg_mNm*scale*(v/12.5)**2-2.8*l*Math.sin(Math.PI/36)};
}
function render(){
 const [v,e,c,m,l]=['v','e','c','m','l'].map(k=>+el(k).value);
 const a=stats(rows[+el('shape').value],v,e,c,m,l);
 const fields={ov:v.toFixed(1)+' m/s',oe:e+'%',oc:c.toFixed(2),om:m.toFixed(2)+' g',ol:l+' mm',speed:a.speed.toFixed(3)+' m/s',
 change:fmt(a.speed-v)+' m/s',mass:a.mass.toFixed(2)+' g',drag:a.force.toFixed(1)+' mN',spin:a.spin.toFixed(3)+' mN·m',pitch:fmt(a.pitch)+' mN·m'};
 for(const [id,value] of Object.entries(fields))el(id).textContent=value;
 el('verdict').textContent=(a.speed<10?'Below school minimum. ':a.speed>15?'Above recommended range. ':'')+(a.pitch>0?'The modelled moment increases tilt.':'The modelled moment opposes tilt.')+' Full vehicle stability remains unverified.';
}
function defaults(){el('shape').value=rows.length-1;document.querySelectorAll('input').forEach(x=>x.value=x.defaultValue);render()}
el('reset').onclick=defaults;document.querySelector('section').oninput=render;defaults();
</script>""".replace('DATA',json.dumps(rows))
article=article.replace('<h2>What the simulations show</h2>',widget+'<h2>What the simulations show</h2>')
(p/'Astros study.html').write_text(head+article+'</main></html>',encoding='utf-8')

