/* Rook Survives ep.3 – Gullrock Island backgrounds (cached once, 1280x720 world).
   Uses lib.js helpers (path/circ/ell/line) on the cache context `x`. */
function skyG(c0,c1,y1=470){const g=x.createLinearGradient(0,0,0,y1);g.addColorStop(0,c0);g.addColorStop(1,c1);x.fillStyle=g;x.fillRect(0,0,1280,720)}
function clouds(n,y0,y1,col,sz=1){for(let k=0;k<n;k++){const cx=R()*1300-10,cy=y0+R()*(y1-y0),w=(60+R()*120)*sz;for(let j=0;j<4;j++)ell(cx+(j-1.5)*w*0.45,cy+(j%2?-8:6)*sz,w*0.42,w*0.2,col,0)}}
function seaBand(y0,y1,c0,c1,lines=true){const g=x.createLinearGradient(0,y0,0,y1);g.addColorStop(0,c0);g.addColorStop(1,c1);x.fillStyle=g;x.fillRect(0,y0,1280,y1-y0);
 if(lines)for(let k=0;k<70;k++){const yy=y0+Math.pow(R(),1.4)*(y1-y0),w=20+R()*90*(1+(yy-y0)/(y1-y0));line(R()*1280,yy,R()*1280+w*0.01+w,yy,2,'rgba(255,255,255,.18)')}line(0,y0,1280,y0,3,'rgba(0,0,0,.45)')}
// sky detail (ep.3 background_check: plain gradient sky + open sea = 43 % "empty" seconds) -> outlined, shaded clouds, far islands, ships, stars
function cloudsL(n,y0,y1,fill,shade,edge,sz=1){for(let k=0;k<n;k++){const cx=R()*1360-40,cy=y0+R()*(y1-y0),w=(70+R()*130)*sz*(0.6+0.8*(cy-y0)/(y1-y0+1));
 const parts=[];for(let j=0;j<5;j++)parts.push([cx+(j-2)*w*0.36,cy+(j%2?-w*0.1:w*0.03)-(j===2?w*0.12:0),w*(j===2?0.36:0.28)]);
 parts.forEach(([a,b,r])=>{x.beginPath();x.arc(a,b,r,0,7);x.lineWidth=4;x.strokeStyle=edge;x.stroke()});
 parts.forEach(([a,b,r])=>{x.beginPath();x.arc(a,b,r,0,7);x.fillStyle=fill;x.fill()});
 x.fillStyle=shade;x.fillRect(cx-w*1.0,cy+w*0.05,w*2.0,w*0.2);x.beginPath();x.ellipse(cx,cy+w*0.15,w*0.95,w*0.12,0,0,7);x.fillStyle=shade;x.fill()}}
function farIslands(yH,col,n=4){for(let k=0;k<n;k++){const X=R()*1280,w=120+R()*260,h=14+R()*30;x.beginPath();x.moveTo(X-w/2,yH);
 for(let j=0;j<=10;j++){const u=j/10;x.lineTo(X-w/2+u*w,yH-h*Math.sin(Math.PI*u)*(0.7+0.3*Math.sin(u*17+k)))}x.closePath();x.fillStyle=col;x.fill();x.lineWidth=2;x.strokeStyle='rgba(0,0,0,.25)';x.stroke()}}
function stars(n,y1){for(let k=0;k<n;k++){const r=0.8+R()*1.6;circ(R()*1280,R()*y1,r,`rgba(255,255,255,${0.4+R()*0.5})`,0);}}
function sunRays(X,Y,col){for(let k=0;k<9;k++){const a=-0.2+k*0.39;x.beginPath();x.moveTo(X,Y);x.lineTo(X+Math.cos(a-0.06)*900,Y+Math.sin(a-0.06)*900);x.lineTo(X+Math.cos(a+0.06)*900,Y+Math.sin(a+0.06)*900);x.closePath();x.fillStyle=col;x.fill()}}
function rock(X,Y,w,h,col='#3a3d42',hi='#575b62'){path([[X-w/2,Y],[X-w*0.45,Y-h*0.6],[X-w*0.15,Y-h],[X+w*0.2,Y-h*0.92],[X+w*0.46,Y-h*0.45],[X+w/2,Y]],col,5);
 path([[X-w*0.38,Y-h*0.62],[X-w*0.15,Y-h*0.95],[X+w*0.1,Y-h*0.9],[X-w*0.12,Y-h*0.7]],hi,0)}
