/* Rook Survives – Episode 4: 60 Days Stranded in a Desert Ghost Town (Copperbell)
   Rules: side view for every walk (walker / rookSide), back view for climbing / walking away / watching the mesa,
   front view only standing / sitting / lying. Every scene shows a real survival task; SURVIVAL TIP cards + HOW TO panels
   come from script.py (engine tipsFor / stepsFor). Humor: light (Pebble only). Mystery clues are shown on screen (fair play):
   Pebble carries the sock in the background (thief), cat eyes in the dark, flashes switch from single to groups of three after day 30. */
window.TIP_ICON='☀';
const C_=(z,cx,cy,cut)=>({z,cx,cy,cut});
const SC={};
const S=1.05,BY=600;
const blinkAt=(lt,seed=0)=>hash(Math.floor(lt*2.3)+seed)>0.93;
const dur=(id,k)=>{const s=TL.scenes.find(q=>q.id===id);return s.lines[clamp(k,0,s.lines.length-1)].dur};
const pk=(v,a,b)=>clamp((v-a)/(b-a),0,1);
const pan=(id,k,z,x0,x1,cy)=>(ltl)=>C_(z,lerp(x0,x1,ease(ltl/dur(id,k))),cy,true);
/* ---------- supplies: water = bottles (2), food = bars (cereal, then the writer's energy bars), temp = °C ---------- */
function H(d,o={}){let food;
 if(d<=1)food=4;else if(d<=3)food=3;else if(d<=5)food=2;else if(d===6)food=8;else if(d<=8)food=7;else if(d<=20)food=Math.max(0.5,6-(d-9)*0.5);else if(d<24)food=0;else if(d<28)food=3-(d-24)*0.5;else if(d<30)food=1;else if(d<44)food=0.5;else food=0;
 return Object.assign({day:d,water:d===1?1:2,food,foodIcon:'bar',temp:o.night?14:o.dusk?31:44},o,{night:undefined,dusk:undefined})}
/* ---------- overlays (screen space) ---------- */
function label(t_,X,Y,a=1,bgc='#ffd23f',fg='#000',size=40){if(a<=0)return;O.setTransform(1,0,0,1,0,0);O.save();O.globalAlpha=clamp(a,0,1);O.font=`900 ${size}px "DejaVu Sans"`;const w=O.measureText(t_).width+44;
 O.fillStyle=bgc;O.beginPath();O.roundRect(X-w/2,Y-size-12,w,size+30,14);O.fill();O.lineWidth=5;O.strokeStyle='#000';O.stroke();O.fillStyle=fg;O.textAlign='center';O.fillText(t_,X,Y);O.restore()}
function bigNote(lines_,k,col='#c0392b',size=92,shaky=0){if(lines_.length>2)size=Math.min(size,74);const gap=size+34,bh=lines_.length*gap+110,top=-bh/2;O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(0,0,0,${0.55*clamp(k/0.3,0,1)})`;O.fillRect(0,0,1920,1080);O.save();O.translate(960,470);O.rotate(-0.03);
 const a=ease(k/0.4);O.scale(0.8+0.2*a,0.8+0.2*a);O.globalAlpha=a;O.fillStyle='#fff3c4';O.fillRect(-640,top,1280,bh);O.lineWidth=6;O.strokeStyle='#000';O.strokeRect(-640,top,1280,bh);O.restore();
 lines_.forEach((l,i)=>{const jit=shaky?Math.sin(i*7+k*0)*4:0;scrawl(l,400,470+top+70+size*0.75+i*gap+jit,size,col,-0.03+(shaky?Math.sin(i*3.1)*0.03:0),(k-0.4-i*0.9)/1.1)})}
function iconRow(list,X,Y,step,k,s=1.3){O.setTransform(1,0,0,1,0,0);list.forEach((ty,i)=>{const a=clamp((k-i*0.12)/0.25,0,1);if(a>0)icon(ty,X+i*step,Y,s*a)})}
function rewindFx(k){O.setTransform(1,0,0,1,0,0);for(let i=0;i<14;i++){const yy=hash(i+Math.floor(k*60))*1080;O.fillStyle=`rgba(255,255,255,${0.25*k})`;O.fillRect(0,yy,1920,3+hash(i)*10)}
 O.fillStyle=`rgba(255,255,255,${0.6*k*k})`;O.fillRect(0,0,1920,1080);O.font='900 60px "DejaVu Sans"';O.textAlign='center';O.fillStyle=`rgba(0,0,0,${k})`;O.fillText('◀◀  DAY 1',960,560)}
function tint(col,a){O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(${col},${a})`;O.fillRect(0,0,1920,1080)}
function morse(seq,k,X=960,Y=250){O.setTransform(1,0,0,1,0,0);O.save();let xx=X-((seq.length-1)*70)/2;seq.forEach((c,i)=>{const a=clamp((k-i*0.35)/0.2,0,1);if(a<=0)return;O.globalAlpha=a;O.fillStyle='#ffd23f';O.strokeStyle='#000';O.lineWidth=6;
 O.beginPath();if(c==='.')O.arc(xx+i*70,Y,16,0,7);else O.roundRect(xx+i*70-30,Y-12,60,24,10);O.fill();O.stroke()});O.restore()}
/* ---------- props (world coords, ctx x) ---------- */
function scarf(X,Y,s,mask=false,side=false){const o=side?4:0;x.save();x.translate(X,Y);x.scale(s,s);
 path([[-30+o,-190],[30+o,-190],[34+o,-176],[-34+o,-176]],'#b8322a',4);if(mask)path([[-44+o,-214],[44+o,-214],[40+o,-188],[0+o,-176],[-40+o,-188]],'#c8423a',4);
 if(!side){path([[18,-182],[38,-150],[26,-146],[12,-178]],'#b8322a',3)}x.restore()}
function writer(X,Y,s,o={}){o=Object.assign({lie:0,sit:0,splint:0,t:0,look:0},o);x.save();x.translate(X,Y);if(o.lie)x.rotate(-Math.PI/2*o.lie);x.scale(s,s);
 if(!o.lie)ell(0,4,60,11,'rgba(0,0,0,.3)',0);const br=Math.sin(o.t*1.6)*1.5;
 // legs + boots (right leg = swollen ankle, splint)
 line(-14,-96,-16,-14,9,'#3a3028');line(14,-96,18,-14,9,'#3a3028');path([[-34,-16],[-6,-16],[-4,0],[-36,0]],'#4a3020',4);path([[6,-16],[36,-16],[40,0],[4,0]],'#4a3020',4);
 if(o.splint){[[4],[32]].forEach(([a])=>path([[a-4,-92],[a+2,-92],[a+2,4],[a-4,4]],'#c9a27a',3));path([[2,-70],[36,-70],[36,-60],[2,-60]],'#e8e2d0',2);path([[2,-30],[36,-30],[36,-20],[2,-20]],'#e8e2d0',2)}
 else ell(18,-22,13,9,'#c98a7a',3);
 // long coat
 path([[-40,-190+br],[40,-190+br],[54,-60],[30,-54],[-30,-54],[-54,-60]],'#6b4a2a',5);line(0,-186,0,-58,3,'rgba(0,0,0,.35)');path([[-20,-190],[20,-190],[10,-150],[-10,-150]],'#5a3c22',3);
 path([[-40,-186],[-60,-130],[-58,-96],[-46,-96],[-42,-130]],'#6b4a2a',5);circ(-52,-90,9,'#e8c9a8',4);
 path([[40,-186],[60,-130],[58,-96],[46,-96],[42,-130]],'#6b4a2a',5);circ(52,-90,9,'#e8c9a8',4);
 // head under a wide hat, scarf over the face
 circ(0,-236+br,44,'#e8c9a8');path([[-40,-226],[40,-226],[36,-196],[0,-184],[-36,-196]],'#7a2a2a',4);path([[-30,-200],[30,-200]],null,0);
 ell(0,-262+br,86,16,'#4a3524',5);path([[-44,-262],[-38,-306],[38,-306],[44,-262]],'#4a3524',5);path([[-42,-276],[42,-276],[42,-266],[-42,-266]],'#2a1c12',0);
 x.fillStyle='rgba(0,0,0,.45)';x.beginPath();x.ellipse(0,-246,40,12,0,0,7);x.fill();circ(-14+o.look,-238,2.6,'#fff',0);circ(14+o.look,-238,2.6,'#fff',0);
 x.restore()}
function jeep(X,Y,s=1,t=0,steam=0,move=0){x.save();x.translate(X,Y+(move?Math.sin(t*20)*1.5:0));x.scale(s,s);
 path([[-170,-40],[170,-40],[176,-100],[60,-104],[30,-150],[-120,-150],[-150,-104],[-176,-100]],'#6d7f4a',5);path([[-110,-140],[20,-140],[42,-104],[-136,-104]],'#bfe0ea',4);line(-46,-140,-46,-104,4);
 path([[100,-100],[176,-100],[174,-70],[100,-74]],'#5b6b3c',3);path([[-176,-80],[-150,-80],[-150,-50],[-176,-50]],'#3a3a3a',3);circ(170,-82,8,'#ffe08a',3);
 for(const wx of [-110,110]){x.save();x.translate(wx,-36);x.rotate(t*move*6);circ(0,0,38,'#222',5);circ(0,0,16,'#888',4);line(-14,0,14,0,3,'#555');line(0,-14,0,14,3,'#555');x.restore()}x.restore();
 if(steam>0)smoke(X+140*s,Y-100*s,t*1.6,steam,'240,240,240',260)}
