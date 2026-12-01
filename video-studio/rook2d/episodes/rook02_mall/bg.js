/* Rook Survives ep.2 – Brightwater Mall backgrounds (cached once, 1280x720 world).
   Uses lib.js helpers (path/circ/ell/line) on the cache context `x`. */
function snowGround(y0,c1='#e9f1f8',c2='#c9d8e6'){const g=x.createLinearGradient(0,y0,0,720);g.addColorStop(0,c1);g.addColorStop(1,c2);x.fillStyle=g;x.fillRect(0,y0,1280,720-y0);
 for(let k=0;k<14;k++){ell(R()*1280,y0+10+R()*(720-y0),60+R()*120,8+R()*10,'rgba(160,185,210,.35)',0)}line(0,y0,1280,y0,4,'#9fb3c8')}
function shopFront(X,Y,w,h,name,col,shut=false,lit=false){path([[X,Y],[X+w,Y],[X+w,Y+h],[X,Y+h]],'#2a2f36',5);
 x.fillStyle=lit?'#3b4a5a':'#161b22';x.fillRect(X+10,Y+44,w-20,h-50);
 for(let k=1;k<4;k++)line(X+10+(w-20)*k/4,Y+44,X+10+(w-20)*k/4,Y+h-6,3,'#3a4450');
 if(shut){x.fillStyle='#6c737c';x.fillRect(X+10,Y+44,w-20,h-50);for(let yy=Y+52;yy<Y+h-6;yy+=12)line(X+12,yy,X+w-12,yy,2,'#4d535b')}
 path([[X+6,Y+6],[X+w-6,Y+6],[X+w-6,Y+40],[X+6,Y+40]],col,4);txt(name,X+w/2,Y+32,Math.min(24,(w-20)/name.length*1.7),'#fff')}
function frostRim(y,x0,x1){for(let xx=x0;xx<x1;xx+=7){const h=3+R()*6;x.fillStyle='rgba(240,248,255,.85)';x.fillRect(xx,y-h,7,h)}}
function icicles(y,x0,x1,n=8){for(let k=0;k<n;k++){const ix=x0+R()*(x1-x0),l=10+R()*34;path([[ix-5,y],[ix+5,y],[ix,y+l]],'rgba(220,240,255,.9)',2)}}
function tileFloor(y0,c1,c2){const g=x.createLinearGradient(0,y0,0,720);g.addColorStop(0,c1);g.addColorStop(1,c2);x.fillStyle=g;x.fillRect(0,y0,1280,720-y0);
 for(let i=-6;i<20;i++){x.strokeStyle='rgba(0,0,0,.14)';x.lineWidth=2;x.beginPath();x.moveTo(i*80,y0);x.lineTo(640+(i*80-640)*2.6,720);x.stroke()}
 for(let k=0;k<6;k++){const yy=y0+Math.pow(k/6,1.6)*(720-y0);line(0,yy,1280,yy,2,'rgba(0,0,0,.12)')}line(0,y0,1280,y0,5)}
function skylight(y1){const g=x.createLinearGradient(0,0,0,y1);g.addColorStop(0,'#a9c4da');g.addColorStop(1,'#d9e7f1');x.fillStyle=g;x.fillRect(0,0,1280,y1);
 for(let k=0;k<24;k++)ell(R()*1280,R()*y1*0.6,40+R()*70,8+R()*12,'rgba(255,255,255,.9)',0);
 for(let xx=0;xx<=1280;xx+=80)line(xx,0,xx,y1,6,'#3d4650');line(0,y1*0.5,1280,y1*0.5,4,'#3d4650');line(0,y1,1280,y1,8,OL)}
