/* shared/life.js – reusable 2D life helpers (world coords, ctx x), copied out of ep.3 scenes.js on 2026-12-08 (ep.4 crashed: 'birds is not defined').
   Load in film.html after engine.js and BEFORE the episode bg.js/scenes.js. Old episodes (ep.1-3) keep their own copies. */
function birds(t,n=4,area=[0,60,1280,200]){x.lineWidth=3;x.strokeStyle='#2b2f35';for(let k=0;k<n;k++){const bx=area[0]+((hash(k)*area[2]+t*(30+hash(k+2)*25))%(area[2]+80))-40,by=area[1]+hash(k+5)*area[3]+Math.sin(t*1.5+k)*8,f=Math.sin(t*7+k*2)*6;
 x.beginPath();x.moveTo(bx-14,by-f);x.quadraticCurveTo(bx-6,by-6,bx,by);x.quadraticCurveTo(bx+6,by-6,bx+14,by-f);x.stroke()}}
function smoke(X,Y,t,str=1,col='235,235,230',h=420){for(let k=0;k<14;k++){const ph=((t*0.22+k/14)%1);const px=X+Math.sin(ph*5+k)*20*ph+ph*90,py=Y-ph*h,r=14+ph*70;
 x.fillStyle=`rgba(${col},${(1-ph)*0.5*str})`;x.beginPath();x.arc(px,py,r,0,7);x.fill()}}
function fire(X,Y,t,s=1){x.save();x.translate(X,Y);x.scale(s,s);line(-34,-4,30,-14,9,'#6e4b33');line(-30,-14,34,-2,9,'#5b4129');
 x.save();x.globalCompositeOperation='lighter';const g=x.createRadialGradient(0,-30,2,0,-30,110);g.addColorStop(0,'rgba(255,170,70,.55)');g.addColorStop(1,'rgba(255,170,70,0)');x.fillStyle=g;x.fillRect(-110,-140,220,220);x.restore();
 for(let k=0;k<4;k++){const f=1+0.18*Math.sin(t*15+k*2)+0.1*Math.sin(t*23+k),ox=(k-1.5)*11;x.beginPath();x.moveTo(ox-14,-8);x.quadraticCurveTo(ox-12,-40*f,ox,-62*f-(k%2)*12);x.quadraticCurveTo(ox+12,-40*f,ox+14,-8);x.closePath();x.fillStyle=k%2?'#ffcf5a':'#ff8a3d';x.fill();x.lineWidth=2.5;x.strokeStyle='#b5451d';x.stroke()}x.restore()}
function drip(X,Y,t,n=4,seed=0){for(let k=0;k<n;k++){const ph=((t*1.3+hash(k+seed))%1);x.fillStyle=`rgba(160,210,240,${0.9*(1-ph)})`;x.beginPath();x.arc(X+(hash(k+seed+3)-.5)*60,Y+ph*70,3.5,0,7);x.fill()}}
function bubbles(X,Y,t,n=6){for(let k=0;k<n;k++){const ph=((t*0.9+k/n)%1);x.strokeStyle=`rgba(230,245,255,${1-ph})`;x.lineWidth=2;x.beginPath();x.arc(X+Math.sin(t*3+k)*14,Y-ph*80,3+hash(k)*5,0,7);x.stroke()}}
function sparks(X,Y,t,n=8){for(let k=0;k<n;k++){const ph=((t*2.2+hash(k))%1),a=hash(k+4)*Math.PI*2;x.fillStyle=`rgba(255,230,120,${1-ph})`;x.fillRect(X+Math.cos(a)*ph*40,Y+Math.sin(a)*ph*40+ph*ph*30,3,3)}}
function flash(a){if(a<=0)return;O.setTransform(1,0,0,1,0,0);O.fillStyle=`rgba(230,240,255,${a})`;O.fillRect(0,0,1920,1080)}
