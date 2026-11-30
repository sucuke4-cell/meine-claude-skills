// node shared/render.cjs <episode> stills|full   (serve video-studio/rook2d on :8770 first)
const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');const path=require('path');
const [ep,mode]=process.argv.slice(2);
if(mode==='full'&&!process.env.SKIP_GATE){try{require('child_process').execFileSync('python3',[path.join(__dirname,'rook_gate.py'),ep],{stdio:'inherit'})}catch(e){console.error('ROOK GATE failed: fix the scenes (SKIP_GATE=1 only for old episodes)');process.exit(5)}}const dir=path.resolve(ep);const url=`http://localhost:8770/${ep}/film.html`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto(url);await p.waitForFunction('window.READY');const total=await p.evaluate(()=>window.TOTAL);
 const grab=i=>p.evaluate(i=>{frame(i);return document.getElementById('out').toDataURL('image/jpeg',0.92)},i);
 if(mode==='stills'){const tl=JSON.parse(fs.readFileSync(path.join(dir,'timeline.json')));fs.mkdirSync(path.join(dir,'stills'),{recursive:true});let k=0;
  for(const s of tl.scenes)for(const l of s.lines){for(const f of [0.15,0.7]){const d=await grab(Math.round((l.start+l.dur*f)*30));fs.writeFileSync(path.join(dir,'stills',`s${String(k++).padStart(3,'0')}.jpg`),Buffer.from(d.split(',')[1],'base64'))}}}
 else{const N=Math.ceil(total*30);const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',path.join(dir,'video_only.mp4')]);
  for(let i=0;i<N;i++){const d=await grab(i);if(!ff.stdin.write(Buffer.from(d.split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r));if(i%1500===0)console.log('frame',i,'/',N)}
  ff.stdin.end();await new Promise(r=>ff.on('close',r))}
 const qa=await p.evaluate(()=>window.QA);const uniq=[...new Set(qa.map(q=>q.replace(/t=[\d.]+/,'')))];
 console.log('PAGE ERRORS',errs.length,errs.slice(0,5));console.log('QA (facing) warnings',qa.length,qa.slice(0,8));await b.close()})();
