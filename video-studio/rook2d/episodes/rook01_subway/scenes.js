/* Rook Survives – Episode 1: 60 Days Trapped in an Abandoned Subway Station (v2)
   Rules used: side view for every walk, back view for climbing / walking away,
   front view only when standing still; every day jump has a montage + HUD change. */
const C_=(z,cx,cy,cut)=>({z,cx,cy,cut});
const SC={};
const S=1.05,FL=590;
const blinkAt=(lt,seed=0)=>hash(Math.floor(lt*2.3)+seed)>0.93;
const tunnelLamps=(n)=>lampsB.slice().reverse().slice(0,n);
function lampsDraw(lit){for(const l of lit){O.fillStyle='#f4fbff';O.beginPath();O.arc(l.x,l.y,Math.max(2,9*l.f),0,7);O.fill()}}
const lampCuts=(lit)=>lit.map(l=>({x:l.x,y:l.y,r:120*l.f+20,a:.9,col:'235,245,255'}));
function doorLamps(){[[200,220],[560,220],[1100,220]].forEach(([lx,ly])=>{path([[lx-14,ly-6],[lx+14,ly-6],[lx+14,ly+10],[lx-14,ly+10]],'#555',3);circ(lx,ly+14,6,'#f4fbff',2)})}

/* ---------- COLD OPEN: Day 41, midnight ---------- */
SC.cold={shots:[C_(1.0,640,380),C_(2.2,640,330,true),C_(1.0,640,360,true),C_(1.2,640,380),C_(2.3,640,330,true),C_(1.4,640,330)],
 draw(lt,li,ltl,ln){W();bg('tunnelB');
  const lit=tunnelLamps(li>=2||li<0?18:Math.floor(ltl*4));
  const flick=(hash(Math.floor(lt*18))>0.25?1:0.25)*(0.7+0.3*Math.sin(lt*31));
  const catK=li===3?clamp(ltl/2.6,0,1):li>3?1:0;
  if(catK<1){const f=lerp(1,0.12,catK);cat(lerp(720,640,catK),lerp(665,350,1-Math.pow(1-catK,0.6)),0.95*f,{dir:-1,phase:lt*16,w:catK>0?1:0,t:lt,sit:catK>0?0:1})}
  let tip;
  if(li===1||li===4)tip=rook(640,650,1.15,{t:lt,armMode:'torch',arm:-0.3,expr:li===4?'scared':'worried',look:li===4?(Math.sin(lt*6)>0?4:-4):0,blink:blinkAt(lt)});
  else tip=rookBack(600,670,1.15,{t:lt,torch:true,arm:-1.25});
  lighting(0.1,lampCuts(lit).concat([{x:600,y:480,r:190,a:.5}]),B(tip,flick*0.8,520,0.2));lampsDraw(lit);dust(lt,40);
  if(li===5&&ltl>2.2){const k=clamp((ltl-2.2)/1.6,0,1);O.setTransform(1,0,0,1,0,0);for(let i=0;i<14;i++){const yy=hash(i+Math.floor(lt*20))*1080;O.fillStyle=`rgba(255,255,255,${0.25*k})`;O.fillRect(0,yy,1920,3+hash(i)*10)}O.fillStyle=`rgba(255,255,255,${0.6*k*k})`;O.fillRect(0,0,1920,1080);
   O.font='900 60px "DejaVu Sans"';O.textAlign='center';O.fillStyle=`rgba(0,0,0,${k})`;O.fillText('◀◀  DAY 1',960,560)}},
 post(lt,li,ltl){if(li===4)countdownBadge(Math.max(0,10-Math.floor(ltl*1.6)))},
 hud:()=>({day:41,water:1,food:1,bat:'3%',low:true})};

/* ---------- DAY 1: train ---------- */
SC.train={shots:[C_(1.0,640,360),C_(1.35,900,380),C_(2.2,905,330,true),C_(1.15,700,360,true)],
 draw(lt,li,ltl,ln){W();bg('train');const stopped=li>=3;
  [[80,420],[860,1200]].forEach(([a,b])=>{O.save();O.beginPath();O.rect(a,170,b-a,170);O.clip();
   if(!stopped){for(let k=0;k<6;k++){const xx=b-((lt*1400+k*260)%((b-a)+400));O.fillStyle='rgba(255,230,160,.8)';O.fillRect(xx,200+hash(k)*110,90,5)}}else{O.fillStyle='rgba(40,50,60,.6)';O.fillRect(a,170,b-a,170)}O.restore()});
  const op=stopped?ease((lt-ln(3))/0.6)*70:0;path([[505,145],[640-op,145],[640-op,588],[505,588]],'#7d8a99',4);path([[640+op,145],[775,145],[775,588],[640+op,588]],'#7d8a99',4);
  if(op>1){O.fillStyle='#050608';O.fillRect(640-op+2,147,op*2-4,440)}
  path([[540,190],[600,190],[600,300],[540,300]],'#141a22',3);path([[680,190],[740,190],[740,300],[680,300]],'#141a22',3);
  const sway=stopped?0:Math.sin(lt*7)*1.5;let expr='calm',blink=blinkAt(lt),tilt=Math.sin(lt*0.7)*0.03;
  if(li===1)tilt=0.05+Math.sin(lt*0.8)*0.05;
  if(li===2){const k=ltl/2;expr=k>0.5?'sleep':'calm';tilt=lerp(0.05,0.28,ease(k*1.5));blink=k>0.3}
  if(li>=3){expr=ltl<0.6?'sleep':'surprised';tilt=ltl<0.6?0.28:Math.sin(ltl*2.2)*0.18;blink=false}
  rook(905+sway,548,S,{t:lt,expr,blink,tilt,look:li>=3?Math.sin(ltl*2.2)*5:0});
  lighting(stopped?0.55:0.95,[{x:640,y:110,r:500,a:.6}])}};

