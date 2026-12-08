/* Rook Survives ep.4 – Copperbell desert ghost town. World 1280x720, cached layers are transparent where the sky is,
   so the sky (day / dusk / night / storm) is drawn live behind them. Uses lib.js (path/circ/ell/line, R, OL) on `x`. */
const SAND='#e3c08a',SANDD='#c99c62',ROCK='#b5694a',ROCKD='#8a4a33',WOOD='#8a6142',WOODD='#5e3f29',ADOBE='#d9a877',ADOBED='#b9845a';
/* ---------- live sky ---------- */
const SKY={day:['#5fa8e0','#bfe3f0','#fbe7b5'],dusk:['#3b2a5c','#c45c5c','#f4a65a'],night:['#070b1c','#101a38','#1d2448'],storm:['#6b4a2a','#a8703c','#c99055'],dawn:['#4a6aa0','#e8a0a0','#fbd9a0']};
function sky(mood,t=0,o={}){const c=SKY[mood]||SKY.day;const g=x.createLinearGradient(0,0,0,o.h||520);g.addColorStop(0,c[0]);g.addColorStop(0.6,c[1]);g.addColorStop(1,c[2]);x.fillStyle=g;x.fillRect(-50,-50,1380,820);
 if(mood==='day'||mood==='dawn'){const sx=o.sunX??1050,sy=o.sunY??110;const sg=x.createRadialGradient(sx,sy,10,sx,sy,360);sg.addColorStop(0,'rgba(255,253,230,1)');sg.addColorStop(0.12,'rgba(255,245,200,.85)');sg.addColorStop(1,'rgba(255,245,200,0)');x.fillStyle=sg;x.fillRect(sx-360,sy-360,720,720);circ(sx,sy,34,'#fffbe6',0)}
 if(mood==='dusk'){const sg=x.createRadialGradient(o.sunX??260,470,10,o.sunX??260,470,420);sg.addColorStop(0,'rgba(255,220,140,.95)');sg.addColorStop(1,'rgba(255,200,120,0)');x.fillStyle=sg;x.fillRect(-200,50,1000,700);circ(o.sunX??260,478,40,'#ffd27a',0)}
 if(mood==='night'||mood==='dusk'){x.drawImage(BG['dz_stars'],0,0,1280,720)}
 x.drawImage(BG[{day:'dz_skyTexDay',dawn:'dz_skyTexDay',dusk:'dz_skyTexDusk',night:'dz_skyTexNight',storm:'dz_skyTexStorm'}[mood]||'dz_skyTexDay'],0,0,1280,720);
 if(mood==='night'&&o.dipper){bigDipper(o.dipper[0],o.dipper[1],o.dipK??1,t)}
 if(mood!=='night'&&mood!=='storm')x.drawImage(BG[mood==='dusk'?'dz_cloudsDusk':'dz_clouds'],((t*6)%1280),0,1280,720),x.drawImage(BG[mood==='dusk'?'dz_cloudsDusk':'dz_clouds'],((t*6)%1280)-1280,0,1280,720);
 if(mood==='night')for(let k=0;k<30;k++){const a=0.4+0.6*Math.abs(Math.sin(t*1.7+k*3.1));circ(hash(k+50)*1280,hash(k+90)*380,1.6,`rgba(255,255,255,${a})`,0)}}
