
const out=document.getElementById('out'),O=out.getContext('2d');
const D=document.createElement('canvas');D.width=1920;D.height=1080;const DX=D.getContext('2d');
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t);
const lerp=(a,b,k)=>a+(b-a)*k;
const hash=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const GREY='#8d939e',GREYD='#6c717b',CWHITE='#f2efe9';
let CAM={z:1,cx:640,cy:360,sx:0,sy:0};
function setCam(ctx){ctx.setTransform(OUT*CAM.z,0,0,OUT*CAM.z,OUT*(640-CAM.cx*CAM.z)+CAM.sx,OUT*(360-CAM.cy*CAM.z)+CAM.sy)}
function W(){x=O;setCam(O)}
function txt(t,X,Y,size,col='#fff',align='center',lw=0,font='bold'){x.font=`${font} ${size}px "DejaVu Sans"`;x.textAlign=align;x.textBaseline='alphabetic';x.lineJoin='round';
 if(lw){x.lineWidth=lw;x.strokeStyle='#000';x.strokeText(t,X,Y)}x.fillStyle=col;x.fillText(t,X,Y)}

/* ================= BACKGROUNDS (cached 2x) ================= */
const BG={};
function cache(name,fn){const cv=document.createElement('canvas');cv.width=2560;cv.height=1440;const keep=x;x=cv.getContext('2d');x.scale(2,2);sd=11+name.length*7;fn();x=keep;BG[name]=cv}
function tiles(y0,y1,base,var_=18){for(let yy=y0;yy<y1;yy+=22)for(let xx=(Math.floor(yy/22)%2)*20-20;xx<1280;xx+=40){const v=base+R()*var_|0;x.fillStyle=`rgb(${v},${v+5},${v+2})`;x.fillRect(xx,yy,38,20)}}
function floorP(y0,c1,c2){const fg=x.createLinearGradient(0,y0,0,720);fg.addColorStop(0,c1);fg.addColorStop(1,c2);x.fillStyle=fg;x.fillRect(0,y0,1280,720-y0);
 for(let i=-4;i<18;i++){x.strokeStyle='rgba(0,0,0,.22)';x.lineWidth=2;x.beginPath();x.moveTo(i*90,y0);x.lineTo(640+(i*90-640)*2.4,720);x.stroke()}line(0,y0,1280,y0,5)}
function sign(t,X,Y,w,h,bgc='#e9e4d6',col='#1c1c1c',size=30){x.fillStyle=bgc;x.fillRect(X-w/2,Y-h/2,w,h);x.lineWidth=5;x.strokeStyle=OL;x.strokeRect(X-w/2,Y-h/2,w,h);txt(t,X,Y+size*0.36,size,col)}
cache('platform',()=>station());
cache('train',()=>{
 const g=x.createLinearGradient(0,0,0,720);g.addColorStop(0,'#55657a');g.addColorStop(1,'#3a4656');x.fillStyle=g;x.fillRect(0,0,1280,720);
 x.fillStyle='#2b323d';x.fillRect(0,0,1280,110);line(0,110,1280,110,5);
 [[180,100],[640,100],[1100,100]].forEach(([lx,ly])=>{x.fillStyle='#fff8e0';x.fillRect(lx-120,ly-8,240,12);x.lineWidth=4;x.strokeStyle=OL;x.strokeRect(lx-120,ly-8,240,12)});
 [[80,420],[860,1200]].forEach(([a,b])=>{x.fillStyle='#0c0f14';x.fillRect(a,170,b-a,170);x.lineWidth=8;x.strokeStyle='#26303b';x.strokeRect(a,170,b-a,170);x.lineWidth=5;x.strokeStyle=OL;x.strokeRect(a-4,166,b-a+8,178)});
 x.fillStyle='#2a3340';x.fillRect(500,140,280,450);x.lineWidth=5;x.strokeStyle=OL;x.strokeRect(500,140,280,450);
 // benches
 [[40,470],[810,1250]].forEach(([a,b])=>{path([[a,370],[b,370],[b,470],[a,470]],'#2e5fa8');path([[a-10,470],[b+10,470],[b+10,510],[a-10,510]],'#3a74c7');
  for(let k=a+90;k<b;k+=90)line(k,374,k,466,3,'rgba(0,0,0,.3)')});
 x.fillStyle='#e0b52c';[470,810].forEach(px=>{x.fillRect(px-7,110,14,480);x.lineWidth=4;x.strokeStyle=OL;x.strokeRect(px-7,110,14,480)});
 floorP(590,'#4c4c55','#2c2c33');
 for(let k=0;k<9;k++){const hx=120+k*130;line(hx,110,hx,150,3);circ(hx,160,10,null,4)}
 sign('LINE 7',640,128,140,30,'#e74c3c','#fff',20);
 grime(80,0.1)});
cache('hall',()=>{
 x.fillStyle='#1a1b1d';x.fillRect(0,0,1280,720);tiles(80,590,92,16);x.fillStyle='rgba(0,0,0,.35)';x.fillRect(0,80,1280,510);
 x.fillStyle='#15171a';x.fillRect(0,0,1280,80);line(0,80,1280,80,5);
 x.fillStyle='#2f6f8f';x.fillRect(0,200,1280,14);
 // left gate: grille + chain
 x.fillStyle='#101114';x.fillRect(120,300,240,290);x.lineWidth=5;x.strokeStyle=OL;x.strokeRect(120,300,240,290);
 for(let gx=135;gx<360;gx+=22)line(gx,300,gx,590,5,'#6d7178');line(120,330,360,330,6,'#6d7178');line(120,560,360,560,6,'#6d7178');
 for(let k=0;k<11;k++){const t=k/10;ell(130+t*220,330+t*230,12,7,null,5,0.8);x.strokeStyle='#a9a9a9';x.lineWidth=3;x.stroke()}
 path([[226,430],[256,430],[256,466],[226,466]],'#c9a227',4);
 sign('EXIT A',240,270,150,40,'#e9e4d6','#1c1c1c',24);
 // middle: bricked
 for(let by=300;by<590;by+=24)for(let bx=520+((by/24)%2)*30;bx<760;bx+=60){x.fillStyle=`rgb(${120+R()*30|0},${60+R()*15|0},${45+R()*10|0})`;x.fillRect(bx,by,58,22)}
 x.lineWidth=5;x.strokeStyle=OL;x.strokeRect(520,300,240,290);sign('EXIT B',640,270,150,40,'#e9e4d6','#1c1c1c',24);
 // right: steel door
 x.fillStyle='#4a5058';x.fillRect(920,300,240,290);x.fillStyle='#3b4047';x.fillRect(1040,300,120,290);x.lineWidth=5;x.strokeStyle=OL;x.strokeRect(920,300,240,290);
 for(let r=0;r<6;r++){circ(935,320+r*50,4,'#888',2);circ(1145,320+r*50,4,'#888',2)}
 sign('EXIT C',1040,270,150,40,'#e9e4d6','#1c1c1c',24);
 // crack
 x.beginPath();x.moveTo(840,100);[[852,130],[838,160],[858,190],[842,222],[856,250]].forEach(p=>x.lineTo(...p));x.lineWidth=9;x.strokeStyle='#050505';x.stroke();
 // stairs bottom-left
 x.fillStyle='#0a0a0b';x.fillRect(0,590,1280,130);
 floorP(590,'#47443f','#25231f');
 x.fillStyle='#0b0b0c';x.beginPath();x.moveTo(0,640);x.lineTo(130,640);x.lineTo(90,720);x.lineTo(0,720);x.fill();
 for(let s=0;s<4;s++)line(0,650+s*18,120-s*10,650+s*18,4,'#3a3835');
 path([[420,420],[490,420],[490,590],[420,590]],'#6b7b8c');path([[432,440],[478,440],[478,480],[432,480]],'#1d2a36',3);txt('TICKETS',455,410,14,'#ddd');
 grime(220,0.16)});