function mallFacade(night){
 const g=x.createLinearGradient(0,0,0,560);if(night){g.addColorStop(0,'#1d2533');g.addColorStop(1,'#3b4658')}else{g.addColorStop(0,'#8fc7ef');g.addColorStop(1,'#eef4f8')}x.fillStyle=g;x.fillRect(0,0,1280,720);
 for(let bx=-20;bx<1300;bx+=70+R()*60){const h=120+R()*200;x.fillStyle=night?'#2a3444':'#a8b8c8';x.fillRect(bx,520-h,60+R()*50,h)}
 // mall body
 path([[200,180],[1080,180],[1080,560],[200,560]],night?'#56606e':'#b9c1cb',6);path([[200,180],[1080,180],[1080,214],[200,214]],night?'#434c58':'#98a2ae',5);
 for(let k=0;k<5;k++){const px=260+k*200;path([[px,214],[px+30,214],[px+30,560],[px,560]],night?'#4a535f':'#a7b0ba',4)}
 // sign
 path([[400,226],[880,226],[880,300],[400,300]],'#14202e',5);txt('BRIGHTWATER',640,280,52,night?'#ffd98a':'#ffcf5a');
 // glass entrance
 path([[500,360],[780,360],[780,560],[500,560]],night?'#ffd98a':'#7da4c4',5);for(let k=1;k<4;k++)line(500+k*70,360,500+k*70,560,5);line(500,400,780,400,4);
 path([[470,330],[810,330],[810,360],[470,360]],'#2a3340',4);txt('MAIN ENTRANCE',640,352,18,'#fff');
 // side windows
 for(const wx of [300,880])for(let r=0;r<2;r++)path([[wx,400+r*0],[wx+100,400],[wx+100,520],[wx,520]],night?'#2b3644':'#9cb8cf',4);
 // snow on ledges + drifts
 for(const [a,b,y] of [[200,1080,180],[400,880,226],[470,810,330]])path([[a-6,y],[b+6,y],[b,y-10],[a,y-12]],'#f4f8fb',3);
 snowGround(560);path([[0,560],[220,470],[420,560]],'#eef4f9',0);path([[860,560],[1080,450],[1280,520],[1280,560]],'#eef4f9',0);
 if(night){const lg=x.createRadialGradient(640,470,20,640,470,420);lg.addColorStop(0,'rgba(255,217,138,.35)');lg.addColorStop(1,'rgba(255,217,138,0)');x.fillStyle=lg;x.fillRect(0,0,1280,720)}
 // lamp post
 line(110,600,110,330,9,'#2a2f36');path([[90,316],[132,316],[124,334],[98,334]],'#2a2f36',4);if(night){const lg=x.createRadialGradient(111,340,4,111,340,160);lg.addColorStop(0,'rgba(255,236,180,.7)');lg.addColorStop(1,'rgba(255,236,180,0)');x.fillStyle=lg;x.fillRect(0,180,300,330)}}