function driver(X,Y){x.save();x.translate(X,Y);x.beginPath();x.rect(-110,-140,152,36);x.clip();circ(-40,-116,17,'#f6f1e6',3);path([[-58,-124],[-22,-124],[-26,-142],[-54,-142]],'#2e8b57',3);circ(-46,-118,5,null,2);circ(-34,-118,5,null,2);x.restore()}
function scarfLie(X,Y,s,k){x.save();x.translate(X,Y+12);x.rotate(-Math.PI/2);x.translate(0,(1-k)*40);scarf(0,0,s,k>0.5);x.restore()}
function envelope(X,Y,s=1,open=0){x.save();x.translate(X,Y);x.scale(s,s);path([[-50,-32],[50,-32],[50,32],[-50,32]],'#f3ead2',4);path([[-50,-32],[0,4],[50,-32]],null,3);if(open)path([[-40,-30],[40,-30],[40,-80*open],[-40,-80*open]],'#fffbe8',3);x.restore()}
function phoneP(X,Y,s=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-12,-22],[12,-22],[12,22],[-12,22]],'#222',3);path([[-9,-17],[9,-17],[9,15],[-9,15]],'#5dade2',0);x.restore()}
function scorpion(X,Y,t,s=1,dir=1){x.save();x.translate(X,Y);x.scale(s*dir,s);const w=Math.sin(t*12)*3;
 for(let k=0;k<4;k++){line(-8+k*8,-4,-18+k*10,6+((k+Math.floor(t*10))%2)*3,2,'#3a2410');line(-8+k*8,-4,-2+k*10,8,2,'#3a2410')}
 ell(0,-6,18,8,'#6b3a1a',3);circ(20,-6,6,'#6b3a1a',3);line(24,-6,40,-16,4,'#6b3a1a');line(24,-6,40,4,4,'#6b3a1a');ell(42,-18,6,4,'#6b3a1a',2);ell(42,6,6,4,'#6b3a1a',2);
 x.beginPath();x.moveTo(-16,-8);x.quadraticCurveTo(-40,-30,-30,-50+w);x.quadraticCurveTo(-18,-58+w,-12,-44+w);x.lineWidth=6;x.strokeStyle='#6b3a1a';x.stroke();x.lineWidth=2;x.strokeStyle=OL;x.stroke();x.restore()}
function snake(X,Y,t,s=1,rat=1){x.save();x.translate(X,Y);x.scale(s,s);ell(0,-8,50,16,'#9a7a4a',4);ell(0,-20,36,12,'#a8885a',4);for(let k=0;k<8;k++)circ(-36+k*10,-10,3,'#5a4022',0);
 const sw=Math.sin(t*3)*4;x.beginPath();x.moveTo(10,-26);x.quadraticCurveTo(26,-70,10+sw,-86);x.lineWidth=12;x.strokeStyle='#a8885a';x.stroke();x.lineWidth=2;x.strokeStyle=OL;x.stroke();
 ell(16+sw,-92,15,10,'#9a7a4a',3);circ(20+sw,-95,2.5,'#111',0);line(28+sw,-90,40+sw,-90+Math.sin(t*20)*2,2,'#c0392b');
 const rx=-48,ry=-30;x.save();x.translate(rx,ry);x.rotate(-0.6+Math.sin(t*40*rat)*0.12*rat);for(let k=0;k<4;k++)ell(0,-k*8,6-k*0.6,4,'#d9c08a',2);x.restore();x.restore()}
function metalBox(X,Y,s=1,open=0,t=0){x.save();x.translate(X,Y);x.scale(s,s);path([[-50,-44],[50,-44],[50,0],[-50,0]],'#7d8a96',4);line(-50,-30,50,-30,3,'#5a6672');path([[-8,-38],[8,-38],[8,-24],[-8,-24]],'#c9a227',2);
 if(open){x.save();x.translate(0,-44);x.rotate(-1.2*open);path([[-50,-14],[50,-14],[50,0],[-50,0]],'#8a97a3',4);x.restore()}else path([[-52,-56],[52,-56],[52,-44],[-52,-44]],'#8a97a3',4);x.restore();
 const g=0.5+0.5*Math.sin(t*3);x.save();x.globalCompositeOperation='lighter';x.fillStyle=`rgba(255,255,230,${0.35*g})`;x.beginPath();x.arc(X+30*s,Y-50*s,8,0,7);x.fill();x.restore()}
function potFire(X,Y,t,boil=0,fireOn=1){if(fireOn)fire(X,Y,t,0.8);x.save();x.translate(X,Y-50);line(-60,40,-40,-30,4,'#444');line(60,40,40,-30,4,'#444');line(-50,-34,50,-34,4,'#444');
 path([[-34,-30],[34,-30],[28,10],[-28,10]],'#3a3a3a',4);ell(0,-30,34,7,boil?'#8ec9e8':'#2a2a2a',3);x.restore();if(boil>0)steamP(X,Y-90,t,boil)}
function steamP(X,Y,t,a=1){for(let k=0;k<6;k++){const ph=(t*0.6+k/6)%1;x.fillStyle=`rgba(255,255,255,${(1-ph)*0.5*a})`;x.beginPath();x.arc(X+Math.sin(ph*6+k)*12,Y-ph*110,8+ph*20,0,7);x.fill()}}
function bucketP(X,Y,s=1,fill=0,col='rgba(150,110,60,.95)'){x.save();x.translate(X,Y);x.scale(s,s);path([[-22,-40],[22,-40],[17,0],[-17,0]],'#7d858f',4);if(fill>0){x.fillStyle=col;x.fillRect(-19,-38+36*(1-fill),38,36*fill)}x.beginPath();x.arc(0,-40,22,Math.PI,0);x.lineWidth=3;x.strokeStyle=OL;x.stroke();x.restore()}
function stoneLine(x0,y0,x1,y1,k=1){const n=Math.floor(12*k);for(let i=0;i<n;i++){const u=i/11;ell(lerp(x0,x1,u),lerp(y0,y1,u),9-u*3,5-u*1.5,'#d8d0c0',2)}}
function solarStill(X,Y,stage,t,cup=0){// stage 0..5: hole, cup, leaves, tarp, stone
 if(stage>0){ell(X,Y,110,24,'#7a5a3a',4);ell(X,Y+4,96,18,'#5a3d24',0)}
 if(stage>1){path([[X-12,Y-6],[X+12,Y-6],[X+10,Y+12],[X-10,Y+12]],'#9aa3ad',3);if(cup>0){x.fillStyle='rgba(120,190,235,.9)';x.fillRect(X-9,Y+10-14*cup,18,14*cup)}}
 if(stage>2)for(let k=0;k<10;k++){const a=k/10*6.28;ell(X+Math.cos(a)*70,Y+Math.sin(a)*12,12,6,'#5d9a52',2,a)}
 if(stage>3){x.beginPath();x.moveTo(X-115,Y);x.quadraticCurveTo(X,Y+(stage>4?30:6),X+115,Y);x.lineTo(X+115,Y-4);x.quadraticCurveTo(X,Y-12,X-115,Y-4);x.closePath();x.fillStyle='rgba(220,235,245,.75)';x.fill();x.lineWidth=3;x.strokeStyle=OL;x.stroke();
  for(let k=0;k<5;k++)ell(X-120+k*60,Y-2,22,8,'#d9b98a',2)}
 if(stage>4){circ(X,Y+18,7,'#8a8a8a',3);for(let k=0;k<4;k++){const ph=(t*0.8+k/4)%1;circ(X-60+k*40+ph*(40-k*20)*0.5,Y+6+ph*10,2.5,`rgba(160,210,240,${1-ph})`,0)}}}
function sticksTongs(X,Y,a=0){x.save();x.translate(X,Y);x.rotate(a);line(0,0,70,-8,5,'#8a6a4a');line(0,6,70,4,5,'#8a6a4a');x.restore()}
function fruit(X,Y,peeled=0){ell(X,Y,9,12,peeled?'#e85a8a':'#c2185b',3)}
function plane(X,Y,s=1,roll=0){x.save();x.translate(X,Y);x.rotate(roll);x.scale(s,s);path([[-60,-6],[50,-8],[66,0],[50,8],[-60,6]],'#f2ede3',4);path([[-10,-6],[12,-6],[0,-50],[-16,-50]],'#e8e2d0',3);path([[-10,6],[12,6],[0,50],[-16,50]],'#d8d2c0',3);
 path([[-60,-4],[-48,-4],[-58,-24],[-66,-24]],'#c63b2f',3);line(66,-12,66,12,3,'#555');path([[30,-6],[46,-6],[44,0],[30,0]],'#7fb7d6',2);x.restore()}
function heli(X,Y,t,s=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-90,-30],[60,-36],[90,-10],[80,20],[-70,20]],'#d23b2f',5);path([[20,-30],[70,-30],[86,-8],[24,-6]],'#9fd8ff',4);path([[-90,-20],[-200,-14],[-200,-2],[-90,0]],'#d23b2f',4);
 line(-60,24,-60,40,4);line(40,24,40,40,4);line(-90,40,80,40,5);line(-10,-36,-10,-56,5);const r=Math.sin(t*40)*170;line(-10-r,-58,-10+r,-58,6,'#333');x.save();x.translate(-200,-8);x.rotate(t*30);line(-24,0,24,0,4,'#333');x.restore();txt('RESCUE',-20,6,18,'#fff');x.restore()}
