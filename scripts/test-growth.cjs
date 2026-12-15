// Run from the website root with Playwright on NODE_PATH. Intercept all requests.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs');
const catalog=require('../listings.json').listings;
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.ADG_BROWSER||undefined});
 try{
 const p=await browser.newPage({viewport:{width:390,height:844},serviceWorkers:'block'});
 const origin='https://adg.invalid/';
 const errors=[];p.on('pageerror',err=>errors.push(err.message));
 await p.route('**/*',r=>{
   const url=new URL(r.request().url()),file='.'+url.pathname;
   if(r.request().method()!=='GET')throw Error('No submissions allowed');
   if(url.origin!=='https://adg.invalid'||!fs.existsSync(file)||!fs.statSync(file).isFile())return r.abort();
   return r.fulfill({path:file});
 });
 await p.goto(origin+'search.html');
 const active=catalog.filter(x=>['Active','Coming Soon'].includes(x.status));
 await p.waitForSelector('#results article',{timeout:4000});
 assert.equal(await p.locator('#results article').count(),active.length);
 await p.fill('#filters [name=place]','No such place');assert.equal(await p.locator('#results article').count(),0);
 await p.click('#filters [type=reset]');await p.waitForSelector('#results article',{timeout:2000});
 await p.selectOption('#filters [name=status]','Pending');
 assert.equal(await p.locator('#results article').count(),catalog.filter(x=>['Pending','Under Contract'].includes(x.status)).length);
 for(const width of [390,1280]){
   await p.setViewportSize({width,height:844});
   await p.goto(origin+'property.html?mls='+active[0].mls+'&open=1&utm_campaign=test');
   await p.waitForSelector('#details a[download]',{timeout:3000});
   assert.equal(await p.inputValue('[name=mls]'),active[0].mls);
   assert.equal(await p.inputValue('[name=request]'),'Open house sign-in');
   assert.equal(await p.inputValue('[name=campaign]'),'test');
   assert.equal(await p.evaluate(()=>document.body.scrollWidth<=innerWidth),true);
   assert.equal(await p.locator('#details img[alt^="Scan"]').evaluate(img=>img.naturalWidth>0),true);
 }
 for(const mls of ['bogus',catalog.find(x=>x.status==='Sold').mls]){
   await p.goto(origin+'property.html?mls='+mls);await p.waitForFunction(()=>document.querySelector('#feedback').textContent!=='Loading listings…');
   assert.equal(await p.isVisible('#inquiry'),false);
 }
 for(const file of ['deal-list','index','contact','sell','home-value','communities/east-york']){
   await p.goto(origin+file+'.html');
   if(file!=='communities/east-york'){
     const f=p.locator('form[action^="https://formsubmit.co/"]');
     assert.equal(await f.count(),1);
     assert.equal(await f.locator('[name=inquiry_ref]').count(),1);
   }
   await p.evaluate(()=>document.querySelectorAll('script[type="application/ld+json"]').forEach(x=>JSON.parse(x.textContent)));
 }
 assert.deepEqual(errors,[]);
 console.log('Passed search, registration, QR image, stale status, form metadata, markup and viewport checks');
 }finally{await browser.close()}
})();