function lighthouse(X,Y,H,night=false){const w0=H*0.2,w1=H*0.13;
 // tower with red bands
 path([[X-w0/2,Y],[X-w1/2,Y-H],[X+w1/2,Y-H],[X+w0/2,Y]],'#f2ede3',5);
 for(let k=0;k<3;k++){const a=0.18+k*0.27,b=a+0.12;const wa=lerp(w0,w1,a)/2,wb=lerp(w0,w1,b)/2;path([[X-wa,Y-H*a],[X-wb,Y-H*b],[X+wb,Y-H*b],[X+wa,Y-H*a]],'#c63b2f',4)}
 path([[X+w0*0.1,Y],[X+w1*0.1,Y-H],[X+w1/2,Y-H],[X+w0/2,Y]],'rgba(0,0,0,.18)',0);
 path([[X-w0*0.12,Y],[X-w0*0.12,Y-H*0.11],[X+w0*0.12,Y-H*0.11],[X+w0*0.12,Y]],'#3b2a1d',4);
 // gallery + lantern room
 path([[X-w1*0.8,Y-H],[X+w1*0.8,Y-H],[X+w1*0.8,Y-H-H*0.03],[X-w1*0.8,Y-H-H*0.03]],'#2b2f35',4);
 path([[X-w1*0.45,Y-H*1.03],[X+w1*0.45,Y-H*1.03],[X+w1*0.45,Y-H*1.17],[X-w1*0.45,Y-H*1.17]],night?'#ffe9a8':'#bfe0f0',4);
 for(let k=1;k<3;k++)line(X-w1*0.45+w1*0.9*k/3,Y-H*1.03,X-w1*0.45+w1*0.9*k/3,Y-H*1.17,3);
 path([[X-w1*0.55,Y-H*1.17],[X,Y-H*1.27],[X+w1*0.55,Y-H*1.17]],'#c63b2f',4);circ(X,Y-H*1.28,H*0.012+2,'#2b2f35',3)}
function sandG(y0,c1='#e2c98f',c2='#c9a86a'){const g=x.createLinearGradient(0,y0,0,720);g.addColorStop(0,c1);g.addColorStop(1,c2);x.fillStyle=g;x.fillRect(0,y0,1280,720-y0);
 for(let k=0;k<500;k++){x.fillStyle=`rgba(${R()<.5?120:255},${R()<.5?90:230},60,${R()*0.25})`;x.fillRect(R()*1280,y0+R()*(720-y0),3,2)}
 for(let k=0;k<12;k++){const sx=R()*1280,sy=y0+20+R()*(700-y0);ell(sx,sy,8+R()*6,5,'#f3e6d0',2)}}
function stoneWall(y0,y1,c=78){for(let yy=y0;yy<y1;yy+=30)for(let xx=((yy/30)%2)*40-40;xx<1280;xx+=80){const v=c+R()*22|0;x.fillStyle=`rgb(${v},${v-2},${v-8})`;x.beginPath();x.roundRect(xx+2,yy+2,76,26,6);x.fill();x.lineWidth=2;x.strokeStyle='rgba(0,0,0,.35)';x.stroke()}}
function woodFloor(y0,c1='#6e4f35',c2='#3e2b1c'){const g=x.createLinearGradient(0,y0,0,720);g.addColorStop(0,c1);g.addColorStop(1,c2);x.fillStyle=g;x.fillRect(0,y0,1280,720-y0);
 for(let k=0;k<6;k++){const yy=y0+Math.pow((k+1)/6,1.5)*(720-y0);line(0,yy,1280,yy,2,'rgba(0,0,0,.3)')}for(let i=-6;i<22;i++){x.strokeStyle='rgba(0,0,0,.18)';x.lineWidth=2;x.beginPath();x.moveTo(i*70,y0);x.lineTo(640+(i*70-640)*2.3,720);x.stroke()}line(0,y0,1280,y0,5)}