function notebook(X,Y,s=1,a=0){x.save();x.translate(X,Y);x.rotate(a);x.scale(s,s);path([[-34,-44],[34,-44],[34,44],[-34,44]],'#6b3a2a',4);path([[-26,-36],[30,-36],[30,40],[-26,40]],'#e8dcc0',0);line(-30,-44,-30,44,5,'#4a2418');for(let k=0;k<5;k++)line(-18,-24+k*14,24,-24+k*14,2,'rgba(0,0,0,.3)');x.restore()}
function footprints(x0,x1,Y,drag=false){for(let xx=x0,i=0;xx<x1;xx+=46,i++){const yy=Y+(i%2)*14;if(drag&&i%2){x.strokeStyle='rgba(110,70,40,.55)';x.lineWidth=7;x.beginPath();x.moveTo(xx-26,yy-2);x.quadraticCurveTo(xx-6,yy+2,xx+12,yy);x.stroke()}else{ell(xx,yy,13,6,'rgba(110,70,40,.5)',0);ell(xx+12,yy,5,4,'rgba(110,70,40,.5)',0)}}}
function curtainBed(X,Y){path([[X-130,Y-30],[X+130,Y-30],[X+140,Y],[X-140,Y]],'#8a2a3a',4);for(let k=0;k<6;k++)line(X-120+k*48,Y-28,X-126+k*48,Y-2,3,'rgba(0,0,0,.25)');path([[X-110,Y-46],[X+100,Y-42],[X+120,Y-30],[X-120,Y-30]],'#a8424a',3)}
function broom(tip,s=1){x.save();x.translate(tip.tx,tip.ty);x.rotate(tip.ang+0.6);line(0,0,0,110*s,5,'#8a6a4a');path([[-16,110*s],[16,110*s],[22,150*s],[-22,150*s]],'#d9b35e',3);x.restore()}
function sock(X,Y,s=1,a=0){x.save();x.translate(X,Y);x.rotate(a);x.scale(s,s);path([[-8,-26],[8,-26],[8,4],[24,8],[24,18],[-8,18]],'#eee',3);line(-8,-20,8,-20,3,'#c0392b');x.restore()}
function spoonP(X,Y,s=1,a=0){x.save();x.translate(X,Y);x.rotate(a);x.scale(s,s);line(-26,0,10,0,4,'#cfd6dd');ell(20,0,10,6,'#cfd6dd',3);x.restore()}
function capP(X,Y,s=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-8,-10],[8,-10],[8,6],[-8,6]],'#aab',3);x.restore()}
function mirrorHand(tip,t,on=0){x.save();x.translate(tip.tx,tip.ty);x.rotate(tip.ang);path([[2,-12],[24,-12],[24,12],[2,12]],'#aac8d8',3);x.restore();if(on>0)mirrorFlash(tip.tx,tip.ty,on,0.8)}
function beam(x0,y0,x1,y1,a){if(a<=0)return;x.save();x.globalCompositeOperation='lighter';x.strokeStyle=`rgba(255,255,220,${a*0.6})`;x.lineWidth=6;x.beginPath();x.moveTo(x0,y0);x.lineTo(x1,y1);x.stroke();x.restore()}
function tallyWall(n,X,Y){O.save();tally(n,X,Y,'#f2e6c8',0.8);O.restore()}
function knotRope(X,Y0,Y1,knots){line(X,Y0,X,Y1,4,'#cfb07a');knots.forEach(kk=>{circ(X,kk,6,'#a8864a',2)})}
/* sky flash timing on the mesa: single flash before day 30, groups of three (SOS) from day 30 */
const SOSq=(()=>{const u=0.3,seq=[1,1,1,1,1,3,3,1,3,1,3,3,1,1,1,1,1,6];let t=0;const on=[];seq.forEach((v,i)=>{if(i%2===0)on.push([t,t+v*u]);t+=v*u});return{on,len:t}})();
function flashA(t,sos){if(sos){const k=t%SOSq.len;return SOSq.on.some(([a,b])=>k>=a&&k<b)?1:0}const k=t%2.6;return k<0.25?1:0}
/* ---------- sets (world): sky → cached layer → life ---------- */
function moodFx(mood){if(mood==='dusk'||mood==='dawn'){x.save();x.globalCompositeOperation='multiply';x.fillStyle=mood==='dusk'?'rgba(255,150,110,.55)':'rgba(255,200,170,.4)';x.fillRect(-50,-50,1380,820);x.restore()}
 if(mood==='storm'){x.save();x.globalCompositeOperation='multiply';x.fillStyle='rgba(210,150,100,.7)';x.fillRect(-50,-50,1380,820);x.restore()}}
function townSet(lt,mood='day',o={}){sky(mood,lt);bg('dz_town');moodFx(mood);windmillBlades(830,322,lt*(mood==='storm'?4:0.8),1);well(WELLX,600,1,o.rope??1);
 if(o.flash)mirrorFlash(FLASH[0],FLASH[1],flashA(lt,o.sos)*(o.flashA??1),0.6);
 if(mood==='day')heat(lt,470,560,0.8);if(o.tumble!==false)tumbleweed(lt,600,mood==='storm'?420:110,3);if(mood!=='night')sandWind(lt,mood==='storm'?40:6,430,720,mood==='storm'?2:0.6)}
function desertSet(lt,mood='day',o={}){sky(mood,lt,o.sky||{});bg('dz_desert');moodFx(mood);if(o.flash)mirrorFlash(300,322,flashA(lt,o.sos)*(o.flashA??1),0.6);
 if(mood==='day'){heat(lt,440,600,o.heat??1);dustDevil(lt,900,480,160,0.35);vultures(lt,3,700,140,120)}if(mood!=='night')tumbleweed(lt,640,140,7,22)}
function roadSet(lt,mood='day'){sky(mood,lt);bg('dz_road');moodFx(mood);for(let k=0;k<6;k++){const bx=1040+k*16;x.fillStyle='rgba(120,90,60,.6)';x.fillRect(bx,476-8-hash(k)*10,12,8+hash(k)*10)}if(mood==='day')heat(lt,440,560,1);tumbleweed(lt,650,90,11,20)}
function washSet(lt,mood='day'){sky(mood,lt);bg('dz_wash');moodFx(mood);if(mood==='day'){heat(lt,420,520,0.6);vultures(lt,2,500,120,100)}flies(lt,1080,420,3);sandWind(lt,5,560,700,0.5)}
function churchSet(lt,mood='day'){sky(mood,lt);bg('dz_church');moodFx(mood);sandWind(lt,10,480,720,0.8);tumbleweed(lt,640,100,13,20);vultures(lt,2,1000,130,90)}
function saloonSet(lt,mood='day'){bg('dz_saloon');if(mood!=='night'){x.save();x.globalCompositeOperation='lighter';const g=x.createLinearGradient(820,170,640,620);g.addColorStop(0,'rgba(255,230,170,.35)');g.addColorStop(1,'rgba(255,230,170,0)');x.fillStyle=g;
 x.beginPath();x.moveTo(820,170);x.lineTo(1000,170);x.lineTo(820,620);x.lineTo(560,620);x.closePath();x.fill();x.restore();dust(lt,50,[560,180,500,420])}}
function underSet(lt){bg('dz_under');for(let k=0;k<6;k++){const xx=60+k*228;x.save();x.globalCompositeOperation='lighter';x.fillStyle='rgba(255,190,120,.10)';x.beginPath();x.moveTo(xx,0);x.lineTo(xx+8,0);x.lineTo(xx+40,560);x.lineTo(xx+10,560);x.fill();x.restore()}}
function towerSet(lt,mood='day'){sky(mood,lt,{sunX:900});vultures(lt,2,640,200,160);bg('dz_tower');bellP(640,140,Math.sin(lt*1.1)*0.06)}
function mesaSet(lt,mood='day',o={}){sky(mood,lt,o.sky||{});bg('dz_mesaTop');moodFx(mood);if(mood==='day')heat(lt,430,520,0.5);sandWind(lt,6,520,720,0.5)}
function mineSet(lt,lightA=0.3){bg('dz_mine');drip(1135,40,lt,3,2);dust(lt,30,[0,100,1280,500])}
function doorSet(lt){bg('dz_door');birds(lt,2,[0,40,1280,100]);x.save();x.translate(920,410);x.rotate(Math.sin(lt*1.3)*0.03);ell(0,0,46,30,'#4f9a52',4);x.restore()}

/* ================= COLD OPEN: day 45, the dust storm ================= */
SC.cold={shots:[C_(1.0,640,360),C_(1.15,600,380,true),C_(1.3,640,470,true),C_(1.7,310,360,true),C_(1.7,310,360,true)],
 draw(lt,li,ltl,ln){W();
  if(li<=1){const k=li<1?0:pk(ltl,0.3,dur('cold',1)+0.5);townSet(lt,li<1?'day':'storm',{tumble:true});dustWall(lt,k*0.85);
   rook(860,BY,S,{t:lt,expr:li<1?'worried':'scared',look:-4,blink:blinkAt(lt)});scarf(860,BY,S,li===1&&ltl>2);cat(990,BY,S*0.85,{dir:-1,t:lt,sit:1,grump:li===1})}
  else if(li===2){underSet(lt);rook(780,585,S,{t:lt,lie:1,expr:'scared',blink:blinkAt(lt,2)});scarfLie(780,585,S,clamp(ltl/1.2,0,1));cat(920,580,S*0.85,{dir:-1,t:lt,curl:1});sandWind(lt,30,0,560,1.2)}
  else{desertSet(lt,'storm',{flash:1,sos:1});sandWind(lt,40,200,720,2)}
  lighting(li===2?0.42:1.0,li===2?[{x:600,y:430,r:380,a:.5}]:[])},
 post(lt,li,ltl){if(li===1)brownout(clamp(ltl/dur('cold',1),0,1)*0.45);if(li===3){brownout(0.3);daysBadge(5,'DAYS WATER')}if(li===4&&ltl>dur('cold',4)-1.2)rewindFx(clamp((ltl-(dur('cold',4)-1.2))/1.0,0,1))},
 hud:(li)=>li<4?H(45,{water:2,food:0}):null};