cache('mallOut',()=>mallFacade(true));
cache('mallDay',()=>mallFacade(false));
cache('atrium',()=>{
 x.fillStyle='#59626d';x.fillRect(0,0,1280,720);skylight(80);
 // third floor
 x.fillStyle='#4a525c';x.fillRect(0,80,1280,140);shopFront(40,96,220,118,'GAMES','#6c3483',true);shopFront(290,96,220,118,'BOOKS','#1f618d',true);shopFront(540,96,220,118,'TOYS','#d35400',true);
 path([[880,92],[1220,92],[1220,214],[880,214]],'#2b1d24',5);path([[890,98],[1210,98],[1210,138],[890,138]],'#8e1c2b',4);txt('CINEMA',1050,130,30,'#ffd98a');for(let k=0;k<10;k++)circ(900+k*34,144,4,'#ffd98a',2);
 x.fillStyle='#0d0d10';x.fillRect(960,152,180,62);
 path([[0,214],[1280,214],[1280,232],[0,232]],'#8c949e',5);for(let xx=0;xx<1280;xx+=40)line(xx,232,xx,262,3,'rgba(200,230,255,.5)');x.fillStyle='rgba(190,220,240,.25)';x.fillRect(0,232,1280,30);line(0,262,1280,262,4);
 // second floor
 x.fillStyle='#525b65';x.fillRect(0,262,1280,140);shopFront(60,276,240,118,'DOLL HOUSE','#c0392b',true);shopFront(330,276,240,118,'WOOL & CO','#7d5a44',false);shopFront(600,276,200,118,'PHONES','#2e86de',true);
 path([[0,402],[1280,402],[1280,420],[0,420]],'#8c949e',5);for(let xx=0;xx<1280;xx+=40)line(xx,420,xx,446,3,'rgba(200,230,255,.5)');x.fillStyle='rgba(190,220,240,.25)';x.fillRect(0,420,1280,26);line(0,446,1280,446,4);
 // ground floor
 x.fillStyle='#5b646f';x.fillRect(0,446,1280,144);shopFront(20,456,250,134,'SHOES','#16a085',false);shopFront(300,456,330,134,'OUTDOOR & CAMPING','#27ae60',false);shopFront(1040,456,230,134,'HARDWARE','#b7950b',false);
 tileFloor(590,'#aeb6bf','#7d858e');
 // escalator (ground -> 2nd floor)
 path([[760,590],[840,590],[1100,402],[1020,402]],'#8a929c',5);for(let k=1;k<14;k++){const u=k/14;line(lerp(762,1022,u),lerp(590,402,u),lerp(838,1098,u),lerp(590,402,u),2,'#5d646d')}
 line(760,560,1020,372,7,OL);line(840,560,1100,372,7,OL);path([[740,590],[760,590],[760,555],[740,560]],'#2f353c',3);
 // planters with frozen plants + bench
 for(const px of [160,690]){path([[px-40,590],[px+40,590],[px+34,550],[px-34,550]],'#6e4b33',4);for(let k=0;k<5;k++){line(px,550,px-30+k*15,500+R()*10,4,'#556b5c');circ(px-30+k*15,498,7,'#e9f1f8',2)}}
 path([[460,560],[620,560],[620,574],[460,574]],'#6e4b33',4);line(474,574,474,592,5);line(606,574,606,592,5);
 // frost
 frostRim(80,0,1280);icicles(232,0,1280,14);icicles(420,0,1280,12);
 grime(80,0.06)});
cache('entrance',()=>{
 x.fillStyle='#4f5862';x.fillRect(0,0,1280,720);x.fillStyle='#3d454e';x.fillRect(0,0,1280,90);line(0,90,1280,90,5);
 // glass wall with snow packed behind
 path([[120,130],[960,130],[960,590],[120,590]],'#b9cddd',6);
 x.fillStyle='#eef4f9';x.beginPath();x.moveTo(120,590);x.lineTo(120,240);for(let xx=120;xx<=960;xx+=60)x.lineTo(xx,210+R()*50);x.lineTo(960,590);x.fill();
 for(let k=0;k<40;k++)ell(140+R()*800,260+R()*320,20+R()*40,6+R()*8,'rgba(170,195,220,.45)',0);
 for(let k=1;k<6;k++)line(120+k*140,130,120+k*140,590,6);line(120,250,960,250,5);
 // security shutters (down)
 x.fillStyle='rgba(90,98,108,.88)';x.fillRect(120,130,840,460);for(let yy=138;yy<590;yy+=14)line(120,yy,960,yy,2,'rgba(40,44,50,.8)');
 for(let k=0;k<6;k++){const px=150+k*140;for(let yy=150;yy<580;yy+=26)circ(px,yy,3,'rgba(30,30,30,.6)',0)}
 path([[110,116],[970,116],[970,138],[110,138]],'#2f353c',5);txt('MAIN ENTRANCE',540,135,20,'#e9e4d6');
 // fire exit door (right)
 path([[1020,250],[1200,250],[1200,590],[1020,590]],'#a93226',5);path([[1060,400],[1160,400],[1160,416],[1060,416]],'#cfd4da',3);
 path([[1050,200],[1170,200],[1170,236],[1050,236]],'#1e8449',4);txt('FIRE EXIT',1110,226,18,'#fff');
 tileFloor(590,'#9aa3ad','#6d757e');frostRim(130,120,960);icicles(90,0,1280,10);grime(70,0.06)});
