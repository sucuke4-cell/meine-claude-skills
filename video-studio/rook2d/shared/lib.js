
let c=document.getElementById('c'),x=c.getContext('2d');
let sd=11;const R=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
const OL='#14110f';
function path(pts,fill,lw=5){x.beginPath();x.moveTo(pts[0][0],pts[0][1]);for(const p of pts.slice(1)){if(p.length===2)x.lineTo(p[0],p[1]);else x.quadraticCurveTo(p[0],p[1],p[2],p[3])}x.closePath();
 if(fill){x.fillStyle=fill;x.fill()}if(lw){x.lineWidth=lw;x.strokeStyle=OL;x.lineJoin='round';x.stroke()}}
function circ(cx,cy,r,fill,lw=5){x.beginPath();x.arc(cx,cy,r,0,Math.PI*2);if(fill){x.fillStyle=fill;x.fill()}if(lw){x.lineWidth=lw;x.strokeStyle=OL;x.stroke()}}
function ell(cx,cy,rx,ry,fill,lw=5,rot=0){x.beginPath();x.ellipse(cx,cy,rx,ry,rot,0,Math.PI*2);if(fill){x.fillStyle=fill;x.fill()}if(lw){x.lineWidth=lw;x.strokeStyle=OL;x.stroke()}}
function line(a,b,cc,d,w=5,col=OL){x.beginPath();x.moveTo(a,b);x.lineTo(cc,d);x.lineWidth=w;x.strokeStyle=col;x.lineCap='round';x.stroke()}

/* ---------- original character "Rook": yellow raincoat, green beanie, round glasses ---------- */
const COAT='#f4c430',COATD='#c99a12',BEAN='#3f8f5a',BEAND='#2c6b42',SKIN='#fbf3ea',HAIR='#2a1d17',PACK='#7a5a3c',PACKD='#5b4129';
function kidFront(X,Y,s,opt={}){x.save();x.translate(X,Y);x.scale(s,s);
 ell(0,4,62,12,'rgba(0,0,0,.35)',0);
 // backpack edges behind
 path([[-48,-170],[48,-170],[52,-95],[-52,-95]],PACK);
 // legs
 line(-14,-92,-16,-12,8);line(14,-92,16,-12,8);
 path([[-36,-14],[-8,-14],[-6,0],[-38,0],[-44,-4]],'#3a3a44',4);path([[8,-14],[36,-14],[44,-4],[38,0],[6,0]],'#3a3a44',4);
 // coat
 path([[-34,-182],[34,-182],[46,-96],[40,-88],[-40,-88],[-46,-96]],COAT);
 path([[6,-180],[34,-182],[46,-96],[40,-88],[14,-88]],COATD,0);
 path([[-34,-182],[34,-182],[46,-96],[40,-88],[-40,-88],[-46,-96]],null);
 line(0,-178,0,-92,3);[-160,-140,-120].forEach(yy=>{circ(-6,yy,2.5,OL,0)});
 path([[-30,-120],[-12,-120],[-12,-104],[-30,-104]],COATD,3);path([[12,-120],[30,-120],[30,-104],[12,-104]],COATD,3);
 // straps
 path([[-30,-182],[-20,-182],[-24,-128],[-33,-130]],PACKD,3);path([[20,-182],[30,-182],[33,-130],[24,-128]],PACKD,3);
 // arms
 path([[-34,-178],[-50,-150],[-56,-112],[-44,-110],[-38,-140]],COAT,5);
 if(opt.wave){path([[34,-178],[60,-196],[74,-226],[62,-232],[48,-206],[30,-160]],COAT,5);circ(70,-238,10,SKIN,4)}
 else if(opt.torch){path([[34,-178],[66,-152],[84,-140],[78,-128],[58,-136],[34,-150]],COAT,5);circ(84,-134,10,SKIN,4);
  path([[84,-144],[112,-152],[114,-136],[86,-126]],'#555',4);}
 else{path([[34,-178],[50,-150],[56,-112],[44,-110],[38,-140]],COAT,5);circ(50,-104,9,SKIN,4)}
 circ(-50,-104,9,SKIN,4);
 // head
 circ(0,-232,50,SKIN);
 // hair under beanie
 path([[-48,-244],[-42,-226],[-32,-242],[-20,-234],[-8,-244],[6,-235],[18,-245],[32,-232],[46,-242],[48,-252],[-48,-252]],HAIR,4);
 // beanie
 path([[-52,-246],[-46,-280,-10,-288],[30,-290,48,-268],[54,-246],[0,-240]],BEAN,5);
 path([[-54,-252],[54,-252],[56,-238],[-56,-238]],BEAND,5);
 circ(0,-292,10,'#e74c3c',4);
 // glasses + eyes
 circ(-17,-220,13,'rgba(255,255,255,.25)',3.5);circ(17,-220,13,'rgba(255,255,255,.25)',3.5);line(-4,-221,4,-221,3);
 const look=opt.look||0;circ(-17+look,-219,4.2,OL,0);circ(17+look,-219,4.2,OL,0);
 if(opt.worried){line(-26,-240,-10,-236,3.5);line(26,-240,10,-236,3.5);x.beginPath();x.arc(0,-190,7,Math.PI*1.15,Math.PI*1.85);x.lineWidth=3.5;x.strokeStyle=OL;x.stroke()}
 else{line(-24,-238,-10,-239,3.5);line(24,-238,10,-239,3.5);x.beginPath();x.arc(0,-200,8,0.2,Math.PI-0.2);x.lineWidth=3.5;x.strokeStyle=OL;x.stroke()}
 x.restore()}