cache('kiosk',()=>{
 x.fillStyle='#1a1b1d';x.fillRect(0,0,1280,720);tiles(80,590,78,16);x.fillStyle='rgba(0,0,0,.3)';x.fillRect(0,80,1280,510);
 x.fillStyle='#15171a';x.fillRect(0,0,1280,80);line(0,80,1280,80,5);x.fillStyle='#8a2f2a';x.fillRect(0,230,1280,14);
 // kiosk booth
 path([[110,260],[480,260],[480,590],[110,590]],'#6b4a32');path([[130,300],[460,300],[460,450],[130,450]],'#141518',4);
 for(let k=0;k<5;k++){path([[130,300+k*18],[460,300+k*18],[460,316+k*18],[130,316+k*18]],k%2?'#b9b9b9':'#9a9a9a',2)}
 path([[100,450],[490,450],[490,480],[100,480]],'#8b6a45');sign('NEWS',295,240,180,46,'#d23b2f','#fff',30);
 [[150,470],[210,470],[400,470]].forEach(([a,b])=>path([[a,b-30],[a+44,b-30],[a+44,b],[a,b]],'#e8e2d0',3));
 // vending machine
 path([[700,210],[920,210],[920,590],[700,590]],'#c0392b');path([[716,232],[850,232],[850,470],[716,470]],'#121820',4);
 const cols=['#f1c40f','#e67e22','#5dade2','#8e5a3c','#5dade2','#f1c40f'];
 for(let r=0;r<4;r++)for(let k=0;k<4;k++){const c=cols[(r*2+k)%6];path([[724+k*31,246+r*56],[748+k*31,246+r*56],[748+k*31,286+r*56],[724+k*31,286+r*56]],c,2);line(720,292+r*56,846,292+r*56,3,'#555')}
 x.strokeStyle='rgba(255,255,255,.7)';x.lineWidth=2;x.beginPath();x.moveTo(770,300);x.lineTo(740,250);x.moveTo(770,300);x.lineTo(830,270);x.moveTo(770,300);x.lineTo(760,380);x.moveTo(770,300);x.lineTo(815,350);x.stroke();
 path([[864,250],[906,250],[906,360],[864,360]],'#922b21',3);for(let k=0;k<4;k++)circ(885,270+k*22,6,'#ddd',2);
 path([[730,500],[890,500],[890,550],[730,550]],'#111',4);txt('SNACKS',810,206,18,'#fff');
 floorP(590,'#3d3f3c','#1d1e1c');grime(200,0.16)});
cache('camp',()=>{
 x.fillStyle='#4f4e49';x.fillRect(0,0,1280,720);
 for(let k=0;k<400;k++){x.fillStyle=`rgba(0,0,0,${R()*0.12})`;x.fillRect(R()*1280,R()*560,4+R()*40,2+R()*14)}
 x.fillStyle='#3e3d39';x.fillRect(0,0,1280,90);line(0,90,1280,90,5);
 x.fillStyle='#6a6e72';x.fillRect(0,48,1280,22);x.lineWidth=4;x.strokeStyle=OL;x.strokeRect(-5,48,1290,22);path([[290,40],[320,40],[320,78],[290,78]],'#6a6e72',4);
 // door
 path([[1060,300],[1200,300],[1200,590],[1060,590]],'#1a1a1c');
 sign('STAFF',800,140,120,34,'#e9e4d6','#1c1c1c',20);
 // shelf
 path([[540,330],[780,330],[780,344],[540,344]],'#7a5a3c',4);path([[560,280],[650,280],[650,330],[560,330]],'#b08a55',4);txt('BATT.',605,312,14,'#3a2a18');
 path([[670,296],[740,296],[740,330],[670,330]],'#2f6f8f',4);
 // first aid
 path([[840,500],[920,500],[920,560],[840,560]],'#f2f2f2',4);path([[872,510],[888,510],[888,550],[872,550]],'#d23b2f',0);path([[860,522],[900,522],[900,538],[860,538]],'#d23b2f',0);
 // mattress
 floorP(590,'#3c3a36','#211f1c');
 path([[90,540],[470,540],[480,600],[80,600]],'#d9cfb8');for(let k=0;k<8;k++)line(110+k*48,544,104+k*48,596,3,'#9bb3c9');path([[90,540],[470,540],[480,600],[80,600]],null);
 path([[110,520],[200,520],[206,546],[104,546]],'#f0ead8',4);
 grime(160,0.12)});
cache('tunnelA',()=>{
 x.fillStyle='#202325';x.fillRect(0,0,1280,720);
 for(let by=40;by<600;by+=26)for(let bx=((by/26)%2)*36-36;bx<1280;bx+=72){const v=48+R()*16|0;x.fillStyle=`rgb(${v},${v-4},${v-8})`;x.fillRect(bx,by,70,24)}
 x.fillStyle='rgba(0,0,0,.35)';x.fillRect(0,0,1280,600);
 for(let rx=0;rx<1280;rx+=320){x.fillStyle='#2b2e31';x.fillRect(rx,0,40,600);x.lineWidth=4;x.strokeStyle=OL;x.strokeRect(rx,0,40,600)}
 for(let k=0;k<3;k++){x.beginPath();x.moveTo(0,150+k*14);for(let cx_=0;cx_<=1280;cx_+=160)x.quadraticCurveTo(cx_+80,170+k*14,cx_+160,150+k*14);x.lineWidth=5;x.strokeStyle='#111';x.stroke()}
 x.fillStyle='#2e2b28';x.fillRect(0,600,1280,120);for(let k=0;k<600;k++){x.fillStyle=`rgba(${R()*60+40|0},${R()*50+35|0},${R()*40+30|0},.8)`;x.fillRect(R()*1280,600+R()*120,3,3)}
 line(0,600,1280,600,5);for(let sx=0;sx<1280;sx+=70)path([[sx,640],[sx+44,640],[sx+44,700],[sx,700]],'#4a3a2c',3);
 x.fillStyle='#8b8f94';x.fillRect(0,648,1280,8);x.fillRect(0,688,1280,8);
 grime(160,0.14)});
const VP=[640,300];const lampsB=[];
cache('tunnelB',()=>{
 x.fillStyle='#050607';x.fillRect(0,0,1280,720);
 const F=[1,0.78,0.6,0.46,0.35,0.27,0.2,0.15,0.11,0.08,0.06];
 for(let k=0;k<F.length;k++){const f=F[k],w=1700*f,h=1000*f,bot=VP[1]+520*f,top=bot-h;const v=Math.round(58*Math.pow(f,0.7));
  x.fillStyle=`rgb(${v},${v+3},${v+5})`;x.beginPath();x.moveTo(VP[0]-w/2,bot);x.lineTo(VP[0]-w/2,top+h*0.35);x.quadraticCurveTo(VP[0]-w/2,top,VP[0],top);x.quadraticCurveTo(VP[0]+w/2,top,VP[0]+w/2,top+h*0.35);x.lineTo(VP[0]+w/2,bot);x.closePath();x.fill();
  x.lineWidth=Math.max(1,5*f);x.strokeStyle='#0d0e10';x.stroke();
  if(k>0&&k<10){lampsB.push({x:VP[0]-w/2*0.86,y:top+h*0.62,f},{x:VP[0]+w/2*0.86,y:top+h*0.62,f})}}
 // floor + rails
 x.fillStyle='#16130f';x.beginPath();x.moveTo(0,720);x.lineTo(VP[0]-6,VP[1]+30);x.lineTo(VP[0]+6,VP[1]+30);x.lineTo(1280,720);x.fill();
 for(let k=0;k<14;k++){const f=Math.pow(0.8,k),yy=VP[1]+30+(720-VP[1]-30)*f;line(VP[0]-520*f,yy,VP[0]+520*f,yy,Math.max(1,8*f),'#3a2e22')}
 [[-200],[200]].forEach(([o])=>line(VP[0]+o,720,VP[0]+o*0.02,VP[1]+31,5,'#7d8288'));
 lampsB.sort((a,b)=>a.f-b.f)});