function shelfStore(X,Y){path([[X,Y],[X+220,Y],[X+220,Y+250],[X,Y+250]],'#5b4129',5);for(let k=1;k<4;k++)path([[X+6,Y+k*62],[X+214,Y+k*62],[X+214,Y+k*62+10],[X+6,Y+k*62+10]],'#7a5a3c',3);
 for(let r=0;r<3;r++)for(let k=0;k<6;k++){if(R()<.2)continue;const cx=X+22+k*32,cy=Y+r*62+58;path([[cx-11,cy-30],[cx+11,cy-30],[cx+11,cy],[cx-11,cy]],'#b8bec6',3);path([[cx-11,cy-20],[cx+11,cy-20],[cx+11,cy-9],[cx-11,cy-9]],R()<.5?'#c0392b':'#e67e22',0)}}
function rope(X,Y,r){for(let k=0;k<4;k++){ell(X,Y-k*7,r,r*0.35,null,4);x.strokeStyle='#c9a86a';x.lineWidth=3;x.stroke()}}
function lifeRing(X,Y,r=34){circ(X,Y,r,'#e74c3c',5);circ(X,Y,r*0.5,'#1c2a36',4);for(let k=0;k<4;k++){x.save();x.translate(X,Y);x.rotate(k*Math.PI/2+0.4);path([[r*0.5,-8],[r,-10],[r,10],[r*0.5,8]],'#f2ede3',2);x.restore()}}

/* ---------- outdoor ---------- */
cache('stormSea',()=>{skyG('#141b26','#2c3a4a',420);cloudsL(14,20,330,'rgba(30,40,52,.95)','rgba(10,14,20,.5)','rgba(120,140,170,.4)',1.4);clouds(26,20,330,'rgba(10,14,20,.55)',1.6);clouds(14,80,300,'rgba(70,85,100,.35)',1.3);
 seaBand(420,720,'#1b2c3a','#0b141d');lighthouse(1130,420,150,true);rock(1100,425,200,40,'#15181c','#222')});
cache('rocksNight',()=>{skyG('#0f1622','#253244',470);stars(160,330);cloudsL(10,40,320,'rgba(28,38,52,.92)','rgba(10,14,20,.5)','rgba(120,140,170,.45)',1.2);farIslands(472,'#121a24',3);
 seaBand(470,720,'#18293a','#0a121b')});
cache('rocksNightFG',()=>{lighthouse(1000,560,330,true);rock(1000,580,420,90,'#202328','#2f3339');
 path([[0,720],[0,560],[120,520],[260,545],[420,590],[620,600],[820,610],[1280,600],[1280,720]],'#1b1d21',5);
 for(let k=0;k<16;k++)rock(R()*1280,640+R()*90,90+R()*140,40+R()*50,'#24272c','#34383e')});
cache('beachDay',()=>{skyG('#7fbfe8','#dff0f7',430);sunRays(160,40,'rgba(255,255,240,.12)');cloudsL(13,40,250,'rgba(255,255,255,.95)','rgba(170,200,222,.5)','rgba(120,160,190,.55)',1.1);farIslands(432,'#7fa6bd',3);seaBand(430,600,'#3f8fb5','#6fb2cf')});
cache('beachFG',()=>{lighthouse(1090,520,300,false);rock(1090,540,300,70,'#585c63','#72767d');rock(1240,560,160,90,'#4d5157','#686c73');
 x.save();x.beginPath();x.moveTo(0,552);for(let xx=0;xx<=1280;xx+=40)x.lineTo(xx,552+Math.sin(xx*0.012)*6);x.lineTo(1280,720);x.lineTo(0,720);x.closePath();x.clip();sandG(540);x.restore();
 for(let k=0;k<7;k++)rock(R()*700+40,650+R()*60,60+R()*90,30+R()*40,'#5d6167','#777b82');
 path([[180,680],[330,670],[334,682],[184,692]],'#8a6a4a',4);for(let k=0;k<10;k++){const sx=60+R()*1200,sy=566+R()*14;line(sx,sy,sx+20+R()*30,sy+4,4,'#2f5b33')}});
