/* Rook Survives – Episode 2: 60 Days Trapped in a Frozen Shopping Mall
   Rules: side view for every walk (walker / rookSide), back view for climbing + walking away,
   front view only standing / sitting / lying. Every scene shows a real survival task.
   SURVIVAL TIP cards come automatically from script.py (engine tipsFor). Humor: light (Pebble). */
const C_=(z,cx,cy,cut)=>({z,cx,cy,cut});
const SC={};
const S=1.05,FL=590;
const blinkAt=(lt,seed=0)=>hash(Math.floor(lt*2.3)+seed)>0.93;
const dur=(id,k)=>{const s=TL.scenes.find(q=>q.id===id);return s.lines[clamp(k,0,s.lines.length-1)].dur};
const shake=(lt,a)=>Math.sin(lt*47)*a+Math.sin(lt*31)*a*0.6;
const mouthF=(X,Y,s,sit=0,drop=70)=>[X,Y+(-196+sit*drop)*s];
const mouthS=(X,Y,s,dir=1)=>[X+dir*44*s,Y-198*s];
/* ---------- supplies: numbers that match the narration ---------- */
const TEMPS=[[1,6],[2,3],[3,0],[5,-4],[7,-5],[14,-7],[16,-8],[25,-10],[27,-11],[37,-11],[38,-14],[39,-9],[40,-9],[41,-12],[42,-10],[59,-3],[60,0]];
function tempAt(d){for(let i=1;i<TEMPS.length;i++)if(d<=TEMPS[i][0]){const [a,ta]=TEMPS[i-1],[b,tb]=TEMPS[i];return Math.round(lerp(ta,tb,(d-a)/Math.max(1,b-a)))}return 0}
function H(d,o={}){const food=d<=2?0:d<=4?40:d<=41?40-(d-4):23-(d-41);const water=d<4?0:(d>=38&&d<=41)?3:6;
 const bat=d<5?2:d<16?16-Math.round((d-5)*4/11):d<=35?Math.max(0,Math.round(12-(d-16)*12/19)):d<41?0:24-Math.round((d-41)/2);
 const h=Object.assign({day:d,water,food,bat,temp:tempAt(d)},o);h.low=h.bat<=2;return h}
/* ---------- props ---------- */
function tent(X,Y,k=1,blankets=true){if(k<=0)return;x.save();x.translate(X,Y);
 const p=clamp(k/0.35,0,1),f=clamp((k-0.35)/0.35,0,1),b=blankets?clamp((k-0.7)/0.3,0,1):0;
 line(-120,0,0,-170*p,6,'#555');line(120,0,0,-170*p,6,'#555');
 if(f>0){x.globalAlpha=f;path([[-130,0],[0,-175],[130,0]],'#e67e22',5);path([[-40,0],[0,-80],[40,0]],'#2b1a10',4);line(0,-175,0,-80,3,'rgba(0,0,0,.3)');x.globalAlpha=1}
 if(b>0){x.save();x.translate(0,-200*(1-b));path([[-150,-20],[-20,-180],[30,-170],[-60,-10]],'#8e44ad',4);path([[20,-176],[150,-10],[80,0],[-10,-150]],'#2e86de',4);for(let i=0;i<4;i++)line(-120+i*30,-30-i*30,-80+i*30,-20-i*30,2,'rgba(255,255,255,.3)');x.restore()}
 x.restore()}
function cardboard(X,Y,n){for(let i=0;i<n;i++)path([[X-150,Y-i*9],[X+150,Y-i*9],[X+150,Y-i*9-9],[X-150,Y-i*9-9]],i%2?'#b8895a':'#c99a68',3)}
function trashBag(X,Y,s=1,melt=0){x.save();x.translate(X,Y);x.scale(s,s);path([[-34,0],[-38,-30],[-20,-48],[20,-48],[38,-30],[34,0]],'#1d1f22',4);path([[-8,-48],[0,-60],[8,-48]],'#1d1f22',3);
 line(-20,-34,-6,-14,3,'rgba(255,255,255,.25)');if(melt>0){x.fillStyle=`rgba(120,190,255,${0.35+0.2*Math.sin(melt*6)})`;x.fillRect(-28,-8-14*melt,56,8+14*melt)}x.restore()}
function heater(X,Y,s=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-40,0],[40,0],[40,-80],[-40,-80]],'#c0392b',4);path([[-30,-70],[30,-70],[30,-20],[-30,-20]],'#2b2b2b',3);for(let i=0;i<4;i++)line(-26,-62+i*12,26,-62+i*12,3,'#e67e22');circ(28,-10,5,'#ddd',2);x.restore()}
function shovel(X,Y,ang){x.save();x.translate(X,Y);x.rotate(ang);line(0,0,120,0,6,'#6e4b33');path([[116,-18],[160,-22],[164,22],[116,18]],'#9aa3ad',4);x.restore()}
function bottle(X,Y,s=1,full=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-10,-30],[10,-30],[12,10],[-12,10]],'rgba(200,230,255,.6)',3);x.fillStyle='rgba(80,160,230,.8)';x.fillRect(-10,10-38*full,20,38*full);path([[-5,-38],[5,-38],[5,-30],[-5,-30]],'#2e86de',3);x.restore()}
function catHead(X,Y,s=1,dir=1){x.save();x.translate(X,Y);x.scale(s*dir,s);path([[-13,-8],[-10,-26],[-1,-12]],GREY,4);path([[5,-12],[14,-26],[15,-6]],GREY,4);circ(0,0,16,GREY,4);circ(-2,-2,3,OL,0);circ(8,-2,3,OL,0);path([[3,5],[8,5],[5.5,8]],'#e88c99',0);x.restore()}
function cracks(cx,cy,k,seed=3){if(k<=0)return;x.save();x.lineCap='round';for(let b=0;b<9;b++){let px=cx,py=cy;const a0=b/9*Math.PI*2+hash(b+seed);x.beginPath();x.moveTo(px,py);
 const n=Math.floor(7*k);for(let j=0;j<n;j++){const a=a0+(hash(b*13+j+seed)-.5)*0.9;px+=Math.cos(a)*26;py+=Math.sin(a)*14;x.lineTo(px,py)}x.lineWidth=3;x.strokeStyle='rgba(255,255,255,.95)';x.stroke()}x.restore()}
function note(X,Y,s=1,rot=0.05){x.save();x.translate(X,Y);x.rotate(rot);x.scale(s,s);path([[-26,-18],[26,-18],[26,18],[-26,18]],'#fff3c4',3);for(let i=0;i<3;i++)line(-18,-8+i*9,16-i*6,-8+i*9,2,'#c0392b');x.restore()}
function heli(X,Y,s,t){x.save();x.translate(X,Y);x.scale(s,s);ell(0,0,60,26,'#d35400',5);path([[50,-6],[150,-14],[154,0],[50,10]],'#d35400',4);path([[-40,-12],[-10,-12],[-14,14],[-44,10]],'#9fd8ff',3);
 line(-20,26,-30,44,4);line(30,26,40,44,4);line(-50,44,60,44,5);line(0,-26,0,-38,5);const r=90*Math.abs(Math.sin(t*40));ell(0,-40,r+10,5,'rgba(40,40,40,.55)',0);line(150,-8,150-14*Math.sin(t*50),-40,3,'#333');x.restore()}
function sleepingBag(X,Y,s=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-140,0],[120,0],[150,-30],[120,-60],[-140,-60]],'#3c8dbc',5);for(let i=1;i<5;i++)line(-140+i*55,-58,-140+i*55,-2,3,'#2a6a92');x.restore()}
function blanketOver(X,Y,s=1){x.save();x.translate(X,Y);x.scale(s,s);path([[-80,0],[-60,-150],[0,-190],[60,-150],[80,0]],'#8e44ad',5);for(let i=0;i<3;i++)line(-50+i*40,-140,-60+i*45,-10,3,'rgba(255,255,255,.25)');x.restore()}
/* ---------- screen overlays ---------- */
function stamp(t_,k,X=960,Y=430,col='#d6231c'){if(k<=0)return;O.setTransform(1,0,0,1,0,0);const sc=1+1.5*Math.max(0,1-k/0.18);O.save();O.translate(X,Y);O.rotate(-0.12);O.scale(sc,sc);O.globalAlpha=clamp(k/0.1,0,1);
 O.font='900 92px "DejaVu Sans"';const w=O.measureText(t_).width+60;O.lineWidth=10;O.strokeStyle=col;O.strokeRect(-w/2,-80,w,110);O.fillStyle=col;O.textAlign='center';O.fillText(t_,0,8);O.restore()}
function label(t_,X,Y,a=1,bgc='#ffd23f',fg='#000',size=40){if(a<=0)return;O.setTransform(1,0,0,1,0,0);O.save();O.globalAlpha=clamp(a,0,1);O.font=`900 ${size}px "DejaVu Sans"`;const w=O.measureText(t_).width+44;
 O.fillStyle=bgc;O.beginPath();O.roundRect(X-w/2,Y-size-12,w,size+30,14);O.fill();O.lineWidth=5;O.strokeStyle='#000';O.stroke();O.fillStyle=fg;O.textAlign='center';O.fillText(t_,X,Y);O.restore()}