/* ================= DAY 1: the envelope, the jeep ================= */
SC.map={shots:[C_(1.2,640,420),C_(1.3,640,420,true),pan('map',2,1.05,560,720,370),C_(1.3,620,440,true),C_(1.5,560,430,true)],
 draw(lt,li,ltl,ln){W();
  if(li<=1){doorSet(lt);envelope(470,640,1.5,li>=1?1:0);if(li<1)rook(640,640,S,{t:lt,expr:'surprised',look:-3,blink:blinkAt(lt)});else rook(640,640,S,{t:lt,armMode:'hold',expr:'worried',look:-2,blink:blinkAt(lt,1)});cat(820,640,S*0.85,{dir:-1,t:lt,sit:1})}
  else if(li===2){roadSet(lt);const jx=lerp(-200,1500,pk(ltl,0,dur('map',2)));smoke(jx-160,560,lt,0.5,'225,200,160',140);jeep(jx,600,1,lt,0,1);driver(jx-20,600)}
  else{roadSet(lt);jeep(760,600,1,lt,li===3?clamp(ltl/0.6,0,1):0.6,0);
   if(li===3)rook(450,BY,S,{t:lt,expr:'surprised',look:4,blink:blinkAt(lt,2)});else{const tip=rook(450,BY,S,{t:lt,armMode:'phone',arm:-1.1,expr:'worried',look:2,blink:blinkAt(lt,3)});phoneP(tip.tx,tip.ty,1.1)}cat(320,BY,S*0.85,{dir:1,t:lt,sit:1})}
  lighting(1.0)},
 post(lt,li,ltl){if(li===1)bigNote(['COPPERBELL.','WAIT FOR ME THERE.'],ltl);if(li===2)label('TOLD NOBODY',1500,220,pk(ltl,dur('map',2)-2.6,dur('map',2)-2.3),'#d6231c','#fff');
  if(li===3)label('RADIATOR CRACKED',1460,260,pk(ltl,1.5,1.8),'#d6231c','#fff');if(li===4)label('NO SIGNAL',1450,300,pk(ltl,0.3,0.6),'#fff','#d6231c')},
 hud:(li)=>li>=2?H(1,{water:2}):null};

/* ================= DAY 1: stay or go ================= */
function townFar(){for(let k=0;k<7;k++){const bx=1180+k*18,bh=10+hash(k)*14;x.fillStyle='#7a5a3c';x.fillRect(bx,476-bh,15,bh)}line(1300,476,1302,440,3,'#6a5a4a')}
function rockArrow(X,Y,k){const pts=[];for(let i=0;i<9;i++)pts.push([X-160+i*36,Y]);pts.push([X+110,Y-26],[X+140,Y-50],[X+110,Y+26],[X+140,Y+50]);pts.slice(0,Math.floor(pts.length*k)).forEach(([a,b])=>ell(a,b,12,7,'#d8d0c0',2))}
SC.arrive={shots:[C_(1.0,640,360),C_(1.3,600,430,true),C_(1.0,640,360,true),C_(1.15,560,450,true),pan('arrive',4,1.1,420,860,420)],
 draw(lt,li,ltl,ln){W();const dusk=li>=3;roadSet(lt,dusk?'dusk':'day');townFar();jeep(820,600,1,lt,li<3?0.25:0.1,0);
  if(li<=2){rook(540,BY,S,{t:lt,armMode:li===0?'shade':'down',arm:-2.1,expr:li===2?'worried':'calm',look:li===0?5:0,blink:blinkAt(lt)});scarf(540,BY,S);cat(420,BY,S*0.85,{dir:1,t:lt,sit:1})}
  else if(li===3){const k=pk(ltl,1.2,dur('arrive',3)-0.5);rockArrow(820,650,k);rook(700+k*200,BY,S,{t:lt,sit:k<0.05?1:0,armMode:'reach',arm:0.9,expr:'determined',look:4,blink:blinkAt(lt,4)});scarf(700+k*200,BY,S);envelope(800,505,0.5);cat(400,BY,S*0.85,{dir:1,t:lt,curl:1})}
  else{rockArrow(820,650,1);const w=walker(lt,ln(4)+0.4,ln(4)+dur('arrive',4)-0.6,620,1180,BY,S,{side:{expr:'determined'},stayside:true});const cx=w.x-120;cat(cx,BY,S*0.85,{dir:1,t:lt,w:1,phase:lt*9})}
  lighting(1.0)},
 post(lt,li,ltl){if(li===0)label('44°C',1500,260,pk(ltl,0.8,1.1),'#d6231c','#fff',56);if(li===1)label('A CAR IS EASIER TO FIND',700,240,pk(ltl,1.2,1.5));
  if(li===4)iconRow(['water','water','bar','bar','bar','bar','radio'],520,230,130,ltl-2.5,1.2)},
 choice:(li,ltl)=>li===2?{opts:['STAY WITH THE JEEP','WALK TO THE TOWN'],k:ltl,y:200}:null,
 hud:(li)=>H(1,{water:2,dusk:li>=3})};

/* ================= DAY 2: the well, safe water ================= */
SC.well={shots:[pan('well',0,1.15,300,980,370),C_(1.6,WELLX,420,true),C_(1.5,WELLX+40,420,true),C_(1.3,800,450,true),C_(1.7,WELLX,420,true),C_(1.45,700,470,true)],
 draw(lt,li,ltl,ln){W();
  if(li===0){townSet(lt,'day');const w=walker(lt,ln(0)+1.0,ln(0)+dur('well',0)-0.8,120,WELLX+120,BY+20,S,{side:{expr:'calm'},front:{expr:'surprised',look:-3}});cat(w.x-110,BY+20,S*0.85,{dir:1,t:lt,w:w.moving?1:0,phase:lt*9})}
  else if(li===1){townSet(lt,'day',{tumble:false});const sF=pk(ltl,0.8,2.6);if(sF>0&&sF<1)circ(WELLX,470+sF*120,6,'#8a8a8a',3);rook(WELLX+120,BY+20,S,{t:lt,expr:ltl>3?'happy':'surprised',look:-5,tilt:0.1,blink:blinkAt(lt,1)});scarf(WELLX+120,BY+20,S)}
  else if(li===2){const up=pk(ltl,0.5,dur('well',2)-1.5);townSet(lt,'day',{rope:1.2-up*0.9,tumble:false});bucketP(WELLX,600-60-170*(1-up)+40,0.9,up>0.95?0.9:0.9);
   rook(WELLX+120,BY+20,S,{t:lt,armMode:'up',expr:up>0.95?'worried':'determined',look:-4,blink:blinkAt(lt,2)});scarf(WELLX+120,BY+20,S)}
  else if(li===3){townSet(lt,'day',{tumble:false});const k=ltl/dur('well',3);bucketP(800,BY+10,1,0.8);potFire(1000,BY+10,lt,k>0.6?1:0,k>0.45);
   const tip=rook(880,BY+20,S,{t:lt,armMode:k<0.45?'pour':'down',arm:-0.3,expr:'determined',look:3,blink:blinkAt(lt,3)});scarf(880,BY+20,S);if(k>0.2&&k<0.45){path([[930,470],[990,470],[984,520],[936,520]],'#e8e2d0',3);line(960,520,980,BY-60,4,'rgba(150,110,60,.8)')}}
  else if(li===4){townSet(lt,'day',{tumble:false});rook(WELLX+110,BY+20,S,{t:lt,armMode:'reach',arm:-2.4,expr:'determined',look:-4,blink:blinkAt(lt,4)});scarf(WELLX+110,BY+20,S)}
  else{townSet(lt,'day');for(let k=0;k<6;k++)ell(780+k*8,BY+18,6,3,'rgba(150,110,60,.4)',0);cat(800,BY+20,S*0.9,{dir:-1,t:lt,w:Math.sin(lt*8)>0?0.6:0,phase:lt*14});rook(560,BY+20,S,{t:lt,expr:'laugh',look:4,blink:blinkAt(lt,5)});scarf(560,BY+20,S)}
  lighting(1.0)},
 post(lt,li,ltl){if(li===1)label('2 SECONDS = WATER!',1300,300,pk(ltl,3.0,3.3));if(li===2&&ltl>dur('well',2)-1.6)label('BROWN WATER',1300,300,1,'#d6231c','#fff');
  if(li===4)label('KNOT = WATER LINE',1250,300,pk(ltl,1.0,1.3))},
 hud:()=>H(2)};