cache('shaft',()=>{
 x.fillStyle='#3f3e3b';x.fillRect(0,0,1280,720);for(let k=0;k<500;k++){x.fillStyle=`rgba(0,0,0,${R()*0.15})`;x.fillRect(R()*1280,R()*720,3+R()*50,2+R()*16)}
 for(let yy=0;yy<720;yy+=120)line(0,yy,1280,yy,3,'rgba(0,0,0,.3)');
 [300,980].forEach(px=>{x.fillStyle='#6a6e72';x.fillRect(px-14,0,28,720);x.lineWidth=4;x.strokeStyle=OL;x.strokeRect(px-14,-5,28,730);for(let yy=60;yy<720;yy+=180)path([[px-20,yy],[px+20,yy],[px+20,yy+14],[px-20,yy+14]],'#5a5e62',3)});
 line(596,70,596,720,8,'#8a8f94');line(684,70,684,720,8,'#8a8f94');line(596,70,596,720,3,OL);line(684,70,684,720,3,OL);
 for(let yy=100;yy<720;yy+=44)line(596,yy,684,yy,7,'#8a8f94');
 path([[540,20],[740,20],[740,66],[540,66]],'#6e4b33');for(let k=0;k<6;k++)circ(555+k*36,43,4,'#3b2a1d',2);
 x.fillStyle='#000';x.fillRect(0,0,1280,20);grime(160,0.14)});
cache('outside',()=>{
 const g=x.createLinearGradient(0,0,0,500);g.addColorStop(0,'#8fc7ef');g.addColorStop(1,'#f8dcb0');x.fillStyle=g;x.fillRect(0,0,1280,720);
 const sun=x.createRadialGradient(1050,140,10,1050,140,420);sun.addColorStop(0,'rgba(255,250,215,1)');sun.addColorStop(0.15,'rgba(255,240,190,.8)');sun.addColorStop(1,'rgba(255,240,190,0)');x.fillStyle=sun;x.fillRect(0,0,1280,720);
 const bcol=['#7d8fa8','#91a1b8','#6f8199','#a3b1c4'];let bx=-20;while(bx<1300){const w=90+R()*120,h=150+R()*230;x.fillStyle=bcol[R()*4|0];x.fillRect(bx,470-h,w,h);x.lineWidth=4;x.strokeStyle=OL;x.strokeRect(bx,470-h,w,h);
  for(let wy=470-h+20;wy<450;wy+=34)for(let wx=bx+14;wx<bx+w-20;wx+=30){x.fillStyle=R()<.3?'#ffe9a8':'#c9d6e6';x.fillRect(wx,wy,16,20)}bx+=w+6}
 x.fillStyle='#a9a196';x.fillRect(0,470,1280,130);line(0,470,1280,470,5);for(let k=0;k<14;k++)line(k*100,470,k*100,600,3,'rgba(0,0,0,.2)');
 x.fillStyle='#55606b';x.fillRect(0,600,1280,120);line(0,600,1280,600,5);for(let k=0;k<10;k++)x.fillRect(k*150+20,655,80,8);x.fillStyle='#e8e2d0';for(let k=0;k<10;k++)x.fillRect(k*150+20,655,80,8);
 for(let k=0;k<6;k++){ell(80+R()*1100,630+R()*70,40+R()*50,7,'rgba(180,215,240,.55)',0)}
 [[180,470],[1180,470]].forEach(([tx,ty])=>{line(tx,ty,tx,ty-120,10,'#5b4129');circ(tx,ty-150,48,'#4f9a52',4);circ(tx-34,ty-126,32,'#5fb062',4);circ(tx+34,ty-126,32,'#5fb062',4)});
 path([[580,560],[700,560],[712,592],[568,592]],'#2a2a2a',4);
 grime(60,0.06)});