SC.platform={shots:[C_(1.0,640,370),C_(1.9,600,230),C_(1.9,560,330,true),C_(1.05,640,370),C_(1.15,600,380)],
 draw(lt,li,ltl,ln){W();bg('platform');let L=0.75,torchOn=false,cuts=[];
  let w;
  if(li<=0)w=walker(lt,ln(0)+0.2,ln(0)+3.2,170,560,FL,S,{side:{expr:'worried'},front:{expr:'worried',look:2}});
  else if(li===1)w={tip:rook(560,FL,S,{t:lt,tilt:-0.18,look:-2,blink:blinkAt(lt)}),x:560};
  else if(li===2)w={tip:rook(560,FL,S,{t:lt,expr:'worried',blink:blinkAt(lt)}),x:560};
  else if(li===3){w={tip:rookSide(560,FL,S,{t:lt,dir:-1,expr:'worried'}),x:560};const k=ltl/4;cuts.push({x:lerp(1400,-200,k),y:640,r:300,a:.8,col:'255,240,200'})}
  else{L=ltl<0.9?(hash(Math.floor(lt*16))>0.5?0.7:0.15):0.06;torchOn=ltl>1.6;w={tip:rook(560,FL,S,{t:lt,armMode:torchOn?'torch':'down',arm:-0.15,expr:ltl>0.9?'scared':'worried'}),x:560}}
  cuts.push({x:w.x,y:470,r:190,a:.6});if(L>0.5)cuts.push({x:300,y:160,r:420,a:.85},{x:860,y:160,r:420,a:.85});
  lighting(L,cuts,torchOn?B(w.tip,1):null);dust(lt)}};

SC.night1={shots:[C_(1.0,640,380),C_(1.7,880,450),C_(2.2,840,450)],
 draw(lt,li,ltl,ln){W();bg('platform');bench(900,FL);
  const look=li===2?(Math.sin(ltl*3)>0?4:-4):0;
  path([[770,488],[830,488],[834,530],[766,530]],PACK,4);
  rook(1040,480,S,{t:lt,lie:1,expr:li>=2?'scared':'worried',look,blink:blinkAt(lt,3)&&li<2});
  const dk=(lt%2.2)/2.2;O.fillStyle='rgba(170,210,255,.9)';O.beginPath();O.ellipse(700,90+dk*500,3,5,0,0,7);O.fill();
  lighting(0.07,[{x:900,y:480,r:300,a:.55,col:'120,150,220'},{x:700,y:300,r:120,a:.2}])}};

/* ---------- DAY 2: hall ---------- */
SC.hall={shots:[C_(1.0,640,370),C_(1.6,330,390),C_(1.7,1000,400),C_(2.4,850,190),C_(1.4,640,380),C_(1.25,640,380)],
 draw(lt,li,ltl,ln){W();bg('hall');
  O.save();O.globalCompositeOperation='lighter';O.strokeStyle=`rgba(255,140,40,${0.5+0.3*Math.sin(lt*5)})`;O.lineWidth=4;O.beginPath();O.moveTo(1040,300);O.lineTo(1040,590);O.stroke();O.restore();
  rain(lt,836,100,26,150,12,'rgba(170,200,240,.8)');
  let w,X=640;
  if(li<=0)w=walker(lt,ln(0)+0.3,ln(0)+3.3,60,640,FL,S,{side:{armMode:'torch',arm:0.05},front:{armMode:'torch',arm:-0.1}});
  else if(li===1)w={tip:rookSide(640,FL,S,{t:lt,dir:-1,armMode:'torch',arm:0.08,expr:'worried'})};
  else if(li===2)w={tip:rookSide(640,FL,S,{t:lt,dir:1,armMode:'torch',arm:0.02,expr:'worried'})};
  else if(li===3)w={tip:rook(640,FL,S,{t:lt,armMode:'torch',arm:-1.0,look:3,tilt:-0.1})};
  else if(li===4){CAM.sx=(hash(Math.floor(lt*30))-.5)*6;w={tip:rook(640,FL,S,{t:lt,armMode:'up',expr:'shout',hop:Math.abs(Math.sin(ltl*5))*6})};bubble(['HELP!','HELLO?!','ANYONE?!'][Math.floor(ltl/1.2)%3],750,360,34)}
  else w={tip:rook(640,FL,S,{t:lt,armMode:'torch',arm:0.5,sit:ease(ltl/0.8),drop:75,expr:'sad'})};
  if(w.x!=null)X=w.x;
  const torch=li!==4;lighting(0.16,[{x:850,y:180,r:160,a:.6},{x:1040,y:440,r:200,a:.35,col:'255,140,40'},{x:X,y:470,r:170,a:.5}],torch?B(w.tip,1):null);dust(lt)},
 hud:()=>({day:2,water:'1/2',food:0,bat:null}),choice:(li,ltl)=>li===5&&ltl>3.5?{opts:['A  FOOD','B  WAY OUT'],k:ltl-3.5}:null};

/* ---------- DAY 3: kiosk + storeroom ---------- */
SC.kiosk={shots:[C_(1.0,640,370),C_(1.8,760,370),C_(1.5,380,380),C_(1.2,640,380),C_(2.2,330,330,true)],
 draw(lt,li,ltl,ln){W();bg('kiosk');
  const open=li>=2?ease((lt-ln(2))/0.8):0;
  if(open>0){O.fillStyle='#0d0d10';O.fillRect(130,300,330,150*open);path([[200,450-60*open],[330,450-60*open],[330,450],[200,450]],'#a07a4a',3);if(open>0.9){txt('BEANS x24',265,425,14,'#2a1a0a')}}
  let w;
  if(li<=0)w=walker(lt,ln(0)+0.3,ln(0)+3.3,180,600,FL,S,{side:{armMode:'torch',arm:0.05},front:{armMode:'torch',arm:-0.4,look:3}});
  else if(li===1)w={tip:rook(600,FL,S,{t:lt,armMode:'torch',arm:-0.5,look:3,expr:ltl>2?'happy':'calm'})};
  else if(li===2)w=walker(lt,ln(2)+0.2,ln(2)+2.4,600,360,FL,S,{side:{armMode:'torch',arm:0.05},front:{armMode:'can',arm:-0.6,expr:'happy'}});
  else if(li===3)w={tip:rook(360,FL,S,{t:lt,armMode:'can',arm:-0.6,expr:'calm',look:2})};
  else w={tip:rook(360,FL,S,{t:lt,armMode:'down',expr:'worried',blink:blinkAt(lt)})};
  const torch=li<=1||(li===2&&ltl<2.4);
  lighting(0.16,[{x:w.x??600,y:470,r:180,a:.5},{x:810,y:400,r:230,a:li===1?.8:.25},{x:290,y:400,r:220,a:li>=2?.7:.1}],torch?B(w.tip,1):null);dust(lt);
  O.setTransform(1,0,0,1,0,0);
  if(li===1){[['crisps',6],['choc',4],['water',3]].forEach(([ty,n],r)=>{for(let k=0;k<n;k++){const a=clamp((ltl-1.8-r*1.0-k*0.1)/0.25,0,1);if(a>0)icon(ty,1180+k*80,250+r*115,1.3*a)}})}
  if(li===2&&ltl>2.4){for(let k=0;k<24;k++){const a=clamp((ltl-2.4-k*0.06)/0.2,0,1);if(a>0)icon('can',1150+(k%8)*80,240+Math.floor(k/8)*95,1.1*a)}}
  if(li===3){const a1=ease((ltl-0.3)/0.4),a2=ease((ltl-2.6)/0.4);O.save();O.fillStyle='rgba(20,20,20,.85)';O.beginPath();O.roundRect(1060,200,760,300,24);O.fill();O.lineWidth=6;O.strokeStyle='#fff';O.stroke();
   O.font='900 54px "DejaVu Sans"';O.textAlign='left';O.globalAlpha=a1;O.fillStyle='#fff';O.fillText('1 can / day = 24 days',1100,310);O.globalAlpha=a2;O.fillStyle='#ffd23f';O.fillText('½ can / day = 48 days',1100,420);O.restore()}},
 hud:(li)=>({day:3,water:li>=1?3:'1/2',food:li>=2?24:0,bat:null})};

