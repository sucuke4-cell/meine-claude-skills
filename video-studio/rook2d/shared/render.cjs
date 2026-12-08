// node shared/render.cjs <episode> stills|full [part nparts]   (no server needed: files are served from disk via page.route)
// parallel: bash shared/render_par.sh <episode> 4  (renders 4 frame ranges at once, then joins them)
const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');const path=require('path');
const [ep,mode,partS,npS]=process.argv.slice(2);const part=partS==null?null:+partS,np=npS==null?1:+npS;
if(mode==='full'&&!process.env.SKIP_GATE&&!(part>0)){try{require('child_process').execFileSync('python3',[path.join(__dirname,'rook_gate.py'),ep],{stdio:'inherit'})}catch(e){console.error('ROOK GATE failed: fix the scenes (SKIP_GATE=1 only for old episodes)');process.exit(5)}}const dir=path.resolve(ep);const url=`http://localhost:8770/${ep}/film.html`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
 const errs=[];p.on('pageerror',e=>errs.push(e.message));
 // no web server needed: answer every localhost:8770 request straight from disk (2026-12-05)
 const ROOT=path.resolve(__dirname,'..');const MIME={'.html':'text/html','.js':'application/javascript','.json':'application/json','.png':'image/png','.jpg':'image/jpeg'};
 await p.route('http://localhost:8770/**',r=>{const f=path.join(ROOT,decodeURIComponent(new URL(r.request().url()).pathname));if(!f.startsWith(ROOT)||!fs.existsSync(f))return r.fulfill({status:404,body:''});r.fulfill({status:200,contentType:MIME[path.extname(f)]||'application/octet-stream',body:fs.readFileSync(f)})});
 await p.goto(url);await p.waitForFunction('window.READY');const total=await p.evaluate(()=>window.TOTAL);
 const grab=i=>p.evaluate(i=>{frame(i);return document.getElementById('out').toDataURL('image/jpeg',0.92)},i);
 if(mode==='stills'){const tl=JSON.parse(fs.readFileSync(path.join(dir,'timeline.json')));fs.mkdirSync(path.join(dir,'stills'),{recursive:true});let k=0;
  for(const s of tl.scenes)for(const l of s.lines)for(const dt of [-0.2,-0.05,0.05])await p.evaluate(i=>frame(i),Math.max(0,Math.round((l.start+dt)*30))); // line changes: catch crashes the stills miss
  for(const s of tl.scenes)for(const l of s.lines){for(const f of [0.15,0.7]){const d=await grab(Math.round((l.start+l.dur*f)*30));fs.writeFileSync(path.join(dir,'stills',`s${String(k++).padStart(3,'0')}.jpg`),Buffer.from(d.split(',')[1],'base64'))}}}
 else{const N=Math.ceil(total*30);const i0=part==null?0:Math.floor(N*part/np),i1=part==null?N:Math.floor(N*(part+1)/np);const outF=path.join(dir,part==null?'video_only.mp4':`video_part_${part}.mp4`);
  const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',outF]);
  for(let i=i0;i<i1;i++){const d=await grab(i);if(!ff.stdin.write(Buffer.from(d.split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r));if(i%900===0)console.log('frame',i,'/',N,'part',part)}
  ff.stdin.end();await new Promise(r=>ff.on('close',r))}
 const qa=await p.evaluate(()=>window.QA);const uniq=[...new Set(qa.map(q=>q.replace(/t=[\d.]+/,'')))];
 console.log('PAGE ERRORS',errs.length,errs.slice(0,5));console.log('QA warnings',qa.length,'unique',uniq.length);uniq.slice(0,40).forEach(q=>console.log('  QA',q));await b.close()})();