cache('rocksDay',()=>{skyG('#86c3ea','#e6f3f8',380);sunRays(1150,30,'rgba(255,255,240,.12)');cloudsL(13,30,230,'rgba(255,255,255,.95)','rgba(170,200,222,.5)','rgba(120,160,190,.55)',1.1);farIslands(382,'#86aac0',3);seaBand(380,720,'#2f7fa6','#1d5a7a');
 for(let k=0;k<5;k++)rock(R()*1280,380,80+R()*90,20+R()*20,'#4d5157','#62666c');lighthouse(150,470,200,false)});
cache('rocksDayFG',()=>{path([[0,720],[0,600],[200,560],[420,585],[600,600],[760,598],[900,610],[1000,640],[1020,720]],'#4f5359',5);
 for(let k=0;k<9;k++)rock(40+R()*900,690+R()*30,100+R()*120,50+R()*40,'#5a5e64','#72767c');
 for(let k=0;k<14;k++){const sx=R()*950,sy=600+R()*20;line(sx,sy,sx+18,sy+6,4,'#2f5b33')}for(let k=0;k<6;k++)ell(100+R()*800,612+R()*30,8,6,'#2b2f35',2)});
cache('sandbar',()=>{skyG('#8cc6ea','#e3f1f7',400);sunRays(200,30,'rgba(255,255,240,.12)');cloudsL(13,30,240,'rgba(255,255,255,.95)','rgba(170,200,222,.5)','rgba(120,160,190,.55)',1.1);farIslands(402,'#86aac0',3);
 seaBand(400,720,'#3f8fb5','#2a6f93');
 lighthouse(1150,470,190,false);rock(1150,480,240,50,'#585c63','#72767d');
 // long flat sandbar from right to left
 path([[1280,520],[1000,540],[700,585],[380,610],[120,616],[-10,618],[-10,660],[160,668],[480,660],[820,632],[1100,600],[1280,590]],'#e2c98f',4);
 for(let k=0;k<80;k++){x.fillStyle='rgba(180,150,100,.4)';x.fillRect(R()*1100,590+R()*60,3,2)}
 for(let k=0;k<8;k++)ell(100+R()*900,620+R()*25,10,4,'rgba(120,160,190,.6)',0)});

/* ---------- inside the lighthouse ---------- */
cache('lhInside',()=>{x.fillStyle='#2a2724';x.fillRect(0,0,1280,720);stoneWall(0,560,74);
 // curved shading = round tower
 const sg=x.createLinearGradient(0,0,1280,0);sg.addColorStop(0,'rgba(0,0,0,.55)');sg.addColorStop(0.25,'rgba(0,0,0,0)');sg.addColorStop(0.75,'rgba(0,0,0,0)');sg.addColorStop(1,'rgba(0,0,0,.55)');x.fillStyle=sg;x.fillRect(0,0,1280,560);
 // door (left)
 path([[70,250],[230,250],[230,560],[70,560]],'#4a3424',5);path([[70,250],[150,190],[230,250]],'#4a3424',5);for(let k=1;k<4;k++)line(70+k*40,240,70+k*40,560,3,'rgba(0,0,0,.35)');line(70,330,230,330,5,'#2b2f35');line(70,480,230,480,5,'#2b2f35');circ(210,410,7,'#c9a227',3);
 // small window
 path([[560,120],[640,120],[640,220],[560,220]],'#9fc3d8',5);line(600,120,600,220,4);line(560,170,640,170,4);
 // spiral stairs (right)
 for(let k=0;k<9;k++){const sy=560-k*58,sx=980+Math.sin(k*0.7)*60;path([[sx-80,sy],[sx+90,sy],[sx+90,sy-14],[sx-80,sy-14]],'#6e6a63',4)}
 line(1080,0,1080,560,14,'#3b3631');line(1080,0,1080,560,4,OL);
 // storeroom shelf + rope + life ring + tally zone
 shelfStore(290,300);rope(760,555,40);lifeRing(700,330);
 path([[300,240],[500,240],[500,262],[300,262]],'#2b2f35',4);txt('STORE',400,258,18,'#e8e2d0');
 woodFloor(560,'#5a4632','#2b2016')});