/* ---------- DAY 4-5: camp ---------- */
SC.camp={shots:[C_(1.0,640,370),C_(1.0,640,370),C_(1.8,320,330),(ltl)=>C_(1.6,330,lerp(380,430,ease(ltl/3)))],
 draw(lt,li,ltl,ln){W();bg('camp');tally(5,560,210);
  let w;
  if(li<=0)w=walker(lt,ln(0)+0.2,ln(0)+3.2,1130,700,FL,S,{side:{armMode:'torch',arm:0.05},front:{armMode:'torch',arm:-0.3}});
  else if(li===1)w={tip:rook(700,FL,S,{t:lt,expr:'happy',armMode:'down'}),x:700};
  else if(li===2)w={tip:rook(420,FL,S,{t:lt,look:-4,tilt:-0.15}),x:420};
  else w={tip:rook(400,FL,S,{t:lt,armMode:'reach',arm:2.3,expr:'calm',sit:ease(ltl/0.6)*0.6,drop:60}),x:400};
  const dk=(lt%1.6)/1.6;O.fillStyle='rgba(170,210,255,.9)';O.beginPath();O.ellipse(305,80+dk*490,3,5,0,0,7);O.fill();
  const fill=li===3?clamp((ltl-2.2)/1.5,0,1):0;path([[290,540],[320,540],[318,590],[292,590]],'rgba(200,230,255,.35)',3);if(fill>0){O.fillStyle='rgba(90,160,230,.8)';O.fillRect(293,588-46*fill,24,46*fill)}
  lighting(0.22,[{x:1130,y:260,r:180,a:.5,col:'80,255,140'},{x:w.x??700,y:470,r:180,a:.55},{x:305,y:330,r:220,a:li>=2?.65:.2}],li<=0?B(w.tip,1):null);dust(lt);
  O.setTransform(1,0,0,1,0,0);
  if(li===0){[['MATTRESS',420,820],['FIRST AID',1320,700],['BATTERIES',900,380]].forEach(([s_,lx,ly],k)=>{const a=clamp((ltl-3.4-k*0.7)/0.3,0,1);if(a>0){O.globalAlpha=a;O.fillStyle='#ffd23f';O.strokeStyle='#000';O.lineWidth=5;O.beginPath();O.roundRect(lx-110,ly-40,220,54,12);O.fill();O.stroke();O.fillStyle='#000';O.font='900 30px "DejaVu Sans"';O.textAlign='center';O.fillText(s_,lx,ly-2);O.globalAlpha=1}})}
  if(li===3&&ltl>2.2){O.font='900 44px "DejaVu Sans"';O.textAlign='center';O.lineWidth=10;O.strokeStyle='#000';O.strokeText('NEXT MORNING',960,200);O.fillStyle='#fff';O.fillText('NEXT MORNING',960,200)}},
 hud:(li)=>({day:li<0?4:5,water:3,food:23,bat:12})};

/* ---------- DAY 6-8: routine montage ---------- */
SC.routine={shots:[C_(1.0,640,370),(ltl)=>C_(1.5,[700,420,330][Math.min(2,Math.floor(ltl/1.6))],380,true),C_(1.1,700,380,true),C_(1.0,640,370,true)],
 draw(lt,li,ltl,ln){
  if(li===2){W();bg('platform');const w=walker(lt,ln(2)+0.2,ln(2)+3.0,300,1000,FL,S,{stayside:true,side:{armMode:'torch',arm:0.05,expr:ltl>3.2?'shout':'calm'}});
   if(ltl>3.2)bubble('HELLO?!',1080,330,34);lighting(0.1,[{x:w.x,y:470,r:200,a:.55}],B(w.tip,0.8,520,0.2));return}
  W();bg('camp');const n=li===3?montageDay(ltl,3.6,[6,7,8]).day:li===1?6:5;tally(n,560,210);
  let tip;
  if(li===1){const sub=Math.min(2,Math.floor(ltl/1.6));
   if(sub===0)tip=rookSide(640,FL,S,{t:lt,dir:1,armMode:'torch',arm:-0.9+Math.sin(ltl*6)*0.12,expr:'determined'});
   else if(sub===1)tip=rook(420,FL,S,{t:lt,sit:1,drop:80,armMode:'can',arm:-0.4,expr:'calm'});
   else tip=rook(330,FL,S,{t:lt,armMode:'reach',arm:2.3,sit:0.6,drop:60});}
  else if(li===3)tip=rook(420,FL,S,{t:lt,sit:1,drop:80,expr:'sad',blink:blinkAt(lt)});
  else tip=rook(700,FL,S,{t:lt,expr:'calm',blink:blinkAt(lt)});
  lighting(0.22,[{x:1130,y:260,r:180,a:.5,col:'80,255,140'},{x:500,y:470,r:260,a:.55}]);dust(lt)},
 post(lt,li,ltl){if(li===3){const m=montageDay(ltl,3.6,[6,7,8]);dayFlip(m.day,m.k)}},
 hud:(li,ltl)=>({day:li===3?montageDay(ltl,3.6,[6,7,8]).day:6,water:3,food:li===3?[22,22,21][Math.min(2,Math.floor(ltl/1.2))]:22,bat:12})};