function panel(X,Y,w,h,a=1){O.setTransform(1,0,0,1,0,0);O.globalAlpha=clamp(a,0,1);O.fillStyle='rgba(15,20,28,.88)';O.beginPath();O.roundRect(X,Y,w,h,24);O.fill();O.lineWidth=6;O.strokeStyle='#fff';O.stroke();O.globalAlpha=1}
function bigNote(lines_,k,col='#c0392b'){O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(0,0,0,${0.55*clamp(k/0.3,0,1)})`;O.fillRect(0,0,1920,1080);O.save();O.translate(960,470);O.rotate(-0.03);
 const a=ease(k/0.4);O.scale(0.8+0.2*a,0.8+0.2*a);O.globalAlpha=a;O.fillStyle='#fff3c4';O.fillRect(-560,-250,1120,470);O.lineWidth=6;O.strokeStyle='#000';O.strokeRect(-560,-250,1120,470);O.restore();
 lines_.forEach((l,i)=>scrawl(l,470,320+i*110,62,col,-0.03,(k-0.4-i*0.9)/1.1))}
function thermo(X,Y,v,a=1){O.setTransform(1,0,0,1,0,0);O.save();O.globalAlpha=clamp(a,0,1);O.translate(X,Y);O.fillStyle='#eef6ff';O.lineWidth=6;O.strokeStyle='#000';O.beginPath();O.roundRect(-22,-230,44,240,22);O.fill();O.stroke();
 O.beginPath();O.arc(0,40,40,0,7);O.fillStyle='#3498db';O.fill();O.stroke();const h=clamp((v+25)/45,0,1)*210;O.fillStyle='#3498db';O.fillRect(-10,10-h,20,h+10);
 O.font='900 64px "DejaVu Sans"';O.textAlign='left';O.lineWidth=10;O.strokeText((v>0?'+':'')+v+'°C',60,-80);O.fillStyle='#9fd8ff';O.fillText((v>0?'+':'')+v+'°C',60,-80);O.restore()}
function iconRow(list,X,Y,step,k,s=1.3){O.setTransform(1,0,0,1,0,0);list.forEach((ty,i)=>{const a=clamp((k-i*0.12)/0.25,0,1);if(a>0)icon(ty,X+i*step,Y,s*a)})}
function rewindFx(k){O.setTransform(1,0,0,1,0,0);for(let i=0;i<14;i++){const yy=hash(i+Math.floor(k*60))*1080;O.fillStyle=`rgba(255,255,255,${0.25*k})`;O.fillRect(0,yy,1920,3+hash(i)*10)}
 O.fillStyle=`rgba(255,255,255,${0.6*k*k})`;O.fillRect(0,0,1920,1080);O.font='900 60px "DejaVu Sans"';O.textAlign='center';O.fillStyle=`rgba(0,0,0,${k})`;O.fillText('◀◀  DAY 1',960,560)}
function glow(tip){line(tip.tx-6,tip.ty-26,tip.tx+6,tip.ty+12,9,'#7CFC00');line(tip.tx-6,tip.ty-26,tip.tx+6,tip.ty+12,3,'#eaffd0')}
function nightCuts(extra=[]){return [{x:640,y:40,r:520,a:.35,col:'170,200,255'}].concat(extra)}

/* ================= COLD OPEN: Day 38, 3 a.m. ================= */
SC.cold={shots:[C_(1.0,640,380),C_(1.9,640,190,true),C_(1.25,560,420,true),C_(1.45,560,440),C_(1.0,640,370,true)],
 draw(lt,li,ltl,ln){W();bg('camping');
  const ck=li<1?0:li===1?ease(ltl/5):1;cracks(640,100,ck);if(li>=2)snow(lt,50+li*20,[540,100,220,500],10,1.2);
  tent(600,FL,1);
  if(li<2)cat(760,FL,S*0.9,{curl:1,t:lt});else cat(720,FL,S*0.9,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,4)});
  if(li>=2)CAM.sx=shake(lt,3);
  const tip=rook(400,FL,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:li>=1?-1.3:-0.6,expr:li>=1?'scared':'worried',look:li===0?2:0,tilt:li===1?-0.12:0,blink:blinkAt(lt)});glow(tip);
  const [mx,my]=mouthF(400,FL,S,1,80);breath(mx,my,lt,1,1);
  lighting(0.12,nightCuts([{x:tip.tx,y:tip.ty,r:330,a:.85,col:'120,255,120'},{x:400,y:470,r:200,a:.4}]))},
 post(lt,li,ltl){frost(0.45);if(li===3)countdownBadge(Math.max(0,9-Math.floor(ltl*2.5)));if(li===4&&ltl>2.4)rewindFx(clamp((ltl-2.4)/1.6,0,1))},
 choice:(li,ltl)=>li===3?{opts:['A  PEBBLE','B  BLANKETS','C  BACKPACK'],k:ltl}:null,
 hud:()=>H(38)};

/* ================= DAY 1: blizzard + shutters ================= */
SC.arrival={shots:[C_(1.0,640,380),C_(1.25,600,440),C_(1.0,600,370,true),(ltl)=>C_(lerp(1.0,1.15,ease(ltl/5)),640,400,true)],
 draw(lt,li,ltl,ln){
  if(li<=1){W();bg('mallOut');const Y=650;
   const sh=li<1?0:ease(ltl/6.2);path([[500,360],[780,360],[780,360+170*sh],[500,360+170*sh]],'#6c737c',4);for(let yy=366;yy<360+170*sh;yy+=12)line(502,yy,778,yy,2,'#4d535b');
   let tip;
   if(li<=0){const w=walker(lt,ln(0)+0.2,ln(0)+6.0,40,420,Y,S,{stayside:true,side:{lean:0.14,expr:'worried'}});catHead(w.x+20*S,Y-150*S,S*0.9);}
   else if(ltl<3.2){const w=walker(lt,ln(1),ln(1)+3.2,420,640,Y,S,{stayside:true,side:{lean:0.12,expr:'scared'}});catHead(w.x+20*S,Y-150*S,S*0.9)}
   else{const k=ease((ltl-3.2)/2.2);rookBack(640,lerp(Y,575,k),S*lerp(1,0.78,k),{t:lt,phase:(ltl-3.2)*9,w:k<1?1:0})}
   snow(lt,260,[0,0,1280,720],-420,1.3);for(let k=0;k<26;k++){const yy=hash(k)*720,xx=((hash(k+3)*1600-lt*900)%1600+1600)%1600-160;line(xx,yy,xx+80,yy-6,2,'rgba(255,255,255,.35)')}
   lighting(0.55,[{x:640,y:460,r:360,a:.6,col:'255,217,138'},{x:110,y:340,r:200,a:.6}]);return}
  if(li===2){W();bg('entrance');const k=clamp((ltl-2.0)/0.35,0,1);
   if(k<1){const h=230*(1-k);O.fillStyle='#e9f1f8';O.fillRect(120,590-h,840,h);snow(lt,60,[120,590-h,840,h],-400,1.2)}
   if(ltl>2.35&&ltl<2.9)CAM.sx=shake(lt,9);
   cat(840,FL,S*0.9,{dir:-1,t:lt,sit:1});
   rook(700,FL,S,{t:lt,expr:ltl<2.0?'surprised':'scared',look:-4,tilt:ltl>2.35?-0.06:0,blink:blinkAt(lt)});
   const [mx,my]=mouthF(700,FL,S);breath(mx,my,lt,-1,2);
   const on=ltl<0.9||(ltl<1.8&&hash(Math.floor(lt*14))>0.5);lighting(on?0.85:0.22,[{x:540,y:420,r:420,a:.4,col:'200,220,240'},{x:1110,y:220,r:140,a:.6,col:'90,255,150'}]);return}
  W();bg('atrium');cat(560,FL,S*0.9,{dir:1,t:lt,sit:1,blink:blinkAt(lt,6)});
  const tip=rook(660,FL,S,{t:lt,armMode:'reach',arm:-0.5,expr:'worried',look:-2,blink:blinkAt(lt,2)});
  path([[tip.tx-12,tip.ty-24],[tip.tx+12,tip.ty-24],[tip.tx+12,tip.ty+10],[tip.tx-12,tip.ty+10]],'#222',3);
  const [mx,my]=mouthF(660,FL,S);breath(mx,my,lt,1,3);if(ltl>0.8)bubble('NO SIGNAL',760,330,30);
  lighting(0.3,[{x:640,y:40,r:620,a:.45,col:'170,200,255'},{x:1110,y:500,r:120,a:.4,col:'90,255,150'}])},
 hud:(li)=>li>=2?H(1,{water:0,food:0,bat:2}):null};

/* ================= night 1: floor steals heat ================= */
SC.night1={shots:[C_(1.3,480,470),C_(1.7,420,470,true),C_(1.15,420,440,true),C_(1.35,560,470,true)],
 draw(lt,li,ltl,ln){W();bg('atrium');
  if(li<=1){const sx=shake(lt,li===1?2.2:1.2);rook(620+sx,612,S,{t:lt,lie:1,expr:'worried',blink:blinkAt(lt,1)});
   if(li===1){for(let k=0;k<7;k++){const ax=420+k*32,ph=((lt*0.8+k*0.13)%1);O.save();O.globalAlpha=1-ph;O.strokeStyle='#ff8a3d';O.lineWidth=5;O.beginPath();for(let s_=0;s_<=10;s_++){const yy=FL+20+ph*60+s_*4;O.lineTo(ax+Math.sin(s_*1.2+lt*6)*5,yy)}O.stroke();O.restore()}}
   breath(380,FL-10,lt,-1,1,0.8);cat(860,FL+20,S*0.9,{curl:1,t:lt})}
  else if(li===2){const n=ltl<2.8?0:1+Math.min(2,Math.floor((ltl-2.8)/0.9));cardboard(520,665,n);
   if(ltl<2.8){const w=walker(lt,ln(2)+0.1,ln(2)+2.6,140,400,FL,S,{stayside:true,side:{armMode:'hold',expr:'determined'}});path([[w.x+30*S,FL-178*S],[w.x+110*S,FL-178*S],[w.x+110*S,FL-120*S],[w.x+30*S,FL-120*S]],'#c99a68',3)}
   else rook(380,FL,S,{t:lt,armMode:'reach',arm:0.6,expr:'determined',look:3,blink:blinkAt(lt)});
   cat(860,FL,S*0.9,{curl:1,t:lt});const [mx,my]=mouthF(380,FL,S);if(ltl>2.8)breath(mx,my,lt,1,2)}
  else{cardboard(520,665,3);rook(760,590,S,{t:lt,lie:1,expr:'worried',look:4,blink:blinkAt(lt,2)});cat(560,638,S*0.9,{curl:1,t:lt});
   O.font='900 40px "DejaVu Sans"';O.fillStyle='rgba(255,255,255,.75)';for(let k=0;k<3;k++){const ph=(lt*0.6+k/3)%1;O.globalAlpha=1-ph;O.fillText('z',580+k*14+ph*20,500-ph*110)}O.globalAlpha=1}
  lighting(0.2,nightCuts([{x:520,y:540,r:340,a:.55,col:'140,170,230'}]));dust(lt,30)},
 post(lt,li,ltl){frost(0.35);if(li===2&&ltl>2.8)label('3 LAYERS',1500,820,clamp((ltl-4.6)/0.3,0,1))},
 hud:()=>H(1,{water:0,food:0,bat:2})};

/* ================= DAY 2: exits + the sweat mistake ================= */
SC.exits={shots:[(ltl)=>C_(1.05,640,400,true),C_(1.3,980,420,true),C_(1.8,520,440,true),C_(1.3,980,420,true),C_(1.1,900,400,true)],
 draw(lt,li,ltl,ln){
  const dig=(slow)=>{W();bg('entrance');O.fillStyle='#0d1014';O.fillRect(1022,252,176,336);O.fillStyle='#eef4f9';O.fillRect(1030,262,160,324);
   const hole=li>=3?1:clamp(ltl/5,0,1);ell(1110,520,40+hole*30,50+hole*30,'#9fb3c8',0);path([[1200,250],[1250,270],[1250,600],[1200,590]],'#a93226',4);
   const sp=slow?3:9,sw=Math.sin(lt*sp);const X=960;
   rookSide(X,FL,S,{t:lt,dir:1,armMode:'hold',expr:slow?'calm':'determined',lean:0.12+sw*0.05});shovel(X+40*S,FL-145*S,0.5+sw*0.35);
   for(let k=0;k<6;k++){const ph=((lt*(slow?0.8:2)+k/6)%1);ell(1090-ph*260,FL-60-Math.sin(ph*Math.PI)*120,10,8,'#f4f8fb',2)}
   if(!slow){for(let k=0;k<3;k++){const ph=((lt*1.5+k/3)%1);O.fillStyle=`rgba(140,200,255,${1-ph})`;O.beginPath();O.ellipse(X+10+k*12,FL-300+ph*60,4,7,0,0,7);O.fill()}}
   const [mx,my]=mouthS(X,FL,S,1);breath(mx,my,lt,1,4,slow?0.7:1.2);snow(lt,30,[1030,262,160,324],10,0.8);
   lighting(0.72,[{x:1110,y:420,r:260,a:.5,col:'220,235,255'}])};
  if(li<=0){const sub=Math.min(2,Math.floor(ltl/(dur('exits',0)/3)));
   if(sub===0){W();bg('entrance');walker(lt,ln(0),ln(0)+1.5,300,560,FL,S,{side:{expr:'worried'},front:{expr:'worried',look:-3}});lighting(0.7,[{x:540,y:360,r:420,a:.4,col:'200,220,240'}]);dust(lt,30)}
   else if(sub===1){W();bg('food');path([[60,300],[220,300],[220,590],[60,590]],'#5d646d',5);for(let k=0;k<5;k++)path([[70+(k%2)*40,590-k*52],[170+(k%2)*40,590-k*52],[170+(k%2)*40,540-k*52],[70+(k%2)*40,540-k*52]],'#b8895a',3);
    rookSide(300,FL,S,{t:lt,dir:-1,lean:0.25,expr:'determined',armMode:'point',arm:0.2});lighting(0.6,[]);dust(lt,30)}
   else{W();bg('third');path([[180,250],[330,250],[330,590],[180,590]],'#7f8c8d',5);txt('ROOF',255,240,22,'#fff');icicles(252,180,330,6);frostRim(250,180,330);
    rookBack(300,FL,S,{t:lt,torch:true,arm:-0.4+Math.sin(lt*14)*0.08});lighting(0.45,[{x:255,y:400,r:240,a:.4,col:'200,220,240'}]);snow(lt,20,[180,250,150,340],0,0.8)}
   return}
  if(li===1||li===3)return dig(li===3);
  if(li===2){W();bg('atrium');cardboard(520,FL+30,3);const sx=shake(lt,2.5);rook(520+sx,FL+3,S,{t:lt,sit:1,drop:80,expr:'sad',blink:blinkAt(lt)});
   for(let k=0;k<5;k++)ell(490+k*16,FL-170+hash(k)*40,4,6,'rgba(90,160,240,.9)',0);const [mx,my]=mouthF(520,FL+3,S,1,80);breath(mx,my,lt,1,5);
   lighting(0.13,nightCuts([{x:520,y:480,r:200,a:.3}]));return}
  W();bg('entrance');O.fillStyle='#0d1014';O.fillRect(1022,252,176,336);O.fillStyle='#eef4f9';O.fillRect(1030,262,160,324);ell(1110,520,70,80,'#9fb3c8',0);path([[1200,250],[1250,270],[1250,600],[1200,590]],'#a93226',4);
  shovel(880,FL-20,-0.2);rook(880,FL,S,{t:lt,expr:'worried',look:4,tilt:-0.06,blink:blinkAt(lt)});const [mx,my]=mouthF(880,FL,S);breath(mx,my,lt,1,6);snow(lt,30,[1030,262,160,324],10,0.8);
  lighting(0.72,[{x:1110,y:420,r:260,a:.5,col:'220,235,255'}])},
 post(lt,li,ltl){frost(0.3);
  if(li===0){const d=dur('exits',0)/3,sub=Math.min(2,Math.floor(ltl/d));stamp(['BURIED','BLOCKED','FROZEN SHUT'][sub],ltl-sub*d-0.4)}
  if(li===1)label(['+1 HOUR','+2 HOURS','+3 HOURS'][Math.min(2,Math.floor(ltl/2))],420,240,1,'#fff');
  if(li===2)label('WET = COLD',420,240,clamp(ltl-1.2,0,1),'#9fd8ff')},
 choice:(li,ltl)=>li===4&&ltl>0.6?{opts:['A  KEEP DIGGING','B  SAVE STRENGTH'],k:ltl-0.6}:null,
 hud:()=>H(2,{water:0,food:0,bat:2})};

/* ================= DAY 3: food court, frozen pipes, snow trap ================= */
SC.food={shots:[(ltl)=>C_(lerp(1.0,1.15,ease(ltl/10)),640,400),C_(1.3,860,400,true),C_(2.2,1020,330,true),C_(1.6,560,380,true),C_(1.5,600,470,true)],
 draw(lt,li,ltl,ln){W();bg('food');
  const pile=()=>{path([[580,FL+40],[600,FL+14],[640,FL+6],[680,FL+22],[690,FL+40]],'#f4f8fb',3);ell(640,FL+26,18,6,'#f4d03f',0)};
  let tip;
  if(li<=0){const w=walker(lt,ln(0)+0.2,ln(0)+3.4,60,560,FL,S,{side:{expr:'worried'},front:{expr:'happy',look:Math.sin(lt*0.8)*4}});
   cat(w.x-140,FL,S*0.9,{dir:1,phase:w.x/40,w:w.moving?1:0,t:lt,sit:w.moving?0:1});const [mx,my]=w.moving?mouthS(w.x,FL,S,1):mouthF(w.x,FL,S);breath(mx,my,lt,1,7)}
  else if(li===1){const o=ease(ltl/0.8);path([[1080,150],[1080+170*(1-o)+6*o,150-10*o],[1080+170*(1-o)+6*o,450+10*o],[1080,450]],'#aeb6bf',4);
   if(o>0.5){for(let r=0;r<4;r++)for(let k=0;k<4;k++)path([[1100+k*36,190+r*60],[1126+k*36,190+r*60],[1126+k*36,226+r*60],[1100+k*36,226+r*60]],['#e67e22','#f1c40f','#d4a25a'][(r+k)%3],2)}
   tip=rook(900,FL,S,{t:lt,armMode:'reach',arm:-0.3,expr:'happy',look:4,blink:blinkAt(lt)});cat(760,FL,S*0.9,{dir:1,t:lt,sit:1});const [mx,my]=mouthF(900,FL,S);breath(mx,my,lt,1,8)}
  else if(li===2){path([[1020,330],[1078,330],[1074,350],[1024,350]],'#cfd4da',3);line(1062,300,1062,316,4,'#5d646d');path([[1056,316],[1068,316],[1062,340]],'rgba(220,240,255,.95)',2);
   rookSide(960,FL,S,{t:lt,dir:1,armMode:'point',arm:-0.35+Math.sin(lt*10)*0.05,expr:'worried'});const [mx,my]=mouthS(960,FL,S,1);breath(mx,my,lt,1,9)}
  else if(li===3){pile();const k=clamp((ltl-0.5)/1.2,0,1);tip=rook(560,FL,S,{t:lt,armMode:'reach',arm:lerp(-0.6,-2.45,k),expr:ltl>3.4?'worried':'calm',look:-2,blink:blinkAt(lt)});
   circ(tip.tx,tip.ty,13,'#f4f8fb',3);cat(380,FL,S*0.9,{dir:1,t:lt,sit:1})}
  else{pile();cat(730,FL+30,S*0.9,{dir:-1,t:lt,sit:1,blink:blinkAt(lt,3)});rook(500,FL,S,{t:lt,expr:'calm',look:4,tilt:0.06,blink:ltl>1.2&&ltl<1.5})}
  lighting(0.7,[{x:640,y:40,r:520,a:.4,col:'220,235,255'}]);dust(lt,25)},
 post(lt,li,ltl){frost(0.3);
  if(li===0)label('THE WHOLE MALL = A FREEZER',960,240,clamp((ltl-5.5)/0.3,0,1),'#9fd8ff');
  if(li===1){O.setTransform(1,0,0,1,0,0);for(let k=0;k<40;k++){const a=clamp((ltl-0.8-k*0.04)/0.2,0,1);if(a>0)icon('soup',140+(k%10)*62,200+Math.floor(k/10)*70,0.95*a)}
   iconRow(['crackers','crackers','cereal','cereal','cereal'],180,520,110,ltl-3);label('≈ 2 MONTHS',420,700,clamp((ltl-4.5)/0.3,0,1))}
  if(li===3){panel(60,240,420,340,clamp((ltl-3.5)/0.3,0,1));if(ltl>3.5){O.font='900 40px "DejaVu Sans"';O.textAlign='center';O.fillStyle='#fff';O.fillText('EAT SNOW',270,310);O.fillStyle='#9fd8ff';O.fillText('BODY GETS',270,400);O.fillText('COLDER ↓',270,450);O.fillStyle='#ff6b6b';O.font='900 90px "DejaVu Sans"';O.fillText('✗',270,550)}}},
 hud:(li)=>H(3,{water:0,food:li>=1?40:0})};

/* ================= DAY 3-4: melting snow on the roof ================= */
const BAGS=[[420,506],[520,494],[760,494],[860,506]];
SC.water={shots:[(ltl)=>C_(ltl<2.2?1.35:1.05,ltl<2.2?180:640,ltl<2.2?440:420,true),C_(2.0,640,470,true),C_(1.8,560,330,true),C_(1.1,640,400,true)],
 draw(lt,li,ltl,ln){W();bg('roof');
  const nb=li<=0?clamp(Math.floor((ltl-2.4)/0.9),0,4):4;for(let k=0;k<nb;k++)trashBag(BAGS[k][0],BAGS[k][1],1,li>=1?clamp(ltl/5,0,1)+(li>1?1:0):0);
  if(li<=0){if(ltl<2.2){rookBack(140,lerp(600,520,ease(ltl/2)),S,{t:lt,mode:'climb',climb:ltl*1.6})}else{const w=walker(lt,ln(0)+2.2,ln(0)+5.6,180,640,620,S,{side:{armMode:'hold',expr:'determined'},front:{expr:'calm'}});if(w.moving)trashBag(w.x+40*S,620-120*S,0.8)}}
  else if(li===1){O.save();O.globalCompositeOperation='lighter';for(let k=0;k<5;k++){O.strokeStyle='rgba(255,240,180,.35)';O.lineWidth=10;O.beginPath();O.moveTo(1240,40);O.lineTo(400+k*120,500);O.stroke()}O.restore();
   for(let k=0;k<4;k++){const ph=(lt*0.7+k/4)%1;line(BAGS[k][0]-10,BAGS[k][1]-60-ph*40,BAGS[k][0]+10,BAGS[k][1]-70-ph*40,2,`rgba(255,255,255,${0.5*(1-ph)})`)}}
  else{const tuck=li===2&&ltl>5.5;const tip=rook(560,620,S,{t:lt,armMode:tuck||li===3?'hold':'reach',arm:-0.2,expr:li===3?'happy':'calm',look:2,blink:blinkAt(lt)});
   if(!tuck&&li===2)bottle(tip.tx,tip.ty,1,0.7);const [mx,my]=mouthF(560,620,S);breath(mx,my,lt*1.6,1,10,1.5)}
  const sun=x.createRadialGradient(1220,60,10,1220,60,300);sun.addColorStop(0,'rgba(255,250,215,.9)');sun.addColorStop(1,'rgba(255,250,215,0)');x.fillStyle=sun;x.fillRect(900,0,380,380);
  snow(lt,30,[0,0,1280,720],60,0.8);lighting(0.95,[])},
 post(lt,li,ltl){if(li===2&&ltl>2.5){label('≈ 2 LITRES / DAY',1500,840,clamp((ltl-2.5)/0.3,0,1),'#9fd8ff');iconRow(['water','water'],1440,700,120,ltl-2.8,1.4)}
  if(li===3){dayFlip(4,ltl);iconRow(['water','water','water','water','water','water'],600,560,130,ltl-0.6,1.5)}},
 hud:(li)=>H(li<3?3:4,{water:li===3?6:0,food:40})};

/* ================= DAY 5: small warm space + wool layers ================= */
SC.camp={shots:[(ltl)=>C_(lerp(1.0,1.1,ease(ltl/8)),640,380),C_(1.15,600,420,true),C_(1.2,520,380,true),C_(1.7,640,470,true)],
 draw(lt,li,ltl,ln){
  if(li<=0){W();bg('atrium');const sx=shake(lt,1);rook(640+sx,FL,S*0.9,{t:lt,expr:'worried',look:Math.sin(lt*0.6)*4,blink:blinkAt(lt)});cat(760,FL,S*0.85,{dir:-1,t:lt,sit:1});
   const [mx,my]=mouthF(640,FL,S*0.9);breath(mx,my,lt,1,11);snow(lt,25,[0,80,1280,500],20,0.6);lighting(0.6,[{x:640,y:40,r:620,a:.4,col:'210,230,255'}]);return}
  if(li===1){W();bg('camping');tent(700,FL,clamp(ltl/6,0,1));rook(420,FL,S,{t:lt,armMode:'reach',arm:-0.3+Math.sin(lt*3)*0.1,expr:'determined',look:4,blink:blinkAt(lt)});
   const [mx,my]=mouthF(420,FL,S);breath(mx,my,lt,1,12);lighting(0.68,[{x:640,y:40,r:520,a:.4,col:'220,235,255'}]);dust(lt,25);return}
  if(li===2){W();bg('clothes');rook(400,FL,S,{t:lt,armMode:'hold',expr:'happy',look:2,blink:blinkAt(lt)});cat(250,FL,S*0.85,{dir:1,t:lt,sit:1});
   const [mx,my]=mouthF(400,FL,S);breath(mx,my,lt,1,13);lighting(0.7,[{x:640,y:200,r:520,a:.4,col:'255,235,210'}]);dust(lt,25);return}
  W();bg('camping');tent(980,FL,1);rook(480,FL,S,{t:lt,expr:'laugh',look:4});cat(700,FL,S*1.15,{dir:-1,t:lt,sit:1,sweater:true,grump:true});
  const [mx,my]=mouthF(480,FL,S);breath(mx,my,lt,1,14);lighting(0.68,[{x:640,y:40,r:520,a:.4,col:'220,235,255'}]);dust(lt,25)},
 post(lt,li,ltl){frost(0.35);
  if(li===0){thermo(260,640,-4,clamp(ltl/0.4,0,1));label('TOO BIG TO HEAT',960,230,clamp((ltl-3.5)/0.3,0,1),'#9fd8ff')}
  if(li===1&&ltl>4){const a=clamp((ltl-4)/0.4,0,1);O.setTransform(1,0,0,1,0,0);O.globalAlpha=a;[[0,'MALL',420,'#5d646d'],[1,'SHOP',300,'#27ae60'],[2,'TENT',180,'#e67e22']].forEach(([i,n,w,c])=>{O.fillStyle=c;O.strokeStyle='#000';O.lineWidth=6;O.beginPath();O.roundRect(310-w/2,560-w/2+i*10,w,w,16);O.fill();O.stroke();O.fillStyle='#fff';O.font='900 30px "DejaVu Sans"';O.textAlign='center';O.fillText(n,310,560-w/2+i*10+40)});O.globalAlpha=1}
  if(li===2&&ltl>1.5){O.setTransform(1,0,0,1,0,0);['WOOL SOCKS','WOOL HAT','LAYER 1','LAYER 2','LAYER 3'].forEach((t_,i)=>label(t_,1430,300+i*95+(i>1?40:0),clamp((ltl-1.5-i*0.7)/0.3,0,1),i<2?'#ffd23f':'#f5e6d3',undefined,34));label('WARM AIR IN BETWEEN',1430,860,clamp((ltl-6)/0.3,0,1),'#ff9f43')}},
 hud:()=>H(5)};

/* ================= DAY 6: the heater (carbon monoxide) ================= */
SC.heater={shots:[C_(1.1,640,400),C_(2.0,560,470,true),C_(1.2,540,420,true),C_(1.05,640,400,true)],
 draw(lt,li,ltl,ln){
  if(li<=0){W();bg('hardware');const w=walker(lt,ln(0)+0.2,ln(0)+2.8,100,560,FL,S,{side:{expr:'calm'},front:{armMode:'hold',expr:'happy',look:2}});if(!w.moving){heater(w.x+14,FL-110,0.8);for(let k=0;k<4;k++){const a=(lt*2+k/4)%1;txt('✦',w.x-60+k*40,FL-260-a*40,26,`rgba(255,230,120,${1-a})`)}}
   const [mx,my]=w.moving?mouthS(w.x,FL,S,1):mouthF(w.x,FL,S);breath(mx,my,lt,1,15);lighting(0.6,[{x:640,y:200,r:520,a:.35}]);dust(lt,25);return}
  W();bg('camping');tent(820,FL,1);
  if(li===1){heater(580,FL,1);const stop=ltl>3.6;rook(420,FL,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:stop?0.9:0.25,expr:stop?'surprised':'calm',look:4,blink:blinkAt(lt)});
   if(stop){O.setTransform(1,0,0,1,0,0);}const [mx,my]=mouthF(420,FL,S,1,80);breath(mx,my,lt,1,16)}
  else if(li===2){heater(620,FL,1);rook(420,FL,S,{t:lt,expr:'worried',look:4,blink:blinkAt(lt)});const [mx,my]=mouthF(420,FL,S);breath(mx,my,lt,1,17)}
  else{const w=walker(lt,ln(3)+0.1,ln(3)+3.2,560,1060,FL,S,{stayside:true,side:{armMode:'hold',expr:'determined'}});heater(w.x+50*S,FL-100,0.7);const [mx,my]=mouthS(w.x,FL,S,1);breath(mx,my,lt,1,18)}
  lighting(0.62,[{x:640,y:40,r:520,a:.4,col:'220,235,255'}]);dust(lt,25)},
 post(lt,li,ltl){frost(0.3);
  if(li===1&&ltl>3.8){const a=clamp((ltl-3.8)/0.3,0,1);O.setTransform(1,0,0,1,0,0);O.globalAlpha=a;O.fillStyle='#fff';O.strokeStyle='#000';O.lineWidth=6;O.beginPath();O.ellipse(1400,330,250,170,0,0,7);O.fill();O.stroke();
   [[1180,520,22],[1130,580,14]].forEach(([a_,b_,r_])=>{O.beginPath();O.arc(a_,b_,r_,0,7);O.fill();O.stroke()});
   const k_=x;x=O;circ(1400,330,70,'#fbf3ea',5);ell(1400,250,50,30,'#ecf0f1',5);circ(1376,330,13,'rgba(255,255,255,.3)',3);circ(1424,330,13,'rgba(255,255,255,.3)',3);circ(1376,332,4,OL,0);circ(1424,332,4,OL,0);
   x.beginPath();x.arc(1400,358,14,0.2,Math.PI-0.2);x.lineWidth=4;x.strokeStyle=OL;x.stroke();x=k_;O.font='900 30px "DejaVu Sans"';O.textAlign='center';O.fillStyle='#000';O.fillText('GRANDMA',1400,460);O.globalAlpha=1}
  if(li===2){const a=clamp((ltl-0.4)/0.4,0,1);panel(70,260,560,520,a);if(a>0){O.globalAlpha=a;O.font='900 44px "DejaVu Sans"';O.textAlign='center';
   O.fillStyle='#ffb142';O.fillText('🔥 → CO',350,350);O.setLineDash([10,10]);O.strokeStyle='#bbb';O.lineWidth=5;for(let i=0;i<3;i++){O.beginPath();O.arc(260+i*90,450+Math.sin(lt*2+i)*8,40,0,7);O.stroke()}O.setLineDash([]);
   O.fillStyle='#fff';O.font='900 36px "DejaVu Sans"';O.fillText("CAN'T SEE IT",350,560);O.fillText("CAN'T SMELL IT",350,610);O.fillStyle='#ff6b6b';O.font='900 50px "DejaVu Sans"';O.fillText('DEADLY',350,700);O.globalAlpha=1}}},
 choice:(li,ltl)=>li===3&&ltl>0.8?{opts:['A  YES','B  NO'],k:ltl-0.8}:null,
 hud:()=>H(6)};

/* ================= DAY 7-14: routine montage ================= */
SC.routine={shots:[C_(1.0,640,380),(ltl)=>{const sub=clamp(Math.floor(ltl/(dur('routine',1)/3)),0,2);return [C_(1.1,640,420,true),C_(1.15,640,420,true),C_(1.4,560,470,true)][sub]},C_(1.3,860,380,true),C_(1.3,600,450,true)],
 draw(lt,li,ltl,ln){
  if(li===1){const d=dur('routine',1)/3,sub=Math.min(2,Math.floor(ltl/d)),t0=ln(1)+sub*d;
   if(sub===0){W();bg('roof');for(let k=0;k<4;k++)trashBag(BAGS[k][0],BAGS[k][1],1,0.5);const w=walker(lt,t0+0.1,t0+d-0.2,160,900,620,S,{stayside:true,side:{armMode:'hold',expr:'calm'}});trashBag(w.x+40*S,620-120*S,0.8);snow(lt,30,[0,0,1280,720],60,0.8);lighting(0.95,[]);return}
   if(sub===1){W();bg('atrium');const w=walker(lt,t0+0.1,t0+d-0.2,100,1180,FL,S,{stayside:true,side:{expr:'determined'}});const [mx,my]=mouthS(w.x,FL,S,1);breath(mx,my,lt*1.5,1,20);lighting(0.6,[{x:640,y:40,r:620,a:.4,col:'210,230,255'}]);dust(lt,20);return}
   W();bg('camping');tent(860,FL,1);rook(480,FL,S,{t:lt,sit:1,drop:80,armMode:'can',arm:-0.4,expr:'calm',blink:blinkAt(lt)});cat(640,FL,S*0.9,{dir:-1,t:lt,sit:1,sweater:true});path([[600,FL],[630,FL],[628,FL-8],[602,FL-8]],'#b8bec6',2);
   lighting(0.3,[{x:560,y:480,r:300,a:.55,col:'255,200,120'}]);dust(lt,20);return}
  W();bg('camping');tent(860,FL,1);const n=li===2?montageDay(ltl,dur('routine',2),[8,10,14]).day:li<=0?7:14;tally(n,1000,230);
  if(li===2){const tip=rook(940,FL,S,{t:lt,armMode:'chalk',arm:-0.9+Math.sin(lt*7)*0.1,expr:'determined',look:4});cat(560,FL,S*0.9,{dir:1,t:lt,sit:1,sweater:true})}
  else if(li===3){const hop=Math.abs(Math.sin(lt*6))*16;rook(520,FL,S,{t:lt,armMode:'cheer',hop,expr:'happy',tilt:Math.sin(lt*6)*0.08});cat(760,FL,S*1.0,{dir:-1,t:lt,sit:1,sweater:true,grump:true});
   O.font='900 40px "DejaVu Sans"';O.fillStyle='rgba(255,230,120,.9)';O.fillText('♪',600+Math.sin(lt*3)*20,300-((lt*40)%60))}
  else{rook(600,FL,S,{t:lt,expr:'determined',look:3,blink:blinkAt(lt)});cat(440,FL,S*0.9,{dir:1,t:lt,sit:1,sweater:true})}
  const [mx,my]=mouthF(li===2?940:li===3?520:600,FL,S);breath(mx,my,lt,1,21);
  lighting(0.62,[{x:640,y:40,r:520,a:.4,col:'220,235,255'}]);dust(lt,25)},
 post(lt,li,ltl){frost(0.3);
  if(li===1){const d=dur('routine',1)/3,sub=Math.min(2,Math.floor(ltl/d));label(['MORNING: SNOW BAGS','NOON: 200 STEPS','EVENING: 1 CAN'][sub],700,200,1,'#fff');
   if(sub===1){O.font='900 64px "DejaVu Sans"';O.textAlign='center';O.lineWidth=10;O.strokeStyle='#000';const s_=String(Math.min(200,Math.floor((ltl-d)/d*220)));O.strokeText(s_,700,320);O.fillStyle='#ffd23f';O.fillText(s_,700,320)}}
  if(li===2){const m=montageDay(ltl,dur('routine',2),[8,10,14]);dayFlip(m.day,m.k)}},
 hud:(li,ltl)=>H(li===2?montageDay(ltl,dur('routine',2),[8,10,14]).day:li<=1?7:14)};

/* ================= DAY 15: SOS + three whistles ================= */
SC.signal={shots:[(ltl)=>C_(lerp(1.15,0.95,ease(ltl/7)),640,lerp(420,440,ease(ltl/7))),C_(1.7,560,340,true),C_(1.0,640,400,true)],
 draw(lt,li,ltl,ln){W();bg('roof');
  const nL=li<=0?clamp(Math.floor((ltl-1)/1.8)+1,0,3):3;const L=[[400,'S'],[640,'O'],[880,'S']];
  for(let i=0;i<nL;i++){x.save();x.translate(L[i][0],615);x.scale(0.8,0.36);x.font='900 220px "DejaVu Sans"';x.textAlign='center';x.lineWidth=10;x.strokeStyle=OL;x.strokeText(L[i][1],0,80);x.fillStyle='#b03030';x.fillText(L[i][1],0,80);x.restore()}
  if(li<=0){const w=walker(lt,ln(0)+0.4,ln(0)+6.6,200,1040,560,S,{stayside:true,side:{armMode:'hold',expr:'determined'}});path([[w.x-40,560-120*S],[w.x-200,560-10],[w.x-180,560]],'#b03030',3);const [mx,my]=mouthS(w.x,560,S,1);breath(mx,my,lt,1,22)}
  else if(li===1){const tip=rook(560,560,S,{t:lt,armMode:'reach',arm:-2.45,expr:'determined',look:2});circ(tip.tx,tip.ty,7,'#f1c40f',3);
   const ph=ltl%2.4,on=ph<1.3?(Math.floor(ph/0.43)%2===0):false;if(on){for(let k=0;k<3;k++){x.beginPath();x.arc(600,360,40+k*28,-0.6,0.6);x.lineWidth=4;x.strokeStyle='rgba(255,255,255,.85)';x.stroke()}}}
  else rook(560,560,S,{t:lt,expr:'calm',look:3,blink:blinkAt(lt)});
  if(li>=1){const [mx,my]=mouthF(560,560,S);breath(mx,my,lt,1,23)}
  snow(lt,40,[0,0,1280,720],80,0.8);lighting(0.92,[])},
 post(lt,li,ltl){if(li===2){const a=clamp((ltl-0.3)/0.4,0,1);panel(80,240,640,420,a);O.globalAlpha=a;O.font='900 80px "DejaVu Sans"';O.textAlign='center';
  [['🔥🔥🔥',330],['♪♪♪',450],['✦✦✦',570]].forEach(([s_,y],i)=>{if(ltl>0.6+i*0.9){O.fillStyle=['#ff9f43','#fff','#ffd23f'][i];O.fillText(s_,400,y)}});O.globalAlpha=1}},
 hud:()=>H(15)};

/* ================= same night: candles on the 3rd floor ================= */
const CANDLE_SPOT=[[1030,214],[1055,214],[1080,214]];
SC.candles={shots:[C_(1.0,640,360),C_(2.4,1050,180,true),(ltl)=>{const k=ease((ltl-0.3)/5.6);return C_(1.3,lerp(800,1060,k),lerp(590,402,k)-130,true)},C_(1.2,960,420,true),C_(2.6,1205,500,true),C_(1.0,640,360,true)],
 draw(lt,li,ltl,ln){
  if(li<=2){W();bg('atrium');const on=li>=1||ltl>3.2;CANDLE_SPOT.forEach(([cx_,cy_],i)=>{if(on&&(li>=1||ltl>3.2+i*0.6))candle(cx_,cy_,lt,0.9,true,i)});
   let tip=null;
   if(li<=0){tent(300,FL,1);tip=rook(520,FL,S,{t:lt,armMode:'torch',arm:-0.9,expr:ltl>3.2?'surprised':'sad',look:ltl>3.2?4:0,tilt:ltl>3.2?-0.12:0,blink:blinkAt(lt)});const [mx,my]=mouthF(520,FL,S);breath(mx,my,lt,1,24)}
   else if(li===2){const k=ease((ltl-0.3)/5.6);tip=rookBack(lerp(800,1060,k),lerp(590,402,k),S*lerp(1,0.85,k),{t:lt,phase:ltl*8,w:k<1?1:0,torch:true,arm:-1.0})}
   const cuts=nightCuts(CANDLE_SPOT.map(([a,b])=>({x:a,y:b-40,r:on?120:0,a:.8,col:'255,190,110'})));lighting(0.1,cuts,tip&&li!==1?B(tip,li===0?0.6:1,560,0.22):null);dust(lt,25);return}
  W();bg('third');const lit=true;[[1180,520],[1205,520],[1230,520]].forEach(([a,b],i)=>candle(a,b,lt,0.9,lit,i+3));note(1205,512,0.8);
  for(let k=0;k<3;k++){const ph=(lt*0.5+k/3)%1;O.fillStyle=`rgba(200,200,200,${0.3*(1-ph)})`;O.beginPath();O.arc(1205+Math.sin(ph*6+k)*10,460-ph*120,6+ph*10,0,7);O.fill()}
  const tip=rook(900,FL,S,{t:lt,armMode:'torch',arm:li===3?-0.4+Math.sin(ltl*1.6)*0.5:0.1,expr:li===4?'surprised':'scared',look:li===3?Math.sin(ltl*1.6)*5:4,blink:blinkAt(lt)});
  const [mx,my]=mouthF(900,FL,S);breath(mx,my,lt,1,25);
  lighting(0.1,[{x:1205,y:470,r:260,a:.9,col:'255,190,110'},{x:900,y:450,r:220,a:.45}],B(tip,0.8,560,0.22));dust(lt,20)},
 post(lt,li,ltl){frost(0.4);
  if(li===4&&ltl>1.6){const a=clamp((ltl-1.6)/0.4,0,1);panel(80,300,560,330,a);O.globalAlpha=a;O.font='900 30px "DejaVu Sans"';O.textAlign='center';O.fillStyle='#ffd23f';O.fillText('EPISODE 1 · HOLLOW ST.',360,350);O.globalAlpha=1;scrawl('DAY 41. FOLLOW THE',120,450,40,'#c0392b',-0.04,(ltl-1.8)/0.6);scrawl('LIGHTS.',120,510,40,'#c0392b',-0.04,(ltl-2.2)/0.4)}
  if(li===5){bigNote(['HELP COMES WHEN THE','RIVER ICE BREAKS.','DAY 40. STAY WARM.'],ltl);if(ltl>4.0)daysBadge(25)}},
 hud:()=>H(15)};

/* ================= DAY 16-25: living with the sun, frostbite ================= */
SC.saving={shots:[C_(1.2,600,420),C_(1.1,600,420,true),C_(1.3,520,440,true),C_(1.6,560,380,true),C_(1.6,560,380)],
 draw(lt,li,ltl,ln){W();bg('camping');tent(860,FL,1);tally(li>=2?20:16,1000,230);
  let L=0.6;
  if(li<=0){const tip=rook(560,FL,S,{t:lt,armMode:'chalk',arm:-0.5+Math.sin(lt*6)*0.1,expr:'determined',look:3});path([[620,FL-160],[720,FL-160],[720,FL-60],[620,FL-60]],'#c99a68',3);txt('40',670,FL-92,46,'#c0392b')}
  else if(li===1){const cyc=(ltl/3.4)%1,day=Math.sin(cyc*Math.PI*2)>0;L=0.15+0.5*Math.max(0,Math.sin(cyc*Math.PI*2));
   if(day)rook(560,FL,S,{t:lt,sit:1,drop:80,expr:'calm',blink:blinkAt(lt)});else rook(680,612,S,{t:lt,lie:1,expr:'sleep'});cat(400,FL+20,S*0.9,{curl:1,t:lt,sweater:true})}
  else if(li===2){blanketOver(520,FL,1.05);rook(520,FL,S,{t:lt,sit:1,drop:80,expr:'sad',blink:blinkAt(lt)});cat(680,FL,S*0.9,{curl:1,t:lt,sweater:true});L=0.5}
  else{const tuck=li===4;rook(560,FL,S,{t:lt,armMode:tuck?'hold':'reach',arm:-0.25,expr:tuck?'calm':'scared',look:tuck?0:3,blink:blinkAt(lt)});cat(740,FL,S*0.9,{dir:-1,t:lt,sit:1,sweater:true});L=0.55;
   if(tuck){x.save();x.globalCompositeOperation='lighter';const g=x.createRadialGradient(560,FL-150,5,560,FL-150,120);g.addColorStop(0,'rgba(255,160,80,.5)');g.addColorStop(1,'rgba(255,160,80,0)');x.fillStyle=g;x.fillRect(440,FL-270,240,240);x.restore()}}
  const [mx,my]=mouthF(560,FL,S,li===1||li===2?1:0,80);if(li!==1)breath(mx,my,lt,1,26);
  lighting(L,[{x:640,y:40,r:520,a:.4,col:'220,235,255'}]);dust(lt,20)},
 post(lt,li,ltl){frost(li>=2?0.55:0.4);const days=li<=1?24:li===2?(ltl<1.9?22:19):15;daysBadge(days);
  if(li===1)iconRow(Array(12).fill('bat'),160,820,70,ltl-0.5,1.0);
  if(li===2){const m=montageDay(ltl,dur('saving',2),[18,21]);dayFlip(m.day,m.k);thermo(200,640,-8-(m.day===21?2:0),1)}
  if(li===3||li===4){const a=clamp((ltl-0.4)/0.3,0,1);panel(80,260,520,420,a);O.globalAlpha=a;O.save();O.translate(340,560);
   [[-120,-40],[-60,-110],[0,-130],[60,-110],[110,-50]].forEach(([fx,fy],i)=>{O.fillStyle='#fbe3d0';O.strokeStyle='#000';O.lineWidth=5;O.beginPath();O.roundRect(fx-22,fy-60,44,120,20);O.fill();O.stroke();O.fillStyle=li===4?`rgba(255,${220-ltl*15},${200-ltl*20},1)`:'#f4f8fb';O.beginPath();O.roundRect(fx-20,fy-58,40,40,18);O.fill()});
   O.fillStyle='#fbe3d0';O.beginPath();O.roundRect(-150,-20,280,120,40);O.fill();O.stroke();O.restore();
   O.font='900 40px "DejaVu Sans"';O.textAlign='center';O.fillStyle=li===4?'#7bed9f':'#9fd8ff';O.fillText(li===4?'WARM SLOWLY ✓':'FROSTBITE',340,320);if(li===4){O.fillStyle='#ff6b6b';O.fillText('RUB ✗',340,660)}O.globalAlpha=1}},
 hud:(li,ltl)=>H(li<=1?16:li===2?montageDay(ltl,dur('saving',2),[18,21]).day:25)};

/* ================= DAY 26: the cut ================= */
SC.injury={shots:[C_(1.2,640,430),C_(1.6,560,470,true),C_(1.5,560,470,true),C_(1.3,560,440,true)],
 draw(lt,li,ltl,ln){
  if(li<=2){W();bg('roof');for(let k=0;k<4;k++)trashBag(BAGS[k][0],BAGS[k][1],1,0.5);const Y=630;
   if(li<=0){if(ltl<3.4){const w=walker(lt,ln(0)+0.2,ln(0)+3.4,200,560,Y,S,{stayside:true,side:{armMode:'hold',expr:'calm'}});trashBag(w.x+40*S,Y-120*S,0.8)}
    else{const k=clamp((ltl-3.4)/0.35,0,1);if(k<1)rookSide(560,Y,S,{t:lt,dir:1,lean:-k*0.9,expr:'scared'});else{rook(560,Y,S,{t:lt,sit:1,drop:80,expr:'scared'});CAM.sx=ltl<4.2?shake(lt,8):0}
     for(let i=0;i<6;i++)path([[620+i*24,Y-4],[632+i*24,Y-20],[640+i*24,Y-2]],'rgba(200,230,255,.9)',2)}}
   else{const tip=rook(560,Y,S,{t:lt,sit:1,drop:80,armMode:li===1?'up':'hold',expr:li===1?'scared':'determined',look:2,blink:blinkAt(lt)});
    if(li===1){for(let k=0;k<3;k++){const ph=(lt*0.9+k/3)%1;ell(632,Y-280+ph*240,4,6,'#c0392b',0)}ell(640,Y-6,16,5,'rgba(192,57,43,.7)',0)}
    else path([[560+40,Y-150],[560+90,Y-150],[560+90,Y-118],[560+40,Y-118]],'#fff',3)}
   const [mx,my]=mouthF(560,Y,S,li>=1||ltl>3.75?1:0,80);breath(mx,my,lt,1,27);snow(lt,30,[0,0,1280,720],60,0.8);lighting(0.92,[]);return}
  W();bg('camping');tent(900,FL,1);rook(760,612,S,{t:lt,lie:1,expr:'sleep'});cat(840,FL+30,S*0.9,{curl:1,t:lt,sweater:true});
  O.font='900 40px "DejaVu Sans"';O.fillStyle='rgba(255,255,255,.7)';for(let k=0;k<3;k++){const ph=(lt*0.6+k/3)%1;O.globalAlpha=1-ph;O.fillText('z',500+k*14+ph*20,440-ph*110)}O.globalAlpha=1;
  lighting(0.18,nightCuts([{x:640,y:560,r:340,a:.6,col:'140,170,230'}]));dust(lt,20)},
 post(lt,li,ltl){frost(0.35);if(li===2){const s_=Math.max(0,600-Math.floor(ltl*120));label(`${Math.floor(s_/60)}:${String(s_%60).padStart(2,'0')}`,330,380,clamp(ltl/0.3,0,1),'#fff','#000',70)}},
 hud:()=>H(26)};

/* ================= DAY 27-37: countdown, last battery ================= */
SC.countdown={shots:[C_(1.2,600,430),C_(2.4,960,330,true),C_(1.3,560,420,true),C_(1.0,640,380,true)],
 draw(lt,li,ltl,ln){W();bg('camping');tent(860,FL,1);tally(li<=0?30:li===1?33:36,1000,230);
  let tip=null,L=0.55;
  if(li<=0||li===3){blanketOver(520,FL,1.05);rook(520,FL,S,{t:lt,sit:1,drop:80,expr:li===3?'determined':'sad',look:li===3?0:-2,tilt:li===3?-0.12:0,blink:blinkAt(lt)});cat(680,FL,S*0.9,{curl:1,t:lt,sweater:true});
   if(li===3)L=0.2+0.4*Math.max(0,Math.sin(ltl/dur('countdown',3)*Math.PI*3))}
  else if(li===1){rook(620,FL,S,{t:lt,expr:'worried',look:4,blink:blinkAt(lt)});path([[945,250],[975,250],[975,420],[945,420]],'#eef6ff',4);circ(960,438,22,'#3498db',4);const h=lerp(120,40,ease(ltl/3));x.fillStyle='#3498db';x.fillRect(953,420-h,14,h);
   for(let k=0;k<=4;k++)line(978,270+k*36,990,270+k*36,3);txt(String(Math.round(lerp(-8,-11,ease(ltl/3))))+'°',1040,350,34,'#9fd8ff',undefined,6)}
  else{const fl=ltl<1.5?1:(ltl<2.4?(hash(Math.floor(lt*16))>0.5?1:0.2):0);tip=rook(560,FL,S,{t:lt,armMode:'torch',arm:-0.3,expr:ltl>2.4?'scared':'worried',blink:blinkAt(lt)});L=0.08;
   if(fl>0)lighting(L,nightCuts(),B(tip,fl,560,0.22));else lighting(L,nightCuts());const [mx,my]=mouthF(560,FL,S);breath(mx,my,lt,1,28);dust(lt,15);return}
  const [mx,my]=mouthF(li===1?620:520,FL,S,li===1?0:1,80);breath(mx,my,lt,1,29);
  lighting(L,[{x:640,y:40,r:520,a:.4,col:'220,235,255'}]);dust(lt,20)},
 post(lt,li,ltl){frost(0.55);
  if(li===0){const m=montageDay(ltl,dur('countdown',0),[29,32]);dayFlip(m.day,m.k);daysBadge(40-m.day)}
  if(li===1)daysBadge(7);
  if(li===2){if(ltl>0.4)dayFlip(35,ltl-0.4);if(ltl>2.4){O.setTransform(1,0,0,1,0,0);icon('bat',1500,700,2.2);label('0',1620,730,1,'#ff4d4d','#fff',60)}daysBadge(5)}
  if(li===3){const m=montageDay(ltl,dur('countdown',3),[35,36,37]);daysBadge(40-m.day)}},
 hud:(li,ltl)=>H(li<=0?montageDay(ltl,dur('countdown',0),[29,32]).day:li===1?33:li===2?35:montageDay(ltl,dur('countdown',3),[35,36,37]).day)};

/* ================= DAY 38: the roof breaks (catches up with the cold open) ================= */
SC.roof={shots:[C_(1.2,600,400),C_(1.0,640,370,true),C_(1.1,480,400,true),(ltl)=>{if(ltl>=5)return C_(1.2,770,420,true);const k=ease(ltl/4.8);return C_(1.3,lerp(800,1060,k),lerp(590,402,k)-130,true)},C_(1.3,560,430,true)],
 draw(lt,li,ltl,ln){
  if(li<=2){W();bg('camping');
   const fall=li<1?0:li===1?ease(ltl/2.5):1;cracks(640,100,li<1?ease(ltl/3.5)*0.7:1);
   if(li>=1){const h=220*fall;path([[640-260,FL],[640-160,FL-h*0.8],[640,FL-h],[640+180,FL-h*0.7],[640+280,FL]],'#f4f8fb',4);snow(lt,140,[380,100,520,500],0,1.4);
    for(let k=0;k<14;k++){const ph=((lt*0.9+hash(k))%1);path([[420+hash(k+5)*440,100+ph*480],[440+hash(k+5)*440,110+ph*480],[430+hash(k+5)*440,130+ph*480]],'rgba(200,230,255,.95)',2)}
    if(li===1&&ltl<1.8)CAM.sx=shake(lt,10)}
   if(fall<0.9)tent(600,FL,1);
   let tip;
   if(li<=0){tip=rook(400,FL,S,{t:lt,sit:1,drop:80,armMode:'reach',arm:-1.3,expr:'scared',look:2,blink:blinkAt(lt)});glow(tip);cat(760,FL,S*0.9,{dir:-1,t:lt,sit:1,sweater:true})}
   else if(li===1){tip=rook(330,FL,S,{t:lt,armMode:'up',expr:'scared'});cat(220,FL,S*0.9,{dir:1,t:lt,sit:1,sweater:true})}
   else{const w=walker(lt,ln(2),ln(2)+2.6,330,-120,FL,S,{stayside:true,side:{armMode:'hold',expr:'scared'}});catHead(w.x-30*S,FL-150*S,S*0.9,-1)}
   lighting(li>=1?0.25:0.12,nightCuts([{x:640,y:120,r:300,a:.5,col:'200,220,255'}].concat(tip&&li<=0?[{x:tip.tx,y:tip.ty,r:330,a:.85,col:'120,255,120'}]:[{x:400,y:470,r:220,a:.4}])));return}
  if(li===3){if(ltl<5){W();bg('atrium');snow(lt,180,[0,80,1280,520],-520,1.2);const k=ease(ltl/4.8);rookBack(lerp(800,1060,k),lerp(590,402,k),S*lerp(1,0.85,k),{t:lt,phase:ltl*9,w:1});catHead(lerp(800,1060,k)-34,lerp(590,402,k)-160,0.8);
    lighting(0.12,nightCuts([{x:640,y:40,r:600,a:.4,col:'170,200,255'}]));return}
   W();bg('third');const k=ease((ltl-5)/5);rookBack(lerp(600,770,k),lerp(700,600,k),S*lerp(1.1,0.75,k),{t:lt,phase:ltl*8,w:k<1?1:0});snow(lt,60,[0,0,1280,720],-400,1);
   lighting(0.1,[{x:770,y:420,r:200,a:.3}]);return}
  W();bg('cinema');const gx=420,gy=FL-170;path([[700,FL],[840,FL],[830,FL-30],[710,FL-34]],'#2e86de',3);for(let k=0;k<4;k++){const ph=(lt*1.2+k/4)%1;ell(720+k*30,FL-30+ph*30,3,5,'rgba(120,190,255,.9)',0)}
  const tip=rook(560,FL,S,{t:lt,armMode:'reach',arm:-1.0,expr:'determined',look:3,blink:blinkAt(lt)});line(tip.tx-6,tip.ty-24,tip.tx+6,tip.ty+12,8,'#7CFC00');cat(400,FL,S*0.9,{dir:1,t:lt,sit:1,sweater:true});
  const [mx,my]=mouthF(560,FL,S);breath(mx,my,lt,1,30);
  lighting(0.18,[{x:tip.tx,y:tip.ty,r:420,a:.85,col:'120,255,120'},{x:1220,y:256,r:110,a:.5,col:'90,255,150'},{x:640,y:200,r:520,a:.3,col:'170,190,230'}]);dust(lt,40,[300,200,700,450])},
 post(lt,li,ltl){frost(0.55);if(li===0)label('3:00 AM',960,240,clamp(ltl/0.3,0,1),'#fff');if(li===1&&ltl<0.5){O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(255,255,255,${0.7*(1-ltl/0.5)})`;O.fillRect(0,0,1920,1080)}
  if(li===3&&ltl>5)label('NO WINDOWS = NO WIND',960,230,clamp((ltl-6)/0.3,0,1),'#9fd8ff')},
 hud:()=>H(38)};

