/* Rook Survives – Episode 3: 60 Days Stranded on a Lighthouse Island
   Rules: side view for every walk (walker / rookSide), back view for climbing + walking away / swimming away,
   front view only standing / sitting / lying. Every scene shows a real survival task.
   SURVIVAL TIP cards come automatically from script.py (engine tipsFor). Humor: light (Pebble vs. water). */
window.TIP_ICON='⚓';
const C_=(z,cx,cy,cut)=>({z,cx,cy,cut});
const SC={};
const S=1.05,FL=590,BY=605;   // FL = floor inside the lighthouse, BY = beach ground line
const blinkAt=(lt,seed=0)=>hash(Math.floor(lt*2.3)+seed)>0.93;
const dur=(id,k)=>{const s=TL.scenes.find(q=>q.id===id);return s.lines[clamp(k,0,s.lines.length-1)].dur};
const shake=(lt,a)=>Math.sin(lt*47)*a+Math.sin(lt*31)*a*0.6;
const mouthF=(X,Y,s,sit=0,drop=70)=>[X,Y+(-196+sit*drop)*s];
/* ---------- supplies (v2, realistic): food = 2 cereal bars (days 1-3), then his own fish/mussels; dried fish stock for storms.
   water: 0 until the first rain (night of day 2), then 6 buckets. No batteries/flashlight (he has none). */
function H(d,o={}){const water=d<2?0:d===2?(o.rain?6:0):6;let food,foodIcon='fish';
 if(d<=3){foodIcon='bar';food=Math.max(0,3-d)}else if(d<7)food=0;else if(d<15)food=1;else if(d<27)food=2;else if(d<44)food=Math.max(1,6-Math.floor((d-27)/3));else if(d<47)food=2;else food=1;
 const h=Object.assign({day:d,water,food,foodIcon},o);delete h.rain;return h}
const SOS=(()=>{const u=0.32,seq=[1,1,1,1,1,3,3,1,3,1,3,3,1,1,1,1,1,7];let t=0;const on=[];seq.forEach((v,i)=>{if(i%2===0)on.push([t,t+v*u]);t+=v*u});return{on,len:t}})();
function sosOn(t){const k=t%SOS.len;return SOS.on.some(([a,b])=>k>=a&&k<b)}
/* new props (v2) */
function lighterP(X,Y,s=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-8,-12],[8,-12],[8,16],[-8,16]],'#d23b2f',3);path([[-8,-20],[8,-20],[8,-12],[-8,-12]],'#aab',3);circ(0,-16,4,'#555',2);x.restore()}
function kettle(X,Y,t,boil=0){x.save();x.translate(X,Y);path([[-30,0],[30,0],[24,-40],[-24,-40]],'#7d858f',4);path([[-12,-40],[12,-40],[8,-50],[-8,-50]],'#7d858f',3);line(30,-30,52,-48,6,'#7d858f');
 x.beginPath();x.arc(0,-50,26,Math.PI*1.1,Math.PI*1.9);x.lineWidth=4;x.strokeStyle=OL;x.stroke();x.restore();
 if(boil>0)for(let k=0;k<6;k++){const ph=(t*0.6+k/6)%1;x.fillStyle=`rgba(255,255,255,${(1-ph)*0.55*boil})`;x.beginPath();x.arc(X+52+ph*30+Math.sin(ph*6+k)*8,Y-50-ph*120,8+ph*22,0,7);x.fill()}}
function pile(X,Y,kind){if(kind==='tinder'){for(let k=0;k<14;k++)line(X-30+hash(k)*60,Y-hash(k+3)*20,X-30+hash(k+5)*60,Y-hash(k+9)*26,3,k%2?'#e3d29a':'#cdb779');circ(X,Y-12,16,'rgba(230,215,160,.6)',2)}
 if(kind==='kindling'){for(let k=0;k<9;k++)line(X-40,Y-4-k*3,X+40,Y-8-k*3+hash(k)*6,3,'#8a6a4a')}
 if(kind==='fuel'){for(let k=0;k<3;k++){line(X-50,Y-8-k*14,X+50,Y-12-k*14,14,'#6e4b33');circ(X+50,Y-12-k*14,7,'#c9a27a',3)}}}
function teepee(X,Y,stage,t){if(stage>0)pile(X,Y,'tinder');if(stage>1)for(let k=0;k<7;k++){const a=-0.45+k*0.15;line(X+Math.sin(a)*48,Y,X,Y-70,3,'#8a6a4a')}
 if(stage>2){const g=clamp(stage-3,0,1);fire(X,Y,t,0.35+0.65*g)}}
function mussels(X,Y,n=8,open=false){for(let k=0;k<n;k++){const mx=X+(hash(k)-0.5)*120,my=Y-hash(k+4)*24;x.save();x.translate(mx,my);x.rotate((hash(k+7)-0.5)*1.4);
 ell(0,0,14,7,'#1f2a44',3);if(open)ell(4,-6,12,6,'#e8a05a',2);x.restore()}}
function rustyCan(X,Y,t,hiss=0){x.save();x.translate(X,Y);path([[-16,-24],[16,-24],[18,0],[16,22],[-16,22],[-18,0]],'#9a8c7c',4);for(let k=0;k<6;k++)circ(-10+hash(k)*20,-16+hash(k+2)*34,3+hash(k+5)*4,'#8b4513',0);
 ell(0,-24,17,5,'#a89a88',3);x.restore();if(hiss>0)for(let k=0;k<3;k++){const ph=(t*2+k/3)%1;line(X+18+ph*20,Y-20-ph*10,X+26+ph*30,Y-24-ph*16,2,`rgba(255,255,255,${(1-ph)*hiss})`)}}
function hookP(X,Y,s=1){x.save();x.translate(X,Y);x.scale(s,s);x.beginPath();x.moveTo(0,-20);x.lineTo(0,6);x.arc(-7,6,7,0,Math.PI);x.lineWidth=3;x.strokeStyle='#cfd6dd';x.stroke();x.restore()}
function sailWrap(X,Y,s){path([[X-60*s,Y-170*s],[X+60*s,Y-170*s],[X+74*s,Y],[X-74*s,Y]],'#e9e2cf',4);line(X-30*s,Y-160*s,X-40*s,Y-10*s,2,'rgba(0,0,0,.15)')}
function switchBox(X,Y,on){path([[X-22,Y-34],[X+22,Y-34],[X+22,Y],[X-22,Y]],'#4a5058',3);circ(X,Y-17,8,on?'#ffe08a':'#333',2)}
/* ---------- living sea + weather (world coords) ---------- */
function waveY(xx,t,y0,amp,sp){return y0+Math.sin(xx*0.018+t*2*sp)*amp+Math.sin(xx*0.043-t*1.3*sp)*amp*0.5}
function water(t,y0,o={}){const x0=o.x0??-60,x1=o.x1??1340,amp=o.amp??6,sp=o.sp??1,col=o.col??'rgba(46,118,158,.92)',col2=o.col2??'rgba(18,60,90,.96)';
 const yb=o.y1??800;x.beginPath();x.moveTo(x0,yb);for(let xx=x0;xx<=x1;xx+=14)x.lineTo(xx,waveY(xx,t,y0,amp,sp));x.lineTo(x1,yb);x.closePath();
 const g=x.createLinearGradient(0,y0-amp,0,Math.max(y0+200,720));g.addColorStop(0,col);g.addColorStop(1,col2);x.fillStyle=g;x.fill();
 x.beginPath();for(let xx=x0;xx<=x1;xx+=14){const yy=waveY(xx,t,y0,amp,sp);xx===x0?x.moveTo(xx,yy):x.lineTo(xx,yy)}x.lineWidth=o.lw??4;x.strokeStyle=o.foam??'rgba(235,248,255,.75)';x.stroke();
 if(o.ripples!==0){const n=o.ripples??130,yb2=Math.min(yb,720);for(let k=0;k<n;k++){const u=Math.pow(hash(k*3+1),1.3),ry=y0+10+u*(yb2-y0-14),rw=14+u*60,rx=x0+((hash(k*3+2)*(x1-x0)+t*(8+u*14)*sp)%(x1-x0));x.fillStyle=k%3?'rgba(255,255,255,.22)':'rgba(0,20,40,.25)';x.fillRect(rx,ry,rw,2+u*2)}} // ripple texture (background_check)
 for(let k=0;k<(o.glints??0);k++){const gx=x0+hash(k)*(x1-x0),gy=y0+8+hash(k+3)*120,a=0.5+0.5*Math.sin(t*3+k);x.fillStyle=`rgba(255,250,220,${a*0.8})`;x.fillRect(gx,gy,10+hash(k+1)*14,3)}}
function surf(t,y,x0,x1,str=1){for(let k=0;k<10;k++){const ph=((t*0.5+k*0.1)%1);const xx=x0+hash(k)*(x1-x0);x.fillStyle=`rgba(255,255,255,${(1-ph)*0.6*str})`;x.beginPath();x.ellipse(xx,y-ph*10,18+ph*30,4,0,0,7);x.fill()}}
function birds(t,n=4,area=[0,60,1280,200]){x.lineWidth=3;x.strokeStyle='#2b2f35';for(let k=0;k<n;k++){const bx=area[0]+((hash(k)*area[2]+t*(30+hash(k+2)*25))%(area[2]+80))-40,by=area[1]+hash(k+5)*area[3]+Math.sin(t*1.5+k)*8,f=Math.sin(t*7+k*2)*6;
 x.beginPath();x.moveTo(bx-14,by-f);x.quadraticCurveTo(bx-6,by-6,bx,by);x.quadraticCurveTo(bx+6,by-6,bx+14,by-f);x.stroke()}}
function wind(t,n=10,area=[0,80,1280,500],str=1){for(let k=0;k<n;k++){const len=60+hash(k)*80,px=((hash(k+1)*1500+t*420*(0.7+hash(k+2)))%1500)-120,py=area[1]+hash(k+3)*area[3];
 x.strokeStyle=`rgba(255,255,255,${0.22*str})`;x.lineWidth=2;x.beginPath();x.moveTo(px,py);x.quadraticCurveTo(px+len/2,py-6+Math.sin(t*3+k)*4,px+len,py);x.stroke()}}