cache('lampRoom',()=>{const g=x.createLinearGradient(0,0,0,520);g.addColorStop(0,'#0e1622');g.addColorStop(1,'#1f2d3d');x.fillStyle=g;x.fillRect(0,0,1280,720);
 for(let k=0;k<50;k++)circ(R()*1280,R()*300,1+R()*1.2,'rgba(255,255,255,.6)',0);seaBand(360,560,'#122233','#0b1520')});
cache('lampRoomFG',()=>{for(let k=0;k<=6;k++){const fx=k*1280/6;line(fx,40,fx,520,12,'#2b2f35');line(fx,40,fx,520,3,OL)}line(0,40,1280,40,14,'#2b2f35');
 path([[0,520],[1280,520],[1280,560],[0,560]],'#3b3f45',5);line(0,450,1280,450,5,'#1b1e22');for(let k=0;k<26;k++)line(k*52,450,k*52,520,3,'#1b1e22');
 path([[560,600],[720,600],[700,420],[580,420]],'#4d5258',5);woodFloor(560,'#3c3f44','#1d1f22');
 ell(640,330,95,120,'rgba(190,220,230,.25)',6);for(let k=1;k<6;k++){ell(640,330,95,120-k*18,null,2);x.strokeStyle='rgba(220,240,245,.4)';x.stroke()}
 path([[600,450],[680,450],[690,420],[590,420]],'#2b2f35',4);path([[560,200],[720,200],[700,210],[580,210]],'#2b2f35',4)});
cache('stairs',()=>{x.fillStyle='#262320';x.fillRect(0,0,1280,720);stoneWall(0,720,66);
 const sg=x.createLinearGradient(0,0,1280,0);sg.addColorStop(0,'rgba(0,0,0,.6)');sg.addColorStop(0.3,'rgba(0,0,0,0)');sg.addColorStop(0.7,'rgba(0,0,0,0)');sg.addColorStop(1,'rgba(0,0,0,.6)');x.fillStyle=sg;x.fillRect(0,0,1280,720);
 line(640,0,640,720,26,'#3b3631');line(640,0,640,720,5,OL);
 for(let k=0;k<12;k++){const sy=720-k*64,dir=k%2?1:-1;path([[640,sy],[640+dir*300,sy-18],[640+dir*300,sy-34],[640,sy-16]],'#6e6a63',4)}
 path([[880,120],[940,120],[940,220],[880,220]],'#9fc3d8',5);line(910,120,910,220,4)});

// window sky for the lamp room (drawn over the mood fill, under the sea): one transparent layer per mood
cache('lampSky_day',()=>{cloudsL(10,50,330,'rgba(255,255,255,.9)','rgba(170,200,222,.5)','rgba(120,160,190,.5)',1.0);farIslands(382,'#86aac0',3)});
cache('lampSky_dusk',()=>{cloudsL(10,50,330,'rgba(255,190,150,.75)','rgba(150,80,90,.45)','rgba(120,60,70,.5)',1.0);farIslands(382,'#5a3a48',3)});
cache('lampSky_night',()=>{stars(140,340);cloudsL(8,50,330,'rgba(28,38,52,.85)','rgba(10,14,20,.5)','rgba(120,140,170,.4)',1.0);farIslands(382,'#0f1720',3)});
cache('lampSky_storm',()=>{cloudsL(14,40,330,'rgba(30,40,52,.95)','rgba(10,14,20,.5)','rgba(120,140,170,.4)',1.3)});