/* ================= ROOK (rig) ================= */
function rook(X,Y,s,P){
 if(P&&P.w>0.05&&!P.lie)window.QA&&QA.push('FRONT rig used while walking at t='+(window.T_||0).toFixed(1));
 if(window.HEADS&&typeof CAM!=='undefined'){const m=x.getTransform(),lie=P&&P.lie,wx=lie?X-232*s:X,wy=lie?Y-10:Y-(244-((P&&P.sit)?(P.drop??70):0))*s;  // ep4: framing QA
  HEADS.push({x:m.a*wx+m.c*wy+m.e,y:m.b*wx+m.d*wy+m.f,r:60*s*Math.abs(m.a)})}
 P=Object.assign({t:0,phase:0,w:0,arm:0,armMode:'down',expr:'calm',look:0,tilt:0,blink:false,sit:0,drop:70,spread:1,lie:0,dir:1,hop:0,arm2:null},P);
 const breath=Math.sin(P.t*2.4)*1.6;
 const bob=-Math.abs(Math.sin(P.phase))*6*P.w+breath*(1-P.lie)-P.hop;
 x.save();x.translate(X,Y);
 if(P.lie){x.rotate(-Math.PI/2*P.lie)}
 x.scale(s*P.dir,s);
 if(!P.lie)ell(0,4,62,12,'rgba(0,0,0,.35)',0);
 const drop=P.sit*P.drop;
 for(const sg of [-1,1]){const ph=P.phase+(sg>0?Math.PI:0);
  const fx=sg*(16+26*P.sit*P.spread)+Math.sin(ph)*24*P.w, fy=-Math.max(0,Math.cos(ph))*12*P.w;
  line(sg*14,-92+drop+bob*(1-P.sit),fx,-12+fy,8);
  x.save();x.translate(fx,fy);if(sg<0)x.scale(-1,1);path([[-16,-14],[12,-14],[22,-4],[16,0],[-16,0]],'#3a3a44',4);x.restore()}
 x.translate(0,drop+bob);
 path([[-48,-170],[48,-170],[52,-95],[-52,-95]],PACK);
 const m=P.armMode;
 // back arm
 x.save();x.translate(-34,-176);
 if(m==='hold'){x.rotate(-0.9)}else if(m==='up'||m==='climb'){x.rotate(Math.PI*0.95+(m==='climb'?Math.sin(P.t*3)*0.1:0))}else if(m==='cheer'){x.rotate(Math.PI*0.85+Math.sin(P.t*9)*0.12)}else x.rotate(Math.sin(P.phase)*0.3*P.w+0.05);
 path([[0,-2],[-16,28],[-22,66],[-10,68],[-4,38]],COAT,5);circ(-16,74,9,SKIN,4);x.restore();
 path([[-34,-182],[34,-182],[46,-96],[40,-88],[-40,-88],[-46,-96]],COAT);
 path([[6,-180],[34,-182],[46,-96],[40,-88],[14,-88]],COATD,0);
 path([[-34,-182],[34,-182],[46,-96],[40,-88],[-40,-88],[-46,-96]],null);
 line(0,-178,0,-92,3);[-160,-140,-120].forEach(yy=>circ(-6,yy,2.5,OL,0));
 path([[-30,-120],[-12,-120],[-12,-104],[-30,-104]],COATD,3);path([[12,-120],[30,-120],[30,-104],[12,-104]],COATD,3);
 path([[-30,-182],[-20,-182],[-24,-128],[-33,-130]],PACKD,3);path([[20,-182],[30,-182],[33,-130],[24,-128]],PACKD,3);
 // front arm
 x.save();x.translate(30,-172);
 if(m==='down'){x.rotate(Math.PI/2-0.25-Math.sin(P.phase)*0.3*P.w);path([[0,-12],[58,-9],[62,9],[0,13]],COAT,5);circ(66,1,9,SKIN,4)}
 else if(m==='hold'){x.rotate(Math.PI*0.75);path([[0,-12],[50,-9],[54,9],[0,13]],COAT,5);circ(58,1,9,SKIN,4)}
 else if(m==='up'||m==='climb'||m==='cheer'){x.rotate(-Math.PI*0.45+(m==='cheer'?Math.sin(P.t*9+1)*0.12:0)+(m==='climb'?Math.sin(P.t*3+1.5)*0.1:0));path([[0,-12],[58,-9],[62,9],[0,13]],COAT,5);circ(66,1,9,SKIN,4)}
 else{x.rotate(P.arm);path([[0,-12],[58,-9],[62,9],[0,13]],COAT,5);
  if(m==='torch'){path([[62,-9],[96,-13],[98,9],[64,11]],'#55555c',4);circ(98,-2,3,'#fff6c8',0)}
  if(m==='hit'){path([[60,-6],[150,-14],[152,0],[60,8]],'#7d7f82',4)}
  if(m==='choc'){path([[58,-14],[86,-14],[86,8],[58,8]],'#6b3e1f',3);path([[58,-4],[86,-4],[86,8],[58,8]],'#c0392b',3)}
  if(m==='can'){path([[58,-18],[84,-18],[84,12],[58,12]],'#b8bec6',3);path([[58,-6],[84,-6],[84,6],[58,6]],'#c0392b',2)}
  if(m==='chalk'){path([[64,-4],[84,-4],[84,2],[64,2]],'#fff',2)}
  circ(64,1,10,SKIN,4)}
 x.restore();
 // head
 x.save();x.translate(0,-232);x.rotate(P.tilt||0);x.translate(0,232);
 circ(0,-232,50,SKIN);
 path([[-48,-244],[-42,-226],[-32,-242],[-20,-234],[-8,-244],[6,-235],[18,-245],[32,-232],[46,-242],[48,-252],[-48,-252]],HAIR,4);
 path([[-52,-246],[-46,-280,-10,-288],[30,-290,48,-268],[54,-246],[0,-240]],BEAN,5);
 path([[-54,-252],[54,-252],[56,-238],[-56,-238]],BEAND,5);
 circ(0,-292+Math.sin(P.t*3)*0.8,10,'#e74c3c',4);
 circ(-17,-220,13,'rgba(255,255,255,.25)',3.5);circ(17,-220,13,'rgba(255,255,255,.25)',3.5);line(-4,-221,4,-221,3);
 const lk=P.look,e=P.expr;
 if(P.blink||e==='sleep'){x.lineWidth=3.5;x.strokeStyle=OL;[-17,17].forEach(ex=>{x.beginPath();x.arc(ex+lk,-221,6,0.2,Math.PI-0.2);x.stroke()})}
 else if(e==='laugh'){x.lineWidth=3.5;x.strokeStyle=OL;[-17,17].forEach(ex=>{x.beginPath();x.arc(ex,-216,6,Math.PI+0.3,-0.3);x.stroke()})}
 else{const r=(e==='scared'||e==='surprised')?3.2:4.2;circ(-17+lk,-219,r,OL,0);circ(17+lk,-219,r,OL,0)}
 const brow=(a,b,c,d)=>{line(-a,b,-c,d,3.5);line(a,b,c,d,3.5)};
 if(e==='calm'||e==='sleep'){brow(24,-238,10,-239);line(-6,-196,6,-196,3.5)}
 else if(e==='worried'){brow(26,-240,10,-236);x.beginPath();x.arc(0,-188,7,Math.PI*1.15,Math.PI*1.85);x.lineWidth=3.5;x.strokeStyle=OL;x.stroke()}
 else if(e==='scared'){brow(26,-244,10,-249);ell(0,-196,6,8,OL,0)}
 else if(e==='surprised'){brow(24,-248,10,-250);ell(0,-196,5,6,OL,0)}
 else if(e==='happy'){brow(24,-240,10,-241);x.beginPath();x.arc(0,-202,10,0.25,Math.PI-0.25);x.lineWidth=3.5;x.strokeStyle=OL;x.stroke()}
 else if(e==='laugh'){brow(24,-242,10,-243);path([[-12,-202],[12,-202],[0,-186,-12,-202]],'#8e2a2a',3.5)}
 else if(e==='sad'){brow(26,-236,10,-242);x.beginPath();x.arc(0,-186,8,Math.PI*1.2,Math.PI*1.8);x.lineWidth=3.5;x.strokeStyle=OL;x.stroke()}
 else if(e==='shout'){brow(26,-246,10,-236);ell(0,-194,9,13,'#8e2a2a',3.5)}
 else if(e==='determined'){brow(26,-245,10,-236);line(-7,-196,7,-196,3.5)}
 x.restore();
 x.restore();
 const lx=30+Math.cos(P.arm)*98, ly=-172+Math.sin(P.arm)*98;
 return {tx:X+P.dir*lx*s, ty:Y+(ly+drop+bob)*s, ang:P.dir>0?P.arm:Math.PI-P.arm};
}
/* ================= PEBBLE ================= */
function cat(X,Y,s,C){C=Object.assign({dir:1,phase:0,w:0,sit:0,t:0,curl:0,blink:false,sweater:false,grump:false},C);
 x.save();x.translate(X,Y);x.scale(s*C.dir,s);ell(0,2,40,7,'rgba(0,0,0,.3)',0);
 const eyes=(ex,ey)=>{if(C.grump&&!C.blink&&!C.curl){line(ex-4,ey-1,ex+3,ey-1,3);line(ex+7,ey-1,ex+14,ey-1,3);line(ex-4,ey-6,ex+3,ey-4,2.5);line(ex+7,ey-4,ex+14,ey-6,2.5);return}if(C.blink||C.curl){x.lineWidth=3;x.strokeStyle=OL;[0,10].forEach(o=>{x.beginPath();x.arc(ex+o,ey,3,0.2,Math.PI-0.2);x.stroke()})}else{circ(ex,ey,3.2,OL,0);circ(ex+10,ey,3.2,OL,0)}};
 const head=(hx,hy)=>{path([[hx-13,hy-8],[hx-10,hy-26],[hx-1,hy-12]],GREY,4);path([[hx+5,hy-12],[hx+14,hy-26],[hx+15,hy-6]],GREY,4);circ(hx,hy,16,GREY,4);eyes(hx-2,hy-2);
  path([[hx+3,hy+5],[hx+8,hy+5],[hx+5.5,hy+8]],'#e88c99',0);line(hx+12,hy+6,hx+26,hy+3,2);line(hx+12,hy+9,hx+26,hy+11,2)};
 if(C.curl){x.lineWidth=12;x.strokeStyle=OL;x.beginPath();x.arc(0,-14,30,0.3,2.6);x.stroke();x.lineWidth=7;x.strokeStyle=GREY;x.stroke();
  ell(0,-18,34,18,GREY,4);ell(6,-14,14,8,CWHITE,0);head(22,-20);x.restore();return}
 const tw=Math.sin(C.t*3)*10;
 x.lineCap='round';x.lineWidth=12;x.strokeStyle=OL;x.beginPath();x.moveTo(-26,-32);x.quadraticCurveTo(-52,-40,-50,-66+tw);x.stroke();x.lineWidth=7;x.strokeStyle=GREY;x.stroke();
 if(C.sit){ell(-4,-30,20,26,GREY,4,-0.3);ell(-14,-10,16,10,GREYD,4);line(6,-20,8,0,6);line(16,-20,18,0,6);if(C.sweater){ell(-2,-32,21,19,'#c0392b',4,-0.3);for(let k=0;k<3;k++)line(-18,-40+k*9,14,-40+k*9,2.5,'#f5d76e')}else ell(8,-34,9,14,CWHITE,0);head(10,-58)}
 else{const legs=[-22,-12,16,26];legs.forEach((lx_,k)=>{const ph=C.phase+(k%2?Math.PI:0)+(k>1?Math.PI/2:0);line(lx_,-20,lx_+Math.sin(ph)*9*C.w,-Math.max(0,Math.cos(ph))*5*C.w,6)});
  ell(0,-30,34,17,GREY,4);if(C.sweater){ell(4,-30,26,18,'#c0392b',4);for(let k=-1;k<=1;k++)line(4+k*10,-46,4+k*10,-14,2.5,'#f5d76e')}else ell(20,-26,10,9,CWHITE,0);head(34,-46)}
 x.restore()}