/* ---------- DAY 9: Pebble ---------- */
SC.cat={shots:[C_(1.05,640,380),C_(1.25,800,380),C_(2.0,1100,470,true),C_(1.6,1000,470),C_(1.5,520,460),C_(1.25,420,430)],
 draw(lt,li,ltl,ln){W();bg('camp');tally(9,560,210);
  let tip,X=440;
  if(li<=0){const lie=ltl<2?1:1-ease((ltl-2)/0.8);X=lerp(440,330,1-lie);tip=rook(X,lerp(497,FL,1-lie),S,{t:lt,lie,expr:ltl<1.6?'sleep':'scared'})}
  else if(li===1){const w=walker(lt,ln(1)+0.4,ln(1)+2.6,330,760,FL,S,{side:{armMode:'torch',arm:0.02,expr:'scared'},front:{armMode:'torch',arm:-0.05,expr:'scared'}});tip=w.tip;X=w.x}
  else if(li<=3){X=760;tip=rookSide(760,FL,S,{t:lt,dir:1,armMode:'torch',arm:0.08,expr:li===3?'surprised':'scared'})}
  else{X=480;tip=rook(480,FL,S,{t:lt,sit:1,drop:80,armMode:li===4?'choc':'down',arm:0.25,expr:'happy',look:4})}
  const door=li<2?Math.sin(lt*30)*(ltl%1<0.4?3:0):0;path([[1060+door,300],[1200,300],[1200,590],[1060+door,590]],'#2a2c30',4);if(li>=2){O.fillStyle='#030303';O.fillRect(1062,302,40,286)}
  if(li===3)cat(lerp(1110,1000,ease(ltl/1.5)),FL,S,{dir:-1,phase:lerp(1110,1000,ease(ltl/1.5))/40,w:ltl<1.5?1:0,t:lt,sit:ltl>1.6?1:0});
  if(li>=4)cat(600,FL,S,{dir:-1,sit:1,t:lt,blink:blinkAt(lt,5)});
  const cuts=[{x:X,y:470,r:150,a:.45},{x:1130,y:260,r:160,a:.45,col:'80,255,140'}];if(li>=4)cuts.push({x:540,y:500,r:260,a:.55,col:'255,200,120'});
  lighting(li>=4?0.3:0.08,cuts,li>=1&&li<=3?B(tip,1):null);
  if(li===2)catEyes(1072,470,ease(ltl/0.5),blinkAt(lt,2)?0.2:1);
  if(li===3&&ltl>1.4)bubble('MEOW',1000,420,30,clamp((ltl-1.4)/0.2,0,1));
  if(li===5){O.save();O.globalCompositeOperation='lighter';for(let k=0;k<3;k++){const ph=(lt*30+k*40)%120;O.font='40px "DejaVu Sans"';O.fillStyle=`rgba(255,120,140,${0.6-ph/200})`;O.fillText('♥',530+k*30,380-ph)}O.restore()}},
 hud:()=>({day:9,water:3,food:21,bat:12})};

/* ---------- DAY 10-13: friends montage ---------- */
SC.friends={shots:[C_(1.2,560,420),C_(1.7,480,400,true),(ltl)=>C_(lerp(1.3,1.6,ease(ltl/5)),300,470,true)],
 draw(lt,li,ltl,ln){W();bg('camp');const days=[10,11,12,13];const d=li<=1?(li<=0?10:11):(ltl<2.5?12:13);tally(d,560,210);
  if(li<=0){rook(420,FL,S,{t:lt,sit:1,drop:80,expr:'calm',look:4,blink:blinkAt(lt)});const cx_=lerp(1000,560,ease(ltl/3.5));x=O;cat(cx_,FL,S,{dir:-1,phase:cx_/40,w:ltl<3.5?1:0,t:lt});mouse(cx_-52,FL-40,1,-1)}
  else if(li===1){rook(420,FL,S,{t:lt,sit:1,drop:80,armMode:'up',expr:'happy'});cat(560,FL,S,{dir:-1,sit:1,t:lt});mouse(520,FL-4,1,-1);if(ltl>0.6)bubble('NO THANK YOU!',560,330,30)}
  else{rook(440,497,S,{t:lt,lie:1,expr:'sleep'});cat(250,470,0.8,{curl:1,t:lt});O.font='900 40px "DejaVu Sans"';O.fillStyle='rgba(255,255,255,.7)';for(let k=0;k<3;k++){const ph=(lt*0.6+k/3)%1;O.globalAlpha=1-ph;O.fillText('z',180+k*14+ph*20,380-ph*120)}O.globalAlpha=1}
  lighting(0.3,[{x:430,y:480,r:300,a:.6,col:'255,200,120'},{x:1130,y:260,r:160,a:.45,col:'80,255,140'}])},
 hud:(li,ltl)=>({day:li<=0?10:li===1?11:(ltl<2.5?12:13),water:3,food:li<=0?20:li===1?20:19,bat:12})};

/* ---------- DAY 14: darkness ---------- */
SC.dark={shots:[C_(1.6,1130,280),C_(1.0,640,370,true),C_(1.2,560,400),C_(1.3,520,440),C_(1.1,640,330)],
 draw(lt,li,ltl,ln){W();bg('camp');tally(14,560,210);
  let exitOn=li<0||li===0&&(ltl<1.2||hash(Math.floor(lt*12))>0.5)&&ltl<2.2;
  const X=li>=3?480:560,torch=li>=1&&li<3;
  const tip=rook(X,FL,S,{t:lt,armMode:torch?'torch':'down',arm:li===2?-0.5:-0.3+Math.sin(lt*0.9)*0.4,sit:li>=3?1:0,drop:80,expr:li>=3?'sad':'worried',look:li===4?-3:0,blink:blinkAt(lt)});
  if(li>=3)cat(600,FL,S,{curl:1,t:lt});
  const cuts=[];if(exitOn)cuts.push({x:1130,y:260,r:240,a:.6,col:'80,255,140'});cuts.push({x:X,y:480,r:120,a:li>=3?.15:.35});
  if(li===4){const k=(ltl%3)/3;cuts.push({x:lerp(-200,1500,k),y:40,r:160,a:.3,col:'255,230,180'})}
  lighting(li<1?0.22:0.03,cuts,torch?B(tip,1):null);
  if(li>=3){catEyes(X+90,520,1,blinkAt(lt,7)?0.2:1);O.save();O.globalCompositeOperation='lighter';[-17,17].forEach(o=>{O.fillStyle='rgba(200,220,255,.25)';O.beginPath();O.arc(X+o*S,FL-(231-80)*S,13,0,7);O.fill()});O.restore()}
  if(li===2){O.setTransform(1,0,0,1,0,0);const a=ease((ltl-0.8)/0.4);O.save();O.globalAlpha=a;O.translate(1450,300);O.rotate(0.05);O.fillStyle='#fff3a0';O.fillRect(-200,-90,400,180);O.lineWidth=5;O.strokeStyle='#000';O.strokeRect(-200,-90,400,180);
   O.fillStyle='#1a1a1a';O.font='900 40px "DejaVu Sans"';O.textAlign='center';O.fillText('RULE #1',0,-30);O.font='bold 30px "DejaVu Sans"';O.fillText('1 HOUR OF LIGHT',0,15);O.fillText('PER DAY',0,55);O.restore()}},
 hud:()=>({day:14,water:3,food:18,bat:12})};