cache('food',()=>{
 x.fillStyle='#4e555e';x.fillRect(0,0,1280,720);skylight(70);
 const stalls=[['NOODLES','#c0392b'],['PIZZA','#e67e22'],['BURGERS','#f1c40f'],['SOUP & CO','#16a085']];
 stalls.forEach(([n,c],k)=>{const X=30+k*260;path([[X,110],[X+240,110],[X+240,150],[X,150]],c,5);txt(n,X+120,140,26,'#fff');
  path([[X,150],[X+240,150],[X+240,300],[X,300]],'#1c2229',5);for(let r=0;r<3;r++)path([[X+16+r*74,170],[X+76+r*74,170],[X+76+r*74,220],[X+16+r*74,220]],'#e9e4d6',3);
  path([[X-6,300],[X+246,300],[X+246,330],[X-6,330]],'#8c949e',5);path([[X,330],[X+240,330],[X+240,450],[X,450]],c,5);x.fillStyle='rgba(0,0,0,.35)';x.fillRect(X+3,333,234,114);frostRim(300,X-6,X+246)});
 // walk-in freezer + sink
 path([[1080,150],[1250,150],[1250,450],[1080,450]],'#aeb6bf',5);path([[1205,280],[1225,280],[1225,330],[1205,330]],'#5d646d',3);txt('FREEZER',1165,190,20,'#2c3e50');
 path([[1060,300],[1066,300],[1066,330],[1060,330]],'#5d646d',2);
 x.fillStyle='#3d444c';x.fillRect(0,450,1280,140);
 tileFloor(590,'#b4bcc4','#8a929b');
 // tables + chairs
 for(const tx of [150,430,820,1100]){ell(tx,560,70,14,'#e3e7ea',4);line(tx,566,tx,640,7);ell(tx,642,30,6,'#5d646d',3);
  for(const s_ of [-1,1]){path([[tx+s_*90-14,600],[tx+s_*90+14,600],[tx+s_*90+14,560],[tx+s_*90-14,560]],'#e67e22',3);line(tx+s_*90-10,600,tx+s_*90-10,640,4);line(tx+s_*90+10,600,tx+s_*90+10,640,4)}}
 icicles(150,0,1280,10);grime(70,0.06)});
cache('camping',()=>{
 x.fillStyle='#3e5a47';x.fillRect(0,0,1280,720);skylight(110);
 for(let k=0;k<160;k++){x.fillStyle=`rgba(0,0,0,${R()*0.12})`;x.fillRect(R()*1280,180+R()*400,6+R()*60,2+R()*10)}
 for(const [px,c,t] of [[520,'#f39c12','TRAIL'],[700,'#2e86de','SUMMIT'],[860,'#c0392b','SALE']]){path([[px,190],[px+120,190],[px+120,330],[px,330]],c,4);path([[px+14,290],[px+60,220],[px+106,290]],'rgba(255,255,255,.5)',2);txt(t,px+60,318,20,'#fff')}
 line(360,450,640,450,5,'#888');for(let k=0;k<5;k++){const lx=380+k*56;line(lx,450,lx,466,2);path([[lx-14,466],[lx+14,466],[lx+10,500],[lx-10,500]],['#f1c40f','#e67e22','#7f8c8d','#16a085','#8e44ad'][k],3)}
 for(let k=0;k<12;k++)line(0,150+k*36,1280,150+k*36,2,'rgba(0,0,0,.15)');
 path([[380,124],[900,124],[900,172],[380,172]],'#27ae60',5);txt('OUTDOOR & CAMPING',640,160,30,'#fff');
 // kayak on wall
 path([[60,200],[330,180],[340,196],[70,216]],'#e67e22',4);line(120,205,280,190,3);
 // shelves left with sleeping bags + lanterns
 for(let r=0;r<3;r++){path([[40,260+r*90],[340,260+r*90],[340,274+r*90],[40,274+r*90]],'#7a5a3c',4);
  for(let k=0;k<5;k++){const c=['#2e86de','#c0392b','#16a085','#f39c12','#8e44ad'][(k+r)%5];ell(70+k*58,238+r*90,24,20,c,4);line(56+k*58,228+r*90,84+k*58,248+r*90,2,'rgba(0,0,0,.3)')}}
 // right wall: boots + jackets
 for(let r=0;r<2;r++){path([[940,250+r*120],[1240,250+r*120],[1240,264+r*120],[940,264+r*120]],'#7a5a3c',4);for(let k=0;k<5;k++)path([[960+k*56,250+r*120],[992+k*56,250+r*120],[1000+k*56,224+r*120],[966+k*56,214+r*120]],'#5b4129',3)}
 line(950,470,1230,470,5,'#888');for(let k=0;k<5;k++){const jx=980+k*52;line(jx,470,jx,482,3);path([[jx-20,482],[jx+20,482],[jx+24,560],[jx-24,560]],['#c0392b','#2e86de','#f1c40f','#27ae60','#34495e'][k],4)}
 // carpet
 const g=x.createLinearGradient(0,590,0,720);g.addColorStop(0,'#2f4a3a');g.addColorStop(1,'#1d2e24');x.fillStyle=g;x.fillRect(0,590,1280,130);line(0,590,1280,590,5);
 for(let k=0;k<200;k++){x.fillStyle=`rgba(0,0,0,${R()*0.2})`;x.fillRect(R()*1280,595+R()*125,3,3)}
 frostRim(110,0,1280);icicles(176,0,1280,8);grime(80,0.07)});