function catEyes(X,Y,a=1,bl=1,col='190,255,120'){[[0,0],[22,0]].forEach(([ox,oy])=>{const ex=X+ox,ey=Y+oy;O.save();O.globalCompositeOperation='lighter';
 const eg=O.createRadialGradient(ex,ey,0,ex,ey,16);eg.addColorStop(0,`rgba(${col},${.9*a})`);eg.addColorStop(1,`rgba(${col},0)`);O.fillStyle=eg;O.fillRect(ex-16,ey-16,32,32);O.restore();
 O.fillStyle=`rgba(225,255,170,${a})`;O.beginPath();O.ellipse(ex,ey,5,5*bl,0,0,7);O.fill();O.fillStyle=`rgba(0,0,0,${a})`;O.fillRect(ex-1,ey-4*bl,2,8*bl)})}

/* ================= LIGHT ================= */
function lighting(L,cuts=[],beam=null,warm=0.35){
 DX.setTransform(1,0,0,1,0,0);DX.clearRect(0,0,1920,1080);DX.globalCompositeOperation='source-over';DX.fillStyle=`rgba(2,3,8,${clamp(1-L,0,1)})`;DX.fillRect(0,0,1920,1080);
 setCam(DX);DX.globalCompositeOperation='destination-out';
 if(beam&&beam.str>0){const g=DX.createRadialGradient(beam.x,beam.y,4,beam.x,beam.y,beam.len);g.addColorStop(0,`rgba(0,0,0,${beam.str})`);g.addColorStop(0.6,`rgba(0,0,0,${.75*beam.str})`);g.addColorStop(1,'rgba(0,0,0,0)');
  DX.fillStyle=g;DX.beginPath();DX.moveTo(beam.x,beam.y);DX.arc(beam.x,beam.y,beam.len,beam.ang-beam.spr,beam.ang+beam.spr);DX.closePath();DX.fill()}
 for(const c of cuts){const g=DX.createRadialGradient(c.x,c.y,1,c.x,c.y,c.r);g.addColorStop(0,`rgba(0,0,0,${c.a??.85})`);g.addColorStop(1,'rgba(0,0,0,0)');DX.fillStyle=g;DX.fillRect(c.x-c.r,c.y-c.r,c.r*2,c.r*2)}
 DX.globalCompositeOperation='source-over';
 O.setTransform(1,0,0,1,0,0);O.drawImage(D,0,0);setCam(O);
 if(beam&&beam.str>0){O.save();O.globalCompositeOperation='lighter';const g=O.createRadialGradient(beam.x,beam.y,4,beam.x,beam.y,beam.len);g.addColorStop(0,`rgba(255,236,180,${warm*beam.str})`);g.addColorStop(1,'rgba(255,236,180,0)');
  O.fillStyle=g;O.beginPath();O.moveTo(beam.x,beam.y);O.arc(beam.x,beam.y,beam.len,beam.ang-beam.spr,beam.ang+beam.spr);O.closePath();O.fill();O.restore()}
 for(const c of cuts)if(c.col){O.save();O.globalCompositeOperation='lighter';const g=O.createRadialGradient(c.x,c.y,1,c.x,c.y,c.r*0.7);g.addColorStop(0,`rgba(${c.col},.35)`);g.addColorStop(1,`rgba(${c.col},0)`);O.fillStyle=g;O.fillRect(c.x-c.r,c.y-c.r,c.r*2,c.r*2);O.restore()}
}
const B=(tip,str=1,len=640,spr=0.24)=>({x:tip.tx,y:tip.ty,ang:tip.ang,len,spr,str});
function dust(t,n=70,area=[0,0,1280,600]){for(let k=0;k<n;k++){const px=area[0]+((hash(k)*area[2]+t*8*(hash(k+3)-.3))%area[2]+area[2])%area[2],py=area[1]+((hash(k+7)*area[3]+t*6)%area[3]);O.fillStyle=`rgba(255,248,220,${0.1+hash(k+5)*0.3})`;O.beginPath();O.arc(px,py,0.8+hash(k+1)*1.6,0,7);O.fill()}}
function bg(n){O.drawImage(BG[n],0,0,1280,720)}
function walkX(lt,t0,t1,a,b){const k=clamp((lt-t0)/(t1-t0),0,1);return {x:lerp(a,b,k),w:(k>0&&k<1)?1:0,phase:(lt-t0)*Math.PI*2*1.55,dir:b>=a?1:-1}}
function rain(t,x0,y0,w,h,n=40,col='rgba(160,190,230,.6)'){O.save();O.beginPath();O.rect(x0,y0,w,h);O.clip();O.strokeStyle=col;O.lineWidth=2;for(let k=0;k<n;k++){const rx=x0+hash(k)*w,ry=y0+((hash(k+2)*h+t*900)%h);O.beginPath();O.moveTo(rx,ry);O.lineTo(rx-3,ry+16);O.stroke()}O.restore()}
function tally(n,X,Y,col='#e8e2d0',sz=1){O.strokeStyle=col;O.lineWidth=3*sz;O.lineCap='round';for(let i=0;i<n;i++){const g=Math.floor(i/5),k=i%5;const gx=X+(g%12)*44*sz,gy=Y+Math.floor(g/12)*50*sz;
 O.beginPath();if(k<4){O.moveTo(gx+k*8*sz,gy);O.lineTo(gx+k*8*sz+1,gy+34*sz)}else{O.moveTo(gx-4*sz,gy+28*sz);O.lineTo(gx+30*sz,gy+6*sz)}O.stroke()}}
function scrawl(t_,X,Y,size,col,rot=-0.05,reveal=1){O.save();O.translate(X,Y);O.rotate(rot);O.font=`italic bold ${size}px "DejaVu Sans"`;O.textAlign='left';O.fillStyle=col;const s=t_.slice(0,Math.floor(t_.length*clamp(reveal,0,1)));O.fillText(s,0,0);O.restore()}
function bubble(t_,X,Y,size=40,a=1){O.save();O.globalAlpha=a;O.font=`900 ${size}px "DejaVu Sans"`;const w=O.measureText(t_).width+40,h=size+30;
 O.fillStyle='#fff';O.lineWidth=5;O.strokeStyle=OL;O.beginPath();O.roundRect(X-w/2,Y-h,w,h,18);O.fill();O.stroke();O.beginPath();O.moveTo(X-14,Y-2);O.lineTo(X-30,Y+26);O.lineTo(X+8,Y-2);O.fillStyle='#fff';O.fill();O.stroke();
 O.fillStyle='#fff';O.fillRect(X-12,Y-6,18,8);O.fillStyle=OL;O.textAlign='center';O.fillText(t_,X,Y-14);O.restore()}