/* ---------- DAY 15-20: Pebble keeps disappearing ---------- */
SC.away={shots:[C_(1.0,640,380),C_(1.2,700,400),C_(1.3,560,420),C_(1.5,420,380)],
 draw(lt,li,ltl,ln){W();bg('tunnelA');
  let tip;
  if(li<=0)tip=rook(330,600,S,{t:lt,armMode:'torch',arm:-0.05,expr:'calm',look:4});
  else if(li===1){tip=rook(330,600,S,{t:lt,armMode:'torch',arm:-0.05,expr:'worried',look:4});const cx_=lerp(470,1250,ease(ltl/3.5));cat(cx_,600,S,{dir:1,phase:cx_/40,w:1,t:lt})}
  else if(li===2){tip=rook(330,600,S,{t:lt,armMode:'torch',arm:-0.05,expr:'surprised',look:4});const cx_=lerp(1250,480,ease(ltl/3));cat(cx_,600,S,{dir:-1,phase:cx_/40,w:ltl<3?1:0,t:lt,sit:ltl>3?1:0});
   O.fillStyle='rgba(200,190,170,.5)';for(let k=0;k<20;k++){O.beginPath();O.arc(cx_-30+hash(k)*60,560+hash(k+1)*30-((lt*20+k*7)%30),2,0,7);O.fill()}}
  else tip=rook(330,600,S,{t:lt,armMode:'torch',arm:-0.05,expr:'determined',blink:blinkAt(lt)});
  lighting(0.08,[{x:330,y:480,r:200,a:.5}],B(tip,0.9,700,0.24));dust(lt)},
 post(lt,li,ltl){if(li===1)dayFlip(ltl<2?15:16,ltl<2?ltl:ltl-2);if(li===3){const m=montageDay(ltl,3.2,[16,18,20]);dayFlip(m.day,m.k)}},
 hud:(li,ltl)=>({day:li<=0?15:li===1?(ltl<2?15:16):li===2?17:montageDay(ltl,3.2,[16,18,20]).day,water:3,food:li<=1?17:16,bat:11})};

/* ---------- DAY 21: the notes ---------- */
SC.notes={shots:[C_(1.0,640,380),C_(1.5,500,350),(ltl)=>C_(2.0,lerp(300,900,ease(ltl/4)),300),C_(2.1,360,360,true),C_(2.0,840,330,true),C_(1.2,420,430,true)],
 draw(lt,li,ltl,ln){
  if(li===5){W();bg('camp');tally(21,560,210);rook(440,497,S,{t:lt,lie:1,expr:'worried',look:lt%3<1.5?-3:3});cat(250,470,0.8,{curl:1,t:lt});lighting(0.07,[{x:300,y:500,r:220,a:.35}]);return}
  W();bg('tunnelA');
  tally(41,140,250,'#d8d2c2',0.7);
  scrawl('DAY 1',150,240,26,'#d8d2c2');scrawl('DAY 2',300,232,24,'#d8d2c2',0.03);scrawl('DAY 10',470,238,26,'#d8d2c2');scrawl('HELP',620,470,40,'#d8d2c2',-0.1);scrawl('DAY 30',980,480,26,'#d8d2c2',0.05);
  const rv=li===4?1:li>4?1:0;
  scrawl("DAY 41.",700,300,36,'#c0392b',-0.04,li===4?ltl/1.2:1);scrawl("DON'T FOLLOW THE LIGHTS",700,345,30,'#c0392b',-0.04,li===4?(ltl-1)/2:1);scrawl('IN TUNNEL B.',700,385,30,'#c0392b',-0.04,li===4?(ltl-2.6)/1.2:1);
  let w;
  if(li<=0){w=walker(lt,ln(0)+0.2,ln(0)+4,80,420,600,S,{side:{armMode:'torch',arm:0.05,expr:'worried'},front:{armMode:'torch',arm:-0.3,expr:'worried'}});const cx_=w.x+160;cat(cx_,600,0.95,{dir:1,phase:cx_/40,w:w.moving?1:0,t:lt,sit:w.moving?0:1})}
  else{cat(580,600,0.95,{sit:1,t:lt});w={tip:rook(420,600,S,{t:lt,armMode:'torch',arm:li===1?-0.55:li===2?-0.7:-0.45,expr:li>=3?'scared':'worried',look:3,tilt:li===4?-0.08:0}),x:420}}
  let beam=B(w.tip,1,760,0.26);if(li===2)beam.ang=Math.atan2(260-w.tip.ty,lerp(300,900,ease(ltl/4))-w.tip.tx);
  lighting(0.05,[{x:w.x,y:480,r:150,a:.4}],beam);dust(lt)},
 post(lt,li,ltl){if(li===5&&ltl>0.5)countdownBadgeText('20 DAYS LEFT')},
 hud:()=>({day:21,water:3,food:15,bat:10})};
function countdownBadgeText(t){O.setTransform(1,0,0,1,0,0);O.fillStyle='rgba(200,30,30,.85)';O.beginPath();O.roundRect(1480,40,400,80,16);O.fill();O.lineWidth=5;O.strokeStyle='#000';O.stroke();O.font='900 40px "DejaVu Sans"';O.textAlign='center';O.fillStyle='#fff';O.fillText(t,1680,95)}

/* ---------- DAY 22-29: searching Tunnel A ---------- */
SC.search={shots:[C_(1.3,450,400),C_(1.0,640,380),C_(1.1,700,380),C_(1.1,640,380)],
 draw(lt,li,ltl,ln){W();bg('tunnelA');
  if(li>=2){x=O;rocks(820,600)}
  let w;
  if(li<=0)w={tip:rook(420,600,S,{t:lt,armMode:'torch',arm:-0.1,expr:'determined',blink:blinkAt(lt)}),x:420};
  else if(li===1){const k=(ltl%2.6)/2.6;const tr=travel(k*2.6,0,2.6,-100,1380);w={tip:rookSide(tr.x,600,S,{t:lt,phase:tr.phase,w:1,dir:1,armMode:'torch',arm:0.05,expr:'determined'}),x:tr.x}}
  else if(li===2)w=walker(lt,ln(2)+0.1,ln(2)+2.4,150,640,600,S,{side:{armMode:'torch',arm:0.05,expr:'determined'},front:{armMode:'torch',arm:-0.15,expr:ltl>3?'sad':'surprised',look:4}});
  else w=walker(lt,ln(3)+0.3,ln(3)+4.5,640,-120,600,S,{stayside:true,side:{armMode:'down',expr:'sad'}});
  lighting(0.06,[{x:w.x,y:480,r:170,a:.45}],li===3?null:B(w.tip,1,700,0.24));dust(lt)},
 post(lt,li,ltl){if(li===1){const m=montageDay(ltl,3.6,[22,24,26]);dayFlip(m.day,m.k)}if(li===3&&ltl<1.5)dayFlip(29,ltl)},
 hud:(li,ltl)=>({day:li<=0?22:li===1?montageDay(ltl,3.6,[22,24,26]).day:li===2?27:29,water:3,food:li<=1?14:12,bat:li<=1?9:8})};