function smoke(X,Y,t,str=1,col='235,235,230',h=420){for(let k=0;k<14;k++){const ph=((t*0.22+k/14)%1);const px=X+Math.sin(ph*5+k)*20*ph+ph*90,py=Y-ph*h,r=14+ph*70;
 x.fillStyle=`rgba(${col},${(1-ph)*0.5*str})`;x.beginPath();x.arc(px,py,r,0,7);x.fill()}}
function fire(X,Y,t,s=1){x.save();x.translate(X,Y);x.scale(s,s);line(-34,-4,30,-14,9,'#6e4b33');line(-30,-14,34,-2,9,'#5b4129');
 x.save();x.globalCompositeOperation='lighter';const g=x.createRadialGradient(0,-30,2,0,-30,110);g.addColorStop(0,'rgba(255,170,70,.55)');g.addColorStop(1,'rgba(255,170,70,0)');x.fillStyle=g;x.fillRect(-110,-140,220,220);x.restore();
 for(let k=0;k<4;k++){const f=1+0.18*Math.sin(t*15+k*2)+0.1*Math.sin(t*23+k),ox=(k-1.5)*11;x.beginPath();x.moveTo(ox-14,-8);x.quadraticCurveTo(ox-12,-40*f,ox,-62*f-(k%2)*12);x.quadraticCurveTo(ox+12,-40*f,ox+14,-8);x.closePath();x.fillStyle=k%2?'#ffcf5a':'#ff8a3d';x.fill();x.lineWidth=2.5;x.strokeStyle='#b5451d';x.stroke()}x.restore()}
function drip(X,Y,t,n=4,seed=0){for(let k=0;k<n;k++){const ph=((t*1.3+hash(k+seed))%1);x.fillStyle=`rgba(160,210,240,${0.9*(1-ph)})`;x.beginPath();x.arc(X+(hash(k+seed+3)-.5)*60,Y+ph*70,3.5,0,7);x.fill()}}
function bubbles(X,Y,t,n=6){for(let k=0;k<n;k++){const ph=((t*0.9+k/n)%1);x.strokeStyle=`rgba(230,245,255,${1-ph})`;x.lineWidth=2;x.beginPath();x.arc(X+Math.sin(t*3+k)*14,Y-ph*80,3+hash(k)*5,0,7);x.stroke()}}
function sparks(X,Y,t,n=8){for(let k=0;k<n;k++){const ph=((t*2.2+hash(k))%1),a=hash(k+4)*Math.PI*2;x.fillStyle=`rgba(255,230,120,${1-ph})`;x.fillRect(X+Math.cos(a)*ph*40,Y+Math.sin(a)*ph*40+ph*ph*30,3,3)}}
function flash(a){if(a<=0)return;O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(230,240,255,${a})`;O.fillRect(0,0,1920,1080)}
function lightning(lt,seed=0){const b=Math.floor(lt*3),f=lt*3-b;const k=hash(b+seed);return k>0.94?0.45*Math.max(0,1-f*5)*(f<0.08||f>0.12?1:0.3):0} // short decaying flicker (~0.07 s), never a held white frame
function rainS(t,n=120,str=1){rain(t,0,0,1280,720,n,`rgba(170,200,230,${0.55*str})`)}


/* ---------- layered sets: background → animated sea → foreground (sea never covers sand/rocks/floor) ---------- */
function wash(t,surge=0){const y=(xx)=>556+Math.sin(xx*0.012)*6+surge*(0.6+0.4*Math.sin(xx*0.01+t))+Math.sin(xx*0.03+t*1.6)*3;
 x.beginPath();x.moveTo(-20,548);for(let xx=-20;xx<=1300;xx+=20)x.lineTo(xx,y(xx));x.lineTo(1300,548);x.closePath();x.fillStyle='rgba(90,170,205,.55)';x.fill();
 x.beginPath();for(let xx=-20;xx<=1300;xx+=20){xx===-20?x.moveTo(xx,y(xx)):x.lineTo(xx,y(xx))}x.lineWidth=4;x.strokeStyle='rgba(255,255,255,.75)';x.stroke()}
function beachSet(lt,o={}){bg('beachDay');water(lt,470,{y1:620,amp:4,sp:0.6,col:'rgba(63,143,181,.0)',col2:'rgba(63,143,181,.0)',lw:2,foam:'rgba(255,255,255,.35)',glints:o.glints??16});bg('beachFG');wash(lt,o.surge||0)}
function rocksSet(lt){bg('rocksDay');water(lt,392,{y1:720,amp:4,sp:0.6,col:'rgba(47,127,166,.85)',col2:'rgba(29,90,122,.95)',glints:14});bg('rocksDayFG');surf(lt,604,200,900,0.6)}
function nightRocksSet(lt){bg('rocksNight');water(lt,560,{y1:720,amp:5,sp:0.8,col:'rgba(28,55,80,.92)',col2:'rgba(10,20,32,.96)'});bg('rocksNightFG');surf(lt,600,400,1280,0.7)}
function lampSet(lt,mood='night'){bg('lampRoom');const M={night:['rgba(18,34,51,.9)','rgba(11,21,32,.95)',3,0.6,0],day:['rgba(70,130,170,.9)','rgba(40,90,120,.95)',5,0.9,10],dusk:['rgba(120,80,90,.88)','rgba(40,30,50,.95)',3,0.6,6],storm:['rgba(25,50,70,.95)','rgba(11,21,32,.97)',16,1.6,0]}[mood];
 if(mood==='day'){x.fillStyle='rgba(150,200,235,.9)';x.fillRect(0,40,1280,330)}if(mood==='dusk'){x.fillStyle='rgba(240,140,90,.55)';x.fillRect(0,40,1280,330)}
 bg('lampSky_'+mood);if(mood!=='storm')birds(lt,mood==='night'?0:3,[0,80,1280,180]);water(lt,mood==='storm'?330:380,{x0:0,x1:1280,y1:560,col:M[0],col2:M[1],amp:M[2],sp:M[3],glints:M[4]});bg('lampRoomFG')}

/* ---------- props ---------- */
function ferry(X,Y,s=1,tilt=0,t=0){x.save();x.translate(X,Y);x.rotate(tilt);x.scale(s,s);
 path([[-180,-40],[190,-40],[150,30],[-150,30]],'#f2ede3',5);path([[-170,-10],[180,-10],[168,6],[-162,6]],'#2e86de',0);path([[-180,-40],[190,-40],[150,30],[-150,30]],null,5);
 path([[-60,-110],[90,-110],[90,-40],[-60,-40]],'#e8e2d0',5);for(let k=0;k<3;k++)path([[-46+k*44,-98],[-14+k*44,-98],[-14+k*44,-72],[-46+k*44,-72]],'#7fb7d6',3);
 line(100,-110,100,-170,5);path([[100,-170],[140,-160],[100,-150]],'#c63b2f',3);txt('GULL',20,-18,20,'#14202e');x.restore()}
function fishBoat(X,Y,s=1,t=0){x.save();x.translate(X,Y+Math.sin(t*2)*4);x.rotate(Math.sin(t*1.6)*0.03);x.scale(s,s);
 path([[-170,-40],[180,-50],[140,30],[-140,30]],'#c63b2f',5);path([[-162,-14],[170,-22],[158,-6],[-156,0]],'#f2ede3',0);path([[-170,-40],[180,-50],[140,30],[-140,30]],null,5);
 path([[-20,-120],[90,-120],[90,-44],[-20,-44]],'#f2ede3',5);path([[0,-106],[40,-106],[40,-78],[0,-78]],'#7fb7d6',3);line(-90,-44,-90,-160,6,'#6e4b33');line(-90,-150,-20,-120,3);
 circ(120,-80,8,'#ffd23f',3);x.restore()}
function ship(X,Y,s=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-60,0],[60,0],[50,10],[-50,10]],'#2b2f35',3);path([[-30,0],[10,0],[10,-14],[-30,-14]],'#3d434b',3);line(0,-14,0,-30,3,'#2b2f35');x.restore()}
function bucket(X,Y,s=1,fill=0){x.save();x.translate(X,Y);x.scale(s,s);path([[-22,-40],[22,-40],[17,0],[-17,0]],'#8a9099',4);if(fill>0){x.fillStyle='rgba(90,170,230,.9)';x.fillRect(-19,-38+36*(1-fill),38,36*fill)}x.beginPath();x.arc(0,-40,22,Math.PI,0);x.lineWidth=3;x.strokeStyle=OL;x.stroke();x.restore()}
const TARP_H=260;function sailTarp(X,Y,w,k=1,sag=30){if(k<=0)return;const w2=w*k,H=TARP_H;line(X-w/2,Y-H,X-w/2,Y,6,'#6e4b33');line(X+w/2,Y-H,X+w/2,Y,6,'#6e4b33');
 path([[X-w/2,Y-H],[X-w/2+w2,Y-H],[X-w/2+w2*0.5,Y-H+sag]],'#e9e2cf',4);for(let i=1;i<4;i++)line(X-w/2+w2*i/4,Y-H,X-w/2+w2*0.5,Y-H+sag*0.9,2,'rgba(0,0,0,.18)')}
function fish(X,Y,s=1,cooked=false,ang=0){x.save();x.translate(X,Y);x.rotate(ang);x.scale(s,s);ell(0,0,26,11,cooked?'#c9a27a':'#8fb3c9',3);path([[22,0],[38,-12],[38,12]],cooked?'#b08a55':'#7a9fb5',3);circ(-14,-3,2.5,OL,0);x.restore()}
function rod(tip,len=150,ang=-0.9,bend=0,lineTo=null){line(tip.tx,tip.ty,tip.tx+Math.cos(ang)*len,tip.ty+Math.sin(ang)*len,4,'#6e4b33');
 if(lineTo){x.beginPath();x.moveTo(tip.tx+Math.cos(ang)*len,tip.ty+Math.sin(ang)*len);x.quadraticCurveTo(lineTo[0]-30,lineTo[1]-60+bend,lineTo[0],lineTo[1]);x.lineWidth=1.5;x.strokeStyle='rgba(255,255,255,.8)';x.stroke()}}
function catHead(X,Y,s=1,dir=1,wet=false){x.save();x.translate(X,Y);x.scale(s*dir,s);path([[-13,-8],[-10,-26],[-1,-12]],GREY,4);path([[5,-12],[14,-26],[15,-6]],GREY,4);circ(0,0,16,GREY,4);
 if(wet){for(let k=0;k<5;k++)path([[-16+k*7,-10],[-12+k*7,-22],[-9+k*7,-10]],GREY,2)}circ(-2,-2,3,OL,0);circ(8,-2,3,OL,0);path([[3,5],[8,5],[5.5,8]],'#e88c99',0);x.restore()}
function note(X,Y,s=1,rot=0.05){x.save();x.translate(X,Y);x.rotate(rot);x.scale(s,s);path([[-26,-18],[26,-18],[26,18],[-26,18]],'#fff3c4',3);for(let i=0;i<3;i++)line(-18,-8+i*9,16-i*6,-8+i*9,2,'#c0392b');x.restore()}
function radioBox(X,Y,s=1,open=false){x.save();x.translate(X,Y);x.scale(s,s);path([[-50,-60],[50,-60],[50,0],[-50,0]],'#555a60',4);circ(-20,-30,16,'#222',3);path([[8,-44],[40,-44],[40,-20],[8,-20]],'#9fd8ff',3);line(30,-60,48,-110,3);
 if(open){line(-50,-20,-120,-6,3,'#d23b2f');line(-50,-12,-120,4,3,'#2b2f35')}x.restore()}
function battery(X,Y,s=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-60,-70],[60,-70],[60,0],[-60,0]],'#2c3e50',4);path([[-40,-84],[-20,-84],[-20,-70],[-40,-70]],'#d23b2f',3);path([[20,-84],[40,-84],[40,-70],[20,-70]],'#2b2f35',3);txt('12V',0,-28,26,'#ffd23f');x.restore()}
function lamp(X,Y,t,col='255,236,170',a=1,beams=true){if(a<=0)return;O.save();O.globalCompositeOperation='lighter';const g=O.createRadialGradient(X,Y,4,X,Y,260);g.addColorStop(0,`rgba(${col},${0.95*a})`);g.addColorStop(0.3,`rgba(${col},${0.45*a})`);g.addColorStop(1,`rgba(${col},0)`);O.fillStyle=g;O.fillRect(X-260,Y-260,520,520);
 if(beams){const ang=t*0.9;for(const off of [0,Math.PI]){const a0=ang+off;const bg_=O.createRadialGradient(X,Y,10,X,Y,1500);bg_.addColorStop(0,`rgba(${col},${0.35*a})`);bg_.addColorStop(1,`rgba(${col},0)`);O.fillStyle=bg_;O.beginPath();O.moveTo(X,Y);O.arc(X,Y,1500,a0-0.12,a0+0.12);O.closePath();O.fill()}}O.restore()}
function floodIn(t,lvl,y=FL+30){if(lvl<=0)return;water(t,y-lvl,{amp:5,sp:2,col:'rgba(40,90,120,.88)',col2:'rgba(15,40,60,.95)'})}
function doorOpen(k){if(k<=0)return;x.fillStyle='#0b1118';x.fillRect(74,254,152,302);x.save();x.translate(74,560);x.scale(1-0.85*k,1);path([[0,-310],[156,-310],[156,0],[0,0]],'#4a3424',5);x.restore()}
function bandage(X,Y,s=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-18,-16],[22,-16],[24,0],[-18,0]],'#f4f1ea',3);line(-10,-16,-8,0,2,'#d9d2c4');x.restore()}
function blush(X,Y,s,a){x.fillStyle=`rgba(230,70,50,${a})`;x.beginPath();x.arc(X,Y-226*s,46*s,0,7);x.fill()}
function bed(X,Y){const T=Y-100;[X-150,X+150].forEach(lx=>{line(lx,T+20,lx-30,Y,6,'#6e4b33');line(lx,T+20,lx+30,Y,6,'#6e4b33')});path([[X-180,T+24],[X+180,T+24],[X+184,T],[X-184,T]],'#6e8a5a',4);path([[X-170,T],[X+170,T],[X+176,T-26],[X-176,T-26]],'#8e44ad',4);path([[X-150,T-26],[X-70,T-26],[X-74,T-46],[X-146,T-46]],'#e8e2d0',3)}
const COT=FL+10-100-26-48; // lying pivot on the cot
function lantern(X,Y,t,lit=true){line(X,Y-40,X,Y-56,3);path([[X-14,Y-40],[X+14,Y-40],[X+12,Y],[X-12,Y]],lit?'#ffe3a0':'#8a8f94',3);path([[X-18,Y],[X+18,Y],[X+18,Y+6],[X-18,Y+6]],'#2b2f35',3);
 if(lit){x.save();x.globalCompositeOperation='lighter';const f=0.9+0.1*Math.sin(t*13);const g=x.createRadialGradient(X,Y-20,2,X,Y-20,150*f);g.addColorStop(0,'rgba(255,200,110,.45)');g.addColorStop(1,'rgba(255,200,110,0)');x.fillStyle=g;x.fillRect(X-150,Y-170,300,300);x.restore()}}
/* ---------- screen overlays ---------- */
function label(t_,X,Y,a=1,bgc='#ffd23f',fg='#000',size=40){if(a<=0)return;O.setTransform(1,0,0,1,0,0);O.save();O.globalAlpha=clamp(a,0,1);O.font=`900 ${size}px "DejaVu Sans"`;const w=O.measureText(t_).width+44;
 O.fillStyle=bgc;O.beginPath();O.roundRect(X-w/2,Y-size-12,w,size+30,14);O.fill();O.lineWidth=5;O.strokeStyle='#000';O.stroke();O.fillStyle=fg;O.textAlign='center';O.fillText(t_,X,Y);O.restore()}
function bigNote(lines_,k,col='#c0392b'){O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(0,0,0,${0.55*clamp(k/0.3,0,1)})`;O.fillRect(0,0,1920,1080);O.save();O.translate(960,470);O.rotate(-0.03);
 const a=ease(k/0.4);O.scale(0.8+0.2*a,0.8+0.2*a);O.globalAlpha=a;O.fillStyle='#fff3c4';O.fillRect(-600,-250,1200,470);O.lineWidth=6;O.strokeStyle='#000';O.strokeRect(-600,-250,1200,470);O.restore();
 lines_.forEach((l,i)=>scrawl(l,420,320+i*110,62,col,-0.03,(k-0.4-i*0.9)/1.1))}