/* ================= ICONS / HUD / OVERLAYS ================= */
function icon(ty,X,Y,s=1,ctx=O,keep=false){const k=x;x=ctx;x.save();if(!keep)x.setTransform(1,0,0,1,0,0);x.translate(X,Y);x.scale(s,s);
 if(ty==='water'){path([[-12,-26],[12,-26],[14,24],[-14,24]],'#7fc8f8',4);path([[-6,-36],[6,-36],[6,-26],[-6,-26]],'#2e86de',4);path([[-14,0],[14,0],[14,10],[-14,10]],'#fff',0)}
 if(ty==='crisps'){path([[-20,-28],[20,-28],[16,28],[-16,28]],'#f1c40f',4);circ(0,0,9,'#e67e22',3)}
 if(ty==='choc'){path([[-26,-14],[26,-14],[26,14],[-26,14]],'#6b3e1f',4);path([[-8,-14],[26,-14],[26,14],[-8,14]],'#c0392b',4)}
 if(ty==='fish'){x.save();x.rotate(-0.5);path([[-24,0],[-8,-12],[12,-10],[20,0],[12,10],[-8,12]],'#9fb3c2',4);path([[20,0],[32,-12],[32,12]],'#7f95a6',4);circ(-12,-3,3,'#000',0);x.restore()}
 if(ty==='bar'){x.save();x.rotate(-0.4);path([[-26,-10],[26,-10],[26,10],[-26,10]],'#d35400',4);path([[-10,-10],[10,-10],[10,10],[-10,10]],'#f5d76e',3);x.restore()}
 if(ty==='can'){path([[-16,-22],[16,-22],[16,22],[-16,22]],'#b8bec6',4);path([[-16,-10],[16,-10],[16,12],[-16,12]],'#c0392b',3);txt('BEANS',0,6,8,'#fff')}
 if(ty==='bat'){path([[-12,-24],[12,-24],[12,24],[-12,24]],'#2c3e50',4);path([[-5,-30],[5,-30],[5,-24],[-5,-24]],'#999',3);path([[-12,0],[12,0],[12,24],[-12,24]],'#27ae60',0);path([[-12,-24],[12,-24],[12,24],[-12,24]],null,4)}
 if(ty==='temp'){path([[-7,-30],[7,-30],[7,10],[-7,10]],'#eef6ff',4);circ(0,18,12,'#5dade2',4);path([[-3,-6],[3,-6],[3,12],[-3,12]],'#5dade2',0)}
 if(ty==='soup'){path([[-16,-22],[16,-22],[16,22],[-16,22]],'#b8bec6',4);path([[-16,-10],[16,-10],[16,12],[-16,12]],'#e67e22',3);txt('SOUP',0,6,8,'#fff')}
 if(ty==='cereal'){path([[-18,-30],[18,-30],[18,30],[-18,30]],'#f1c40f',4);circ(0,-4,10,'#e74c3c',3);txt('O',0,18,12,'#c0392b')}
 if(ty==='crackers'){path([[-26,-12],[26,-12],[26,12],[-26,12]],'#d4a25a',4);for(let k=-2;k<=2;k++)circ(k*9,0,2,'#8a5a20',0)}
 if(ty==='bag'){path([[-24,-16],[24,-16],[26,18],[-26,18]],'#3c8dbc',4);line(-20,-2,20,-2,3,'#2a6a92')}
 if(ty==='radio'){path([[-26,-16],[26,-16],[26,20],[-26,20]],'#555',4);circ(-10,4,9,'#222',3);path([[6,-6],[20,-6],[20,8],[6,8]],'#9fd8ff',2);line(14,-16,24,-38,3)}
 x.restore();x=k}
/* ---- v3 helpers (ep.2, reusable): survival tip card, snow, breath, frost, candles, days badge ---- */
function wrapTxt(t,maxW){const w=t.split(' ');const out=[];let cur='';for(const s of w){const tr=cur?cur+' '+s:s;if(O.measureText(tr).width>maxW&&cur){out.push(cur);cur=s}else cur=tr}if(cur)out.push(cur);return out}
// how-to panel (user 2026-12-05: show HOW it is really done): left side, numbered steps appear one by one.
// howTo('MAKE A FIRE',['TINDER: DRY GRASS','KINDLING: THIN STICKS','FUEL: THICK WOOD'],ltl,[0,2.5,5]) – times = when each step appears (s); done steps get a tick
function howTo(title,steps,k,times,kOut=99,side='left'){O.setTransform(1,0,0,1,0,0);const a=clamp(Math.min(k/0.35,kOut/0.35),0,1);if(a<=0)return;times=times||steps.map((_,i)=>i*2.2);
 O.save();O.globalAlpha=a;const W=760,X=side==='right'?1110:50,Y=210;O.font='900 30px "DejaVu Sans"';
 const vis=steps.map((st,i)=>({i,lines:wrapTxt(st,W-120)})).filter(o=>k>=times[o.i]);const shown=vis.length;
 const h=70+vis.reduce((n,o)=>n+o.lines.length*40+18,0);
 O.fillStyle='rgba(12,22,30,.9)';O.beginPath();O.roundRect(X,Y,W,Math.max(h,90),22);O.fill();O.lineWidth=6;O.strokeStyle='#ffd23f';O.stroke();
 const head='HOW TO: '+title;const tw=O.measureText(head).width;
 O.fillStyle='#ffd23f';O.beginPath();O.roundRect(X+24,Y-26,tw+40,52,14);O.fill();O.lineWidth=5;O.strokeStyle='#000';O.stroke();
 O.fillStyle='#000';O.textAlign='left';O.fillText(head,X+44,Y+11);
 let yy=Y+76;vis.forEach(({i,lines},n)=>{const ka=clamp((k-times[i])/0.3,0,1),done=n<shown-1;O.globalAlpha=a*ka;
  O.fillStyle=done?'#27ae60':'#ffd23f';O.beginPath();O.arc(X+50,yy-11,20,0,7);O.fill();O.fillStyle='#000';O.font='900 24px "DejaVu Sans"';O.textAlign='center';O.fillText(done?'✓':String(i+1),X+50,yy-2);
  O.textAlign='left';O.fillStyle=done?'rgba(255,255,255,.65)':'#fff';O.font='900 30px "DejaVu Sans"';lines.forEach((l,m)=>O.fillText(l,X+86,yy+m*40));yy+=lines.length*40+18});
 O.restore()}
function tipCard(text,k,kOut){// k: seconds since shown, kOut: seconds until hidden
 O.setTransform(1,0,0,1,0,0);const a=clamp(Math.min(k/0.35,kOut/0.35),0,1);if(a<=0)return;const sl=(1-ease(Math.min(1,k/0.45)))*500;
 O.save();O.globalAlpha=a;O.translate(sl,0);O.font='900 40px "DejaVu Sans"';const lines=wrapTxt(text,600);const h=86+lines.length*50,X=1170,Y=150,W=700;if(a>0.6&&sl<50)window.TIPBOX={X:X-20,Y:Y-30,W:W+40,H:h+50};
 O.fillStyle='rgba(10,40,48,.92)';O.beginPath();O.roundRect(X,Y,W,h,22);O.fill();O.lineWidth=6;O.strokeStyle='#7fe0d0';O.stroke();
 O.fillStyle='#ffd23f';O.beginPath();O.roundRect(X+24,Y-26,330,52,14);O.fill();O.lineWidth=5;O.strokeStyle='#000';O.stroke();
 O.fillStyle='#000';O.font='900 32px "DejaVu Sans"';O.textAlign='left';O.fillText((window.TIP_ICON||'❄')+' SURVIVAL TIP',X+44,Y+11);
 O.font='900 40px "DejaVu Sans"';O.fillStyle='#fff';lines.forEach((l,i)=>O.fillText(l,X+34,Y+82+i*50));O.restore()}
// steps panels from script.py survival['steps'] = [(line_from, line_to, title, [steps])]: steps appear evenly over the lines
function stepsFor(sc,t){if(!sc.steps)return;for(const [l0,l1,title,st,side] of sc.steps){const a=sc.lines[l0],b=sc.lines[l1];if(!a||!b)continue;const t0=a.start+0.2,t1=b.start+b.dur+0.8;if(t<t0||t>=t1)continue;
 const span=Math.max(1,(t1-t0-1.2));howTo(title,st,t-t0,st.map((_,i)=>0.3+i*span/st.length),t1-t,side||'left')}}  /* side: 'left' (default) or 'right' when no tip card shows */
function tipsFor(sc,t){if(!sc.tips)return;for(const [li,text] of sc.tips){const l=sc.lines[li];if(!l)continue;const t0=l.start+0.3,t1=Math.max(l.start+l.dur+1.0,t0+5.0);if(t>=t0&&t<t1)tipCard(text,t-t0,t1-t)}}
function snow(t,n=90,area=[0,0,1280,720],wind=40,size=1,col='rgba(255,255,255,.85)'){O.save();O.beginPath();O.rect(...area);O.clip();O.fillStyle=col;
 for(let k=0;k<n;k++){const sp=40+hash(k+9)*60,py=area[1]+((hash(k+7)*area[3]+t*sp)%area[3]),px=area[0]+(((hash(k)*area[2]+t*wind*(0.6+hash(k+2))+Math.sin(t*1.3+k)*8)%area[2])+area[2])%area[2];
  O.beginPath();O.arc(px,py,(1.2+hash(k+1)*2.4)*size,0,7);O.fill()}O.restore()}