/* ================= DAY 3: the heat mistake ================= */
SC.heat={shots:[C_(1.2,520,430),pan('heat',1,1.1,300,900,400),C_(1.55,640,440,true),C_(1.3,330,460,true),C_(1.15,500,420,true),C_(1.4,340,460,true)],
 draw(lt,li,ltl,ln){W();const sunX=li<=2?lerp(900,700,pk(ltl,0,6)):li===3?lerp(700,300,ltl/dur('heat',3)):1000;
  desertSet(lt,'day',{heat:li===2?2.5:1.2,sky:{sunX,sunY:li===3?lerp(90,400,ltl/dur('heat',3)):90}});
  if(li===0){const tip=rook(520,BY,S,{t:lt,armMode:'hold',expr:'determined',look:3,blink:blinkAt(lt)});scarf(520,BY,S);cat(380,BY,S*0.85,{dir:1,t:lt,sit:1})}
  else if(li===1){walker(lt,ln(1)+0.3,ln(1)+dur('heat',1)-0.3,140,1060,BY,S,{side:{expr:'worried'},stayside:true})}
  else if(li===2){const wob=Math.sin(lt*2.2)*0.12;rook(640,BY,S,{t:lt,expr:'sad',tilt:wob,look:Math.sin(lt*1.5)*3,blink:blinkAt(lt,2)});scarf(640,BY,S);for(let k=0;k<3;k++){const ph=(lt*1.2+k/3)%1;circ(600+k*40,BY-260+ph*40,4,`rgba(150,200,240,${1-ph})`,0)}}
  else{rook(300,BY,S,{t:lt,sit:1,drop:80,expr:li===5?'worried':'calm',look:2,blink:blinkAt(lt,3)});scarf(300,BY,S,false);path([[262,BY-196],[338,BY-196],[330,BY-180],[270,BY-180]],'#7fb7d6',3);
   x.save();x.globalAlpha=0.35;x.fillStyle='#000';x.beginPath();x.ellipse(220,BY+5,180,30,0,0,7);x.fill();x.restore();icon('water',420,BY-30,0.9,x,true);icon('water',460,BY-30,0.9,x,true);cat(150,BY,S*0.85,{dir:1,t:lt,curl:1})}
  lighting(1.0)},
 post(lt,li,ltl){if(li===0)label('80 KM TO THE ROAD',1300,260,pk(ltl,1.5,1.8));if(li===2)tint('255,240,200',0.18+0.1*Math.sin(lt*3));
  if(li===5){label('NEED: 4+ LITRES / DAY',1300,260,pk(ltl,0.5,0.8),'#d6231c','#fff');label('CAN CARRY: 2',1300,370,pk(ltl,2.0,2.3),'#fff')}},
 hud:()=>H(3,{water:1})};

/* ================= DAY 4: the scorpion ================= */
SC.boots={shots:[C_(1.4,360,470),C_(1.75,330,500,true),C_(1.2,420,440,true),C_(1.5,380,480,true)],
 draw(lt,li,ltl,ln){W();townSet(lt,'dawn',{tumble:false});
  const shake=li===1?Math.sin(ltl*30)*0.3*pk(ltl,0.3,1.2)*(1-pk(ltl,1.8,2.2)):0;
  const tip=rook(300,BY+20,S,{t:lt,sit:1,drop:80,armMode:'boot',arm:li===1?-0.8+shake:0.4,expr:li===0?'surprised':li===1?'scared':li===3?'happy':'calm',look:3,blink:blinkAt(lt)});scarf(300,BY+20,S);
  path([[tip.tx-10,tip.ty-26],[tip.tx+14,tip.ty-26],[tip.tx+14,tip.ty+8],[tip.tx+34,tip.ty+12],[tip.tx+34,tip.ty+24],[tip.tx-10,tip.ty+24]],'#5b4129',3);
  if(li>=1){const k=pk(ltl,1.5,dur('boots',1));if(li===1&&k>0)scorpion(lerp(tip.tx+10,520,k),lerp(tip.ty+20,BY+18,Math.min(1,k*3)),lt,0.9,1);if(li>=2)scorpion(lerp(560,1300,pk(ltl,0,6)),BY+18,lt,0.9,1)}
  cat(470,BY+20,S*0.85,{dir:-1,t:lt,sit:1,grump:li<2,blink:blinkAt(lt,3)});if(li===3)icon('bar',430,BY-60,0.6,x,true);
  lighting(1.0)},
 post(lt,li,ltl){if(li===0&&ltl>1.2)label('HISSS!',1150,330,1,'#fff','#000',44)},
 hud:()=>H(4)};

/* ================= DAY 5: camp — never in a dry riverbed ================= */
function floodWave(lt,k){if(k<=0)return;const front=lerp(1400,-200,k);x.save();x.beginPath();x.moveTo(1400,560);x.lineTo(front,600);for(let xx=front;xx<1400;xx+=30)x.lineTo(xx,600-40-Math.sin(xx*0.05+lt*6)*12);x.lineTo(1400,720);x.lineTo(front,720);x.closePath();
 x.fillStyle='rgba(120,90,60,.92)';x.fill();x.lineWidth=4;x.strokeStyle='rgba(240,230,210,.8)';x.stroke();for(let k2=0;k2<8;k2++)ell(front+20+k2*40,600-48-Math.sin(k2+lt*8)*8,16,6,'rgba(255,255,255,.6)',0);x.restore()}
SC.saloon={shots:[C_(1.1,640,400),C_(1.1,640,420,true),C_(1.2,640,420,true),C_(1.4,900,470,true)],
 draw(lt,li,ltl,ln){W();
  if(li===0){washSet(lt);const w=walker(lt,ln(0)+0.5,ln(0)+3.5,200,560,640,S,{side:{expr:'happy'},front:{expr:'happy',look:2}});if(ltl>4)ell(600,650,90,10,'rgba(0,0,0,.1)',0);cat(w.x-120,640,S*0.85,{dir:1,t:lt,sit:ltl>4?1:0,w:w.moving?1:0,phase:lt*9})}
  else if(li===1){washSet(lt);floodWave(lt,pk(ltl,0.3,dur('saloon',1)-0.5)*0.7);rook(380,640,S,{t:lt,expr:'scared',look:5,blink:blinkAt(lt,1)});scarf(380,640,S)}
  else if(li===2){saloonSet(lt);const tip=rook(640+Math.sin(ltl*1.4)*80,BY,S,{t:lt,armMode:'broom',arm:1.0+Math.sin(ltl*6)*0.25,expr:'determined',look:Math.sin(ltl)*4,blink:blinkAt(lt,2)});broom(tip,1);dust(lt,40,[400,450,500,150]);cat(1000,BY,S*0.85,{dir:-1,t:lt,sit:1})}
  else{saloonSet(lt,'night');curtainBed(900,BY+10);rook(1000,BY-26,S,{t:lt,lie:1,expr:'sleep',blink:true});cat(900,BY-96,S*0.75,{dir:1,t:lt,curl:1})}
  lighting(li===3?0.32:1.0,li===3?[{x:910,y:280,r:300,a:.6,col:'170,190,255'},{x:880,y:520,r:340,a:.45}]:[])},
 post(lt,li,ltl){if(li===1)label('FLASH FLOOD',560,300,pk(ltl,1.0,1.3),'#d6231c','#fff',48);if(li===2)label('THICK WALLS = COOL',1250,250,pk(ltl,1.0,1.3))},
 hud:(li)=>H(5,{night:li===3})};

/* ================= DAY 6: the first box ================= */
SC.cache={shots:[C_(1.2,700,430),C_(1.55,780,460,true),C_(1.3,760,440,true),C_(1.0,640,360,true)],
 draw(lt,li,ltl,ln){W();churchSet(lt);const open=li>=1?pk(ltl+(li>1?9:0),0.3,1.2):0;metalBox(800,BY,1,open,lt);
  if(li===0){const w=walker(lt,ln(0)+0.4,ln(0)+3.6,120,660,BY,S,{side:{expr:'calm'},front:{expr:'surprised',look:4}});cat(w.x-110,BY,S*0.85,{dir:1,t:lt,w:w.moving?1:0,phase:lt*9})}
  else{const look=li===3?Math.sin(lt*1.6)*5:3;rook(680,BY,S,{t:lt,armMode:li===1?'reach':'hold',arm:0.6,expr:li===1?'surprised':li===3?'worried':'calm',look,blink:blinkAt(lt,1)});scarf(680,BY,S);cat(560,BY,S*0.85,{dir:1,t:lt,sit:1})}
  lighting(1.0)},
 post(lt,li,ltl){if(li===1)iconRow(['bar','bar','bar','bar','bar','bar'],1100,260,110,ltl-1.0,1.1);if(li===1&&ltl>3)label('+ MATCHES + A MIRROR',1380,400,pk(ltl,3,3.3),'#fff');
  if(li===2)bigNote(['WATER IS GOLD.',"DON'T WASTE A DROP."],ltl)},
 hud:()=>H(6)};

/* ================= DAY 7–8: the solar still ================= */
SC.still={shots:[C_(1.55,WELLX,430),C_(1.35,880,460,true),C_(1.35,880,460),C_(1.75,900,500,true),C_(1.15,1000,420,true)],
 draw(lt,li,ltl,ln){W();
  if(li===0){townSet(lt,'day',{tumble:false});rook(WELLX+120,BY+20,S,{t:lt,expr:'worried',look:-4,blink:blinkAt(lt)});scarf(WELLX+120,BY+20,S)}
  else{washSet(lt);const prog=li===1?pk(ltl,0,dur('still',1))*3:li===2?3+pk(ltl,0,dur('still',2)*0.6)*2:5;solarStill(940,650,Math.floor(prog)+(li>=3?0:0),lt,li>=3?0.25:0);
   if(li<=2){const dig=li===1&&ltl<3;rook(1080,640,S,{t:lt,armMode:dig?'hit':'reach',arm:0.9+Math.sin(lt*8)*0.2*(dig?1:0),expr:'determined',look:-3,blink:blinkAt(lt,2)});scarf(1080,640,S)}
   else{rook(1060,640,S,{t:lt,armMode:'reach',arm:0.7,expr:li===3?'sad':'worried',look:-4,blink:blinkAt(lt,3)});scarf(1060,640,S);cat(820,640,S*0.85,{dir:1,t:lt,sit:1})}}
  lighting(1.0)},
 post(lt,li,ltl){if(li===0)label('DRY BY DAY 50',1300,280,pk(ltl,3.0,3.3),'#d6231c','#fff',50);if(li===3)label('A FEW SIPS',700,280,pk(ltl,2.6,2.9),'#fff')},
 hud:(li)=>H(li>=3?8:7)};

