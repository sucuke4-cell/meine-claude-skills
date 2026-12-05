// node shared/covers.cjs <episode> <ThumbName>   -> <ep>/TikTok_Cover_Part_n_von_N.jpg (from covers.html: window.COVERS=[[n,[lines],[cols]],...])
//                                                  + <ep>/Thumbnail_<ThumbName>.png (from thumb.html: thumb())   no web server needed (2026-12-05)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const [ep,name='Rook']=process.argv.slice(2);const ROOT=path.resolve(__dirname,'..');
(async()=>{const b=await chromium.launch();const errs=[];
 async function open(file){const p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>errs.push(file+': '+e.message));
  await p.route('http://localhost:8770/**',r=>{const f=path.join(ROOT,decodeURIComponent(new URL(r.request().url()).pathname));if(!fs.existsSync(f))return r.fulfill({status:404,body:''});r.fulfill({status:200,contentType:f.endsWith('.html')?'text/html':'application/javascript',body:fs.readFileSync(f)})});
  await p.goto(`http://localhost:8770/${ep}/${file}`);await p.waitForFunction('window.READY',null,{timeout:60000});return p}
 const save=(f,d)=>{fs.writeFileSync(path.join(ep,f),Buffer.from(d.split(',')[1],'base64'));console.log('wrote',f)};
 if(fs.existsSync(path.join(ep,'covers.html'))){const p=await open('covers.html');const C=await p.evaluate(()=>window.COVERS);
  for(const [n,lines,cols] of C)save(`TikTok_Cover_Part_${n}_von_${C.length}.jpg`,await p.evaluate(([n,l,c])=>cover(n,l,c),[n,lines,cols]))}
 if(fs.existsSync(path.join(ep,'thumb.html'))){const p=await open('thumb.html');save(`Thumbnail_${name}.png`,await p.evaluate(()=>thumb()))}
 console.log('PAGE ERRORS',errs);await b.close()})();