function bigDipper(X,Y,k=1,t=0){const P=[[0,0],[60,10],[118,28],[170,52],[176,108],[250,122],[262,62]];x.save();x.globalAlpha=k;
 x.strokeStyle='rgba(180,210,255,.35)';x.lineWidth=2;x.beginPath();P.forEach(([a,b],i)=>i?x.lineTo(X+a,Y+b):x.moveTo(X+a,Y+b));x.lineTo(X+176,Y+108);x.stroke();
 P.forEach(([a,b],i)=>{const r=3.6+Math.sin(t*2+i)*0.5;const g=x.createRadialGradient(X+a,Y+b,0,X+a,Y+b,14);g.addColorStop(0,'rgba(255,255,255,.9)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(X+a-14,Y+b-14,28,28);circ(X+a,Y+b,r,'#fff',0)});x.restore()}
/* ---------- cached sky parts ---------- */
cache('dz_stars',()=>{for(let k=0;k<260;k++){const r=0.6+R()*1.5;circ(R()*1280,R()*430,r,`rgba(255,255,255,${0.35+R()*0.6})`,0)}
 for(let k=0;k<70;k++){const u=R();circ(200+u*900+R()*60,40+u*300+R()*40,0.8,`rgba(220,230,255,${0.3+R()*0.3})`,0)}});
function cloudsD(n,y0,y1,fill,edge,shade){for(let k=0;k<n;k++){const cx=R()*1280,cy=y0+R()*(y1-y0),w=60+R()*120;const parts=[];for(let j=0;j<4;j++)parts.push([cx+(j-1.5)*w*0.42,cy-(j===1||j===2?w*0.12:0),w*(j===1||j===2?0.3:0.22)]);
 parts.forEach(([a,b,r])=>{x.beginPath();x.arc(a,b,r,0,7);x.lineWidth=4;x.strokeStyle=edge;x.stroke()});parts.forEach(([a,b,r])=>{x.beginPath();x.arc(a,b,r,0,7);x.fillStyle=fill;x.fill()});
 x.fillStyle=shade;x.beginPath();x.ellipse(cx,cy+w*0.1,w*0.8,w*0.08,0,0,7);x.fill()}}
/* ep4 v2: sky texture layers (background_check found 45 % flat seconds: smooth gradient skies) */
function cirrus(n,y0,y1,fill,edge){for(let k=0;k<n;k++){const cx=R()*1380-50,cy=y0+R()*(y1-y0),w=80+R()*220,h=4+R()*7;x.save();x.translate(cx,cy);x.rotate(-0.06+R()*0.12);
 x.beginPath();x.ellipse(0,0,w,h,0,0,7);x.fillStyle=fill;x.fill();x.lineWidth=2;x.strokeStyle=edge;x.stroke();x.beginPath();x.moveTo(-w*0.7,h*0.2);x.lineTo(w*0.6,h*0.4);x.lineWidth=1.5;x.stroke();x.restore()}}
function cloudBank(y,fill,edge,shade){let xx=-60;while(xx<1340){const r=24+R()*34;x.beginPath();x.arc(xx,y-R()*16,r,Math.PI,0);x.fillStyle=fill;x.fill();x.lineWidth=3;x.strokeStyle=edge;x.stroke();xx+=r*1.3}
 x.fillStyle=fill;x.fillRect(-60,y-4,1400,60);x.fillStyle=shade;for(let k=0;k<14;k++)x.fillRect(R()*1280,y+6+R()*30,60+R()*120,3)}
function birdsV(n,y0,y1,col){for(let k=0;k<n;k++){const bx=R()*1280,by=y0+R()*(y1-y0),w=5+R()*5;x.beginPath();x.moveTo(bx-w,by-w*0.5);x.quadraticCurveTo(bx-w*0.4,by-w*0.6,bx,by);x.quadraticCurveTo(bx+w*0.4,by-w*0.6,bx+w,by-w*0.5);x.lineWidth=2;x.strokeStyle=col;x.stroke()}}
cache('dz_skyTexDay',()=>{sd=13;cirrus(46,20,300,'rgba(255,255,255,.38)','rgba(110,150,190,.45)');cloudBank(430,'rgba(250,244,230,.9)','rgba(150,160,180,.7)','rgba(200,190,175,.8)');cloudsD(9,90,330,'rgba(255,255,255,.9)','rgba(120,150,180,.55)','rgba(170,190,215,.6)');birdsV(9,120,300,'rgba(60,60,70,.7)')});
cache('dz_skyTexDusk',()=>{sd=14;cirrus(42,20,320,'rgba(255,190,150,.35)','rgba(110,50,80,.45)');cloudBank(440,'rgba(240,140,110,.85)','rgba(110,50,70,.7)','rgba(160,80,90,.8)');birdsV(8,140,320,'rgba(40,20,30,.75)')});
cache('dz_skyTexNight',()=>{sd=15;for(let k=0;k<1400;k++){const u=R(),v=(R()+R()+R())/3-0.5;circ(u*1400-60,60+u*340+v*170,0.5+R()*1.1,`rgba(220,228,255,${0.25+R()*0.5})`,0)}
 for(let k=0;k<26;k++){const u=R();ell(u*1400-60,60+u*340+(R()-0.5)*40,30+R()*60,6+R()*10,'rgba(10,12,30,.45)',0)}
 for(let k=0;k<90;k++){const sx=R()*1280,sy=R()*440,r=1.2+R()*1.8;circ(sx,sy,r,'#fff',0);if(r>2.4){line(sx-7,sy,sx+7,sy,1,'rgba(255,255,255,.7)');line(sx,sy-7,sx,sy+7,1,'rgba(255,255,255,.7)')}}
 cirrus(10,300,430,'rgba(60,70,110,.35)','rgba(140,150,200,.35)')});
cache('dz_skyTexStorm',()=>{sd=16;for(let k=0;k<170;k++){const yy=R()*480,xx=R()*1280,w=120+R()*400;x.beginPath();x.moveTo(xx-w,yy);for(let j=0;j<=8;j++)x.lineTo(xx-w+j*w/4,yy+Math.sin(j*1.3+k)*6);x.lineWidth=2+R()*4;x.strokeStyle=R()<0.5?'rgba(80,45,20,.45)':'rgba(225,175,115,.4)';x.stroke()}});
cache('dz_clouds',()=>{sd=5;cloudsD(6,60,230,'rgba(255,255,255,.92)','rgba(120,150,180,.5)','rgba(170,190,215,.6)')});
cache('dz_cloudsDusk',()=>{sd=8;cloudsD(5,70,250,'rgba(255,170,150,.85)','rgba(90,50,90,.5)','rgba(150,80,110,.6)')});
/* ---------- terrain helpers (cache ctx) ---------- */
function mesa(X,Y,w,h,col=ROCK,dark=ROCKD,cap='#c98060'){x.beginPath();x.moveTo(X-w/2,Y);x.lineTo(X-w*0.38,Y-h*0.7);x.lineTo(X-w*0.3,Y-h);x.lineTo(X+w*0.28,Y-h);x.lineTo(X+w*0.36,Y-h*0.72);x.lineTo(X+w/2,Y);x.closePath();x.fillStyle=col;x.fill();x.lineWidth=4;x.strokeStyle=OL;x.stroke();
 path([[X+w*0.05,Y-h],[X+w*0.28,Y-h],[X+w*0.36,Y-h*0.72],[X+w/2,Y],[X+w*0.12,Y]],dark,0);for(let k=1;k<4;k++)line(X-w*0.36+k*4,Y-h+k*h*0.22,X+w*0.34-k*4,Y-h+k*h*0.22,2,'rgba(0,0,0,.18)');
 path([[X-w*0.3,Y-h],[X+w*0.28,Y-h],[X+w*0.27,Y-h+6],[X-w*0.29,Y-h+6]],cap,0)}
function hills(y,col,amp,n,seed){sd=seed;x.beginPath();x.moveTo(-20,720);x.lineTo(-20,y);for(let k=0;k<=n;k++){const xx=k*1300/n-20;x.lineTo(xx,y-amp*(0.4+0.6*R()))}x.lineTo(1300,y);x.lineTo(1300,720);x.closePath();x.fillStyle=col;x.fill();x.lineWidth=3;x.strokeStyle='rgba(0,0,0,.35)';x.stroke()}
function sandGround(y0,c1=SAND,c2=SANDD){const g=x.createLinearGradient(0,y0,0,720);g.addColorStop(0,c1);g.addColorStop(1,c2);x.fillStyle=g;x.fillRect(-20,y0,1320,740-y0);
 for(let k=0;k<700;k++){const yy=y0+Math.pow(R(),0.8)*(720-y0);x.fillStyle=`rgba(${R()<.5?120:255},${R()<.5?80:220},${R()<.5?40:150},${0.12+R()*0.18})`;x.fillRect(R()*1280,yy,2+R()*3*(yy-y0)/300,2)}
 for(let k=0;k<26;k++){const yy=y0+20+R()*(700-y0),w=40+R()*120*(yy-y0)/200;x.strokeStyle='rgba(150,100,50,.25)';x.lineWidth=2;x.beginPath();x.moveTo(R()*1280,yy);x.quadraticCurveTo(R()*1280,yy-6,R()*1280+w,yy);x.stroke()}line(-20,y0,1300,y0,4,'rgba(0,0,0,.35)')}
function pebbles(n,y0,y1){for(let k=0;k<n;k++){const yy=y0+R()*(y1-y0),r=3+R()*7*(yy-y0+60)/300;ell(R()*1280,yy,r*1.4,r,['#a88a66','#94755a','#c2a582'][k%3],2)}}
function stoneR(X,Y,w,h){path([[X-w/2,Y],[X-w*0.42,Y-h*0.7],[X-w*0.1,Y-h],[X+w*0.3,Y-h*0.85],[X+w/2,Y-h*0.2],[X+w/2,Y]],'#b0835c',4);path([[X-w*0.35,Y-h*0.68],[X-w*0.1,Y-h*0.95],[X+w*0.15,Y-h*0.86],[X-w*0.05,Y-h*0.6]],'#c99e75',0);path([[X+w*0.1,Y],[X+w*0.3,Y-h*0.85],[X+w/2,Y-h*0.2],[X+w/2,Y]],'rgba(80,40,20,.3)',0)}
function prickly(X,Y,s=1,fruit=true,seed=1){sd=seed+40;const pads=[[0,-40,34,44,0],[-36,-92,26,34,-0.5],[30,-96,28,36,0.4],[0,-140,22,30,0.1],[-60,-40,22,30,-0.8]];
 x.save();x.translate(X,Y);x.scale(s,s);pads.forEach(([a,b,rx,ry,r])=>{ell(a,b,rx,ry,'#5d9a52',4,r);ell(a-rx*0.25,b-ry*0.2,rx*0.45,ry*0.5,'rgba(255,255,255,.12)',0,r);for(let k=0;k<6;k++){const u=R()*6.28,v=R()*0.7;circ(a+Math.cos(u)*rx*v,b+Math.sin(u)*ry*v,1.6,'#f3e7c0',0)}});
 if(fruit)[[ -14,-180],[12,-176],[-50,-122],[46,-128],[24,-168]].forEach(([a,b])=>{ell(a,b,9,12,'#c2185b',3);circ(a-3,b-4,2.5,'rgba(255,255,255,.4)',0)});x.restore()}
function saguaro(X,Y,h,seed=1){const w=h*0.12;x.save();x.translate(X,Y);path([[-w/2,0],[-w/2,-h+w/2],[0,-h,w/2,-h+w/2],[w/2,0]],'#4f8a48',4);
 path([[-w/2,-h*0.45],[-w*1.6,-h*0.45,-w*1.6,-h*0.62],[-w*1.6,-h*0.75],[-w*2.1,-h*0.8,-w*2.2,-h*0.74],[-w*2.2,-h*0.5],[-w*2.2,-h*0.34,-w/2,-h*0.32]],'#4f8a48',4);
 if(seed%2)path([[w/2,-h*0.55],[w*1.5,-h*0.55,w*1.5,-h*0.7],[w*1.5,-h*0.82],[w*2.0,-h*0.86,w*2.0,-h*0.8],[w*2.0,-h*0.58],[w*2.0,-h*0.44,w/2,-h*0.42]],'#4f8a48',4);
 for(let k=-1;k<=1;k++)line(k*w*0.25,-h+w,k*w*0.25,-6,2,'rgba(0,0,0,.25)');x.restore()}
function mesquite(X,Y,s=1,pods=true){x.save();x.translate(X,Y);x.scale(s,s);line(0,0,-8,-90,14,'#5b4129');line(-8,-90,-60,-150,9,'#5b4129');line(-8,-90,50,-160,9,'#5b4129');line(-4,-60,40,-90,7,'#5b4129');
 sd=33;for(let k=0;k<16;k++){ell(-90+R()*180,-200+R()*90,30+R()*26,16+R()*10,['#7d9a4a','#6a8a3e','#8aa856'][k%3],3)}
 if(pods)for(let k=0;k<12;k++){const px=-80+R()*160,py=-140+R()*40;x.save();x.translate(px,py);x.rotate(0.3+R()*0.6);path([[-3,0],[3,0],[4,34,0,40],[-4,34]],'#d9b35e',2);x.restore()}x.restore()}
function bush(X,Y,s=1,col='#7a9a4e'){x.save();x.translate(X,Y);x.scale(s,s);for(let k=0;k<5;k++)ell(-36+k*18,-18-(k%2)*12,24,18,k%2?col:'#6b8a40',3);x.restore()}
function fenceL(x0,x1,Y){for(let xx=x0;xx<x1;xx+=70){line(xx,Y,xx+(hash(xx)-.5)*6,Y-60,6,WOODD)}line(x0,Y-44,x1,Y-48,4,WOOD);line(x0,Y-22,x1,Y-20,4,WOOD)}
function planks(X,Y,w,h,c1=WOOD,c2=WOODD,vert=true){x.fillStyle=c1;x.fillRect(X,Y,w,h);if(vert)for(let xx=X;xx<X+w;xx+=22){line(xx,Y,xx,Y+h,2,'rgba(0,0,0,.35)');if(hash(xx)>0.6)line(xx+6,Y+h*hash(xx+1),xx+14,Y+h*hash(xx+1)+4,2,'rgba(0,0,0,.25)')}
 else for(let yy=Y;yy<Y+h;yy+=18)line(X,yy,X+w,yy,2,'rgba(0,0,0,.35)');x.lineWidth=4;x.strokeStyle=OL;x.strokeRect(X,Y,w,h)}
function win(X,Y,w,h,broken=false,lit=null){path([[X,Y],[X+w,Y],[X+w,Y+h],[X,Y+h]],lit||'#2a1d16',4);line(X+w/2,Y,X+w/2,Y+h,3);line(X,Y+h/2,X+w,Y+h/2,3);
 if(broken){path([[X+4,Y+4],[X+w*0.45,Y+4],[X+w*0.2,Y+h*0.35]],'rgba(200,220,230,.35)',0)}line(X-6,Y-6,X+w+6,Y-6,5,WOODD);line(X-6,Y+h+5,X+w+6,Y+h+5,5,WOODD)}
function tumbleS(X,Y,r){x.lineWidth=2;x.strokeStyle='#9c7a4a';for(let k=0;k<9;k++){x.beginPath();x.ellipse(X,Y,r,r*0.8,k*0.35,0,7);x.stroke()}}
/* ---------- the town square ---------- */
function saloonFront(X,B){planks(X,B-330,370,330,'#9a6a46','#6b4428');path([[X-10,B-330],[X+380,B-330],[X+380,B-352],[X-10,B-352]],WOODD,4);
 path([[X+70,B-318],[X+300,B-318],[X+300,B-272],[X+70,B-272]],'#e9d8b4',4);txt('SALOON',X+185,B-283,36,'#7a2a1a');
 win(X+30,B-240,70,70,true);win(X+270,B-240,70,70);path([[X+0,B-140],[X+370,B-140],[X+386,B-124],[X-16,B-124]],WOODD,4);
 for(const px of [X+4,X+120,X+250,X+366])line(px,B-124,px,B,7,WOODD);path([[X+140,B-112],[X+230,B-112],[X+230,B-10],[X+140,B-10]],'#1a120c',4);
 path([[X+146,B-96],[X+182,B-90],[X+182,B-40],[X+146,B-46]],WOOD,3);path([[X+224,B-96],[X+188,B-90],[X+188,B-40],[X+224,B-46]],WOOD,3);
 win(X+30,B-104,74,64,true);win(X+266,B-104,74,64,true);path([[X-14,B],[X+384,B],[X+384,B+10],[X-14,B+10]],WOODD,3)}
function storeFront(X,B){planks(X,B-230,190,230,'#b08a5a','#7a5a3c');path([[X-6,B-260],[X+196,B-260],[X+196,B-230],[X-6,B-230]],'#8a6a45',4);txt('GENERAL STORE',X+95,B-238,16,'#3a2416');
 win(X+20,B-200,60,60,true);win(X+112,B-200,60,60,true);path([[X+66,B-110],[X+126,B-110],[X+126,B],[X+66,B]],'#1a120c',4);line(X+66,B-110,X+120,B-10,4,WOOD)}
function church(X,B){path([[X,B],[X,B-220],[X+150,B-300],[X+300,B-220],[X+300,B]],ADOBE,5);path([[X+150,B-300],[X+300,B-220],[X+300,B],[X+170,B]],'rgba(120,70,40,.2)',0);
 for(let k=0;k<30;k++)ell(X+20+R()*260,B-20-R()*190,6+R()*8,3,'rgba(140,90,50,.25)',0);
 path([[X+110,B-150],[X+190,B-150],[X+190,B],[X+110,B]],WOODD,4);x.beginPath();x.arc(X+150,B-150,40,Math.PI,0);x.fillStyle=WOODD;x.fill();x.lineWidth=4;x.strokeStyle=OL;x.stroke();line(X+150,B-190,X+150,B,3);
 // tower
 path([[X+190,B-220],[X+190,B-420],[X+290,B-420],[X+290,B-220]],ADOBE,5);path([[X+180,B-420],[X+300,B-420],[X+240,B-480]],ADOBED,5);line(X+240,B-480,X+240,B-520,5);line(X+226,B-506,X+254,B-506,5);
 path([[X+205,B-400],[X+275,B-400],[X+275,B-320],[X+205,B-320]],'#2a1a10',4);x.beginPath();x.arc(X+240,B-400,35,Math.PI,0);x.fillStyle='#2a1a10';x.fill();x.lineWidth=4;x.strokeStyle=OL;x.stroke()}
function waterTower(X,B,H){[[-40],[40]].forEach(([o])=>line(X+o,B,X+o*0.6,B-H,7,WOODD));line(X-36,B-H*0.4,X+36,B-H*0.6,4,WOODD);line(X+36,B-H*0.4,X-36,B-H*0.6,4,WOODD);
 path([[X-56,B-H],[X+56,B-H],[X+52,B-H-110],[X-52,B-H-110]],WOOD,5);for(let k=1;k<4;k++)line(X-55,B-H-k*27,X+55,B-H-k*27,4,'#3a3a3a');path([[X-62,B-H-110],[X+62,B-H-110],[X,B-H-150]],WOODD,5)}
function windmillTower(X,B,H){line(X-30,B,X-6,B-H,6,'#6b6b6b');line(X+30,B,X+6,B-H,6,'#6b6b6b');for(let k=1;k<5;k++){const y=B-H*k/5;line(X-30+24*k/5,y,X+30-24*k/5,y,3,'#6b6b6b')}}
function windmillBlades(X,Y,a,s=1){x.save();x.translate(X,Y);x.rotate(a);for(let k=0;k<12;k++){x.save();x.rotate(k*Math.PI/6);path([[6,-5],[46*s,-9*s],[46*s,9*s],[6,5]],k%3?'#9a9a9a':'#7d7d7d',2);x.restore()}circ(0,0,7,'#555',3);x.restore();path([[X,Y-4],[X+60*s,Y-10],[X+70*s,Y-24*s],[X+70*s,Y+6],[X,Y+4]],'#8a8a8a',3)}
cache('dz_town',()=>{sd=21;
 mesa(720,500,300,110,'#c98a6a','#a0664c','#d9a080');mesa(1060,500,200,60,'#cf9578','#a86e52','#ddae90');hills(505,'#d8b088',18,9,4);
 sandGround(505);pebbles(60,520,720);
 waterTower(560,512,170);windmillTower(830,512,190);
 storeFront(-30,512);saloonFront(150,520);church(890,520);
 // props: barrels, wagon wheel, hitching post, crates
 [[560,560],[600,562]].forEach(([a,b])=>{path([[a-18,b],[a-22,b-40],[a+22,b-40],[a+18,b]],'#7a5a3c',4);line(a-21,b-30,a+21,b-30,3,'#3a3a3a');line(a-20,b-10,a+20,b-10,3,'#3a3a3a')});
 circ(1150,566,30,null,6);x.strokeStyle=WOODD;x.lineWidth=4;for(let k=0;k<8;k++){x.beginPath();x.moveTo(1150,566);x.lineTo(1150+Math.cos(k*0.785)*30,566+Math.sin(k*0.785)*30);x.stroke()}
 line(1010,585,1010,545,6,WOODD);line(1080,585,1080,545,6,WOODD);line(1002,550,1088,550,6,WOODD);
 prickly(1220,620,0.9,true,3);bush(80,640,1.1);bush(1150,600,0.8);fenceL(1120,1300,560)});
const WELLX=440,FLASH=[720,392];   // well position in the square; where the mirror flashes on the mesa (town view)
// the well: stone ring + wooden frame (drawn live so rope/bucket can move)
function well(X,Y,s=1,ropeK=1){x.save();x.translate(X,Y);x.scale(s,s);line(-70,-40,-70,-210,10,WOODD);line(70,-40,70,-210,10,WOODD);path([[-90,-200],[90,-200],[90,-216],[-90,-216]],WOOD,4);
 line(-70,-170,70,-170,8,'#6b4a32');circ(0,-170,10,'#4a3222',3);line(0,-160,0,-160+70*ropeK,3,'#cfb07a');
 path([[-82,-60],[82,-60],[78,0],[-78,0]],'#a8927a',5);for(let r=0;r<3;r++)for(let k=0;k<5;k++){const bx=-78+k*32+(r%2)*16,by=-56+r*19;x.beginPath();x.roundRect(bx,by,30,17,5);x.fillStyle=['#b9a48c','#9e8a72','#c7b29a'][(r+k)%3];x.fill();x.lineWidth=2;x.strokeStyle='rgba(0,0,0,.4)';x.stroke()}
 ell(0,-60,82,14,'#1a120c',5);x.restore()}
/* ---------- other locations ---------- */
cache('dz_desert',()=>{sd=31;mesa(300,470,360,150);mesa(980,470,240,80,'#c07a58','#93543c','#d09070');hills(480,'#d4a878',26,8,7);sandGround(480);pebbles(80,500,720);
 stoneR(120,640,220,120);stoneR(1150,600,180,90);saguaro(860,560,190,1);saguaro(1240,540,140,2);prickly(200,700,0.8,false,5);bush(620,560,0.7,'#9aa860');bush(1000,700,1.0,'#9aa860')});
cache('dz_road',()=>{sd=41;mesa(860,470,380,140);mesa(260,470,200,70,'#c07a58','#93543c','#d09070');hills(478,'#d4a878',20,8,9);sandGround(476);
 x.fillStyle='#4a4644';x.beginPath();x.moveTo(560,476);x.lineTo(720,476);x.lineTo(1280,720);x.lineTo(0,720);x.closePath();x.fill();line(560,476,0,720,4);line(720,476,1280,720,4);
 for(let k=0;k<9;k++){const u=Math.pow(k/9,1.8),y=476+u*244,w=4+u*16,h=4+u*40;x.fillStyle='#e8d36a';x.fillRect(640-w/2,y,w,h)}
 for(let k=0;k<6;k++){const u=k/5,X=lerp(980,1500,u*u),Y=lerp(476,720,u*u),h=lerp(40,360,u*u);line(X,Y,X,Y-h,lerp(3,10,u*u),WOODD);line(X-h*0.12,Y-h*0.9,X+h*0.12,Y-h*0.9,lerp(2,6,u*u),WOODD)}
 for(let k=0;k<5;k++){const a=980+k*300;line(a,476-40*0,a+300,476,1,'rgba(0,0,0,.0)')}
 saguaro(200,560,160,1);prickly(1180,640,0.7,false,7);bush(80,660,1.0,'#9aa860')});
cache('dz_wash',()=>{sd=51;mesa(980,460,300,110);hills(470,'#d4a878',22,8,3);sandGround(470,'#e0bd88','#c69a64');
 // dry riverbed: pale sand band with banks
 x.fillStyle='#efd6a6';x.beginPath();x.moveTo(-20,600);x.bezierCurveTo(300,560,500,640,800,590);x.bezierCurveTo(1000,560,1150,600,1300,580);x.lineTo(1300,690);x.bezierCurveTo(1000,700,800,720,500,690);x.bezierCurveTo(300,670,100,720,-20,700);x.closePath();x.fill();
 x.lineWidth=4;x.strokeStyle='rgba(120,80,40,.5)';x.stroke();for(let k=0;k<30;k++){const xx=R()*1280;line(xx,610+R()*70,xx+30+R()*40,612+R()*70,2,'rgba(140,100,60,.3)')}
 for(let k=0;k<14;k++)ell(R()*1280,620+R()*60,8+R()*10,5,'#c9b08a',2);
 mesquite(1080,560,1.15,true);prickly(220,560,1.0,true,2);prickly(380,575,0.75,true,4);bush(620,560,0.9);bush(760,575,0.7);bush(60,560,0.8)});
cache('dz_church',()=>{sd=61;hills(470,'#d4a878',22,8,5);sandGround(470);pebbles(40,500,720);
 // back wall of the church (adobe) filling the left 2/3
 path([[-20,520],[-20,120],[760,120],[760,520]],ADOBE,5);for(let k=0;k<60;k++)ell(R()*760,140+R()*370,8+R()*10,4,'rgba(140,90,50,.22)',0);
 path([[300,520],[300,330],[420,330],[420,520]],WOODD,4);x.beginPath();x.arc(360,330,60,Math.PI,0);x.fillStyle=WOODD;x.fill();x.lineWidth=4;x.strokeStyle=OL;x.stroke();line(360,270,360,520,3);
 win(110,220,80,90,true);win(560,220,80,90,true);path([[-20,120],[760,120],[760,96],[-20,96]],ADOBED,4);
 // little graveyard
 for(let k=0;k<5;k++){const gx=840+k*90,gy=560+(k%2)*20;line(gx,gy,gx,gy-70,8,WOODD);line(gx-22,gy-50,gx+22,gy-50,7,WOODD);ell(gx,gy+4,30,7,'rgba(120,80,40,.35)',0)}
 mesquite(1180,540,1.0,true);prickly(60,640,0.8,false,8)});
cache('dz_saloon',()=>{sd=71;
 x.fillStyle='#5a3d28';x.fillRect(0,0,1280,720);for(let xx=0;xx<1280;xx+=26){line(xx,0,xx,590,2,'rgba(0,0,0,.35)');if(R()<.3)line(xx+8,R()*560,xx+18,R()*560+6,2,'rgba(0,0,0,.25)')}
 x.fillStyle='rgba(0,0,0,.25)';x.fillRect(0,0,1280,90);line(0,90,1280,90,5);for(let xx=40;xx<1280;xx+=200)path([[xx,80],[xx+30,80],[xx+30,100],[xx,100]],WOODD,3);
 // back bar with shelves + broken mirror
 path([[60,170],[560,170],[560,400],[60,400]],'#4a3020',5);path([[110,190],[510,190],[510,300],[110,300]],'#8fa5ad',4);x.strokeStyle='rgba(255,255,255,.5)';x.lineWidth=2;x.beginPath();x.moveTo(330,240);x.lineTo(280,195);x.moveTo(330,240);x.lineTo(400,200);x.moveTo(330,240);x.lineTo(300,300);x.moveTo(330,240);x.lineTo(470,290);x.stroke();
 for(let k=0;k<12;k++){const bx=90+k*38;if(R()<.3)continue;path([[bx,370],[bx+14,370],[bx+14,340],[bx+10,330],[bx+10,318],[bx+4,318],[bx+4,330],[bx,340]],['#3b6a3a','#6b3a2a','#8a7a4a'][k%3],2)}line(70,372,550,372,5,WOODD);
 // bar counter
 path([[20,430],[640,430],[640,592],[20,592]],'#6e4a30',5);path([[10,418],[650,418],[650,434],[10,434]],'#8a5e3c',4);for(let xx=60;xx<640;xx+=96)path([[xx,450],[xx+70,450],[xx+70,570],[xx,570]],'#5e3f29',3);
 // window with light + stairs
 path([[820,170],[1000,170],[1000,380],[820,380]],'#f7dfa8',5);line(910,170,910,380,5);line(820,275,1000,275,5);for(let k=0;k<6;k++)line(840+k*30,180+k*30,860+k*30,180+k*30,2,'rgba(0,0,0,.15)');
 for(let k=0;k<7;k++)path([[1080+k*30,590-k*50],[1280,590-k*50],[1280,600-k*50+10],[1080+k*30,600-k*50+10]],'#7a5232',3);line(1080,590,1270,240,6,WOODD);
 woodFloorD(590);
 // piano (broken) + table + chair
 path([[660,470],[790,470],[790,590],[660,590]],'#3a2618',4);path([[660,500],[790,500],[790,512],[660,512]],'#f3eee0',2);for(let k=0;k<12;k++)line(664+k*11,500,664+k*11,512,1,'#111')});
function woodFloorD(y0){const g=x.createLinearGradient(0,y0,0,720);g.addColorStop(0,'#7a5232');g.addColorStop(1,'#4a2f1c');x.fillStyle=g;x.fillRect(0,y0,1280,720-y0);
 for(let i=-6;i<22;i++){x.strokeStyle='rgba(0,0,0,.25)';x.lineWidth=2;x.beginPath();x.moveTo(i*70,y0);x.lineTo(640+(i*70-640)*2.3,720);x.stroke()}for(let k=0;k<5;k++){const yy=y0+Math.pow((k+1)/5,1.5)*(720-y0);line(0,yy,1280,yy,2,'rgba(0,0,0,.25)')}line(0,y0,1280,y0,5)}
cache('dz_under',()=>{sd=81;x.fillStyle='#1c130c';x.fillRect(0,0,1280,720);
 for(let xx=-20;xx<1300;xx+=120){path([[xx,0],[xx+108,0],[xx+108,260],[xx,260]],'#3a2618',3)}for(let k=0;k<6;k++)line(0,40+k*44,1280,40+k*44,2,'rgba(0,0,0,.4)');
 for(const px of [180,640,1100]){path([[px-20,240],[px+20,240],[px+20,720],[px-20,720]],'#2e1e12',4)}
 x.fillStyle='#3a2a1c';x.beginPath();x.moveTo(0,560);for(let xx=0;xx<=1280;xx+=40)x.lineTo(xx,560+Math.sin(xx*0.02)*10);x.lineTo(1280,720);x.lineTo(0,720);x.fill();line(0,560,1280,560,3,'rgba(0,0,0,.5)')});
cache('dz_tower',()=>{sd=91;x.fillStyle=ADOBED;x.fillRect(0,0,1280,720);
 // three open arches (transparent sky behind)
 [[160,420],[640,420],[1120,420]].forEach(([ax,aw])=>{x.save();x.globalCompositeOperation='destination-out';x.beginPath();x.moveTo(ax-150,560);x.lineTo(ax-150,260);x.arc(ax,260,150,Math.PI,0);x.lineTo(ax+150,560);x.closePath();x.fill();x.restore();
  x.beginPath();x.moveTo(ax-150,560);x.lineTo(ax-150,260);x.arc(ax,260,150,Math.PI,0);x.lineTo(ax+150,560);x.lineWidth=6;x.strokeStyle=OL;x.stroke()});
 path([[-20,40],[1300,40],[1300,80],[-20,80]],WOODD,5);line(640,80,640,140,8,WOODD);
 const g=x.createLinearGradient(0,560,0,720);g.addColorStop(0,'#8a5e3c');g.addColorStop(1,'#5e3f29');x.fillStyle=g;x.fillRect(0,560,1280,160);line(0,560,1280,560,5);for(let xx=0;xx<1280;xx+=60)line(xx,560,xx-40,720,2,'rgba(0,0,0,.3)');
 path([[860,600],[1060,600],[1080,700],[840,700]],'#1a120c',4)});
function bellP(X,Y,a=0,s=1){x.save();x.translate(X,Y);x.rotate(a);x.scale(s,s);line(0,0,0,30,6,'#3a3a3a');path([[-20,30],[20,30],[34,90],[52,118],[-52,118],[-34,90]],'#b8873a',5);path([[-52,118],[52,118],[52,128],[-52,128]],'#9a6e2a',4);circ(0,132,9,'#6b4a1e',3);path([[-14,40],[-6,40],[-18,110],[-30,110]],'rgba(255,255,255,.25)',0);x.restore()}
cache('dz_mesaTop',()=>{sd=101;
 // far desert floor seen from above + ghost town far away
 hills(430,'#d7b08a',16,10,11);x.fillStyle='#ddb88c';x.fillRect(-20,430,1320,300);for(let k=0;k<200;k++)x.fillRect(R()*1280,430+R()*200,2,1);
 for(let k=0;k<7;k++){const bx=980+k*14,bh=6+R()*10;x.fillStyle='#8a6a4a';x.fillRect(bx,470-bh,11,bh)}line(1060,470,1062,440,2,'#6a5a4a');
 // rock plateau foreground
 x.fillStyle=ROCK;x.beginPath();x.moveTo(-20,560);x.lineTo(240,548);x.lineTo(520,560);x.lineTo(860,540);x.lineTo(1300,556);x.lineTo(1300,740);x.lineTo(-20,740);x.closePath();x.fill();x.lineWidth=5;x.strokeStyle=OL;x.stroke();
 x.fillStyle='#c98060';x.beginPath();x.moveTo(-20,560);x.lineTo(240,548);x.lineTo(520,560);x.lineTo(860,540);x.lineTo(1300,556);x.lineTo(1300,572);x.lineTo(-20,576);x.closePath();x.fill();
 for(let k=0;k<40;k++){const xx=R()*1280,yy=580+R()*130;line(xx,yy,xx+20+R()*40,yy+R()*6,2,'rgba(60,20,10,.3)')}
 // mine entrance on the left
 path([[30,560],[30,300],[300,300],[300,560]],'#7a3e2a',5);path([[70,560],[70,360],[260,360],[260,560]],'#0e0907',4);line(60,560,60,350,14,WOODD);line(270,560,270,350,14,WOODD);path([[40,330],[290,330],[290,358],[40,358]],WOOD,4);
 line(70,560,250,560,3,'#3a3a3a');stoneR(420,600,120,60)});
cache('dz_mine',()=>{sd=111;x.fillStyle='#2a1a12';x.fillRect(0,0,1280,720);for(let k=0;k<300;k++){ell(R()*1280,R()*600,10+R()*40,6+R()*20,`rgba(${90+R()*40|0},${50+R()*20|0},${30},.35)`,0)}
 for(const px of [120,520,920]){line(px,600,px,90,16,WOODD);line(px+260,600,px+260,90,16,WOODD);path([[px-20,70],[px+280,70],[px+280,100],[px-20,100]],WOOD,4)}
 x.fillStyle='#3a2618';x.fillRect(0,600,1280,120);line(0,600,1280,600,5);for(let k=0;k<200;k++){x.fillStyle=`rgba(${R()*60+60|0},${R()*40+40|0},30,.6)`;x.fillRect(R()*1280,600+R()*120,3,3)}
 // rain tank (old barrel under a crack in the rock)
 path([[1080,600],[1080,460],[1200,460],[1200,600]],'#4a5058',5);for(let k=0;k<3;k++)line(1080,490+k*40,1200,490+k*40,4,'#2a2e33');x.save();x.globalCompositeOperation='destination-out';x.fillRect(1120,0,30,40);x.restore();
 line(40,600,1240,600,4,'#555')});
cache('dz_door',()=>{sd=121;x.fillStyle='#8f4a3a';x.fillRect(0,0,1280,720);for(let yy=0;yy<620;yy+=26)for(let xx=((yy/26)%2)*30-30;xx<1280;xx+=60){x.fillStyle=`rgb(${130+R()*30|0},${62+R()*16|0},${48+R()*12|0})`;x.fillRect(xx+2,yy+2,56,22)}
 path([[460,150],[820,150],[820,620],[460,620]],'#d9cfb8',5);path([[500,190],[780,190],[780,620],[500,620]],'#2e5d8a',5);for(let k=0;k<2;k++)path([[530,220+k*200],[750,220+k*200],[750,390+k*200-30],[530,390+k*200-30]],'#29537b',3);circ(740,420,9,'#e0b52c',3);
 path([[540,165],[740,165],[740,182],[540,182]],'#ddd',2);txt('7',640,180,14,'#333');
 x.fillStyle='#6b6f75';x.fillRect(0,620,1280,100);line(0,620,1280,620,5);path([[520,640],[760,640],[780,680],[500,680]],'#7a4a2a',3);txt('WELCOME',640,668,18,'#e6d2a8');
 path([[880,420],[960,420],[960,620],[880,620]],'#3c7a4a',4);ell(920,410,46,30,'#4f9a52',4)});
/* ---------- live life helpers (world coords, ctx x) ---------- */
function tumbleweed(t,y,speed=120,seed=0,r=26){const span=1500,px=((t*speed+hash(seed)*span)%span)-110,bounce=Math.abs(Math.sin(t*4+seed))*14;x.save();x.translate(px,y-r-bounce);x.rotate(t*speed/r);tumbleS(0,0,r);x.restore();ell(px,y,r*0.9,4,'rgba(0,0,0,.18)',0)}
function heat(t,y0,y1,str=1){x.save();x.globalAlpha=0.16*str;x.strokeStyle='#fff8e0';x.lineWidth=2;for(let k=0;k<16;k++){const yy=y0+hash(k)*(y1-y0),xx=hash(k+3)*1280;x.beginPath();for(let j=0;j<8;j++)x.lineTo(xx+j*14,yy+Math.sin(t*6+j+k)*3);x.stroke()}x.restore()}
function dustDevil(t,X,Y,h=180,a=0.5){const px=X+Math.sin(t*0.4)*80;for(let k=0;k<12;k++){const u=k/12,w=10+u*50,yy=Y-u*h;x.strokeStyle=`rgba(210,170,120,${a*(1-u*0.6)})`;x.lineWidth=3;x.beginPath();x.ellipse(px+Math.sin(t*3+u*4)*10*u,yy,w,w*0.25,0,t*5+k,t*5+k+4);x.stroke()}}
function vultures(t,n=3,cx=640,cy=150,r=120){x.lineWidth=3;x.strokeStyle='#2b2018';for(let k=0;k<n;k++){const a=t*0.35+k*2.1,bx=cx+Math.cos(a)*r*(1+k*0.2),by=cy+Math.sin(a)*r*0.3,f=Math.sin(t*3+k)*3;x.beginPath();x.moveTo(bx-20,by-f);x.quadraticCurveTo(bx-8,by-8,bx,by);x.quadraticCurveTo(bx+8,by-8,bx+20,by-f);x.stroke()}}
function sandWind(t,n=14,y0=420,y1=720,str=1){for(let k=0;k<n;k++){const len=50+hash(k)*120,px=((hash(k+1)*1600+t*520*(0.6+hash(k+2)))%1600)-160,py=y0+hash(k+3)*(y1-y0);x.strokeStyle=`rgba(240,215,170,${0.35*str})`;x.lineWidth=2;x.beginPath();x.moveTo(px,py);x.quadraticCurveTo(px+len/2,py-4+Math.sin(t*3+k)*3,px+len,py);x.stroke()}}
function lizard(X,Y,t,s=1,dir=1){x.save();x.translate(X,Y);x.scale(s*dir,s);const w=Math.sin(t*14)*0.4;x.beginPath();x.moveTo(-40,0);x.quadraticCurveTo(-20,-6+w*6,0,-4);x.lineWidth=5;x.strokeStyle='#7a6a3a';x.stroke();ell(10,-4,16,5,'#8a7a44',2);circ(26,-5,5,'#8a7a44',2);
 [[0,1],[16,-1]].forEach(([a,b])=>{line(a,-2,a-6+w*6,6,2,'#6a5a30');line(a,-2,a+6-w*6,6,2,'#6a5a30')});x.restore()}
function flies(t,X,Y,n=3){for(let k=0;k<n;k++)circ(X+Math.sin(t*7+k*2)*16,Y+Math.cos(t*9+k)*10,1.8,'#111',0)}
function mirrorFlash(X,Y,a,size=1){if(a<=0)return;x.save();x.globalCompositeOperation='lighter';const g=x.createRadialGradient(X,Y,0,X,Y,60*size);g.addColorStop(0,`rgba(255,255,240,${a})`);g.addColorStop(0.2,`rgba(255,250,210,${a*0.6})`);g.addColorStop(1,'rgba(255,250,210,0)');x.fillStyle=g;x.fillRect(X-60*size,Y-60*size,120*size,120*size);
 x.strokeStyle=`rgba(255,255,230,${a*0.8})`;x.lineWidth=2;for(let k=0;k<4;k++){const ang=k*Math.PI/4;x.beginPath();x.moveTo(X-Math.cos(ang)*40*size,Y-Math.sin(ang)*40*size);x.lineTo(X+Math.cos(ang)*40*size,Y+Math.sin(ang)*40*size);x.stroke()}x.restore()}
function dustWall(t,k,y0=520){if(k<=0)return;const front=lerp(-700,1500,k);x.save();const g=x.createLinearGradient(front-500,0,front+100,0);g.addColorStop(0,'rgba(150,95,50,.97)');g.addColorStop(0.8,'rgba(170,110,60,.9)');g.addColorStop(1,'rgba(170,110,60,0)');x.fillStyle=g;
 x.beginPath();x.moveTo(-100,y0+200);for(let yy=y0+200;yy>-100;yy-=40)x.lineTo(front+Math.sin(yy*0.03+t*2)*40,yy);x.lineTo(-100,-100);x.closePath();x.fill();
 for(let j=0;j<10;j++){const yy=-60+j*70,r=70+hash(j)*60;ell(front-20+Math.sin(t*1.5+j)*30,yy,r,r*0.7,'rgba(185,125,70,.75)',0)}x.restore()}
function brownout(a){if(a<=0)return;O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(120,75,40,${a})`;O.fillRect(0,0,1920,1080)}