/* ================= DAY 9–14: desert food ================= */
SC.cactus={shots:[C_(1.4,640,460),C_(1.5,330,440,true),C_(1.35,960,450,true),C_(1.3,1000,420,true),C_(1.2,520,440,true),C_(1.45,520,470,true)],
 draw(lt,li,ltl,ln){W();washSet(lt);
  if(li===0){rook(640,640,S,{t:lt,sit:1,drop:80,armMode:'choc',arm:0.6,expr:'sad',look:2,blink:blinkAt(lt)});scarf(640,640,S);cat(780,640,S*0.85,{dir:-1,t:lt,sit:1})}
  else if(li===1){rook(470,640,S,{t:lt,armMode:'reach',arm:-0.5,expr:'happy',look:-4,blink:blinkAt(lt,1)});scarf(470,640,S)}
  else if(li===2){fire(940,650,lt,0.8);const k=(ltl/1.5)%1;const tip=rook(1060,640,S,{t:lt,armMode:'tongs',arm:2.5,expr:'determined',look:-4,blink:blinkAt(lt,2)});sticksTongs(tip.tx,tip.ty,Math.PI-0.15);fruit(tip.tx-64,tip.ty+8,k>0.5);if(k>0.3)sparks(940,610,lt,6)}
  else if(li===3){const tip=rook(1000,640,S,{t:lt,armMode:'up',expr:'calm',look:3,blink:blinkAt(lt,3)});for(let k=0;k<4;k++)path([[1110+k*8,610],[1124+k*8,610],[1124+k*8,624],[1110+k*8,624]],'#d9b35e',2);
   ell(1130,640,30,10,'#9a8a7a',3);circ(1130+Math.sin(lt*5)*10,628,12,'#b0a090',3)}
  else if(li===4){const tip=rook(300,640,S,{t:lt,armMode:'reach',arm:-0.3,expr:'calm',look:2,blink:blinkAt(lt,4)});scarf(300,640,S);fruit(tip.tx,tip.ty,1)}
  else{lizard(760+Math.sin(lt)*40,646,lt,1.1,-1);cat(680,640,S*0.85,{dir:1,t:lt,sit:Math.floor(lt*1.5)%3===0?1:0,w:0.6,phase:lt*10});rook(460,640,S,{t:lt,expr:'laugh',look:4,blink:blinkAt(lt,5)});scarf(460,640,S)}
  lighting(1.0)},
 post(lt,li,ltl){if(li===0)label('½ BAR A DAY',1300,280,pk(ltl,2.5,2.8));if(li===1)label('PRICKLY PEAR: SAFE',1300,280,pk(ltl,3,3.3),'#27ae60','#fff')},
 hud:(li)=>H(li===5?14:9)};

/* ================= DAY 15–19: routine ================= */
SC.routine={shots:[C_(1.3,WELLX+80,440),C_(1.15,700,420,true),C_(1.0,640,360,true),C_(1.5,WELLX,420,true)],
 draw(lt,li,ltl,ln){W();
  if(li===0){townSet(lt,'dawn');const k=ltl/dur('routine',0);potFire(760,BY+20,lt,k>0.5?1:0,1);rook(WELLX+120,BY+20,S,{t:lt,armMode:k<0.5?'up':'down',expr:'calm',look:-3,blink:blinkAt(lt)});scarf(WELLX+120,BY+20,S);cat(900,BY+20,S*0.85,{dir:-1,t:lt,curl:1})}
  else if(li===1){townSet(lt,'dusk',{flash:0});fire(760,BY+20,lt,1.6);smoke(760,BY-60,lt,0.5,'90,80,70',380);rook(600,BY+20,S,{t:lt,armMode:'reach',arm:0.4,expr:'determined',look:3,blink:blinkAt(lt,1)});scarf(600,BY+20,S);cat(480,BY+20,S*0.85,{dir:1,t:lt,sit:1})}
  else{townSet(lt,li===2?'day':'dusk');rook(WELLX+120,BY+20,S,{t:lt,expr:'worried',look:-4,blink:blinkAt(lt,2)});scarf(WELLX+120,BY+20,S)}
  lighting(li===1?0.6:1.0,li===1?[{x:760,y:520,r:460,a:.7,col:'255,170,80'}]:[])},
 post(lt,li,ltl){if(li===2){const md=montageDay(ltl,dur('routine',2),[15,17,19]);dayFlip(md.day,md.k);tallyWall(md.day,1480,700)}if(li===3)daysBadge(50,'= WELL DRY')},
 hud:(li)=>H(li===2?montageDay(0,1,[15])&&17:li<2?15:19,{dusk:li===1})};

/* ================= DAY 19 evening: the light on the mesa ================= */
SC.flash={shots:[(ltl)=>C_(lerp(1.0,1.5,ease(pk(ltl,1.2,4.5))),lerp(640,FLASH[0],ease(pk(ltl,1.2,4.5))),lerp(360,FLASH[1]+40,ease(pk(ltl,1.2,4.5))),true),C_(2.4,FLASH[0],FLASH[1]+20,true),C_(1.5,820,430,true),C_(1.0,640,360,true)],
 draw(lt,li,ltl,ln){W();townSet(lt,'dusk',{flash:1,sos:0});fire(980,BY+20,lt,1.2);rook(860,BY+20,S,{t:lt,expr:li===2?'happy':'surprised',look:-5,blink:blinkAt(lt)});scarf(860,BY+20,S);cat(740,BY+20,S*0.85,{dir:1,t:lt,sit:1});
  lighting(0.62,[{x:980,y:520,r:420,a:.7,col:'255,170,80'},{x:FLASH[0],y:FLASH[1],r:120,a:.8}])},
 choice:(li,ltl)=>li===3?{opts:['FOLLOW THE LIGHT','WAIT, LIKE THE NOTE SAID'],k:ltl,y:200}:null,
 hud:()=>H(19,{dusk:true})};

/* ================= DAY 20: try again, fail again, learn ================= */
SC.try2={shots:[pan('try2',0,1.1,900,400,400),C_(1.45,640,440,true),C_(1.1,640,420,true),C_(1.15,560,430,true),C_(1.4,420,460,true)],
 draw(lt,li,ltl,ln){W();
  if(li<=2){desertSet(lt,'day',{heat:li===1?2.2:1.2});
   if(li===0)walker(lt,ln(0)+0.4,ln(0)+dur('try2',0)-0.4,1150,380,BY,S,{side:{expr:'determined'},stayside:true});
   else if(li===1){rook(640,BY,S,{t:lt,expr:'sad',tilt:Math.sin(lt*2)*0.1,look:-3,blink:blinkAt(lt,1)});scarf(640,BY,S)}
   else{footprints(660,1280,640);const k=pk(ltl,0,dur('try2',2));if(k<0.5){rook(640,BY,S,{t:lt,expr:'scared',look:Math.sin(lt*3)*5,blink:blinkAt(lt,2)});scarf(640,BY,S)}else walker(lt,ln(2)+dur('try2',2)*0.5,ln(2)+dur('try2',2),640,1100,BY,S,{side:{expr:'sad'},stayside:true})}}
  else{townSet(lt,'dusk',{flash:1,sos:0,tumble:false});const k=li===3?pk(ltl,0.5,dur('try2',3)-1):1;stoneLine(420,650,700,520,k);
   rook(360+(li===3?k*60:0),BY+20,S,{t:lt,sit:li===4?1:0,drop:80,armMode:'reach',arm:0.9,expr:'determined',look:4,blink:blinkAt(lt,3)});scarf(360+(li===3?k*60:0),BY+20,S);cat(240,BY+20,S*0.85,{dir:1,t:lt,sit:1})}
  lighting(li>=3?0.7:1.0,li>=3?[{x:FLASH[0],y:FLASH[1],r:120,a:.8},{x:400,y:500,r:500,a:.5}]:[])},
 post(lt,li,ltl){if(li===1)label('THE MESA NEVER GETS CLOSER',1250,260,pk(ltl,1.0,1.3));if(li===2)label('SAME MISTAKE. TWICE.',1300,280,pk(ltl,dur('try2',2)-2.5,dur('try2',2)-2.2),'#d6231c','#fff');if(li===4)label('THE NOTE SAID: WAIT.',1300,300,pk(ltl,1,1.3),'#fff')},
 hud:(li)=>H(20,{dusk:li>=3})};

/* ================= DAY 21–23: the thief ================= */
SC.thief={shots:[C_(1.2,640,420),C_(1.5,820,430,true),C_(1.3,700,450,true),C_(1.4,900,470,true)],
 draw(lt,li,ltl,ln){W();const night=li>=2;saloonSet(lt,night?'night':'day');curtainBed(900,BY+10);
  if(li===0){rook(560,BY,S,{t:lt,expr:'worried',look:Math.sin(lt*2)*5,blink:blinkAt(lt)});scarf(560,BY,S);
   // clue in plain sight: Pebble trots across the back with the sock
   const cx=lerp(1150,200,pk(ltl,dur('thief',0)*0.45,dur('thief',0)*0.85));cat(cx,BY-10,S*0.6,{dir:-1,t:lt,w:1,phase:lt*12});sock(cx-44,BY-40,0.6,0.4)}
  else if(li===1){rook(780,BY,S,{t:lt,expr:'worried',look:5,blink:blinkAt(lt,1)});scarf(780,BY,S)}
  else if(li===2){rook(700,BY,S,{t:lt,sit:1,drop:80,expr:ltl>2.5?'scared':'worried',look:ltl>2.5?5:-2,blink:blinkAt(lt,2)})}
  else{rook(1000,BY-26,S,{t:lt,lie:1,expr:'sleep',blink:true})}
  lighting(night?0.25:1.0,night?[{x:910,y:280,r:300,a:.5,col:'170,190,255'},{x:700,y:460,r:300,a:.4}]:[]);
  if(li===2){const a=pk(ltl,0.5,1.2)*(1-pk(ltl,2.4,2.8));catEyes(140,BY-40,a,1)}},  // clue: cat eyes in the dark
 post(lt,li,ltl){if(li===0){const md=montageDay(ltl,dur('thief',0),[21,22,23]);dayFlip(md.day,md.k,190);label(['SPOON?','SOCK?','LIGHTER CAP?'][Math.min(2,Math.floor(ltl/dur('thief',0)*3))],1500,300,1,'#fff')}},
 hud:(li)=>H(li===0?21:23,{night:li>=2})};