function kidSide(X,Y,s,dir=1){x.save();x.translate(X,Y);x.scale(s*dir,s);
 ell(0,4,62,12,'rgba(0,0,0,.35)',0);
 line(-6,-92,-14,-12,8);line(8,-92,14,-12,8);
 path([[-30,-14],[-6,-14],[-4,0],[-32,0]],'#3a3a44',4);path([[4,-14],[30,-14],[38,-4],[32,0],[2,0]],'#3a3a44',4);
 // backpack big
 path([[-62,-176],[-24,-182],[-20,-96],[-58,-100],[-66,-130]],PACK);path([[-62,-150],[-36,-152],[-36,-118],[-60,-116]],PACKD,4);
 ell(-46,-186,18,9,'#4a6fa5',4);
 path([[-26,-182],[26,-182],[34,-96],[28,-88],[-28,-88],[-30,-96]],COAT);path([[-26,-182],[-4,-182],[-10,-88],[-28,-88],[-30,-96]],COATD,0);
 path([[-26,-182],[26,-182],[34,-96],[28,-88],[-28,-88],[-30,-96]],null);
 path([[-4,-176],[10,-150],[18,-118],[8,-114],[-2,-142]],COAT,5);circ(14,-108,9,SKIN,4);
 circ(4,-232,50,SKIN);x.beginPath();x.moveTo(53,-222);x.quadraticCurveTo(60,-214,52,-208);x.lineWidth=4;x.strokeStyle=OL;x.stroke();
 path([[-46,-246],[-48,-212],[-36,-228],[-28,-210],[-16,-232],[14,-244],[30,-238],[44,-246],[-46,-252]],HAIR,4);
 path([[-48,-246],[-40,-282,0,-290],[40,-288,54,-262],[56,-246],[0,-240]],BEAN,5);path([[-50,-252],[56,-252],[58,-238],[-52,-238]],BEAND,5);circ(-6,-292,10,'#e74c3c',4);
 circ(32,-220,13,'rgba(255,255,255,.25)',3.5);line(19,-222,-4,-226,3);circ(36,-219,4.2,OL,0);line(26,-238,42,-238,3.5);
 line(34,-196,44,-198,3.5);
 x.restore()}