/* ---------- DAY 30: flood (quiet water!) ---------- */
SC.flood={shots:[C_(1.6,850,250),C_(1.4,250,560),C_(1.0,640,370,true),C_(1.4,560,420),C_(1.15,640,380)],
 draw(lt,li,ltl,ln){
  if(li<=1){W();bg('hall');rain(lt,836,100,26,150,30,'rgba(170,200,240,.9)');
   if(li===1){O.save();O.beginPath();O.moveTo(0,620);O.lineTo(140,620);O.lineTo(100,720);O.lineTo(0,720);O.clip();for(let k=0;k<40;k++){const yy=620+((hash(k)*100+lt*300)%100);O.fillStyle=`rgba(120,170,220,${.5+hash(k+1)*.4})`;O.fillRect(hash(k+2)*140,yy,30,6)}O.restore();
    O.fillStyle='rgba(90,140,190,.55)';O.beginPath();O.moveTo(0,700);for(let xx=0;xx<=1280;xx+=40)O.lineTo(xx,700-ltl*14+Math.sin(xx*0.03+lt*4)*4);O.lineTo(1280,720);O.lineTo(0,720);O.fill()}
   lighting(0.2,[{x:850,y:180,r:200,a:.7}]);return}
  W();bg('camp');tally(30,560,210);
  const lvl=li===2?ease(ltl/3)*80:80;let w;
  if(li===2)w=walker(lt,ln(2)+0.3,ln(2)+2.2,750,380,FL,S,{stayside:true,side:{armMode:'torch',arm:0.05,expr:'scared'}});
  else w={tip:rook(380,FL,S,{t:lt,armMode:'hold',expr:li===3?'determined':'sad'}),x:380};
  if(li>=3)cat(386,470,0.75,{sit:1,t:lt});
  [['crisps',800,0],['choc',980,1.3],['can',1100,2.1]].forEach(([ty,fx,ph])=>{if(li>=2){const yy=FL-lvl+Math.sin(lt*2+ph)*4;O.save();O.translate(fx+Math.sin(lt*0.5+ph)*20,yy);O.rotate(Math.sin(lt+ph)*0.3);icon(ty,0,0,0.7,O,true);O.restore()}});
  O.fillStyle='rgba(70,120,170,.6)';O.beginPath();O.moveTo(0,720);for(let xx=0;xx<=1280;xx+=30)O.lineTo(xx,600-lvl+Math.sin(xx*0.025+lt*3)*5);O.lineTo(1280,720);O.fill();
  O.strokeStyle='rgba(220,240,255,.6)';O.lineWidth=3;O.beginPath();for(let xx=0;xx<=1280;xx+=30)O[xx?'lineTo':'moveTo'](xx,600-lvl+Math.sin(xx*0.025+lt*3)*5);O.stroke();
  lighting(0.12,[{x:w.x,y:470,r:180,a:.5},{x:1130,y:260,r:160,a:.3}],li===2?B(w.tip,1):null)},
 hud:(li,ltl)=>li>=3?{day:30,water:2,food:4,bat:7,loss:ltl}:{day:30,water:3,food:10,bat:7},
 choice:(li,ltl)=>li===4&&ltl>2.4?{opts:['A  WATER','B  FOOD','C  PEBBLE'],k:ltl-2.4}:null};

/* ---------- DAY 31-40: hunger countdown ---------- */
SC.hunger={shots:[C_(1.5,460,420),C_(1.4,540,440,true),C_(1.6,480,380,true),C_(1.0,640,370,true),C_(2.3,460,330,true)],
 draw(lt,li,ltl,ln){W();bg('camp');const d=li===3?montageDay(ltl,3.4,[38,39,40]).day:li<=0?31:li===1?33:li===2?36:40;tally(d,560,210);
  let tip;
  if(li<=0)tip=rook(440,FL,S,{t:lt,sit:1,drop:80,armMode:'can',arm:-0.5+Math.max(0,Math.sin(ltl*3))*-0.4,expr:'sad'});
  else if(li===1){tip=rook(440,FL,S,{t:lt,sit:1,drop:80,expr:'worried',look:5});cat(600,FL,S,{dir:-1,sit:1,t:lt});mouse(560,FL-4,1,-1)}
  else if(li===2)tip=rook(440,FL,S,{t:lt,sit:1,drop:80,armMode:'torch',arm:-0.2,expr:'sad',blink:blinkAt(lt)});
  else if(li===3)tip=rook(440,FL,S,{t:lt,sit:1,drop:80,expr:'sad',blink:blinkAt(lt)});
  else tip=rook(440,FL,S,{t:lt,expr:'determined'});
  const fl=li===2?(hash(Math.floor(lt*10))>0.4?0.7:0.15):0;
  lighting(0.1,[{x:440,y:480,r:200,a:.45}],li===2?B(tip,fl,500,0.2):null)},
 post(lt,li,ltl){if(li===3){const m=montageDay(ltl,3.4,[38,39,40]);dayFlip(m.day,m.k)}if(li===4)countdownBadgeText('DAY 41: TOMORROW')},
 hud:(li,ltl)=>({day:li<=0?31:li===1?33:li===2?36:li===3?montageDay(ltl,3.4,[38,39,40]).day:40,water:2,food:li<=1?3:li===2?2:1,bat:li<=1?5:li===2?3:2,low:li>=2})};