function breath(mx,my,t,dir=1,seed=0,strength=1){const per=2.6,ph=((t+hash(seed)*per)%per)/per;if(ph>0.55)return;const k=ph/0.55;O.save();
 for(let i=0;i<3;i++){const kk=clamp(k*1.3-i*0.15,0,1);if(kk<=0)continue;O.fillStyle=`rgba(235,245,255,${0.45*(1-kk)*strength})`;O.beginPath();O.arc(mx+dir*(10+kk*55+i*8),my-kk*18-i*4,6+kk*16,0,7);O.fill()}O.restore()}
function frost(a=0.5){O.setTransform(1,0,0,1,0,0);const g=O.createRadialGradient(960,540,520,960,540,1150);g.addColorStop(0,'rgba(220,240,255,0)');g.addColorStop(1,`rgba(220,240,255,${a})`);O.fillStyle=g;O.fillRect(0,0,1920,1080);
 O.strokeStyle=`rgba(255,255,255,${a*0.7})`;O.lineWidth=2;for(let k=0;k<26;k++){const side=k%4,u=hash(k+40);let X=side===0?u*1920:side===1?1920:side===2?u*1920:0,Y=side===0?0:side===1?u*1080:side===2?1080:u*1080;
  const ang=Math.atan2(540-Y,960-X)+(hash(k+3)-.5);O.beginPath();O.moveTo(X,Y);let px=X,py=Y;for(let j=0;j<4;j++){px+=Math.cos(ang+(hash(k*7+j)-.5))*40;py+=Math.sin(ang+(hash(k*5+j)-.5))*40;O.lineTo(px,py)}O.stroke()}}
function candle(X,Y,t,s=1,lit=true,seed=0){x.save();x.translate(X,Y);x.scale(s,s);path([[-7,-34],[7,-34],[7,0],[-7,0]],'#f3ead2',3);line(0,-34,0,-40,2);
 if(lit){const f=1+0.15*Math.sin(t*17+seed*3)+0.1*Math.sin(t*29+seed);x.save();x.globalCompositeOperation='lighter';const g=x.createRadialGradient(0,-48,1,0,-48,60);g.addColorStop(0,'rgba(255,200,110,.55)');g.addColorStop(1,'rgba(255,200,110,0)');x.fillStyle=g;x.fillRect(-60,-108,120,120);x.restore();
  x.beginPath();x.moveTo(0,-62*f+10);x.quadraticCurveTo(8,-46,0,-40);x.quadraticCurveTo(-8,-46,0,-62*f+10);x.fillStyle='#ffcf5a';x.fill();x.lineWidth=2;x.strokeStyle='#b5651d';x.stroke()}
 x.restore()}
function daysBadge(n,label='DAYS LEFT'){O.setTransform(1,0,0,1,0,0);O.fillStyle='rgba(200,30,30,.88)';O.beginPath();O.roundRect(1570,40,310,96,16);O.fill();O.lineWidth=5;O.strokeStyle='#000';O.stroke();
 O.font='900 62px "DejaVu Sans"';O.textAlign='center';O.fillStyle='#fff';O.fillText(String(n),1650,112);const [a,...b]=label.split(' ');O.font='900 28px "DejaVu Sans"';O.textAlign='left';O.fillText(a,1712,80);O.fillText(b.join(' '),1712,116)}
function hud(h,lt){if(!h)return;O.setTransform(1,0,0,1,0,0);const items=[['water',h.water],[h.foodIcon||'can',h.food]]; /* foodIcon: 'fish'/'bar' (ep.3: no cans in an old lighthouse) */if(h.bat!=null)items.push(['bat',h.bat]);if(h.temp!=null)items.push(['temp',h.temp]);
 const w=190+items.length*175;O.fillStyle='rgba(0,0,0,.55)';O.beginPath();O.roundRect(30,30,w,96,18);O.fill();
 O.font='900 40px "DejaVu Sans"';O.textAlign='left';O.fillStyle='#ffd23f';O.fillText('DAY '+h.day,52,92);
 items.forEach(([ty,v],k)=>{const ix=270+k*175;icon(ty,ix,78,0.9);let col='#fff';if(h.low&&ty==='bat'&&Math.floor(lt*3)%2)col='#ff4d4d';if(h.loss!=null&&h.loss<1.5&&Math.floor(h.loss*6)%2)col='#ff4d4d';
  if(ty==='temp'&&typeof v==='number'&&v<0)col='#9fd8ff';O.font='900 40px "DejaVu Sans"';O.fillStyle=col;O.textAlign='left';O.fillText(ty==='temp'?(v>0?'+':'')+v+'°':'×'+v,ix+26,92)})}
function choice(c){if(!c)return;O.setTransform(1,0,0,1,0,0);const n=c.opts.length,w=420,gap=40,tot=n*w+(n-1)*gap;
 c.opts.forEach((o,k)=>{const a=clamp((c.k-k*0.25)/0.3,0,1);if(a<=0)return;const X=960-tot/2+k*(w+gap),Y=(c.y??300)+(1-a)*40;O.globalAlpha=a;
  O.fillStyle=['#2e86de','#e67e22','#27ae60'][k];O.beginPath();O.roundRect(X,Y,w,110,22);O.fill();O.lineWidth=7;O.strokeStyle='#000';O.stroke();
  O.fillStyle='#fff';let fs=50;O.font=`900 ${fs}px "DejaVu Sans"`;while(O.measureText(o).width>w-36&&fs>26){fs-=2;O.font=`900 ${fs}px "DejaVu Sans"`}O.textAlign='center';O.fillText(o,X+w/2,Y+55+fs*0.36);O.globalAlpha=1});
 O.font='900 46px "DejaVu Sans"';O.textAlign='center';O.lineWidth=10;O.strokeStyle='#000';const ty=(c.y??300)-30;O.strokeText('COMMENT YOUR ANSWER ↓',960,ty);O.fillStyle='#ffd23f';O.fillText('COMMENT YOUR ANSWER ↓',960,ty)}
function dayCard(card,k){O.setTransform(1,0,0,1,0,0);O.fillStyle='#050505';O.fillRect(0,0,1920,1080);
 const e=ease(k/0.35);const sc=lerp(1.35,1,e);O.save();O.translate(960,520);O.scale(sc,sc);O.globalAlpha=e;O.textAlign='right';O.font='900 190px "DejaVu Sans"';O.fillStyle='#fff';O.fillText(card,120,0);
 O.textAlign='left';O.fillStyle='#d6231c';O.font='900 110px "DejaVu Sans"';O.fillText('/ 60',150,0);O.restore();O.globalAlpha=1;
 const k2=ease((k-0.6)/0.5);O.fillStyle='#e0b52c';O.fillRect(960-300*k2,600,600*k2,7)}
function captions(sc,t){for(const l of sc.lines){if(t>=l.start&&t<l.start+l.dur+0.25){
 const words=l.text.split(' ');const chunks=[];let cur=[];for(const w_ of words){if(cur.length&&(cur.join(' ')+' '+w_).length>30){chunks.push(cur);cur=[]}cur.push(w_);if(cur.length>=6||/[.,?!:]$/.test(w_)&&cur.length>=3){chunks.push(cur);cur=[]}}if(cur.length){if(cur.length<=2&&chunks.length&&chunks[chunks.length-1].length+cur.length<=8&&(chunks[chunks.length-1].join(' ')+' '+cur.join(' ')).length<=34)chunks[chunks.length-1]=chunks[chunks.length-1].concat(cur);else chunks.push(cur)}
 for(let q=0;q<chunks.length;q++)chunks[q]=chunks[q].join(' ');
 const tot=chunks.reduce((a,c)=>a+c.length,0);let acc=0,show=chunks[chunks.length-1];for(const c of chunks){const st=l.start+l.dur*acc/tot;acc+=c.length;if(t<l.start+l.dur*acc/tot){show=c;break}}
 O.setTransform(1,0,0,1,0,0);O.font='900 58px "DejaVu Sans"';O.textAlign='center';O.lineJoin='round';O.lineWidth=14;O.strokeStyle='#000';O.strokeText(show.toUpperCase(),960,985);O.fillStyle='#fff';O.fillText(show.toUpperCase(),960,985);return}}}