cache('hardware',()=>{
 x.fillStyle='#5a5348';x.fillRect(0,0,1280,720);x.fillStyle='#423c33';x.fillRect(0,0,1280,80);line(0,80,1280,80,5);
 path([[460,96],[820,96],[820,144],[460,144]],'#b7950b',5);txt('HARDWARE',640,132,32,'#1c1c1c');
 // pegboard with tools
 path([[40,170],[620,170],[620,450],[40,450]],'#c8a97a',5);for(let yy=185;yy<450;yy+=22)for(let xx=55;xx<620;xx+=22)circ(xx,yy,2,'rgba(0,0,0,.3)',0);
 for(let k=0;k<5;k++){const sx=90+k*110;line(sx,190,sx,400,7,'#6e4b33');path([[sx-24,400],[sx+24,400],[sx+20,440],[sx-20,440]],'#7d858e',4)}
 // shelves right: boxes, paint cans
 for(let r=0;r<3;r++){path([[700,200+r*110],[1240,200+r*110],[1240,214+r*110],[700,214+r*110]],'#5d646d',4);
  for(let k=0;k<8;k++){const c=['#c0392b','#2e86de','#f1c40f','#7f8c8d'][(k+r)%4];if((k+r)%3)path([[716+k*66,200+r*110],[766+k*66,200+r*110],[766+k*66,150+r*110],[716+k*66,150+r*110]],c,3);else{path([[720+k*66,200+r*110],[760+k*66,200+r*110],[760+k*66,160+r*110],[720+k*66,160+r*110]],'#aeb6bf',3);line(720+k*66,174+r*110,760+k*66,174+r*110,4,c)}}}
 tileFloor(590,'#8e8778','#5f5a50');icicles(84,0,1280,6);grime(110,0.08)});
cache('clothes',()=>{
 x.fillStyle='#6b5a52';x.fillRect(0,0,1280,720);x.fillStyle='#4e4038';x.fillRect(0,0,1280,80);line(0,80,1280,80,5);
 path([[470,96],[810,96],[810,144],[470,144]],'#7d5a44',5);txt('WOOL & CO',640,132,32,'#f5e6d3');
 for(const [rx,cols] of [[80,['#c0392b','#e67e22','#7f8c8d','#2c3e50','#16a085']],[820,['#8e44ad','#f1c40f','#bdc3c7','#d35400','#27ae60']]]){
  line(rx,250,rx+380,250,6,'#888');line(rx+20,250,rx+20,590,5,'#888');line(rx+360,250,rx+360,590,5,'#888');
  cols.forEach((c,k)=>{const cx_=rx+50+k*70;line(cx_,250,cx_,262,3);path([[cx_-30,262],[cx_+30,262],[cx_+38,330],[cx_+26,330],[cx_+24,400],[cx_-24,400],[cx_-26,330],[cx_-38,330]],c,4);for(let j=0;j<3;j++)line(cx_-22,290+j*30,cx_+22,290+j*30,2,'rgba(255,255,255,.3)')})}
 // mannequin
 circ(640,250,30,'#e8dccb',4);line(640,280,640,300,6);path([[600,300],[680,300],[690,420],[590,420]],'#c0392b',5);line(620,420,616,560,7);line(660,420,664,560,7);path([[600,560],[680,560],[680,580],[600,580]],'#5d646d',4);
 // mirror
 path([[1180,200],[1250,200],[1250,520],[1180,520]],'#c9d6e2',5);line(1190,230,1240,300,3,'rgba(255,255,255,.7)');
 tileFloor(590,'#a08b7a','#6e5d50');grime(70,0.07)});