/* ---------- environment: abandoned subway station ---------- */
function grime(n,a){for(let i=0;i<n;i++){x.fillStyle=`rgba(${R()<.5?20:60},${R()<.5?25:40},20,${R()*a})`;const w=10+R()*80;x.fillRect(R()*1280,R()*720,w,2+R()*30)}}
function station(red=false){
 const g=x.createLinearGradient(0,0,0,720);g.addColorStop(0,'#1d2024');g.addColorStop(1,'#0c0d0f');x.fillStyle=g;x.fillRect(0,0,1280,720);
 // back wall with tiles
 const VP=[700,300];
 x.fillStyle='#4b5250';x.fillRect(0,90,1280,370);
 for(let yy=96;yy<456;yy+=22)for(let xx=(yy/22%2)*20;xx<1280;xx+=40){const v=70+R()*18|0;x.fillStyle=`rgb(${v},${v+6},${v+3})`;x.fillRect(xx,yy,38,20)}
 x.fillStyle='rgba(0,0,0,.35)';x.fillRect(0,90,1280,370);
 // stripe & sign
 x.fillStyle='#8a2f2a';x.fillRect(0,250,1280,18);x.fillStyle='#d9c27a';x.fillRect(0,270,1280,5);
 x.fillStyle='#e9e4d6';x.fillRect(420,150,360,70);x.lineWidth=5;x.strokeStyle=OL;x.strokeRect(420,150,360,70);
 x.fillStyle='#1c1c1c';x.font='bold 40px "DejaVu Sans"';x.textAlign='center';x.fillText('HOLLOW ST.',600,200);
 x.fillStyle='#2b5aa8';circ(760,185,0,0,0);
 // boarded exit
 x.fillStyle='#22262a';x.fillRect(930,200,180,260);x.strokeRect(930,200,180,260);
 x.fillStyle='#e8e2d0';x.font='bold 22px "DejaVu Sans"';x.fillText('EXIT',1020,236);
 [[910,300,1130,270],[915,360,1125,400],[912,420,1128,430]].forEach(([a,b,cc,d])=>{x.save();x.translate((a+cc)/2,(b+d)/2);x.rotate(Math.atan2(d-b,cc-a));x.fillStyle='#8b6a45';x.fillRect(-120,-14,240,28);x.lineWidth=4;x.strokeRect(-120,-14,240,28);x.restore()});
 x.save();x.translate(1020,330);x.rotate(-0.08);x.fillStyle='#d23b2f';x.font='bold 26px "DejaVu Sans"';x.fillText('NO EXIT',0,0);x.restore();
 // pillars
 [[120,60],[1180,60]].forEach(([px,w])=>{x.fillStyle='#5a605d';x.fillRect(px-w/2,0,w,560);x.fillStyle='rgba(0,0,0,.35)';x.fillRect(px,0,w/2,560);x.lineWidth=5;x.strokeStyle=OL;x.strokeRect(px-w/2,0,w,560)});
 // ceiling
 x.fillStyle='#15171a';x.fillRect(0,0,1280,90);x.lineWidth=5;x.strokeStyle=OL;x.beginPath();x.moveTo(0,90);x.lineTo(1280,90);x.stroke();
 // platform floor
 const fg=x.createLinearGradient(0,460,0,720);fg.addColorStop(0,'#3d3f3c');fg.addColorStop(1,'#1d1e1c');x.fillStyle=fg;x.fillRect(0,460,1280,260);
 for(let i=0;i<14;i++){x.strokeStyle='rgba(0,0,0,.25)';x.lineWidth=2;x.beginPath();x.moveTo(i*100,460);x.lineTo(VP[0]+(i*100-VP[0])*2.2,720);x.stroke()}
 // platform edge + tracks pit
 x.fillStyle='#e0b52c';x.fillRect(0,600,1280,12);x.fillStyle='#0a0a0b';x.fillRect(0,612,1280,108);
 x.fillStyle='#3a332b';x.fillRect(0,650,1280,8);x.fillRect(0,690,1280,8);
 line(0,460,1280,460,5);
 // debris
 [[300,520],[820,560],[1060,500],[200,580]].forEach(([dx,dy])=>{path([[dx,dy],[dx+30,dy-14],[dx+60,dy-4],[dx+44,dy+8]],'#6b6660',4)});
 path([[980,520],[1040,520],[1046,580],[974,580]],'#5d7a8c',4);path([[990,540],[1036,540]],null,3);
 grime(260,0.18);
 // lights
 const lights=red?[[300,95,'255,70,50'],[860,95,'255,70,50']]:[[300,95,'255,246,214'],[860,95,'200,255,240']];
 lights.forEach(([lx,ly,col],i)=>{const rg=x.createRadialGradient(lx,ly+10,10,lx,ly+120,520);rg.addColorStop(0,`rgba(${col},.45)`);rg.addColorStop(1,'rgba(0,0,0,0)');
  x.fillStyle=rg;x.fillRect(0,0,1280,720);x.fillStyle=`rgb(${col})`;x.fillRect(lx-70,ly,140,12);x.lineWidth=4;x.strokeStyle=OL;x.strokeRect(lx-70,ly,140,12);
  if(i===1&&!red){x.strokeStyle=`rgba(${col},.9)`;x.lineWidth=3;[[-90,-6,-104,-16],[90,-6,104,-16],[-84,18,-100,26],[84,18,100,26]].forEach(([a,b,cc,d])=>{x.beginPath();x.moveTo(lx+a,ly+b+6);x.lineTo(lx+cc,ly+d+6);x.stroke()})}});
}
function vignette(a=.75){const v=x.createRadialGradient(640,380,200,640,380,820);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,`rgba(0,0,0,${a})`);x.fillStyle=v;x.fillRect(0,0,1280,720)}
function torch(fx,fy,ang,len,spread){x.save();x.globalCompositeOperation='lighter';const g=x.createRadialGradient(fx,fy,5,fx,fy,len);g.addColorStop(0,'rgba(255,240,190,.55)');g.addColorStop(1,'rgba(255,240,190,0)');
 x.fillStyle=g;x.beginPath();x.moveTo(fx,fy);x.arc(fx,fy,len,ang-spread,ang+spread);x.closePath();x.fill();x.restore()}
function dust(){for(let i=0;i<120;i++){x.fillStyle=`rgba(255,250,230,${R()*.35})`;x.beginPath();x.arc(R()*1280,R()*600,R()*2.2,0,7);x.fill()}}