/* ================= DAY 39: hypothermia, Pebble's warmth ================= */
SC.hypo={shots:[C_(1.5,600,420),C_(1.8,600,420,true),C_(1.8,600,420),C_(1.3,560,440,true)],
 draw(lt,li,ltl,ln){W();bg('cinema');
  if(li<=2){const amp=li===0?4:li===1?lerp(4,0.3,ease(ltl/3)):0.2;rook(600+shake(lt,amp),FL,S,{t:lt,sit:1,drop:80,expr:li===0?'worried':'sleep',blink:li>=1&&Math.sin(lt*1.3)>0,tilt:li>=1?0.12:0});
   cat(780,FL,S*0.9,{dir:-1,t:lt,sit:1,sweater:true,blink:blinkAt(lt,8)});const [mx,my]=mouthF(600,FL,S,1,80);breath(mx,my,lt,1,31,li===0?1:0.5);
   if(li===0){O.font='900 26px "DejaVu Sans"';O.fillStyle='rgba(255,255,255,.85)';if(Math.sin(lt*30)>0)O.fillText('chk chk',640,330)}}
  else{rook(760,615,S,{t:lt,lie:1,expr:'sleep'});cat(640,572,S*0.85,{curl:1,t:lt,sweater:true});
   x.save();x.globalCompositeOperation='lighter';const g=x.createRadialGradient(600,FL-80,10,600,FL-80,240);g.addColorStop(0,'rgba(255,150,60,.45)');g.addColorStop(1,'rgba(255,150,60,0)');x.fillStyle=g;x.fillRect(360,FL-320,480,480);x.restore();
   for(let k=0;k<3;k++){const ph=(lt*0.4+k/3)%1;x.font='40px "DejaVu Sans"';x.fillStyle=`rgba(255,120,140,${0.7-ph*0.7})`;x.fillText('♥',600+k*30,FL-160-ph*100)}}
  lighting(li===3?0.26:0.2,[{x:600,y:430,r:420,a:.7,col:li===3?'255,170,90':'120,255,120'},{x:1220,y:256,r:110,a:.5,col:'90,255,150'},{x:640,y:200,r:520,a:.35,col:'170,190,230'}]);dust(lt,40,[300,200,700,450])},
 post(lt,li,ltl){frost(li===3?0.4:0.6);
  if(li===1||li===2){O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(120,120,130,${li===1?0.25*ease(ltl/3):0.25})`;O.fillRect(0,0,1920,1080)}
  if(li===2){const p=0.5+0.5*Math.sin(lt*5);const v=O.createRadialGradient(960,540,300,960,540,1100);v.addColorStop(0,'rgba(200,0,0,0)');v.addColorStop(1,`rgba(200,0,0,${0.35+0.25*p})`);O.fillStyle=v;O.fillRect(0,0,1920,1080)}},
 hud:()=>H(39)};

/* ================= DAY 40: the deadline ================= */
SC.deadline={shots:[C_(2.0,700,390),C_(1.2,700,420,true),C_(1.8,600,430,true),C_(1.1,640,400,true)],
 draw(lt,li,ltl,ln){
  if(li<=0){W();bg('roof');const k=clamp((ltl-0.8)/3,0,1);for(let i=0;i<16;i++){const xx=120+i*70;if(k>0.2)path([[xx+6,384],[xx+58,384+k*3],[xx+54,406],[xx+2,406]],`rgba(30,50,80,${0.8*k})`,0);line(xx,382,xx+(hash(i)-.5)*50*k,408,5,'rgba(30,45,70,.95)');path([[xx+10,386+k*2],[xx+50,387+k*3],[xx+48,403],[xx+12,402]],'#e3edf4',2)}
   if(ltl>0.8&&ltl<2.2)CAM.sx=shake(lt,6);snow(lt,40,[0,0,1280,720],60,0.8);lighting(0.8,[]);return}
  W();bg('cinema');const cols=['150,190,255','255,255,240','255,160,80'];const ci=li===1?Math.min(2,Math.floor(ltl/1.3)):2;
  if(li<=2){rook(600,FL,S,{t:lt,sit:1,drop:80,expr:li===2?'sad':'worried',look:li===1?5:0,blink:blinkAt(lt)});cat(760,FL,S*0.9,{dir:-1,t:lt,sit:1,sweater:true})}
  else{rook(600,FL,S,{t:lt,expr:'determined',look:2,blink:blinkAt(lt)});cat(760,FL,S*0.9,{dir:-1,t:lt,sit:1,sweater:true})}
  const [mx,my]=mouthF(600,FL,S,li<=2?1:0,80);breath(mx,my,lt,1,32);
  lighting(0.22,[{x:1220,y:400,r:340,a:.7,col:cols[ci]},{x:600,y:430,r:320,a:.65},{x:640,y:200,r:520,a:.35,col:'170,190,230'}]);dust(lt,40,[300,200,700,450])},
 post(lt,li,ltl){frost(0.5);if(li===0&&ltl>0.8)label('BOOM',960,300,clamp(1.6-(ltl-0.8),0,1),'#fff','#000',70);
  if(li===1)label(['MORNING','NOON','EVENING'][Math.min(2,Math.floor(ltl/1.3))],960,240,1,'#fff');daysBadge(0)},
 choice:(li,ltl)=>li===3&&ltl>4.5?{opts:['A  WAIT','B  THE ROOF'],k:ltl-4.5}:null,
 hud:()=>H(40)};

/* ================= DAY 41: the signal mirror ================= */
SC.mirror={shots:[C_(1.1,500,420),C_(1.3,800,350,true),C_(1.4,700,330,true),C_(1.0,640,380,true),C_(1.0,640,380)],
 draw(lt,li,ltl,ln){W();bg('roof');O.fillStyle=`rgba(255,150,120,${li<=1?0.22:0.12})`;O.fillRect(0,0,1280,420);
  const hx=li<=3?1150-Math.sin(lt*0.3)*20:lerp(1150,820,ease(ltl/2.4)),hy=li<=3?210:lerp(210,150,ease(ltl/2.4)),hs=li<=3?0.18:lerp(0.18,0.6,ease(ltl/2.4));
  if(li>=1)heli(hx,hy,hs,lt);
  const Y=600;let tip;
  if(li<=0){if(ltl<2.4)rookBack(140,lerp(600,520,ease(ltl/2.2)),S,{t:lt,mode:'climb',climb:ltl*1.6});else{tip=rook(520,Y,S,{t:lt,armMode:'reach',arm:-0.4,expr:'determined',look:2,blink:blinkAt(lt)});path([[tip.tx-10,tip.ty-14],[tip.tx+10,tip.ty-14],[tip.tx+10,tip.ty+14],[tip.tx-10,tip.ty+14]],'#c9d6e2',3)}}
  else if(li===1)rook(620,Y,S,{t:lt,expr:'surprised',look:5,tilt:-0.08,blink:blinkAt(lt)});
  else if(li===2||li===3){tip=rookSide(620,Y,S,{t:lt,dir:1,armMode:'point',arm:-0.45,expr:'determined'});path([[tip.tx-6,tip.ty-16],[tip.tx+10,tip.ty-16],[tip.tx+10,tip.ty+14],[tip.tx-6,tip.ty+14]],'#e8f4ff',3);
   const on=Math.floor(lt*3)%2===0;if(on){x.save();x.globalCompositeOperation='lighter';x.strokeStyle='rgba(255,255,220,.6)';x.lineWidth=5;x.beginPath();x.moveTo(tip.tx,tip.ty);x.lineTo(hx,hy);x.stroke();
    const g=x.createRadialGradient(tip.tx,tip.ty,2,tip.tx,tip.ty,70);g.addColorStop(0,'rgba(255,255,230,1)');g.addColorStop(1,'rgba(255,255,230,0)');x.fillStyle=g;x.fillRect(tip.tx-70,tip.ty-70,140,140);x.restore()}}
  else rook(620,Y,S,{t:lt,armMode:'cheer',hop:Math.abs(Math.sin(lt*6))*10,expr:'happy'});
  const [mx,my]=li===2||li===3?mouthS(620,Y,S,1):mouthF(li<=0?520:620,Y,S);if(li>=1||ltl>2.4)breath(mx,my,lt,1,33);
  snow(lt,30,[0,0,1280,720],60,0.8);lighting(0.9,[])},
 post(lt,li,ltl){if(li===3){O.setTransform(1,0,0,1,0,0);O.setLineDash([14,12]);O.strokeStyle='#ffd23f';O.lineWidth=6;O.beginPath();O.moveTo(700,560);O.lineTo(1700,300);O.stroke();O.setLineDash([]);label('10+ KM',1450,700,clamp(ltl/0.4,0,1))}},
 hud:()=>H(41)};

/* ================= DAY 41: supply drop + radio ================= */
SC.drop={shots:[C_(1.0,640,380),C_(1.3,700,440,true),C_(2.2,780,500,true),C_(1.7,700,500,true)],
 draw(lt,li,ltl,ln){W();bg('roof');const Y=600;
  if(li<=0)heli(820,140+Math.sin(lt*2)*6,0.6,lt);else heli(820-ltl*120-li*300,140,0.6,lt);
  const by=li<=0?lerp(140,Y,ease(ltl/4.6)):Y;
  if(li<=0&&by<Y-4){x.beginPath();x.arc(780,by-140,80,Math.PI,0);x.fillStyle='#e74c3c';x.fill();x.lineWidth=4;x.strokeStyle=OL;x.stroke();line(700,by-140,770,by-50,2);line(860,by-140,790,by-50,2)}
  path([[730,by],[830,by],[830,by-60],[730,by-60]],'#b8895a',4);line(730,by-30,830,by-30,3,'#7a5a3c');
  if(li>=2){path([[750,by-60],[810,by-60],[810,by-96],[750,by-96]],'#555',3);circ(766,by-78,9,'#222',2);line(800,by-96,812,by-130,3);
   if(li===2)for(let k=0;k<3;k++){const ph=(lt*1.4+k/3)%1;x.beginPath();x.arc(780,by-90,20+ph*60,-1.2,-0.2);x.lineWidth=4;x.strokeStyle=`rgba(255,255,255,${1-ph})`;x.stroke()}}
  if(li===3)catHead(780,by-70,1.1,-1);
  const tip=rook(560,Y,S,{t:lt,expr:li===3?'laugh':li===2?'worried':'happy',look:li===0?(by<Y-4?3:4):4,tilt:li===0?-0.15:0,blink:li!==3&&blinkAt(lt)});
  const [mx,my]=mouthF(560,Y,S);breath(mx,my,lt,1,34);snow(lt,30,[0,0,1280,720],60,0.8);lighting(0.92,[])},
 post(lt,li,ltl){if(li===1)iconRow(['soup','soup','bat','bat','bag','radio'],520,260,150,ltl-0.4,1.6);if(li===2&&ltl>3.5)daysBadge(19,'DAYS LEFT')},
 hud:(li)=>H(41,li>=1?{food:23,bat:24}:{food:3,bat:0})};

/* ================= DAY 42-59: waiting, the empty can ================= */
SC.wait={shots:[C_(1.2,600,440),C_(1.3,1050,440,true),C_(1.2,1000,450,true)],
 draw(lt,li,ltl,ln){
  if(li<=0){W();bg('cinema');sleepingBag(600,FL,1);rook(520,FL-30,S,{t:lt,sit:1,drop:80,expr:'calm',blink:blinkAt(lt)});cat(700,FL-50,S*0.85,{curl:1,t:lt,sweater:true});
   const [mx,my]=mouthF(520,FL-30,S,1,80);breath(mx,my,lt,1,35);lighting(0.24,[{x:560,y:450,r:400,a:.7,col:'255,236,180'},{x:640,y:200,r:520,a:.35,col:'170,190,230'}]);dust(lt,40,[300,200,700,450]);return}
  W();bg('third');[[1180,520],[1230,520]].forEach(([a,b],i)=>candle(a,b,lt,0.9,false,i));
  if(li===1){path([[1196,520],[1214,520],[1214,498],[1196,498]],'#b8bec6',2);
   if(ltl<3.4){rook(1100,FL,S,{t:lt,armMode:'can',arm:-0.2,expr:'calm',look:4,blink:blinkAt(lt)});}
   else{const k=ease((ltl-3.4)/1.8);rookBack(lerp(1060,800,k),lerp(FL,640,k),S*lerp(1,1.1,k),{t:lt,phase:ltl*8,w:1})}
   snow(lt,20,[0,80,1280,500],10,0.6);lighting(0.2,[{x:1205,y:480,r:260,a:.5},{x:1080,y:440,r:300,a:.6,col:'200,220,255'},{x:770,y:160,r:360,a:.4,col:'255,217,138'}]);return}
  path([[1192,520],[1218,520],[1222,508],[1196,500]],'#b8bec6',2);for(let k=0;k<10;k++){const fx=1150-k*70,fy=FL+30+(k%2)*16;ell(fx,fy,9,5,'rgba(90,100,120,.6)',0)}
  rook(900,FL,S,{t:lt,expr:'surprised',look:5,tilt:-0.1,blink:blinkAt(lt)});const [mx,my]=mouthF(900,FL,S);breath(mx,my,lt,1,36);snow(lt,15,[0,80,1280,500],10,0.6);
  lighting(0.55,[{x:640,y:200,r:500,a:.4,col:'220,235,255'}])},
 post(lt,li,ltl){frost(0.35);if(li===0){const m=montageDay(ltl,dur('wait',0),[45,50,55]);dayFlip(m.day,m.k);daysBadge(60-m.day)}else daysBadge(li===1?5:4);
  if(li===2)label('EMPTY.',1480,620,clamp((ltl-0.6)/0.3,0,1),'#fff')},
 hud:(li,ltl)=>H(li===0?montageDay(ltl,dur('wait',0),[45,50,55]).day:li===1?55:56)};

/* ================= DAY 60: rescue + the last note ================= */
SC.rescue={shots:[C_(1.0,600,380),C_(1.2,600,420,true),(ltl)=>{const k=ease((ltl-0.2)/4);return C_(1.3,lerp(800,1060,k),lerp(590,402,k)-130,true)},C_(1.4,1100,460,true),C_(1.0,640,360,true)],
 draw(lt,li,ltl,ln){
  if(li<=1){W();bg('entrance');const op=li<=0?ease((ltl-2.5)/4):1;const h=380*op;
   if(h>2){O.fillStyle='#fff6dc';O.fillRect(120,590-h,840,h);path([[300,590],[780,590],[760,590-h*0.35],[320,590-h*0.35]],'#f1c40f',4);
    x.save();x.globalCompositeOperation='lighter';for(let k=0;k<6;k++){x.fillStyle='rgba(255,240,190,.12)';x.beginPath();x.moveTo(200+k*130,590-h);x.lineTo(240+k*130,590-h);x.lineTo(400+k*160,720);x.lineTo(300+k*160,720);x.fill()}x.restore()}
   if(li<=0&&Math.floor(lt*3)%2===0){x.save();x.globalCompositeOperation='lighter';const g=x.createRadialGradient(540,300,10,540,300,400);g.addColorStop(0,'rgba(255,140,30,.5)');g.addColorStop(1,'rgba(255,140,30,0)');x.fillStyle=g;x.fillRect(140,0,800,700);x.restore()}
   if(li<=0&&ltl<2.6)CAM.sx=shake(lt,4);
   if(li<=0){walker(lt,ln(0)+0.4,ln(0)+3.4,1180,860,FL,S,{side:{expr:'surprised'},front:{expr:'happy',look:-4}});cat(1060,FL,S*0.9,{dir:-1,t:lt,sit:1,sweater:true})}
   else{rook(860,FL,S,{t:lt,armMode:'cheer',expr:'laugh',hop:Math.abs(Math.sin(lt*5))*8});cat(1010,FL,S*0.9,{dir:-1,t:lt,sit:1,sweater:true,blink:blinkAt(lt,9)})}
   snow(lt,40,[120,210,840,380],-60,0.8);lighting(li<=0?0.45:0.95,[{x:540,y:420,r:500,a:.7,col:'255,236,180'}]);return}
  if(li===2){W();bg('atrium');const k=ease((ltl-0.2)/4);rookBack(lerp(800,1060,k),lerp(590,402,k),S*lerp(1,0.85,k),{t:lt,phase:ltl*9,w:k<1?1:0});snow(lt,20,[0,80,1280,500],10,0.5);dust(lt,30);
   lighting(0.95,[]);return}
  W();bg('third');[[1180,520],[1230,520]].forEach(([a,b],i)=>candle(a,b,lt,0.9,false,i));path([[1196,520],[1214,520],[1214,498],[1196,498]],'#b8bec6',2);note(1150,512,0.8,-0.1);
  rook(980,FL,S,{t:lt,expr:'surprised',look:5,blink:blinkAt(lt)});const [mx,my]=mouthF(980,FL,S);breath(mx,my,lt,1,37,0.5);dust(lt,30);snow(lt,10,[0,80,1280,500],10,0.5);
  lighting(0.85,[])},
 post(lt,li,ltl){if(li===0)label('ENGINE?!',960,240,clamp((ltl-0.5)/0.3,0,1)*(ltl<2.5?1:0),'#fff');
  if(li===4)bigNote(['YOU LEARNED FASTER','THAN I DID.','SEE YOU AT THE NEXT ONE.'],ltl,'#1f3a93')},
 hud:()=>H(60)};

/* ================= ending: recap + question ================= */
const RECAP=['FLOOR FIRST','DON\'T SWEAT','NEVER EAT SNOW','STAY SMALL','WEAR WOOL','NO FIRE INSIDE','THREE = HELP'];
SC.tease={shots:[C_(1.0,640,400),C_(1.0,640,400,true),C_(1.25,640,440,true)],
 draw(lt,li,ltl,ln){W();bg('mallDay');const Y=650;
  if(li<=0){const w=walker(lt,ln(0)+0.2,ln(0)+5.6,200,1000,Y,S,{stayside:true,side:{expr:'happy'}});cat(w.x-150,Y,S*0.9,{dir:1,phase:w.x/40,w:w.moving?1:0,t:lt,sweater:true})}
  else{rook(640,Y,S,{t:lt,armMode:li===2?'cheer':'down',expr:'happy',look:li===1?-3:0,hop:li===2?Math.abs(Math.sin(lt*5))*8:0,blink:blinkAt(lt)});cat(800,Y,S*0.9,{dir:-1,t:lt,sit:1,sweater:true,blink:blinkAt(lt,4)})}
  for(let k=0;k<20;k++){const a=0.5+0.5*Math.sin(lt*4+k*1.7);x.fillStyle=`rgba(255,255,255,${a})`;x.fillRect(hash(k)*1280,600+hash(k+4)*110,3,3)}
  snow(lt,15,[0,0,1280,720],30,0.6);lighting(0.98,[])},
 post(lt,li,ltl){if(li===1){const d=dur('tease',1);RECAP.forEach((t_,i)=>{const a=clamp((ltl-0.2-i*d/7.5)/0.25,0,1);label(t_,i<4?470:1450,280+(i%4)*150,a,'#7fe0d0','#000',40)})}
  if(li===2){label('WHICH TIP SAVES YOU? ↓',960,180,clamp(ltl/0.3,0,1));label('SUBSCRIBE',1500,620,clamp((ltl-2.4)/0.3,0,1),'#d6231c','#fff',54)}}};
