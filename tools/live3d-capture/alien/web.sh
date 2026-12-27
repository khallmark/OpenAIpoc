#!/bin/bash
# web.sh X Y Z YAW PITCH SCALE OUT.png [nofog]: the published page at a camera given in map units, without its own controls.
agent-browser eval "(()=>{const f='$8'==='nofog';if(!window.__m)window.__m=__e('drawMurk');__e(f?'drawMurk=()=>{}':'drawMurk=window.__m');__e('angle=$4*Math.PI/180;tilt=$5*Math.PI/180;X=$1;Y=$2;Z=$3;s=$6;');for(const e of document.querySelectorAll('header,.bar,#pins,#hint,#mini,nav,aside'))e.style.visibility='hidden';__e('draw()');return JSON.stringify(battlePose())})()"
sleep 2; agent-browser screenshot $7 >/dev/null
