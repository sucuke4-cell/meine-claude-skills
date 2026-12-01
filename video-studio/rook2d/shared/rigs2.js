/* Rook side view (profile, faces +x) and back view rigs.
   Pure functions of their inputs (no state) so frames can render in any order. */
function legSide(hipX,hipY,ph,w,col){const fx=hipX+Math.sin(ph)*30*w,fy=-Math.max(0,Math.cos(ph))*14*w;
 // knee bends forward when foot lifts
 const kx=(hipX+fx)/2+Math.max(0,Math.cos(ph))*10*w+2,ky=(hipY+fy-12)/2;
 x.lineCap='round';x.lineJoin='round';x.beginPath();x.moveTo(hipX,hipY);x.lineTo(kx,ky);x.lineTo(fx,-12+fy);x.lineWidth=8;x.strokeStyle=col;x.stroke();
 x.save();x.translate(fx,fy);path([[-14,-14],[12,-14],[24,-4],[18,0],[-14,0]],col===OL?'#3a3a44':'#2a2a33',4);x.restore()}
function rookSide(X,Y,s,P){
 P=Object.assign({t:0,phase:0,w:0,dir:1,armMode:'down',arm:0,expr:'calm',blink:false,lean:0,tilt:0},P);
 const breath=Math.sin(P.t*2.4)*1.5,bob=-Math.abs(Math.cos(P.phase))*7*P.w+breath*(1-P.w);
 x.save();x.translate(X,Y);x.scale(s*P.dir,s);ell(0,4,52,11,'rgba(0,0,0,.35)',0);
 // far leg (darker) then far arm behind body
 legSide(-4,-92+bob,P.phase+Math.PI,P.w,'#2b2622');
 x.save();x.translate(-2,-174+bob);x.rotate(Math.PI/2+Math.sin(P.phase)*0.55*P.w-0.05);path([[0,-10],[56,-8],[60,8],[0,11]],COATD,5);circ(64,1,9,'#e9dfd2',4);x.restore();
 legSide(6,-92+bob,P.phase,P.w,OL);
 x.translate(0,bob);x.rotate(P.lean);
 // backpack
 path([[-64,-178],[-22,-184],[-18,-98],[-58,-100],[-68,-134]],PACK);path([[-62,-152],[-36,-154],[-36,-120],[-60,-118]],PACKD,4);
 ell(-48,-188,18,9,'#4a6fa5',4);line(-58,-104,-40,-102,3);
 // body
 path([[-26,-184],[24,-184],[34,-96],[28,-88],[-28,-88],[-30,-96]],COAT);
 path([[-26,-184],[-6,-184],[-12,-88],[-28,-88],[-30,-96]],COATD,0);path([[-26,-184],[24,-184],[34,-96],[28,-88],[-28,-88],[-30,-96]],null);
 path([[10,-124],[30,-124],[32,-106],[12,-106]],COATD,3);path([[-24,-182],[-14,-182],[-16,-128],[-26,-130]],PACKD,3);
 // near arm
 x.save();x.translate(4,-174);
 if(P.armMode==='torch'){x.rotate(P.arm);path([[0,-11],[58,-9],[62,9],[0,12]],COAT,5);path([[62,-9],[96,-13],[98,9],[64,11]],'#55555c',4);circ(98,-2,3,'#fff6c8',0);circ(64,1,10,SKIN,4)}
 else if(P.armMode==='point'){x.rotate(P.arm);path([[0,-11],[58,-9],[62,9],[0,12]],COAT,5);circ(66,1,10,SKIN,4)}
 else if(P.armMode==='hold'){x.rotate(0.6);path([[0,-11],[44,-9],[48,9],[0,12]],COAT,5);circ(52,1,9,SKIN,4)}
 else{x.rotate(Math.PI/2-Math.sin(P.phase)*0.55*P.w+0.05);path([[0,-11],[56,-9],[60,9],[0,12]],COAT,5);circ(64,1,9,SKIN,4)}
 x.restore();
 // head (profile)
 x.save();x.translate(6,-232);x.rotate(P.tilt);x.translate(-6,232);
 circ(6,-232,50,SKIN);
 x.beginPath();x.moveTo(53,-226);x.quadraticCurveTo(64,-216,53,-207);x.lineWidth=4;x.strokeStyle=OL;x.fillStyle=SKIN;x.fill();x.stroke();
 path([[-44,-250],[-46,-206],[-34,-222],[-26,-204],[-14,-228],[12,-244],[28,-238],[42,-248],[-44,-256]],HAIR,4);
 ell(-6,-222,7,10,SKIN,4);
 path([[-46,-246],[-38,-282,2,-290],[42,-288,56,-262],[58,-246],[2,-240]],BEAN,5);path([[-48,-252],[58,-252],[60,-238],[-50,-238]],BEAND,5);circ(-4,-292+Math.sin(P.t*3)*0.8,10,'#e74c3c',4);
 circ(34,-220,13,'rgba(255,255,255,.25)',3.5);line(21,-223,-2,-228,3);
 const e=P.expr;
 if(P.blink||e==='sleep'){x.beginPath();x.arc(37,-220,5,0.2,Math.PI-0.2);x.lineWidth=3.5;x.strokeStyle=OL;x.stroke()}
 else circ(38,-219,(e==='scared'||e==='surprised')?3.2:4.2,OL,0);
 const br={calm:[-240,-240],worried:[-242,-236],scared:[-248,-246],determined:[-240,-245],happy:[-241,-241],sad:[-237,-243],surprised:[-250,-250]}[e]||[-240,-240];
 line(26,br[0],44,br[1],3.5);
 if(e==='happy'||e==='laugh'){x.beginPath();x.arc(38,-202,7,0.1,Math.PI*0.7);x.lineWidth=3.5;x.stroke()}
 else if(e==='scared'||e==='surprised')ell(40,-197,4,6,OL,0);
 else if(e==='shout')ell(42,-198,7,10,'#8e2a2a',3.5);
 else if(e==='sad'||e==='worried'){x.beginPath();x.arc(40,-192,6,Math.PI*1.2,Math.PI*1.75);x.lineWidth=3.5;x.stroke()}
 else line(34,-198,44,-199,3.5);
 x.restore();x.restore();
 const ax=4+Math.cos(P.arm)*98,ay=-174+Math.sin(P.arm)*98;
 return {tx:X+P.dir*ax*s,ty:Y+(ay+bob)*s,ang:P.dir>0?P.arm:Math.PI-P.arm};
}
function rookBack(X,Y,s,P){
 P=Object.assign({t:0,phase:0,w:0,mode:'walk',climb:0,torch:false,arm:-1.2},P);
 const breath=Math.sin(P.t*2.4)*1.5;let bob=breath;
 x.save();x.translate(X,Y);x.scale(s,s);
 const climbing=P.mode==='climb'||P.mode==='hit';
 if(!climbing){bob=-Math.abs(Math.cos(P.phase))*6*P.w+breath*(1-P.w);ell(0,4,62,12,'rgba(0,0,0,.35)',0)}
 // legs
 for(const sg of [-1,1]){let fx,fy;
  if(climbing){const c=P.climb*Math.PI+(sg>0?Math.PI:0);fx=sg*20;fy=-Math.max(0,Math.sin(c))*36}
  else{const ph=P.phase+(sg>0?Math.PI:0);fx=sg*16;fy=-Math.max(0,Math.cos(ph))*10*P.w}
  line(sg*14,-92+bob,fx,-12+fy,8);x.save();x.translate(fx,fy);path([[-15,-14],[15,-14],[15,0],[-15,0]],'#3a3a44',4);x.restore()}
 x.translate(0,bob);
 // arms (behind body when climbing they reach up)
 const arm=(sg,ang,len=62)=>{x.save();x.translate(sg*32,-174);x.rotate(ang);path([[0,-11],[len-4,-9],[len,9],[0,12]],COAT,5);circ(len+4,1,9,SKIN,4);x.restore()};
 if(!climbing){arm(-1,Math.PI/2+0.25+Math.sin(P.phase)*0.3*P.w);if(P.torch)arm(1,P.arm);else arm(1,Math.PI/2-0.25-Math.sin(P.phase)*0.3*P.w)}
 // coat back
 path([[-34,-182],[34,-182],[46,-96],[40,-88],[-40,-88],[-46,-96]],COAT);path([[8,-182],[34,-182],[46,-96],[40,-88],[16,-88]],COATD,0);
 path([[-34,-182],[34,-182],[46,-96],[40,-88],[-40,-88],[-46,-96]],null);line(0,-150,0,-90,3);
 // backpack
 path([[-38,-178],[38,-178],[42,-104],[-42,-104]],PACK);path([[-30,-150],[30,-150],[30,-112],[-30,-112]],PACKD,4);path([[-38,-178],[38,-178],[36,-152],[-36,-152]],'#8a6848',4);
 ell(0,-186,22,10,'#4a6fa5',4);circ(0,-164,4,'#c9a227',2);
 // head from behind
 circ(0,-232,50,SKIN);ell(-50,-222,7,10,SKIN,4);ell(50,-222,7,10,SKIN,4);
 path([[-50,-250],[-48,-208],[-30,-196,0,-194],[30,-196,48,-208],[50,-250]],HAIR,4);
 path([[-52,-246],[-46,-280,-10,-288],[30,-290,48,-268],[54,-246],[0,-240]],BEAN,5);path([[-54,-252],[54,-252],[56,-238],[-56,-238]],BEAND,5);circ(0,-292+Math.sin(P.t*3)*0.8,10,'#e74c3c',4);
  if(P.mode==='hit'){const sw=P.swing||0;arm(-1,-Math.PI/2-0.45,82);x.save();x.translate(32,-174);x.rotate(-Math.PI/2+0.7-sw*0.6);path([[0,-11],[66,-9],[70,9],[0,12]],COAT,5);path([[66,-8],[160,-14],[162,2],[66,8]],'#7d7f82',4);circ(70,1,10,SKIN,4);x.restore()}
 else if(climbing){const c=P.climb*Math.PI;const uL=Math.max(0,Math.sin(c+Math.PI)),uR=Math.max(0,Math.sin(c));
  arm(-1,-Math.PI/2-0.55+uL*0.15,78+uL*26);arm(1,-Math.PI/2+0.55-uR*0.15,78+uR*26)}
 x.restore();
 const ax=32+Math.cos(P.arm)*98,ay=-174+Math.sin(P.arm)*98;return {tx:X+ax*s,ty:Y+(ay+bob)*s,ang:P.arm};
}
// walk helper: feet don't slide — phase comes from distance travelled
const STRIDE=130; // px per full leg cycle at scale 1
function travel(lt,t0,t1,a,b){const d=t1-t0,k=clamp((lt-t0)/d,0,1);
 const acc=0.25;let e;if(k<acc)e=k*k/(2*acc*(1-acc));else if(k>1-acc)e=1-(1-k)*(1-k)/(2*acc*(1-acc));else e=(k-acc/2)/(1-acc);
 const xpos=lerp(a,b,e),dist=Math.abs(xpos-a);const spd=clamp(Math.min(lt-t0,t1-lt)/0.35,0,1);
 return {x:xpos,phase:dist/STRIDE*Math.PI*2,w:spd,dir:b>=a?1:-1,moving:k>0&&k<1}}
