const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
(async()=>{const S=JSON.parse(fs.readFileSync('specs.json'));const f=process.argv[2]?new RegExp(process.argv[2]):/./;
const srv=http.createServer((q,r)=>{const p=path.join(__dirname,path.basename(q.url));r.setHeader('content-type',p.endsWith('.js')?'text/javascript':'text/html');fs.createReadStream(p).pipe(r)}).listen(0);const port=srv.address().port;
const jobs=[];for(const s of S)for(const v of ['assembled','exploded','section'])if(f.test(s.dir+'/'+s.ref+'_'+v))jobs.push([s,v]);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
await Promise.all([0,1,2,3].map(async()=>{const c=await b.newContext({viewport:{width:1200,height:800},deviceScaleFactor:2});const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(`http://localhost:${port}/page.html`);await p.waitForFunction('window.ready');
while(jobs.length){const [s,v]=jobs.shift();try{await p.evaluate(([s,v])=>go(s,v),[s,v]);fs.mkdirSync('out/'+s.dir,{recursive:true});await p.screenshot({path:`out/${s.dir}/${s.ref}_${v}.png`,timeout:90000})}catch(e){console.log(s.dir,s.ref,v,e.message.split('\n')[0])}}}));
await b.close();srv.close()})()