cache('roof',()=>{
 const g=x.createLinearGradient(0,0,0,420);g.addColorStop(0,'#9fb6c9');g.addColorStop(1,'#e3ebf1');x.fillStyle=g;x.fillRect(0,0,1280,720);
 // skyline in snow + frozen river
 for(let bx=-20;bx<1300;bx+=60+R()*50){const h=60+R()*170,w=50+R()*40;x.fillStyle=['#8a9bad','#9aabbd','#7f90a3'][R()*3|0];x.fillRect(bx,380-h,w,h);path([[bx-2,380-h],[bx+w+2,380-h],[bx+w,380-h-8],[bx,380-h-8]],'#f4f8fb',2);
  for(let wy=380-h+12;wy<370;wy+=22)for(let wx=bx+8;wx<bx+w-10;wx+=16){x.fillStyle='#5d6d7e';x.fillRect(wx,wy,8,10)}}
 x.fillStyle='#d6e4ee';x.fillRect(0,380,1280,30);for(let k=0;k<20;k++)line(R()*1280,384+R()*22,R()*1280,384+R()*22,2,'rgba(120,150,180,.6)');line(0,380,1280,380,3,'#7f90a3');line(0,410,1280,410,3,'#7f90a3');
 txt('RIVER',1160,402,14,'#6d84a0');
 // roof surface
 snowGround(430,'#f2f7fb','#d4e1ec');
 // parapet
 path([[0,420],[1280,420],[1280,440],[0,440]],'#8c949e',4);
 // long glass skylight ridge
 path([[300,520],[640,470],[980,520],[640,560]],'#3f6c8f',5);for(let k=1;k<8;k++){const u=k/8;line(lerp(300,640,u),lerp(520,470,u),lerp(640,980,u),lerp(560,520,u),3,'#2c4f6b')}
 line(640,470,640,560,4,'#2c4f6b');x.fillStyle='rgba(255,255,255,.25)';x.beginPath();x.moveTo(330,516);x.lineTo(500,492);x.lineTo(560,500);x.lineTo(380,526);x.fill();
 // roof hatch housing + ladder + vents
 path([[60,370],[220,370],[220,520],[60,520]],'#7d858e',5);path([[60,356],[220,356],[226,372],[54,372]],'#f4f8fb',3);path([[100,410],[180,410],[180,520],[100,520]],'#3d444c',4);txt('ROOF ACCESS',140,398,14,'#fff');
 for(const vx of [1080,1180]){path([[vx-24,470],[vx+24,470],[vx+24,540],[vx-24,540]],'#aeb6bf',4);path([[vx-30,458],[vx+30,458],[vx+30,472],[vx-30,472]],'#f4f8fb',3);icicles(472,vx-24,vx+24,3)}});