/* ================= ENGINE ================= */
let TL=null;
window.QA=[];async function init(){TL=await (await fetch('timeline.json')).json();window.TOTAL=TL.total+TAIL;window.READY=true}
function camFor(S,sc,lt,li,ltl,ln){const get=(k,lx)=>{const s=S.shots[clamp(k,0,S.shots.length-1)];const r=typeof s==='function'?s(lx):s;if(!r){window.QA&&QA.push('shot function returned nothing: '+sc.id+' line '+k);return {z:1,cx:640,cy:360}}return r};
 const k=Math.max(0,li);const cur=get(k,ltl);if(li<=0||cur.cut)return cur;const prev=get(k-1,ln(k)-ln(k-1));const e=ease(ltl/0.9);return {z:lerp(prev.z,cur.z,e),cx:lerp(prev.cx,cur.cx,e),cy:lerp(prev.cy,cur.cy,e)}}
function frame(i){const t=i/FPS;window.T_=t;window.HEADS=[];window.TIPBOX=null;O.setTransform(1,0,0,1,0,0);O.globalAlpha=1;O.globalCompositeOperation='source-over';O.fillStyle='#000';O.fillRect(0,0,1920,1080);
 let sc=TL.scenes.find(s=>t>=s.start&&t<s.end)||TL.scenes[TL.scenes.length-1];const S=SC[sc.id];const lt=t-sc.start;
 const ln=k=>sc.lines[clamp(k,0,sc.lines.length-1)].start-sc.start;
 let li=-1;sc.lines.forEach((l,k)=>{if(t>=l.start-0.15)li=k});const ltl=li>=0?t-sc.lines[li].start:lt;
 if(sc.card&&lt<2.0){dayCard(sc.card,lt);return}
 const c=camFor(S,sc,lt,li,ltl,ln);const drift=1+0.012*Math.sin(t*0.4);CAM={z:Math.max(1,c.z*drift),cx:c.cx+Math.sin(t*0.3)*4,cy:c.cy+Math.cos(t*0.25)*3,sx:0,sy:0};{const hw=640/CAM.z,hh=360/CAM.z;CAM.cx=clamp(CAM.cx,hw,1280-hw);CAM.cy=clamp(CAM.cy,hh,720-hh)}
 S.draw(lt,Math.max(0,li),li>=0?ltl:t-sc.lines[0].start,ln);   // ep4: before the first line (li=-1) scenes drew their 'else' branch for ~0.4 s
 O.setTransform(1,0,0,1,0,0);O.globalAlpha=1;
 const v=O.createRadialGradient(960,560,350,960,560,1250);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.6)');O.fillStyle=v;O.fillRect(0,0,1920,1080);
 if(S.hud)hud(S.hud(li,ltl),t);
 if(S.choice)choice(S.choice(li,ltl));
 captions(sc,t);
 if(S.post)S.post(lt,li,ltl,ln);
 stepsFor(sc,t);tipsFor(sc,t);
 // fades
 if(sc.card&&lt<2.4){O.fillStyle=`rgba(0,0,0,${1-ease((lt-2.0)/0.4)})`;O.fillRect(0,0,1920,1080)}
 if(!sc.card&&lt<0.4){O.fillStyle=`rgba(0,0,0,${1-lt/0.4})`;O.fillRect(0,0,1920,1080)}
 const toEnd=sc.end-t;if(toEnd<0.3&&sc.id!=='tease'){O.fillStyle=`rgba(0,0,0,${1-toEnd/0.3})`;O.fillRect(0,0,1920,1080)}
 frameQA(sc,Math.max(0,li));
 if(t>TL.total+TAIL-0.8){O.fillStyle=`rgba(0,0,0,${(t-(TL.total+TAIL-0.8))/0.8})`;O.fillRect(0,0,1920,1080)}
}
// ep4 (2026-12-08): stills review kept finding the tip card on Rook's face and heads cut at the frame edge → check it every frame
function frameQA(sc,li){if(!window.QA)return;const tag=sc.id+' line '+li;
 for(const h of HEADS){if(h.r<12)continue;
  const cut=(h.x-h.r*0.6<0&&h.x+h.r*0.5>0)||(h.x+h.r*0.6>1920&&h.x-h.r*0.5<1920)||(h.y-h.r*0.6<0&&h.y+h.r*0.5>0);if(cut)QA.push('HEAD out of frame: '+tag+' t='+window.T_.toFixed(1));
  const b=window.TIPBOX;if(b&&h.x+h.r>b.X&&h.x-h.r<b.X+b.W&&h.y+h.r>b.Y&&h.y-h.r<b.Y+b.H)QA.push('TIP CARD over the head: '+tag+' t='+window.T_.toFixed(1))}}
window.frame=frame;

/* ===== v2 helpers (side/back rigs, montage) ===== */
// walk in side view, then turn to the front (head first) once arrived
function walker(lt,t0,t1,a,b,Y,s,o={}){const tr=travel(lt,t0,t1,a,b);const after=lt-t1;
 if(lt<t0&&o.startFront!==false&&o.preFront)return {tip:rook(a,Y,s,Object.assign({t:lt},o.front||{})),x:a,moving:false};
 if(tr.moving||after<0.18||o.stayside)return {tip:rookSide(tr.x,Y,s,Object.assign({t:lt,phase:tr.phase,w:tr.w,dir:tr.dir},o.side||{})),x:tr.x,moving:tr.moving};
 return {tip:rook(tr.x,Y,s,Object.assign({t:lt,hop:after<0.3?-3:0},o.front||{})),x:tr.x,moving:false}}
function dayFlip(day,k,y=200,X=960){O.setTransform(1,0,0,1,0,0);const sc=1+0.25*Math.max(0,1-k/0.25);O.save();O.translate(X,y);O.scale(sc,sc);
 O.font='900 120px "DejaVu Sans"';O.textAlign='center';O.lineJoin='round';O.lineWidth=16;O.strokeStyle='#000';O.strokeText('DAY '+day,0,0);O.fillStyle='#ffd23f';O.fillText('DAY '+day,0,0);O.restore()}
function montageDay(ltl,dur,list){const n=list.length;const k=Math.min(n-1,Math.floor(ltl/dur*n));return {day:list[k],k:ltl-k*dur/n}}
function bench(X,Y){path([[X-150,Y-60],[X+150,Y-60],[X+150,Y-40],[X-150,Y-40]],'#8b6a45');line(X-130,Y-40,X-130,Y,6);line(X+130,Y-40,X+130,Y,6);path([[X-150,Y-110],[X+150,Y-110],[X+150,Y-92],[X-150,Y-92]],'#8b6a45');line(X-120,Y-92,X-120,Y-60,5);line(X+120,Y-92,X+120,Y-60,5)}
function rocks(X,Y){sd=77;for(let k=0;k<26;k++){const rx=X+R()*360-40,ry=Y-R()*R()*420,r=20+R()*45;path([[rx-r,ry],[rx-r*0.6,ry-r*0.8],[rx+r*0.4,ry-r],[rx+r,ry-r*0.2],[rx+r*0.7,ry+r*0.3]],['#5d5a55','#6e6a63','#4d4a45'][k%3],4)}
 for(let k=0;k<4;k++){x.save();x.translate(X+60+k*70,Y-140-k*40);x.rotate(0.3*k-0.4);path([[-60,-10],[60,-10],[60,10],[-60,10]],'#7a7d80',4);line(-50,0,50,0,3,'#a33');x.restore()}}
function mouse(X,Y,s=1,dir=1){x.save();x.translate(X,Y);x.scale(s*dir,s);ell(0,-6,10,6,'#8a7e72',3);circ(9,-9,4,'#8a7e72',2);line(-10,-5,-20,-10,2);x.restore()}
function countdownBadge(n){O.setTransform(1,0,0,1,0,0);O.fillStyle='rgba(200,30,30,.85)';O.beginPath();O.roundRect(1650,40,230,90,16);O.fill();O.lineWidth=5;O.strokeStyle='#000';O.stroke();
 O.font='900 56px "DejaVu Sans"';O.textAlign='center';O.fillStyle='#fff';O.fillText('0:'+String(n).padStart(2,'0'),1765,105)}