/* ================= DAY 24–28: smaller boxes, a dragging foot ================= */
SC.smaller={shots:[C_(1.4,760,450),C_(1.75,960,560,true),C_(1.3,760,440,true),C_(1.0,640,360,true)],
 draw(lt,li,ltl,ln){W();churchSet(lt,li===3?'dusk':'day');if(li<3)metalBox(800,BY,1,1,lt);footprints(860,1300,620,true);
  if(li===0){rook(660,BY,S,{t:lt,armMode:'hold',expr:'worried',look:3,blink:blinkAt(lt)});scarf(660,BY,S)}
  else if(li===1){}
  else if(li===2){rook(660,BY,S,{t:lt,armMode:'hold',expr:'sad',look:3,blink:blinkAt(lt,2)});scarf(660,BY,S)}
  else{rook(640,BY,S,{t:lt,expr:'sad',look:-2,blink:blinkAt(lt,3)});scarf(640,BY,S);cat(520,BY,S*0.85,{dir:1,t:lt,sit:1})}
  lighting(1.0)},
 post(lt,li,ltl){if(li===0)iconRow(['bar','bar','bar'],1300,260,110,ltl-1.2,1.2);if(li===1)label('ONE FOOT DRAGS',1300,260,pk(ltl,1.5,1.8),'#d6231c','#fff');if(li===2)bigNote(['KEEP THE FIRE','GOING.'],ltl,'#c0392b',92,1)},
 hud:(li)=>H(li<2?24:28,{dusk:li===3})};

/* ================= DAY 29–43: countdown, the snake, the flashes change ================= */
SC.countdown={shots:[C_(1.2,420,440),C_(1.5,WELLX,430,true),C_(1.2,640,420,true),C_(1.2,640,420,true),(ltl)=>C_(lerp(2.2,1.3,ease(pk(ltl,2.5,6))),lerp(FLASH[0],640,ease(pk(ltl,2.5,6))),lerp(FLASH[1]+30,380,ease(pk(ltl,2.5,6))),true)],
 draw(lt,li,ltl,ln){W();
  if(li===0){townSet(lt,'day');rook(380,BY+20,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:0.5,expr:'sad',look:2,blink:blinkAt(lt)});scarf(380,BY+20,S);fruit(450,BY-80,1);cat(520,BY+20,S*0.85,{dir:-1,t:lt,curl:1})}
  else if(li===1){townSet(lt,'day',{tumble:false});rook(WELLX+120,BY+20,S,{t:lt,expr:'sad',look:-4,blink:blinkAt(lt,1)});scarf(WELLX+120,BY+20,S)}
  else if(li<=3){towerSet(lt);const back=li===3?pk(ltl,0.5,dur('countdown',3)-0.5):0;snake(800,BY+10,lt,1.1,1);
   rook(600-back*120,BY,S,{t:lt,expr:li===2&&ltl<1.5?'calm':'scared',look:4,blink:blinkAt(lt,2)});scarf(600-back*120,BY,S)}
  else{townSet(lt,'dusk',{flash:1,sos:1});fire(980,BY+20,lt,1.0);rook(860,BY+20,S,{t:lt,expr:'sad',look:-5,blink:blinkAt(lt,3)});scarf(860,BY+20,S)}
  lighting(li===4?0.62:1.0,li===4?[{x:980,y:520,r:420,a:.7,col:'255,170,80'},{x:FLASH[0],y:FLASH[1],r:120,a:.8}]:[])},
 post(lt,li,ltl){if(li===0){const md=montageDay(ltl,dur('countdown',0),[30,35,40]);dayFlip(md.day,md.k,190)}if(li===2&&ltl>1.5)label('RATTLE!',1250,300,1,'#d6231c','#fff',46);
  if(li===4&&ltl>dur('countdown',4)-1.8)label('DID YOU NOTICE?',960,250,pk(ltl,dur('countdown',4)-1.8,dur('countdown',4)-1.5),'#ffd23f','#000',56)},
 hud:(li)=>H([30,38,38,38,43][li]||30,{dusk:li===4})};

/* ================= DAY 44: S.O.S. ================= */
SC.sos={shots:[C_(1.6,WELLX,430),C_(1.3,WELLX+100,430,true),C_(1.0,640,360,true),C_(2.2,FLASH[0],FLASH[1]+30,true),C_(2.2,FLASH[0],FLASH[1]+30),C_(1.6,640,420,true)],
 draw(lt,li,ltl,ln){W();
  if(li<=1){townSet(lt,'day',{tumble:false});if(li===0)bucketP(WELLX+60,BY-100,1,0.4,'rgba(120,170,210,.9)');rook(WELLX+140,BY+20,S,{t:lt,armMode:li===0?'hold':'down',expr:li===0?'worried':'determined',look:-4,blink:blinkAt(lt)});scarf(WELLX+140,BY+20,S)}
  else if(li<=4){const k=li===3?ltl:li===4?ltl+6:ltl;townSet(lt,'dusk',{flash:1,sos:1,tumble:false});fire(1000,BY+20,lt,0.9);cat(820,BY+30,S*0.8,{dir:-1,t:lt,curl:1});stoneLine(420,650,700,520,1);if(li===2){rookBack(640,BY+60,S,{t:lt});scarf(640,BY+60,S)}}
  else{townSet(lt,'dusk',{flash:1,sos:1,tumble:false});rook(640,BY+20,S,{t:lt,expr:'scared',look:-3,blink:blinkAt(lt,5)});scarf(640,BY+20,S)}
  lighting(li>=2?0.6:1.0,li>=2?[{x:FLASH[0],y:FLASH[1],r:140,a:.9},{x:640,y:480,r:420,a:.5}]:[])},
 post(lt,li,ltl){if(li===3)morse(['.','.','.','-','-','-','.','.','.'],ltl*1.2-0.3);if(li===4){morse(['.','.','.','-','-','-','.','.','.'],9);O.setTransform(1,0,0,1,0,0);O.font='900 200px "DejaVu Sans"';O.textAlign='center';O.lineWidth=18;O.strokeStyle='#000';
   const a=pk(ltl,0.1,0.4);O.globalAlpha=a;O.strokeText('S O S',960,560);O.fillStyle='#ffd23f';O.fillText('S O S',960,560);O.globalAlpha=1}},
 hud:(li)=>H(44,{dusk:li>=2,water:2})};

/* ================= DAY 45: the dust storm (back to the cold open) + Pebble's treasure ================= */
SC.storm={shots:[C_(1.2,520,440),C_(1.0,640,360,true),C_(1.3,700,450,true),C_(1.7,640,500,true),C_(1.5,660,480,true),pan('storm',5,1.1,500,900,400)],
 draw(lt,li,ltl,ln){W();
  if(li<=1){townSet(lt,li===0?'dawn':'storm');if(li===1)dustWall(lt,pk(ltl,0,dur('storm',1))*0.6);rook(560,BY+20,S,{t:lt,expr:li===0?'determined':'scared',look:li===0?2:-5,blink:blinkAt(lt)});scarf(560,BY+20,S,li===1);cat(680,BY+20,S*0.85,{dir:-1,t:lt,sit:1,grump:li===1})}
  else if(li===2){underSet(lt);sandWind(lt,30,0,560,1.2);rook(780,585,S,{t:lt,lie:1,expr:'sleep',blink:true});scarfLie(780,585,S,1);cat(920,580,S*0.85,{dir:-1,t:lt,curl:1})}
  else if(li<=4){underSet(lt);const n=li===3?Math.floor(pk(ltl,1.2,dur('storm',3)-0.5)*3+0.999):3;if(n>0)sock(780,580,1.1,0.3);if(n>1)spoonP(840,585,1.1,-0.2);if(n>2)capP(890,584,1.2);
   rook(700,585,S,{t:lt,lie:1,expr:li===4?'laugh':'surprised',blink:blinkAt(lt,3)});cat(990,600,S*0.9,{dir:-1,t:lt,sit:1,grump:li===4})}
  else{townSet(lt,'day');walker(lt,ln(5)+0.5,ln(5)+dur('storm',5)-0.5,420,1150,BY+20,S,{side:{expr:'determined'},stayside:true});cat(lerp(300,1030,pk(ltl,0.5,dur('storm',5)-0.5)),BY+20,S*0.85,{dir:1,t:lt,w:1,phase:lt*9})}
  lighting(li>=2&&li<=4?0.42:1.0,li>=2&&li<=4?[{x:640,y:470,r:380,a:.55}]:[])},
 post(lt,li,ltl){if(li===0)iconRow(['water','water','bar'],1250,250,120,ltl-1.0,1.2);if(li===1)brownout(pk(ltl,1,dur('storm',1))*0.4);if(li===4)label("PEBBLE'S TREASURE",1300,280,pk(ltl,0.5,0.8))},
 hud:(li)=>H(45,{water:2})};