/* ---------- DAY 41: the lights ---------- */
SC.lights={shots:[C_(1.0,640,380),C_(1.0,640,360),C_(1.2,640,420),C_(2.2,640,330,true),C_(2.2,640,330),(ltl)=>C_(lerp(1.0,1.2,ease(ltl/3)),640,360,true)],
 draw(lt,li,ltl,ln){W();bg('tunnelB');
  let on=0;if(li===1)on=Math.floor(ltl*4);if(li>=2)on=99;const lit=tunnelLamps(on);
  const catK=li===2?clamp((ltl-0.8)/2.4,0,1):li>2?1:0;
  if(catK<1){const f=lerp(1,0.12,catK);cat(lerp(720,640,catK),lerp(665,350,1-Math.pow(1-catK,0.6)),0.95*f,{dir:-1,phase:lt*16,w:catK>0?1:0,t:lt,sit:catK>0?0:1})}
  let tip;
  if(li===3||li===4)tip=rook(640,650,1.15,{t:lt,armMode:'torch',arm:-0.3,expr:li===4?'determined':'worried',blink:blinkAt(lt)});
  else if(li===5){const k=clamp(ltl/3.2,0,1);const f=lerp(1,0.35,k);const ph=lt*14;tip=rookBack(lerp(600,640,k),lerp(670,420,1-Math.pow(1-k,0.7)),1.15*f,{t:lt,phase:ph,w:1,torch:true,arm:-1.25})}
  else tip=rookBack(600,670,1.15,{t:lt,torch:true,arm:-1.25});
  lighting(0.1,lampCuts(lit).concat([{x:600,y:480,r:190,a:.5}]),B(tip,0.7*(hash(Math.floor(lt*15))>0.25?1:0.35),520,0.2));lampsDraw(lit);
  if(li===2&&ltl<0.8){/* ears up */}},
 hud:()=>({day:41,water:1,food:1,bat:'3%',low:true})};

/* ---------- Day 41, same night: the door ---------- */
SC.door={shots:[C_(1.0,640,380),C_(1.5,820,420),(ltl)=>C_(1.3,640,lerp(560,180,ease((ltl-2.5)/3.5)),true)],
 draw(lt,li,ltl,ln){
  if(li<=1){W();bg('tunnelA');path([[820,330],[980,330],[980,600],[820,600]],'#6e4b33');path([[840,350],[960,350],[960,440],[840,440]],'#5a3c28',3);sign('MAINTENANCE',900,385,130,26,'#f1c40f','#111',14);sign('STAFF ONLY',900,420,110,22,'#c0392b','#fff',13);circ(950,480,7,'#c9a227',3);doorLamps();
   if(li===0&&ltl>1.5){path([[540,232],[580,232],[580,262],[540,262]],'#333',3);txt('TIMER',560,252,10,'#ffd23f')}
   const w=li<=0?walker(lt,ln(0)+0.3,ln(0)+5,60,560,600,S,{stayside:true,side:{armMode:'torch',arm:0.05,expr:'determined'}}):walker(lt,ln(1)+0.1,ln(1)+2.2,560,760,600,S,{side:{armMode:'torch',arm:0.05,expr:'determined'},front:{armMode:'torch',arm:-0.1,expr:'determined',look:4}});
   lighting(0.16,[[200,226],[560,226],[1100,226]].map(([lx,ly])=>({x:lx,y:ly,r:260,a:.85,col:'235,245,255'})).concat([{x:900,y:460,r:240,a:.75}]),B(w.tip,0.4,400,0.2));return}
  W();bg('shaft');cat(560,690,1.0,{sit:1,t:lt});
  const w=walker(lt,ln(2)+0.2,ln(2)+2.0,1100,760,715,S,{side:{armMode:'torch',arm:0.05},front:{armMode:'torch',arm:-1.2,expr:'happy',look:-3,tilt:-0.15}});
  lighting(0.12,[{x:600,y:600,r:260,a:.6},{x:640,y:40,r:160,a:.4},{x:w.x,y:560,r:160,a:.4}])},
 hud:()=>({day:41,water:1,food:1,bat:'3%',low:true})};

/* ---------- DAY 42-58: the hatch ---------- */
SC.shaft={shots:[(ltl)=>C_(1.4,640,lerp(330,200,ease(ltl/2.5))),C_(1.5,640,200),(ltl)=>C_(1.4,640,[330,560,560][Math.min(2,Math.floor(ltl/2.6))],true),C_(1.4,620,560,true),C_(1.5,640,200,true),C_(1.6,640,170,true)],
 draw(lt,li,ltl,ln){W();bg('shaft');
  const lightOn=li===5&&ltl>1.2;
  if(li<=0){const y=lerp(520,300,ease(ltl/2.5));rookBack(640,y,S,{t:lt,mode:'climb',climb:(520-y)/44})}
  else if(li===1||li===4){const sw=Math.max(0,Math.sin(ltl*Math.PI*1.5));rookBack(640,300,S,{t:lt,mode:'hit',climb:0.5,swing:sw});if(sw>0.97){O.save();O.globalCompositeOperation='lighter';O.fillStyle='rgba(255,220,150,.5)';O.beginPath();O.arc(640,70,40,0,7);O.fill();O.restore()}}
  else if(li===2){const sub=Math.min(2,Math.floor(ltl/2.6));
   if(sub===0){const y=lerp(300,620,ease((ltl%2.6)/2.4));rookBack(640,y,S,{t:lt,mode:'climb',climb:(620-y)/44})}
   else if(sub===1){rookSide(860,715,S,{t:lt,dir:1,armMode:'reach',arm:-1.1,expr:'calm'});O.fillStyle='rgba(170,210,255,.9)';for(let k=0;k<3;k++){const dk=((lt*2+k/3)%1);O.beginPath();O.ellipse(986,560+dk*80,3,5,0,0,7);O.fill()}}
   else{rook(820,690,S,{t:lt,lie:1,expr:'sleep'});cat(560,690,1.0,{curl:1,t:lt})}}
  else if(li===3)rook(620,715,S,{t:lt,sit:1,drop:80,armMode:'can',arm:-0.3,expr:'sad',look:3});
  else if(li===5){rookBack(640,300,S,{t:lt,mode:'climb',climb:0.5})}
  const cuts=[{x:640,y:300,r:260,a:.4},{x:640,y:600,r:300,a:.35}];if(lightOn)cuts.push({x:640,y:66,r:260,a:.95,col:'255,240,200'});
  lighting(0.12,cuts);
  if(lightOn){const h=ease((ltl-1.2)/0.5)*6;O.save();O.globalCompositeOperation='lighter';O.fillStyle='rgba(255,245,210,.95)';O.fillRect(560,64-h,160,h+3);for(let k=0;k<6;k++){O.fillStyle=`rgba(255,240,200,${0.06+0.04*Math.sin(lt*2+k)})`;O.beginPath();O.moveTo(570+k*28,66);O.lineTo(450+k*70,720);O.lineTo(480+k*70,720);O.closePath();O.fill()}O.restore()}},
 post(lt,li,ltl){if(li===2){const d=[42,43,44][Math.min(2,Math.floor(ltl/2.6))];dayFlip(d,ltl%2.6)}if(li===4){const m=montageDay(ltl,3.4,[48,52,55]);dayFlip(m.day,m.k)}if(li===5&&ltl<1.5)dayFlip(58,ltl)},
 hud:(li,ltl)=>({day:li<=1?42:li===2?[42,43,44][Math.min(2,Math.floor(ltl/2.6))]:li===3?44:li===4?montageDay(ltl,3.4,[48,52,55]).day:58,water:1,food:li<=2?1:0,bat:'1%',low:true})};