function iconRow(list,X,Y,step,k,s=1.3){O.setTransform(1,0,0,1,0,0);list.forEach((ty,i)=>{const a=clamp((k-i*0.12)/0.25,0,1);if(a>0)icon(ty,X+i*step,Y,s*a)})}
function rewindFx(k){O.setTransform(1,0,0,1,0,0);for(let i=0;i<14;i++){const yy=hash(i+Math.floor(k*60))*1080;O.fillStyle=`rgba(255,255,255,${0.25*k})`;O.fillRect(0,yy,1920,3+hash(i)*10)}
 O.fillStyle=`rgba(255,255,255,${0.6*k*k})`;O.fillRect(0,0,1920,1080);O.font='900 60px "DejaVu Sans"';O.textAlign='center';O.fillStyle=`rgba(0,0,0,${k})`;O.fillText('◀◀  DAY 1',960,560)}
function tint(col,a){O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(${col},${a})`;O.fillRect(0,0,1920,1080)}
function stepCounter(n,a=1){label(n+' / 112',1560,230,a,'#fff','#000',48)}
const nightCuts=(extra=[])=>[{x:640,y:120,r:520,a:.3,col:'150,180,230'}].concat(extra);

/* ================= COLD OPEN: Day 44, 2 a.m. ================= */
SC.cold={shots:[C_(1.15,620,400),C_(1.5,330,420,true),C_(1.0,640,380,true),C_(1.0,640,380,true),C_(1.0,640,380,true)],
 draw(lt,li,ltl,ln){W();bg('lhInside');
  const lvl=li<2?0:li===2?ease(ltl/4.5)*55:55+ltl*9;doorOpen(li<2?0:clamp(ltl/0.3,0,1));
  if(li>=2&&ltl<1.2&&li===2){water(lt,420+ltl*120,{x0:70,x1:230,amp:4,sp:3});surf(lt,560,80,330,1.5)}
  bed(640,FL+10);lantern(330,286,lt,true);
  if(li<=0){rook(800,COT,S,{t:lt,lie:1,expr:'sleep'});cat(500,FL+10-126,S*0.8,{curl:1,t:lt})}
  else if(li===1){rook(560,FL,S,{t:lt,sit:1,drop:80,expr:'scared',look:-4,tilt:-0.06,blink:blinkAt(lt)});cat(800,FL+10-126,S*0.8,{dir:-1,t:lt,sit:1})}
  else{if(li===2)CAM.sx=shake(lt,4);rook(720,FL,S,{t:lt,expr:li===2?'shout':'scared',look:-3,blink:blinkAt(lt,3)});cat(1039,444,S*0.85,{dir:-1,t:lt,sit:1})}
  floodIn(lt,lvl);rain(lt,560,120,80,100,20);drip(600,260,lt,3);
  lighting(0.16,nightCuts([{x:330,y:270,r:330,a:.9,col:'255,200,120'},{x:600,y:170,r:120,a:.5,col:'170,200,255'}]))},
 post(lt,li,ltl){flash(lightning(lt,2)*(li<2?1:0.5));if(li===3)countdownBadge(Math.max(0,9-Math.floor(ltl*2.5)));if(li===4&&ltl>2.2)rewindFx(clamp((ltl-2.2)/1.6,0,1))},
 choice:(li,ltl)=>li===3?{opts:['A  UP THE STAIRS','B  OUT THE DOOR','C  SAVE THE FOOD'],k:ltl,y:200}:null,
 hud:()=>H(44)};

/* ================= DAY 1: the ferry sinks ================= */
SC.wreck={shots:[C_(1.15,560,360),C_(1.25,560,360,true),C_(1.7,560,470,true),C_(1.6,400,500,true),(ltl)=>C_(lerp(1.3,1.05,ease(ltl/5)),lerp(620,760,ease(ltl/5)),lerp(450,400,ease(ltl/5)),true)],
 draw(lt,li,ltl,ln){W();bg('stormSea');const sea=470;
  if(li<=1){const tilt=li<1?Math.sin(lt*1.4)*0.06:Math.sin(lt*1.4)*0.06+(ltl>2.2?ease((ltl-2.2)/1.6)*1.4:0);const by=sea-6+Math.sin(lt*1.6)*8+(li===1&&ltl>2.2?ease((ltl-2.6)/2)*90:0);
   if(!(li===1&&ltl>3.0)){const dx=-120*Math.cos(tilt),dy=-120*Math.sin(tilt);rook(560+dx,by-40+dy,S*0.9,{t:lt,expr:li===1?'scared':'worried',look:li===1?-3:2,blink:blinkAt(lt),tilt:tilt});catHead(560+dx+52*S*0.9,by-40+dy-210*S*0.9,S*0.8,1,true)}
   ferry(560,by,1,tilt,lt);if(li===1&&ltl>0.4&&ltl<2)smoke(640,by-120,lt,0.6,'60,60,60',160);
   if(li===1&&ltl>2.4&&ltl<3.6)surf(lt,sea,380,760,2);
   water(lt,sea,{amp:14,sp:1.6})}
  else if(li===2){const Y=sea+150;rook(560,Y,S,{t:lt,expr:'scared',look:Math.sin(lt*5)*3,tilt:Math.sin(lt*3)*0.1,blink:blinkAt(lt,1)});catHead(560+52*S,Y-210*S,S*0.8,1,true);
   water(lt,Y-165*S,{amp:12,sp:2});bubbles(600,Y-160*S,lt,5)}
  else if(li===3){const Y=sea+70+Math.sin(lt*1.5)*6;rook(470,Y,S,{t:lt,lie:1,expr:ltl<2?'worried':'calm',blink:blinkAt(lt,2)});catHead(470-150*S,Y-70,S*0.8,1,true);
   water(lt,Y+10,{amp:8,sp:1.1,col:'rgba(46,118,158,.78)'});bubbles(520,Y+10,lt,3)}
  else{const k=ease(ltl/LD4());rookBack(lerp(720,920,k),lerp(sea+260,sea+40,k),S*lerp(1,0.55,k),{t:lt,mode:'climb',climb:lt*1.4});
   water(lt,lerp(sea+110,sea+10,k),{amp:10,sp:1.4})}
  rainS(lt,140);wind(lt,6,[0,60,1280,300],0.8);
  lighting(0.38,[{x:1130,y:400,r:160,a:.6,col:'140,255,160'},{x:560,y:400,r:420,a:.35}])},
 post(lt,li,ltl){const sx=(1130-CAM.cx)*CAM.z*OUT+960+CAM.sx,sy=(400-CAM.cy)*CAM.z*OUT+540+CAM.sy;lamp(sx,sy,lt,'120,255,140',Math.floor(lt*1.2)%2?0.6:0.12,false);flash(lightning(lt,7)*0.6);
  if(li===1&&ltl>0.6&&ltl<2.2)label('ENGINE: DEAD',700,260,clamp((ltl-0.6)/0.2,0,1),'#d6231c','#fff');if(li===2)label('COLD SHOCK: 1 MINUTE',760,260,clamp((ltl-1.5)/0.3,0,1),'#fff')}};
function LD4(){return dur('wreck',4)}

/* ================= DAY 1: ashore, the lighthouse ================= */
SC.shore={shots:[C_(1.3,480,430),C_(1.0,640,360,true),C_(1.25,560,430,true),C_(1.25,560,430,true),C_(1.1,640,400,true)],
 draw(lt,li,ltl,ln){
  if(li<=1){W();nightRocksSet(lt);
   if(li<=0){const k=ease(ltl/2.5);if(k<1)rook(lerp(520,580,k),556,S,{t:lt,lie:1,expr:'worried',blink:blinkAt(lt)});else rook(480,600,S,{t:lt,sit:1,drop:80,expr:'sad',look:3,blink:blinkAt(lt,1)});
    cat(660,600,S*0.85,{dir:-1,t:lt,sit:ltl>3?1:0,blink:blinkAt(lt,5),grump:ltl>3});drip(660,540,lt,4,3);drip(480,450,lt,3,9)}
   else{const w=walker(lt,ln(1)+0.3,ln(1)+LDs(1)-0.4,240,720,605,S*0.8,{stayside:true,side:{expr:'determined'}});cat(w.x-120,605,S*0.7,{dir:1,phase:w.x/40,w:w.moving?1:0,t:lt})}
   rain(lt,0,0,1280,720,40,'rgba(170,200,230,.3)');
   lighting(0.42,[{x:1000,y:200,r:120,a:.5,col:'140,255,160'},{x:640,y:520,r:600,a:.25}]);return}
  W();bg('lhInside');bed(640,FL+10);
  if(li===2){const wrap=ltl>2.6;rook(560,FL,S,{t:lt,sit:wrap?1:0,drop:80,expr:wrap?'calm':'worried',look:2,blink:blinkAt(lt)});if(wrap)sailWrap(560,FL,S);else drip(560,FL-60,lt,4,2)}
  else{rook(560,FL,S,{t:lt,sit:1,drop:80,expr:li===3?'worried':'calm',look:li===3?4:0,blink:blinkAt(lt)});sailWrap(560,FL,S)}
  cat(740,FL,S*0.85,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,6),grump:true});
  lighting(0.3,nightCuts([{x:600,y:170,r:220,a:.6,col:'170,200,255'},{x:560,y:420,r:300,a:.35,col:'170,200,255'}]))},
 post(lt,li,ltl){if(li===1){const sx=(1000-CAM.cx)*CAM.z*OUT+960,sy=(400-CAM.cy)*CAM.z*OUT+540;lamp(sx,sy,lt,'120,255,140',Math.floor(lt*1.2)%2?0.55:0.1,false);label('GULLROCK ISLAND',960,880,clamp(ltl/0.3,0,1),'#fff');label('BIG LAMP: DARK',1380,250,clamp((ltl-4)/0.3,0,1),'#2b2f35','#fff')}
  if(li===2&&ltl>3)label('WET CLOTHES STEAL HEAT',760,250,clamp((ltl-3)/0.3,0,1),'#fff');
  if(li===3){const it=['EMPTY BOTTLE','2 CEREAL BARS','POCKET KNIFE','WET LIGHTER','FIRST AID KIT','POCKET RADIO'];const d=dur('shore',3);it.forEach((t_,i)=>label(t_,i<3?1300:1650,300+(i%3)*110,clamp((ltl-0.8-i*d/8)/0.25,0,1),'#fff','#000',34))}},
 choice:(li,ltl)=>li===4?{opts:['A  STAY INSIDE','B  EXPLORE'],k:ltl,y:200}:null,
 hud:(li)=>li>=2?H(1):null};
function LDs(k){return dur('shore',k)}
/* ================= DAY 2: seawater trap, rain catcher ================= */
SC.water={shots:[C_(1.3,480,450),C_(1.15,700,430,true),C_(1.55,520,450,true),C_(1.1,560,420,true),C_(1.25,560,440,true),C_(1.55,600,470,true)],
 draw(lt,li,ltl,ln){W();beachSet(lt);const night=li===4;
  const tarpK=li<3?0:li===3?ease(ltl/3):1;sailTarp(560,BY,360,tarpK,34);
  const fill=li<4?0:li===4?clamp((ltl-3.2)/3,0,1):1;if(li>=3)[[470,BY],[560,BY],[650,BY]].forEach(([a,b],i)=>bucket(a,b,1,li===3?0:fill*(0.8+i*0.1)));
  if(li<=0){rook(420,BY,S,{t:lt,sit:1,drop:80,expr:'sad',tilt:0.08,blink:blinkAt(lt)});cat(560,BY,S*0.85,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,4)})}
  else if(li===1){const w=walker(lt,ln(1)+0.2,ln(1)+2.6,300,760,BY,S,{side:{expr:'determined'},front:{armMode:'reach',arm:0.9,expr:ltl>4?'worried':'calm',look:3}});cat(380,BY,S*0.85,{dir:1,t:lt,sit:1})}
  else if(li===2){rook(560,BY,S,{t:lt,expr:'worried',look:2,blink:blinkAt(lt,1)});cat(380,BY,S*0.85,{dir:1,t:lt,sit:1})}
  else if(li===3){const w=walker(lt,ln(3)+0.2,ln(3)+2.4,200,380,BY,S,{side:{armMode:'hold',expr:'determined'},front:{armMode:'reach',arm:-0.6,expr:'determined',look:4}});cat(150,BY,S*0.85,{dir:1,t:lt,sit:1})}
  else if(li===4){const tip=rook(300,BY,S,{t:lt,armMode:ltl<3?'reach':'down',arm:-0.2,expr:ltl<3?'determined':'happy',look:3,blink:blinkAt(lt,2)});cat(160,BY,S*0.85,{dir:1,t:lt,curl:1})}
  else{rook(360,BY,S,{t:lt,expr:'laugh',look:4});cat(560,BY-TARP_H+34,S*0.85,{dir:-1,t:lt,sit:1,grump:true,blink:blinkAt(lt,3)})}
  birds(lt,night?0:4);if(night)rainS(lt,150);
  lighting(night?0.35:1.0,night?[{x:560,y:520,r:420,a:.3}]:[])},
 post(lt,li,ltl){if(li===4)tint('20,30,60',0.25);if(li===2)label('SALT = MORE THIRST',700,250,clamp((ltl-0.5)/0.3,0,1),'#d6231c','#fff');
  if(li===4&&ltl<3.2&&false)label('1ST WATER: THROW AWAY',740,250,clamp((ltl-0.4)/0.3,0,1),'#fff');if(li===5)label('DRY SPOT: TAKEN',700,250,clamp((ltl-0.8)/0.3,0,1),'#fff')},
 hud:(li,ltl)=>H(2,{rain:li>=5||(li===4&&ltl>5)})};

/* ================= DAY 3: a real fire, step by step ================= */
SC.fire={shots:[C_(1.1,700,420),C_(1.7,760,470,true),C_(1.25,760,450,true),C_(1.35,760,470,true),C_(1.35,840,470,true),C_(1.3,700,460,true),C_(1.25,700,450,true)],
 draw(lt,li,ltl,ln){W();beachSet(lt);sailTarp(560,BY,360,1,34);[[470,BY],[560,BY],[650,BY]].forEach(([a,b])=>bucket(a,b,1,0.9));
  if(li<=0){rook(820,BY,S,{t:lt,expr:'determined',look:-3,blink:blinkAt(lt)});cat(980,BY,S*0.85,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,3)})}
  else if(li===1){const tip=rook(760,BY,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:-0.9,expr:ltl>4.5?'happy':'determined',look:3,blink:blinkAt(lt,1)});lighterP(tip.tx+8,tip.ty-10,1.3);
   if(ltl>4.5)sparks(tip.tx+8,tip.ty-34,lt,6);cat(900,BY,S*0.85,{dir:-1,t:lt,curl:1})}
  else if(li===2){rook(560,BY,S,{t:lt,armMode:'reach',arm:0.6,expr:'calm',look:3,blink:blinkAt(lt,2)});pile(720,BY,'tinder');pile(860,BY,'kindling');pile(1010,BY,'fuel')}
  else if(li===3){const tip=rook(900,BY,S,{t:lt,sit:1,drop:80,armMode:'hit',arm:Math.sin(lt*6)*0.3,expr:'determined',look:3,blink:blinkAt(lt,3)});
   line(tip.tx+10,tip.ty+30,tip.tx+90,tip.ty+40,14,'#6e4b33');path([[tip.tx+40,tip.ty+26],[tip.tx+56,tip.ty+26],[tip.tx+52,tip.ty+46],[tip.tx+44,tip.ty+46]],'#c9a27a',2);
   pile(1060,BY,'tinder');pile(1140,BY,'kindling')}
  else if(li===4){rock(980,BY+8,220,26,'#5d6167','#777b82');const st=1+clamp(ltl/(dur('fire',4)*0.75),0,1)*2.99;teepee(980,BY-14,st,lt);
   const tip=rook(840,BY,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:-0.2,expr:st>3?'happy':'determined',look:4,blink:blinkAt(lt,4)});if(st>2.9&&st<3.2)sparks(980,BY-30,lt,6);wind(lt,6,[0,300,700,200],0.8)}
  else{rock(760,BY+8,200,26,'#5d6167','#777b82');fire(760,BY-12,lt,0.9);kettle(760,BY-60,lt,li===5?clamp((ltl-1)/2,0,1):1);
   if(li===5)rook(580,BY,S,{t:lt,sit:1,drop:80,expr:'calm',look:4,blink:blinkAt(lt,5)});
   else{smoke(760,BY-120,lt,0.8,'225,225,220',300);rook(560,BY,S,{t:lt,expr:'laugh',look:4});const run=clamp((ltl-1.6)/0.8,0,1);cat(lerp(860,1080,ease(run)),BY,S*0.85,{dir:1,t:lt,sit:run<=0?1:0,phase:lt*12,w:run>0&&run<1?1:0,grump:true})}}
  birds(lt,3);lighting(1.0,[])},
 post(lt,li,ltl){if(li===0){const it=[['BOIL WATER',600],['COOK',900],['WARMTH',1170],['BE SEEN',1440]];it.forEach(([t_,X],i)=>label(t_,X,250,clamp((ltl-0.6-i*0.6)/0.3,0,1),'#fff','#000',36))}
  if(li===1)label(ltl<4.5?'DRY THE WHEEL: 1 HOUR':'SPARK!',760,250,clamp(ltl/0.3,0,1),'#fff');
  if(li===2){label('TINDER',(720-CAM.cx)*CAM.z*OUT+960,700,clamp((ltl-1.2)/0.3,0,1),'#fff','#000',34);label('KINDLING',(860-CAM.cx)*CAM.z*OUT+960,620,clamp((ltl-1.8)/0.3,0,1),'#fff','#000',34);label('FUEL',(1010-CAM.cx)*CAM.z*OUT+960,700,clamp((ltl-2.4)/0.3,0,1),'#fff','#000',34)}
  if(li===5)label('ROLLING BOIL: 1 MINUTE',700,250,clamp((ltl-1.6)/0.3,0,1),'#fff')},
 hud:()=>H(3)};

/* ================= DAY 4-7: old cans = poison, mussels, hook + line, the first fish ================= */
SC.food={shots:[C_(1.3,450,430),C_(1.45,470,440,true),C_(1.3,860,470,true),C_(1.6,880,480,true),C_(1.2,520,460,true),C_(1.6,560,480,true)],
 draw(lt,li,ltl,ln){
  if(li<=1){W();bg('lhInside');lantern(330,286,lt,true);
   if(li===0){const tip=rook(420,FL,S,{t:lt,armMode:'reach',arm:-0.6,expr:'surprised',look:-3,blink:blinkAt(lt)});rustyCan(tip.tx+10,tip.ty-6,lt,0)}
   else{const toss=ltl>dur('food',1)*0.7;const tip=rook(420,FL,S,{t:lt,armMode:toss?'down':'reach',arm:-0.6,expr:toss?'determined':'worried',look:-3,blink:blinkAt(lt)});
    if(!toss)rustyCan(tip.tx+10,tip.ty-6,lt,ltl>1.2&&ltl<4?1:0);path([[700,FL],[770,FL],[764,FL-70],[706,FL-70]],'#3d434b',4);txt('BIN',735,FL-30,16,'#ddd');if(toss)rustyCan(735,FL-74,lt,0)}
   cat(820,FL,S*0.85,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,4)});dust(lt,30);
   lighting(0.5,[{x:600,y:170,r:300,a:.6,col:'230,240,255'},{x:330,y:270,r:300,a:.6,col:'255,200,120'}]);return}
  W();rocksSet(lt);
  if(li===2){mussels(900,600,10,false);mussels(1060,606,8,false);const tip=rook(940,600,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:0.9+Math.sin(lt*3)*0.15,expr:'determined',look:-2,blink:blinkAt(lt,1)});cat(1120,600,S*0.85,{dir:-1,t:lt,sit:1})}
  else if(li===3){const tip=rook(920,600,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:-0.4+Math.sin(lt*4)*0.1,expr:'determined',look:3,blink:blinkAt(lt,2)});hookP(tip.tx+6,tip.ty-4,1.4);
   for(let k=0;k<3;k++)line(tip.tx+14,tip.ty+4,tip.tx+70,tip.ty+20+k*4,2,'#e3d29a');cat(1100,600,S*0.85,{dir:-1,t:lt,curl:1})}
  else if(li===4){const d4=dur('food',4),caught=ltl>d4*0.6;if(!caught){const tip=rook(560,600,S,{t:lt,armMode:'reach',arm:-0.7,expr:ltl<d4*0.45?'sad':'determined',look:4,blink:blinkAt(lt,2)});rod(tip,150,-0.9,Math.sin(lt*3)*8,[900,420])}
    else{fire(760,600,lt,0.9);smoke(760,540,lt,0.35,'230,230,225',220);const tip=rook(560,600,S,{t:lt,armMode:'reach',arm:-0.2,expr:'happy',look:4,blink:blinkAt(lt,2)});line(tip.tx,tip.ty,740,480,4,'#6e4b33');fish(745,478,1,ltl>d4*0.8,0.2)}
   cat(360,600,S*0.85,{dir:1,t:lt,sit:1})}
  else{fire(760,600,lt,0.9);smoke(760,540,lt,0.35,'230,230,225',220);rook(520,600,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:-0.4,expr:'calm',look:4,blink:blinkAt(lt,3)});fish(640,520,1,true,0.1);
   const lean=Math.min(1,ltl/2);cat(640+20*lean,600,S*0.85,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,8)})}
  birds(lt,3);lighting(1.0,[])},
 post(lt,li,ltl){if(li===0)label('20 YEARS OLD',400,250,clamp((ltl-2)/0.3,0,1),'#fff');
  if(li===1){[['RUST',120],['BULGING',320],['HISSING',540]].forEach(([t_,X],i)=>label(t_,X,250,clamp((ltl-0.4-i*0.7)/0.3,0,1),'#d6231c','#fff',36))}
  if(li===4){const m=montageDay(ltl,dur('food',4),[4,5,7]);dayFlip(m.day,m.k,210);if(ltl>dur('food',4)*0.8)label('WHITE + FLAKY = DONE',700,330,clamp((ltl-dur('food',4)*0.8)/0.3,0,1),'#fff')}
  if(li===5)label('SUPERVISOR',1240,420,clamp((ltl-0.6)/0.3,0,1),'#fff','#000',34)},
 hud:(li,ltl)=>H(li===4?montageDay(ltl,dur('food',4),[4,5,7]).day:li===5?7:4)};
/* ================= DAY 8: the sunburn mistake ================= */
SC.sun={shots:[C_(1.0,640,380),C_(1.3,560,430,true),C_(1.6,520,470,true),C_(1.15,700,420,true),C_(1.35,560,460,true)],
 draw(lt,li,ltl,ln){W();beachSet(lt,{glints:li===3?40:16});sailTarp(560,BY,360,1,34);[[470,BY],[560,BY],[650,BY]].forEach(([a,b])=>bucket(a,b,1,0.9));
  if(li<=0){const w=walker(lt,ln(0)+0.3,ln(0)+LDsun(0)-0.3,1000,200,BY,S,{stayside:true,side:{armMode:'hold',expr:'determined'}});line(w.x-40,BY-170*S,w.x+60,BY-176*S,10,'#8a6a4a')}
  else if(li===1){const tip=rook(640,BY,S,{t:lt,armMode:'up',expr:'happy',look:-2,blink:blinkAt(lt)});wind(lt,14,[0,200,1280,400],1.4)}
  else if(li===2){rook(520,BY,S,{t:lt,sit:1,drop:80,expr:'sad',blink:blinkAt(lt,2),tilt:Math.sin(lt*2)*0.05});blush(520,BY+80*S,S,0.45);cat(680,BY,S*0.85,{dir:-1,t:lt,sit:1})}
  else if(li===3){rook(700,BY,S,{t:lt,expr:'worried',look:-3,blink:blinkAt(lt,4)});blush(700,BY,S,0.4);cat(860,BY,S*0.85,{dir:-1,t:lt,sit:1})}
  else{rook(560,BY,S,{t:lt,sit:1,drop:80,expr:'calm',look:2,blink:blinkAt(lt,5)});blush(560,BY+80*S,S,0.2);cat(420,BY,S*0.85,{dir:1,t:lt,curl:1})}
  birds(lt,3);lighting(1.0,[])},
 post(lt,li,ltl){if(li===2)tint('255,110,40',0.18);if(li===0||li===1){O.setTransform(1,0,0,1,0,0);const g=O.createRadialGradient(1750,120,10,1750,120,420);g.addColorStop(0,'rgba(255,250,210,.9)');g.addColorStop(1,'rgba(255,250,210,0)');O.fillStyle=g;O.fillRect(1300,0,620,560)}
  if(li===1)label('WIND ≠ NO SUN',600,250,clamp((ltl-0.6)/0.3,0,1),'#fff');if(li===3)label('THE SEA REFLECTS THE SUN',700,250,clamp((ltl-2.6)/0.3,0,1),'#fff');
  if(li===4){label('NOON = SHADE',700,250,clamp((ltl-1.6)/0.3,0,1),'#7fe0d0');label('HAT: SAILCLOTH',1150,250,clamp((ltl-4)/0.3,0,1),'#7fe0d0')}},
 hud:()=>H(8)};
function LDsun(k){return dur('sun',k)}

/* ================= DAY 9-14: routine ================= */
SC.routine={shots:[C_(1.15,560,420),C_(1.4,560,470,true),C_(1.3,860,400,true),C_(1.2,640,420,true),C_(1.0,640,380,true)],
 draw(lt,li,ltl,ln){
  if(li===2||li===3){W();bg('lhInside');lantern(330,286,lt,true);const n=li===2?montageDay(ltl,dur('routine',2),[9,11,14]).day:14;tally(n,800,160,'#e8e2d0',1);
   if(li===2)rook(860,FL,S,{t:lt,armMode:'chalk',arm:-0.9+Math.sin(lt*7)*0.1,expr:'determined',look:4});
   else rook(640,FL,S,{t:lt,expr:'calm',look:2,blink:blinkAt(lt)});cat(480,FL,S*0.85,{dir:1,t:lt,sit:1,blink:blinkAt(lt,3)});dust(lt,25);
   lighting(0.42,[{x:330,y:270,r:340,a:.8,col:'255,200,120'},{x:600,y:170,r:200,a:.5,col:'230,240,255'}]);return}
  W();const surge=li===4?Math.max(0,Math.sin(clamp(ltl/1.8,0,1)*Math.PI))*1:0;beachSet(lt,{surge:surge*70});sailTarp(560,BY,360,1,34);[[470,BY],[560,BY],[650,BY]].forEach(([a,b])=>bucket(a,b,1,0.9));
  if(li<=0){rook(700,BY,S,{t:lt,armMode:'reach',arm:0.5,expr:'calm',look:-3,blink:blinkAt(lt)});cat(860,BY,S*0.85,{dir:-1,t:lt,sit:1})}
  else if(li===1){rook(560,BY,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:-0.2+Math.sin(lt*5)*0.1,expr:'determined',look:3,blink:blinkAt(lt,1)});cat(420,BY,S*0.85,{dir:1,t:lt,curl:1})}
  else{rook(300,BY,S,{t:lt,expr:'laugh',look:4});const run=clamp((ltl-0.4)/1.2,0,1);const cx=lerp(860,1180,ease(run));cat(cx,BY,S*0.85,{dir:1,phase:lt*12,w:run<1&&run>0?1:0,t:lt,grump:true})}
  birds(lt,4);lighting(1.0,[])},
 post(lt,li,ltl){if(li===0)label('MORNING: BUCKETS + BOIL',700,250,clamp(ltl/0.3,0,1),'#fff');if(li===1)label('NOON: SHADE + REPAIRS',700,250,clamp(ltl/0.3,0,1),'#fff');
  if(li===2){label('EVENING: 1 LINE',420,880,clamp(ltl/0.3,0,1),'#fff');const m=montageDay(ltl,dur('routine',2),[9,11,14]);dayFlip(m.day,m.k,210)}
  if(li===4)label('EVERY. SINGLE. TIME.',700,250,clamp((ltl-1.4)/0.3,0,1),'#fff')},
 hud:(li,ltl)=>H(li===2?montageDay(ltl,dur('routine',2),[9,11,14]).day:li<=1?9:14)};

/* ================= DAY 15: smoke signal ================= */
SC.signal={shots:[C_(1.0,640,360),C_(1.2,600,400,true),C_(1.0,640,330,true),C_(1.4,520,460,true)],
 draw(lt,li,ltl,ln){W();beachSet(lt);
  const shipX=li<=2?lerp(200,700,(lt)/40):900;if(li<=2)ship(shipX,445,0.8);
  const lit=li>=1&&(li>1||ltl>1.2);if(lit){fire(700,BY,lt,1.1);smoke(700,BY-60,lt,li===1?clamp((ltl-2.6)/1.5,0,1)*1.6+0.3:1.5,'240,240,235',460)}
  if(li<=0){const w=walker(lt,ln(0)+0.3,ln(0)+2.4,240,480,BY,S,{side:{armMode:'point',arm:-0.5,expr:'surprised'},front:{armMode:'up',expr:'shout',look:-2}})}
  else if(li===1){const tip=rook(540,BY,S,{t:lt,armMode:ltl<2.6?'reach':'hold',arm:0.3,expr:'determined',look:4,blink:blinkAt(lt)});if(ltl>2.4&&ltl<3.4){line(tip.tx,tip.ty,700,BY-30,4,'#2f5b33')}}
  else if(li===2){rook(620,BY,S,{t:lt,armMode:'cheer',expr:'shout',look:-2});const k3=clamp((ltl-2)/1.5,0,1);if(k3>0){fire(930,BY+20,lt,0.7*k3);fire(1090,BY+20,lt,0.7*k3);fire(1010,BY-10,lt,0.6*k3)}}
  else{rook(520,BY,S,{t:lt,expr:'sad',look:-4,blink:blinkAt(lt,2)});cat(380,BY,S*0.85,{dir:1,t:lt,sit:1,blink:blinkAt(lt,6)})}
  birds(lt,3);lighting(1.0,[])},
 post(lt,li,ltl){if(li===1&&ltl>2.6)label('WET SEAWEED = WHITE SMOKE',1380,250,clamp((ltl-2.8)/0.3,0,1),'#fff');},
 hud:()=>H(15)};

/* ================= night 16: the lamp turns on ================= */
SC.lamp={shots:[C_(1.2,640,430),C_(1.0,640,360,true),(ltl)=>C_(1.2,640,lerp(560,300,ease(ltl/dur('lamp',2))),true),C_(1.3,640,380,true),C_(1.0,640,360,true),C_(1.3,520,420,true)],
 draw(lt,li,ltl,ln){
  if(li<=0){W();bg('lhInside');bed(640,FL+10);const on=ltl>2.2;rook(560,FL,S,{t:lt,sit:1,drop:80,expr:on?'surprised':'worried',look:on?4:-2,tilt:on?-0.15:0,blink:blinkAt(lt)});cat(780,FL+10-126,S*0.8,{curl:1,t:lt});
   const flick=on?(hash(Math.floor(lt*12))>0.3?1:0.4):0;dust(lt,20);
   lighting(0.12+0.25*flick*clamp((ltl-2.2)/0.5,0,1),nightCuts([{x:1080,y:0,r:500,a:.8*flick,col:'255,236,170'}]));return}
  if(li===1){W();nightRocksSet(lt);birds(lt,0);
   lighting(0.5,[{x:1000,y:200,r:420,a:.95,col:'255,236,170'}]);return}
  if(li===2){W();bg('stairs');const k=ltl/dur('lamp',2);const Y=lerp(700,440,ease(k));rookBack(640+Math.sin(k*9)*120,Y,S*0.9,{t:lt,phase:lt*9,w:1,torch:true,arm:-1.3});dust(lt,30);
   lighting(0.2,[{x:640,y:Y-260,r:280,a:.6,col:'255,236,170'},{x:910,y:170,r:150,a:.4,col:'170,200,255'}]);return}
  W();lampSet(lt,'night');
  note(760,300,1.2,0.04);
  rook(470,FL,S,{t:lt,expr:li===5?'worried':'scared',look:4,blink:blinkAt(lt,3)});
  lighting(0.35,[{x:640,y:330,r:520,a:.9,col:'255,236,170'}])},
 post(lt,li,ltl){if(li===1){const sx=(1000-CAM.cx)*CAM.z*OUT+960,sy=(197-CAM.cy)*CAM.z*OUT+540;lamp(sx,sy,lt,'255,236,170',1)}
  if(li===2)stepCounter(Math.min(112,Math.floor(ltl/dur('lamp',2)*120)));
  if(li>=3){const sx=(640-CAM.cx)*CAM.z*OUT+960,sy=(330-CAM.cy)*CAM.z*OUT+540;lamp(sx,sy,lt*0.3,'255,236,170',0.55,false)}
  if(li===4)bigNote(['The ferry comes when','the lamp turns GREEN.','Day 45.'],ltl);
  if(li===5)daysBadge(29)},
 hud:(li)=>li===0||li>=3?H(16):null};

/* ================= DAY 17-20: the cut ================= */
SC.cut={shots:[C_(1.1,560,420),C_(1.4,520,460,true),C_(1.6,520,480,true),C_(1.5,430,480,true),C_(1.6,560,490,true)],
 draw(lt,li,ltl,ln){W();rocksSet(lt);
  if(li<=0){const tip=rook(560,600,S,{t:lt,armMode:'reach',arm:-0.7,expr:'calm',look:4,blink:blinkAt(lt)});rod(tip,150,-0.9,Math.sin(lt*3)*8,[900,420]);cat(380,600,S*0.85,{dir:1,t:lt,sit:1})}
  else if(li===1){const slip=ltl>1.6;if(!slip){const w=walker(lt,ln(1)+0.2,ln(1)+1.6,700,520,600,S,{stayside:true,side:{expr:'calm'}})}
   else{const k=clamp((ltl-1.6)/0.4,0,1);rook(520,600,S,{t:lt,sit:k,drop:80,expr:'shout',tilt:-0.2*k,look:2});if(ltl>2&&ltl<2.6)CAM.sx=shake(lt,6)}}
  else{const tip=rook(500,600,S,{t:lt,sit:1,drop:80,armMode:li===3&&ltl<3.5?'reach':'down',arm:0.7,expr:li===2?'worried':li===4?'laugh':'determined',look:3,blink:blinkAt(lt,2)});
   if(li===3&&ltl<3.5){x.save();x.translate(tip.tx,tip.ty);x.rotate(2.2);path([[-10,-30],[10,-30],[12,10],[-12,10]],'rgba(200,230,255,.7)',3);x.restore();drip(tip.tx+10,tip.ty+10,lt,4,4)}
   if(li>=3&&ltl>(li===3?3.5:0))bandage(500+40*S,600-4,S);else{x.fillStyle='rgba(200,30,30,.8)';x.beginPath();x.arc(500+44*S,596,7,0,7);x.fill()}
   if(li===4)cat(600,600,S*0.85,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,6)});else cat(340,600,S*0.85,{dir:1,t:lt,sit:1})}
  birds(lt,3);lighting(1.0,[])},
 post(lt,li,ltl){if(li===0)daysBadge(29-Math.min(4,Math.floor(ltl/dur('cut',0)*5)));if(li===1&&ltl>1.9&&ltl<2.3)tint('200,20,20',0.35*(1-(ltl-1.9)/0.4));
  if(li===2)label('DIRT + SEAWATER = INFECTION',700,250,clamp((ltl-1.2)/0.3,0,1),'#d6231c','#fff');
  },
 hud:(li,ltl)=>H(li<=0?17:20)};

/* ================= DAY 26: the tide ================= */
SC.tide={shots:[C_(1.0,640,380),C_(1.1,520,440,true),C_(1.0,640,380,true),(ltl)=>C_(1.25,lerp(420,900,ease(ltl/dur('tide',3))),470,true),C_(1.3,1000,430,true)],
 draw(lt,li,ltl,ln){W();bg('sandbar');
  const rise=li<=0?0:li===1?ease(ltl/dur('tide',1))*30:li===2?30+ltl*2:li===3?42+ease(ltl/dur('tide',3))*55:20;
  if(li<=0){const w=walker(lt,ln(0)+0.3,ln(0)+dur('tide',0)-0.3,1000,280,640,S*0.85,{stayside:true,side:{expr:'happy'}})}
  else if(li===1){rook(300,640,S*0.85,{t:lt,expr:ltl>2.4?'scared':'calm',look:ltl>2.4?4:-3,blink:blinkAt(lt)})}
  else if(li===2){rook(300,640,S*0.85,{t:lt,expr:'scared',look:4,blink:blinkAt(lt,2)})}
  else if(li===3){const k=ease(ltl/dur('tide',3));rookSide(lerp(300,1000,k),640+k*10,S*0.85,{t:lt,phase:lt*13,w:1,dir:1,lean:0.18,expr:'scared'})}
  else{rock(1040,640,420,110,'#585c63','#72767d');rook(1000,560,S*0.85,{t:lt,armMode:'chalk',arm:-0.3,expr:'determined',look:4,blink:blinkAt(lt,3)});line(1080,470,1180,470,5,'#f2ede3')}
  if(li>=1&&li<=3){water(lt,640-rise,{amp:4,sp:1.3,col:'rgba(63,143,181,.8)',col2:'rgba(42,111,147,.9)',x0:-60,x1:1340});surf(lt,640-rise,0,1280,1.2)}
  else water(lt,li>=4?612:668,{amp:3,sp:0.8,col:'rgba(63,143,181,.6)',col2:'rgba(42,111,147,.7)',x1:li>=4?960:1340});
  birds(lt,3);lighting(1.0,[])},
 post(lt,li,ltl){if(li===2){label('TWICE A DAY',640,250,clamp((ltl-2.6)/0.3,0,1),'#fff');label('FASTER THAN YOU WALK',1440,420,clamp((ltl-0.8)/0.3,0,1),'#d6231c','#fff')}
  if(li===3){label(ltl<dur('tide',3)/2?'KNEES':'WAIST',1500,700,1,'#fff')}if(li===4)label('HIGH WATER LINE',1400,250,clamp((ltl-1)/0.3,0,1),'#7fe0d0')},
 hud:()=>H(26)};

/* ================= DAY 27-43: countdown montage ================= */
SC.countdown={shots:[C_(1.1,640,400),C_(1.3,700,450,true),C_(1.25,640,420,true)],
 draw(lt,li,ltl,ln){
  if(li===1){W();rocksSet(lt);line(560,600,560,440,6,'#6e4b33');line(900,600,900,440,6,'#6e4b33');line(560,450,900,450,3,'#ddd');
   for(let k=0;k<6;k++){const fx=600+k*56;line(fx,450,fx,470,2,'#ddd');fish(fx,490,0.9,true,Math.PI/2+Math.sin(lt*2+k)*0.08)}
   rook(1000,600,S,{t:lt,expr:'sad',look:-3,blink:blinkAt(lt,2)});cat(420,600,S*0.85,{dir:1,t:lt,sit:1});wind(lt,8,[0,200,1280,300],0.8);lighting(0.85,[]);return}
  W();bg('lhInside');lantern(330,286,lt,true);const d=li<=0?montageDay(ltl,dur('countdown',0),[30,35,40]).day:43;tally(Math.min(d,43),800,160,'#e8e2d0',1);
  rain(lt,560,120,80,100,30);
  if(li<=0){rook(640,FL,S,{t:lt,sit:1,drop:80,expr:'worried',look:-3,blink:blinkAt(lt)});cat(800,FL,S*0.85,{curl:1,t:lt})}
  else{rook(640,FL,S,{t:lt,expr:'determined',look:4,blink:blinkAt(lt,4)});cat(480,FL,S*0.85,{dir:1,t:lt,sit:1})}
  lighting(0.2,nightCuts([{x:330,y:270,r:330,a:.85,col:'255,200,120'}]))},
 post(lt,li,ltl){flash(lightning(lt,11)*0.4);if(li<=0){const m=montageDay(ltl,dur('countdown',0),[30,35,40]);dayFlip(m.day,m.k,210)}
  if(li===1){label('SUN + WIND = DRIED FISH',760,250,clamp((ltl-0.4)/0.3,0,1),'#fff');label('NEVER ENOUGH',1500,880,clamp((ltl-4)/0.3,0,1),'#d6231c','#fff')}
  if(li===2)daysBadge(5)},
 hud:(li,ltl)=>H(li<=0?montageDay(ltl,dur('countdown',0),[30,35,40]).day:li===1?41:43)};
/* ================= DAY 44: the flood (back to the cold open) ================= */
SC.flood={shots:[C_(1.0,640,380),C_(1.2,780,430,true),(ltl)=>C_(1.2,640,lerp(560,300,ease(ltl/dur('flood',2))),true),C_(1.15,640,330,true),C_(1.2,600,420,true)],
 draw(lt,li,ltl,ln){
  if(li<=1){W();bg('lhInside');doorOpen(1);bed(640,FL+10);const lvl=li<=0?ease(ltl/2)*40:40+ltl*8;
   if(li<=0)rook(720,FL,S,{t:lt,expr:'shout',look:-3,blink:blinkAt(lt)});
   else{const w=walker(lt,ln(1)+1.0,ln(1)+dur('flood',1)-0.2,720,1000,FL,S,{stayside:true,side:{expr:'scared',armMode:'hold'}});catHead(w.x+30,FL-180*S,S*0.8,1,true)}
   cat(980,FL-130,S*0.85,{dir:-1,t:lt,sit:1});floodIn(lt,lvl);surf(lt,FL+30-lvl,80,1000,1.4);rain(lt,560,120,80,100,30);
   lighting(0.2,nightCuts([{x:150,y:400,r:300,a:.4,col:'170,200,255'},{x:600,y:170,r:120,a:.5,col:'170,200,255'}]));return}
  if(li<=3){W();bg('stairs');const k=li===2?ltl/dur('flood',2):1;const Y=lerp(700,440,ease(k));
   rookBack(640+Math.sin(k*9)*120,Y,S*0.9,{t:lt,phase:lt*11,w:li===2?1:0});catHead(640+Math.sin(k*9)*120+40,Y-190*S*0.9,S*0.7,1,true);
   water(lt,lerp(760,620,li===2?k:1)+(li===3?-ltl*4:0),{amp:6,sp:2,col:'rgba(40,90,120,.9)',col2:'rgba(15,40,60,.95)'});dust(lt,20);
   lighting(0.22,[{x:640,y:Y-240,r:300,a:.6,col:'255,220,160'},{x:910,y:170,r:160,a:.4,col:'170,200,255'}]);return}
  W();lampSet(lt,'storm');rain(lt,0,40,1280,480,90,'rgba(170,200,230,.4)');
  rook(520,FL,S,{t:lt,expr:'sad',look:4,blink:blinkAt(lt,4)});cat(660,FL,S*0.85,{dir:1,t:lt,sit:1,blink:blinkAt(lt,7)});radioBox(380,FL,0.9);
  lighting(0.3,[{x:640,y:330,r:420,a:.5,col:'200,220,255'}])},
 post(lt,li,ltl){flash(lightning(lt,13)*0.4);if(li===2)stepCounter(Math.min(112,Math.floor(ltl/dur('flood',2)*118)));if(li===1&&ltl<1.2)label('NOT OUTSIDE',700,250,1,'#d6231c','#fff');if(li===3)label('KNEE-DEEP CAN KNOCK YOU OVER',760,250,clamp((ltl-3)/0.3,0,1),'#fff')},
 hud:()=>H(44)};

/* ================= DAY 45: the green lamp ================= */
SC.deadline={shots:[C_(1.1,640,360),C_(1.3,480,470,true),C_(1.0,640,360,true),C_(1.2,520,440,true)],
 draw(lt,li,ltl,ln){
  if(li<=0){W();lampSet(lt,'dusk');rook(420,FL,S,{t:lt,expr:ltl>2.6?'surprised':'calm',look:4,blink:blinkAt(lt)});cat(280,FL,S*0.85,{dir:1,t:lt,sit:1});
   lighting(0.6,[{x:640,y:330,r:400,a:ltl>2.6?.9:0,col:'120,255,140'}]);return}
  W();nightRocksSet(lt);
  if(li===1)rook(380,620,S,{t:lt,sit:1,drop:80,expr:'calm',look:-2,blink:blinkAt(lt,2)});
  else if(li===2)rook(380,620,S,{t:lt,sit:1,drop:80,expr:'sad',look:-4,blink:blinkAt(lt,3)});
  else rook(380,620,S,{t:lt,expr:'determined',look:0,blink:blinkAt(lt,5)});
  cat(520,620,S*0.85,{dir:-1,t:lt,curl:li<3?1:0,sit:1});
  lighting(0.4,[{x:1000,y:200,r:420,a:.95,col:'120,255,140'},{x:380,y:520,r:260,a:.25}])},
 post(lt,li,ltl){if(li<=0){tint('255,120,60',0.15);if(ltl>2.6){const sx=(640-CAM.cx)*CAM.z*OUT+960,sy=(330-CAM.cy)*CAM.z*OUT+540;lamp(sx,sy,lt*0.3,'120,255,140',1,false);label('GREEN',960,250,clamp((ltl-2.8)/0.3,0,1),'#27ae60','#fff')}}
  else{const sx=(1000-CAM.cx)*CAM.z*OUT+960,sy=(197-CAM.cy)*CAM.z*OUT+540;lamp(sx,sy,lt,'120,255,140',0.9)}
  if(li===1){const h=Math.min(8,Math.floor(ltl*1.3));label(`${String((19+h)%24).padStart(2,'0')}:00`,1600,250,1,'#fff')}if(li===2)label('NO FERRY',960,250,clamp((ltl-1)/0.3,0,1),'#d6231c','#fff')},
 choice:(li,ltl)=>li===3?{opts:['A  KEEP WAITING','B  DO SOMETHING'],k:ltl,y:200}:null,
 hud:()=>H(45)};

/* ================= DAY 46: the radio ================= */
SC.radio={shots:[C_(1.35,480,460),C_(1.45,460,470,true),C_(1.3,500,450,true),C_(1.25,560,400,true)],
 draw(lt,li,ltl,ln){W();lampSet(lt,'day');
  battery(260,FL,1);radioBox(430,FL,1,true);
  if(li<=0){const tip=rook(600,FL,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:2.6+Math.sin(lt*6)*0.1,expr:'determined',look:-4,blink:blinkAt(lt)});if(ltl>2.5)sparks(330,FL-80,lt,8);cat(780,FL,S*0.85,{dir:-1,t:lt,sit:1})}
  else if(li===1){rook(600,FL,S,{t:lt,sit:1,drop:80,expr:'surprised',look:-4,blink:blinkAt(lt,2)});cat(780,FL,S*0.85,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,4)})}
  else if(li===2){rook(600,FL,S,{t:lt,sit:1,drop:80,expr:ltl<dur('radio',2)*0.6?'shout':'sad',look:-4,blink:blinkAt(lt,3)});cat(780,FL,S*0.85,{dir:-1,t:lt,sit:1})}
  else{rook(600,FL,S,{t:lt,sit:1,drop:80,expr:'determined',look:2,tilt:-0.12,blink:blinkAt(lt,5)});cat(430,FL-62,S*0.85,{curl:1,t:lt})}
  if(li===1||li===2){for(let k=0;k<3;k++){const ph=(lt*0.8+k/3)%1;x.strokeStyle=`rgba(255,255,255,${1-ph})`;x.lineWidth=3;x.beginPath();x.arc(478,FL-160,20+ph*60,-0.9,0.9);x.stroke()}}
  birds(lt,3);lighting(0.92,[])},
 post(lt,li,ltl){if(li===0)label('SOLAR BATTERY',(260-CAM.cx)*CAM.z*OUT+960,250,clamp((ltl-3)/0.3,0,1),'#fff');
  if(li===1)label('CHANNEL 16 = EMERGENCY',760,250,clamp((ltl-1.5)/0.3,0,1),'#fff');
  if(li===2){O.save();O.setTransform(1,0,0,1,0,0);O.globalAlpha=clamp(ltl/0.3,0,1);bubble('MAYDAY, MAYDAY, MAYDAY',700,300,40);O.restore();label('RANGE: ONLY A FEW MILES',700,880,clamp((ltl-dur('radio',2)*0.65)/0.3,0,1),'#d6231c','#fff')}
  if(li===3){O.font='900 40px "DejaVu Sans"';O.fillStyle='rgba(255,255,255,.8)';for(let k=0;k<3;k++){const ph=(lt*0.6+k/3)%1;O.globalAlpha=1-ph;O.fillText('z',(430-CAM.cx)*CAM.z*OUT+990+k*16+ph*20,(FL-120-CAM.cy)*CAM.z*OUT+540-ph*110)}O.globalAlpha=1}},
 hud:()=>H(46)};
/* ================= DAY 47-59: waiting + the fish on the top step ================= */
SC.wait={shots:[C_(1.0,640,360),C_(1.0,640,360,true),C_(1.35,640,440,true)],
 draw(lt,li,ltl,ln){
  if(li===1){W();nightRocksSet(lt);lighting(0.4,[{x:640,y:520,r:600,a:.2}]);return}
  W();const night=li===0||ltl<dur('wait',2)*0.5;lampSet(lt,night?'night':'day');
  path([[760,FL],[860,FL],[856,FL-8],[764,FL-8]],'#e8e2d0',3);
  if(li===0){switchBox(1000,FL-150,sosOn(ltl));const on=sosOn(ltl);rook(960,FL,S,{t:lt,armMode:'reach',arm:on?-0.5:-0.3,expr:'determined',look:4,blink:blinkAt(lt)});cat(1140,FL,S*0.85,{dir:-1,t:lt,sit:1})}
  else if(night){fish(810,FL-16,1,true,0);const w=walker(lt,ln(2)+0.2,ln(2)+2.2,420,700,FL,S,{side:{expr:'calm',armMode:'hold'},front:{expr:'calm',look:3}})}
  else{rook(600,FL,S,{t:lt,expr:'surprised',look:4,blink:blinkAt(lt,2)});cat(450,FL,S*0.85,{dir:1,t:lt,sit:1,blink:blinkAt(lt,3)})}
  dust(lt,20);lighting(night?0.25:0.9,night?[{x:640,y:330,r:420,a:li===0&&!sosOn(ltl)?0.15:.6,col:'255,236,170'}]:[])},
 post(lt,li,ltl){if(li===0){const sx=(640-CAM.cx)*CAM.z*OUT+960,sy=(330-CAM.cy)*CAM.z*OUT+540;if(sosOn(ltl))lamp(sx,sy,lt*0.3,'255,236,170',1,false)}
  if(li===1){const sx=(1000-CAM.cx)*CAM.z*OUT+960,sy=(197-CAM.cy)*CAM.z*OUT+540;if(sosOn(ltl))lamp(sx,sy,lt*0.5,'255,236,170',1);const m=montageDay(ltl,dur('wait',1),[50,55,58]);dayFlip(m.day,m.k,450,1150);daysBadge(60-m.day)}
  if(li===2&&ltl>dur('wait',2)*0.5)label('GONE',1290,620,clamp((ltl-dur('wait',2)*0.5-0.4)/0.3,0,1),'#d6231c','#fff')},
 hud:(li,ltl)=>H(li<=0?47:li===1?montageDay(ltl,dur('wait',1),[50,55,58]).day:59)};
/* ================= DAY 60: rescue + the last note ================= */
SC.rescue={shots:[C_(1.0,640,380),C_(1.25,640,440,true),(ltl)=>C_(1.2,640,lerp(560,300,ease(ltl/dur('rescue',2))),true),C_(1.4,760,330,true),C_(1.0,640,360,true)],
 draw(lt,li,ltl,ln){
  if(li<=1){W();beachSet(lt);
   const bx=li<=0?lerp(-200,420,ease(ltl/dur('rescue',0))):420;fishBoat(bx,540,0.9,lt);
   if(li<=0)rook(800,BY,S,{t:lt,armMode:'cheer',expr:'laugh',look:-4});
   else{rook(720,BY,S,{t:lt,armMode:'hold',expr:'happy',look:-3,blink:blinkAt(lt)});catHead(720+50,BY-200*S,S*0.85,1);label('NOPE.',1400,330,clamp((ltl-1.4)/0.3,0,1),'#fff','#000',36)}
   birds(lt,5);lighting(1.0,[]);return}
  if(li===2){W();bg('stairs');const k=ltl/dur('rescue',2);const Y=lerp(700,440,ease(k));rookBack(640+Math.sin(k*9)*120,Y,S*0.9,{t:lt,phase:lt*10,w:1});dust(lt,30);
   lighting(0.75,[{x:910,y:170,r:260,a:.6,col:'255,250,230'}]);return}
  W();lampSet(lt,'day');
  path([[760,FL],[860,FL],[856,FL-8],[764,FL-8]],'#e8e2d0',3);fish(810,FL-16,1,true,0);note(760,300,1.2,0.04);
  rook(470,FL,S,{t:lt,expr:'surprised',look:4,blink:blinkAt(lt,3)});
  lighting(0.85,[])},
 post(lt,li,ltl){if(li===4)bigNote(['You keep following my lights.','Good. Next time,','I will need YOU.'],ltl)},
 hud:()=>H(60)};

/* ================= ending: recap + question ================= */
const RECAP=['FLOAT FIRST','NO SEAWATER','3 SIZES OF FUEL','BULGING CAN? NO','KNOW THE TIDES','GO UP, NOT OUT'];
SC.tease={shots:[C_(1.0,640,380),C_(1.0,640,380,true),C_(1.2,640,420,true)],
 draw(lt,li,ltl,ln){W();beachSet(lt);
  const bx=li<=0?lerp(420,260,ease(ltl/8)):260;fishBoat(bx,540,0.8,lt);
  if(li<=0){rookBack(bx+20,510,S*0.6,{t:lt});catHead(bx+44,510-200*S*0.6,S*0.55,1)}
  else{rook(700,BY,S,{t:lt,armMode:li===2?'cheer':'down',expr:'happy',look:li===1?-3:0,hop:li===2?Math.abs(Math.sin(lt*5))*8:0,blink:blinkAt(lt)});cat(860,BY,S*0.85,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,4)})}
  birds(lt,5);lighting(1.0,[])},
 post(lt,li,ltl){tint('255,170,90',0.12);if(li===1){const d=dur('tease',1);RECAP.forEach((t_,i)=>{const a=clamp((ltl-0.2-i*d/6.5)/0.25,0,1);label(t_,i<3?470:1450,300+(i%3)*160,a,'#7fe0d0','#000',42)})}
  if(li===2){label('WHICH TIP SAVES YOU? ↓',960,200,clamp(ltl/0.3,0,1));label('SUBSCRIBE',1500,640,clamp((ltl-2.4)/0.3,0,1),'#d6231c','#fff',54)}}};