/* ================= DAY 45–46 night: the trek, the North Star ================= */
SC.trek={shots:[pan('trek',0,1.05,360,900,380),C_(1.0,640,360,true),C_(1.25,380,420,true),C_(1.3,640,460,true),C_(1.6,560,480,true)],
 draw(lt,li,ltl,ln){W();
  if(li<=1){desertSet(lt,'night',{sky:{dipper:[700,70],dipK:li===1?1:0.6}});stoneLine(200,640,1280,600,1);
   if(li===0)walker(lt,ln(0)+0.4,ln(0)+dur('trek',0)-0.4,240,1100,BY+20,S,{side:{expr:'determined'},stayside:true});
   else{rook(1000,BY+20,S,{t:lt,armMode:'point',arm:-2.2,expr:'determined',look:-3,blink:blinkAt(lt,1)});cat(880,BY+20,S*0.85,{dir:1,t:lt,sit:1});
    const k=pk(ltl,1.0,dur('trek',1)-1);if(k>0){x.save();x.setLineDash([10,10]);line(700+262,70+62,700+262+ (262-250)*0,70+62-200*k,3,'rgba(255,240,150,.9)');x.restore();if(k>0.9){mirrorFlash(962,-68+130,0.9,0.5)}}}}
  else if(li===2){mesaSet(lt,'night');rookBack(420,lerp(760,600,pk(ltl,0,dur('trek',2)-1)),S,{t:lt,mode:'climb',climb:lt});}
  else{mineSet(lt);writer(860,612,S,{lie:1,t:lt});bucketP(560,612,0.6,0);const tip=rook(1000,BY+10,S,{t:lt,armMode:'torch',arm:-0.4,expr:li===4?'worried':'surprised',look:-4,blink:blinkAt(lt,4)});fire(tip.tx+6,tip.ty-6,lt,0.12)}
  lighting(li<=2?0.3:0.25,li<=2?[{x:640,y:300,r:900,a:.25,col:'150,170,255'}]:[{x:960,y:440,r:380,a:.85,col:'255,180,90'}])},
 post(lt,li,ltl){if(li===4)label('THE WRITER',1300,260,pk(ltl,0.5,0.8),'#fff')},
 hud:(li)=>H(li<3?45:46,{night:true})};

/* ================= DAY 46: splint the ankle ================= */
SC.splint={shots:[C_(1.3,788,470),C_(1.5,853,470,true),C_(1.3,788,470,true),C_(1.5,853,490,true),C_(1.4,823,450,true)],
 draw(lt,li,ltl,ln){W();mineSet(lt);cat(1240,BY+10,S*0.8,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,7)});dust(lt,40,[700,200,500,400]);const spl=li>=2?(li===2?pk(ltl,dur('splint',2)*0.5,dur('splint',2)*0.9):1):0;writer(1000,612,0.95,{lie:1,t:lt,splint:spl>0.5?1:0});
  const tip=rook(1120,BY+10,S,{t:lt,sit:1,drop:80,armMode:li===1?'bottle':'reach',arm:li===1?-2.8:2.9,expr:li===4?'surprised':li===3?'happy':'worried',look:-4,blink:blinkAt(lt)});
  if(li===1)icon('water',tip.tx,tip.ty,0.8,x,true);if(li===2&&spl<0.5)sock(960,560,0.8,0.2);
  lighting(0.62,[{x:640,y:300,r:700,a:.6,col:'255,220,170'},{x:1000,y:520,r:420,a:.6}])},
 post(lt,li,ltl){if(li===4)label('"PLANE. EVERY THIRD DAY."',760,240,pk(ltl,0.3,0.6),'#fff3c4','#5a2a1a',44)},
 hud:()=>H(46,{water:1})};

/* ================= DAY 47–59: the signal mirror ================= */
SC.mirror={shots:[C_(1.0,640,360),C_(1.0,640,330,true),C_(1.0,640,360,true),C_(1.0,640,330,true),C_(1.3,900,440,true)],
 draw(lt,li,ltl,ln){W();const sunL=li===1;mesaSet(lt,'day',{sky:{sunX:sunL?260:1100,sunY:110}});
  writer(170,600,0.85,{sit:1,t:lt,splint:1,look:2});cat(300,600,S*0.8,{dir:1,t:lt,curl:1});
  if(li===1||li===3){const k=pk(ltl,0,dur('mirror',li));plane(lerp(-100,1400,k),120+Math.sin(k*3)*10,li===3?0.35:0.6,0)}
  if(li===2){plane(1180,90,0.4,0)}
  const tip=rook(li===4?880:1000,BY,S,{t:lt,sit:li===4?1:0,drop:80,armMode:'mirror',arm:li===2?-0.75:-1.0,expr:li===1?'worried':li===4?'sad':'determined',look:3,blink:blinkAt(lt)});scarf(li===4?880:1000,BY,S);
  if(li!==4)mirrorHand(tip,lt,li===2?(pk(ltl,dur('mirror',2)*0.75,dur('mirror',2)*0.8)>0?0.6+0.4*Math.sin(lt*20):0):li===1?0.3:0);
  if(li===2&&ltl>dur('mirror',2)*0.75)beam(tip.tx,tip.ty,1180,90,0.8);
  if(li===1)beam(tip.tx,tip.ty,tip.tx+60,tip.ty+260,0.4);
  lighting(1.0)},
 post(lt,li,ltl){if(li===1)label('SUN BEHIND YOU = NO FLASH',700,260,pk(ltl,3,3.3),'#d6231c','#fff');if(li===3){const md=montageDay(ltl,dur('mirror',3),[51,54,57]);dayFlip(md.day,md.k,200)}if(li===4)label('10+ KM',1300,260,pk(ltl,1.5,1.8))},
 hud:(li)=>H([47,48,48,57,57][li],{water:2})};

/* ================= DAY 60: rescue + the notebook ================= */
SC.rescue={shots:[C_(1.0,640,330),C_(1.0,640,330,true),C_(1.0,640,360,true),C_(1.5,600,450,true),C_(1.5,600,450)],
 draw(lt,li,ltl,ln){W();mesaSet(lt,'day');
  if(li<=1){writer(170,600,0.85,{sit:1,t:lt,splint:1,look:3});cat(300,600,S*0.8,{dir:1,t:lt,sit:1});
   const k=li===0?pk(ltl,0,dur('rescue',0)):1;let px=lerp(1350,900,k),py=110,roll=0;if(li===1){const u=pk(ltl,0,dur('rescue',1));px=lerp(900,200,u);py=110+Math.sin(u*Math.PI)*120;roll=Math.sin(ltl*4)*0.35*pk(ltl,1.5,2)}plane(px,py,0.7,roll);
   const tip=rook(760,BY,S,{t:lt,armMode:li===0?'mirror':'cheer',arm:-0.8,expr:li===0?'determined':'laugh',look:3,blink:blinkAt(lt)});scarf(760,BY,S);if(li===0){mirrorHand(tip,lt,Math.floor(ltl*3)%2?0.9:0.2);if(Math.floor(ltl*3)%2)beam(tip.tx,tip.ty,px,py,0.7)}}
  else if(li===2){const land=pk(ltl,0,dur('rescue',2)*0.6);heli(900,lerp(200,560,land),lt,1);dust(lt,60,[600,480,600,160]);rook(500,BY,S,{t:lt,expr:'happy',look:4,blink:blinkAt(lt,2)});scarf(500,BY,S);cat(380,BY,S*0.85,{dir:1,t:lt,sit:1,grump:true})}
  else{heli(1050,560,lt*0.3,1);writer(780,600,0.85,{lie:1,t:lt,splint:1});const tip=rook(480,BY,S,{t:lt,armMode:'hold',expr:li===4?'surprised':'calm',look:3,blink:blinkAt(lt,3)});scarf(480,BY,S);notebook(tip.tx+10,tip.ty,0.9,0.2);cat(360,BY,S*0.85,{dir:1,t:lt,sit:1})}
  lighting(1.0)},
 post(lt,li,ltl){if(li===1&&ltl>2)label('= WE SEE YOU',700,260,1,'#27ae60','#fff',48);if(li===4)bigNote(["I DIDN'T BRING YOU HERE","TO SURVIVE.","I BROUGHT YOU HERE","TO FIND THE OTHERS."],ltl*1.6,'#5a2a1a',54)},
 hud:(li)=>H(60,{water:2})};

/* ================= END: recap + question ================= */
SC.tease={shots:[C_(1.0,640,360),C_(1.0,640,360,true),C_(1.2,600,420,true)],
 draw(lt,li,ltl,ln){W();mesaSet(lt,'dusk');heli(lerp(700,1500,pk(lt,0,30)),lerp(300,120,pk(lt,0,30)),lt,0.6);rook(560,BY,S,{t:lt,expr:'happy',look:2,blink:blinkAt(lt)});scarf(560,BY,S);cat(680,BY,S*0.85,{dir:-1,t:lt,sit:1});notebook(470,BY-130,0.6,0.1);
  lighting(1.0)},
 post(lt,li,ltl){if(li===1){const tips=['TELL SOMEONE YOUR ROUTE','SAVE SWEAT, NOT WATER','NO DRY RIVERBEDS','SHAKE OUT YOUR SHOES','COUNT THE FLASHES'];tips.forEach((t_,i)=>label(t_,1450,200+i*110,pk(ltl,0.3+i*1.4,0.6+i*1.4),'#fff','#000',36))}
  if(li===2)label('WHO ARE THE OTHERS?',960,260,pk(ltl,0.2,0.5),'#ffd23f','#000',60)}};