/* ---------- DAY 59-60: outside ---------- */
SC.outside={shots:[C_(1.5,640,180),C_(1.15,640,420),C_(1.0,640,360,true),C_(1.3,640,400,true),(ltl)=>C_(lerp(1.3,0.95,ease(ltl/4)),lerp(640,760,ease(ltl/4)),lerp(400,360,ease(ltl/4)))],
 draw(lt,li,ltl,ln){
  if(li<=0){W();bg('shaft');const sw=Math.max(0,Math.sin(ltl*Math.PI*1.5));rookBack(640,300,S,{t:lt,mode:'hit',climb:0.5,swing:sw});lighting(0.12,[{x:640,y:300,r:260,a:.4},{x:640,y:66,r:260,a:.95,col:'255,240,200'}]);
   if(ltl>2.2){O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(255,255,255,${clamp((ltl-2.2)/0.5,0,1)})`;O.fillRect(0,0,1920,1080)}return}
  if(li===2){O.setTransform(1,0,0,1,0,0);O.fillStyle='#5a3c28';O.fillRect(0,0,1920,1080);x=O;O.setTransform(OUT,0,0,OUT,0,0);
   for(let k=0;k<40;k++){O.fillStyle=`rgba(0,0,0,${hash(k)*0.25})`;O.fillRect(hash(k+1)*1280,hash(k+2)*720,30+hash(k+3)*120,6+hash(k+4)*20)}
   const rv=clamp(ltl/3.5,0,1);scrawl('DAY 41.',330,250,60,'#e8d8c0',-0.05,rv*3);scrawl('I WAS WRONG.',330,350,60,'#e8d8c0',-0.05,rv*3-1);scrawl('FOLLOW THE LIGHTS.',330,450,60,'#e8d8c0',-0.05,rv*3-2);
   O.setTransform(1,0,0,1,0,0);const g=O.createRadialGradient(960,540,200,960,540,1100);g.addColorStop(0,'rgba(255,240,200,.15)');g.addColorStop(1,'rgba(0,0,0,.6)');O.fillStyle=g;O.fillRect(0,0,1920,1080);return}
  W();bg('outside');path([[700,592],[830,592],[838,600],[692,600]],'#6e4b33',4);
  if(li===1){const rise=ease((ltl-0.4)/1.6);O.save();O.beginPath();O.rect(0,0,1280,596);O.clip();const Y=lerp(860,FL,rise);rook(640,Y,S,{t:lt,armMode:'up',expr:'surprised'});if(rise>0.6)cat(648,Y-70,0.55,{sit:1,t:lt});O.restore()}
  else if(li===3){rook(640,FL,S,{t:lt,expr:'happy',armMode:'down',tilt:0.05});cat(648,FL-70,0.55,{sit:1,t:lt})}
  else{const hop=ltl<2.5?Math.abs(Math.sin(ltl*4))*14:0;if(ltl<2.5){rook(640,FL,S,{t:lt,armMode:'cheer',expr:'laugh',hop});cat(648,FL-70-hop,0.55,{sit:1,t:lt})}
   else{const w=walker(lt,ln(4)+2.5,ln(4)+6,640,1100,FL,S,{stayside:true,side:{expr:'happy',armMode:'hold'}});cat(w.x+22,FL-150,0.55,{sit:1,t:lt})}}
  path([[575,592],[705,592],[712,602],[568,602]],'#4a4a4a',4);
  for(let k=0;k<4;k++){const bx=((lt*60+k*300)%1500)-100,by=120+k*30+Math.sin(lt*3+k)*10;O.strokeStyle='#333';O.lineWidth=3;O.beginPath();O.moveTo(bx-12,by);O.quadraticCurveTo(bx-6,by-8+Math.sin(lt*12+k)*5,bx,by);O.quadraticCurveTo(bx+6,by-8+Math.sin(lt*12+k)*5,bx+12,by);O.stroke()}
  if(li===1&&ltl<1.0){O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(255,255,255,${1-ltl/1.0})`;O.fillRect(0,0,1920,1080)}}};

/* ---------- TEASER + END CARD ---------- */
SC.tease={shots:[(ltl)=>C_(1.8,lerp(560,760,ease(ltl/4)),lerp(230,300,ease(ltl/4))),C_(2.3,760,320),C_(1,640,360)],
 draw(lt,li,ltl,ln){
  if(li<=1){W();bg('camp');tally(60,560,210);const rv=li===1?clamp((ltl-0.4)/1.8,0,1):0;scrawl('DAY 1.',700,345,40,'#ffffff',-0.06,rv);
   lighting(0.05,[{x:760,y:320,r:li===1?220:120,a:.7}],li===1?{x:1300,y:500,ang:Math.PI+0.5,len:800,spr:0.18,str:0.8}:null);return}
  O.setTransform(1,0,0,1,0,0);O.fillStyle='#0b0d10';O.fillRect(0,0,1920,1080);x=O;O.setTransform(OUT,0,0,OUT,0,0);bg('platform');O.fillStyle='rgba(0,0,0,.6)';O.fillRect(0,0,1280,720);
  rook(380,640,1.25,{t:lt,armMode:'cheer',expr:'happy'});cat(520,640,0.9,{sit:1,t:lt});
  txt('WOULD YOU HAVE',860,250,54,'#fff','center',10,'900');txt('FOLLOWED THE LIGHTS?',860,320,54,'#ffd23f','center',10,'900');
  const pk=1+Math.sin(lt*6)*0.04;O.save();O.translate(860,470);O.scale(pk,pk);O.fillStyle='#d6231c';O.beginPath();O.roundRect(-200,-45,400,90,20);O.fill();O.lineWidth=6;O.strokeStyle='#000';O.stroke();txt('▶  SUBSCRIBE',0,16,40,'#fff','center',0,'900');O.restore()}};