cache('third',()=>{
 x.fillStyle='#3e434b';x.fillRect(0,0,1280,720);x.fillStyle='#2c3036';x.fillRect(0,0,1280,80);line(0,80,1280,80,5);
 shopFront(30,140,250,200,'GAMES','#6c3483',true);
 // cinema entrance
 path([[420,110],[1120,110],[1120,590],[420,590]],'#2b1d24',6);path([[440,124],[1100,124],[1100,200],[440,200]],'#8e1c2b',5);txt('CINEMA',770,180,54,'#ffd98a');for(let k=0;k<17;k++)circ(460+k*38,210,5,'#ffd98a',2);
 for(const px of [470,960]){path([[px,240],[px+110,240],[px+110,400],[px,400]],'#14181d',4);path([[px+10,250],[px+100,250],[px+100,390],[px+10,390]],['#2e4053','#6c3483'][px>500?1:0],3);txt('NOW',px+55,300,18,'#ffd98a');txt('SHOWING',px+55,322,14,'#ffd98a')}
 path([[620,260],[920,260],[920,590],[620,590]],'#0b0b0e',5);line(770,260,770,590,4,'#26262b');
 // glass balustrade foreground
 tileFloor(590,'#8e959e','#5d646d');
 // small table for candles
 path([[1150,520],[1260,520],[1260,534],[1150,534]],'#6e4b33',4);line(1162,534,1162,590,5);line(1248,534,1248,590,5);
 frostRim(110,420,1120);icicles(84,0,1280,8);grime(100,0.08)});
cache('cinema',()=>{
 x.fillStyle='#4a1d26';x.fillRect(0,0,1280,720);
 // wall panels + sconces + frost
 for(let xx=0;xx<1280;xx+=80){path([[xx+6,20],[xx+74,20],[xx+74,380],[xx+6,380]],xx%160?'#5a2530':'#52212b',3);for(let k=0;k<6;k++)line(xx+14,40+k*58,xx+66,40+k*58,2,'rgba(0,0,0,.18)')}
 for(const sx of [60,1220]){path([[sx-16,150],[sx+16,150],[sx+10,190],[sx-10,190]],'#c9a227',3);circ(sx,146,7,'#f3e6b3',2)}
 // screen with frost and a faint frozen last frame
 path([[160,60],[1120,60],[1120,330],[160,330]],'#c9ccd1',6);x.fillStyle='#4f5966';x.fillRect(166,66,948,258);
 x.fillStyle='rgba(180,200,220,.35)';for(let k=0;k<18;k++)ell(200+R()*880,90+R()*210,40+R()*90,8+R()*14,'rgba(200,215,235,.25)',0);
 path([[380,300],[520,200],[640,260],[760,170],[900,300]],'rgba(120,140,165,.6)',0);
 frostRim(66,166,1114);for(let k=0;k<30;k++){line(166,66+R()*258,166+R()*60,66+R()*258,2,'rgba(255,255,255,.35)');line(1114,66+R()*258,1114-R()*60,66+R()*258,2,'rgba(255,255,255,.35)')}
 path([[120,40],[220,40],[220,360],[120,360]],'#9b1b2a',4);path([[1060,40],[1160,40],[1160,360],[1060,360]],'#9b1b2a',4);for(const cx_ of [140,170,200,1080,1110,1140])line(cx_,44,cx_,356,3,'rgba(0,0,0,.25)');
 // exit sign + door
 path([[1180,240],[1260,240],[1260,272],[1180,272]],'#1e8449',3);txt('EXIT',1220,264,18,'#cfe');path([[1180,280],[1260,280],[1260,520],[1180,520]],'#2a1015',4);
 // step lights + seat rows
 x.fillStyle='#2b1116';x.fillRect(0,400,1280,320);for(let k=0;k<12;k++)circ(30,420+k*26,3,'#7a5a3c',0);
 for(let r=0;r<4;r++){const y=430+r*80,sc_=1+r*0.12;for(let k=-1;k<14;k++){const sx=k*100*sc_-r*30;path([[sx,y],[sx+80*sc_,y],[sx+84*sc_,y+60*sc_],[sx-4,y+60*sc_]],'#b3283a',4);path([[sx+6,y+34*sc_],[sx+74*sc_,y+34*sc_],[sx+78*sc_,y+60*sc_],[sx+2,y+60*sc_]],'#8c1a2a',3);circ(sx+40*sc_,y-6,4,'#e3c26b',2)}}
 // popcorn + blanket left behind
 path([[980,680],[1010,680],[1004,640],[986,640]],'#e74c3c',3);for(let k=0;k<5;k++)circ(986+k*5,636,5,'#f7f1d0',2);
 grime(90,0.08)});
