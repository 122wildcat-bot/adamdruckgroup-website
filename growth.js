(() => {
 const root=document.querySelector('#growth');
 const view=root.dataset.view, el=id=>document.getElementById(id);
 const query=new URLSearchParams(location.search);
 const status=el('feedback'),results=el('results'),detail=el('details'),form=el('request');
 const create=(tag,label,cls='')=>{const n=document.createElement(tag); n.textContent=label;n.className=cls;return n;};
 const amount=r=>r.status==='Sold'?r.soldPrice:r.price;
 const money=n=>Number(n)>0?Number(n).toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0}):'Price unavailable';
 const baths=r=>Number(r.bathsFull??r.baths??0)+Number(r.bathsHalf||0)*.5;
 const link=(title,url)=>{const a=create('a',title,'btn btn--ghost');a.href=url;return a;};
 const slugifyPart=value=>String(value||'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
 const listingBaseSlug=r=>{
   const parts=[r.address,r.city,r.state,r.zip].map(slugifyPart).filter(Boolean);
   return parts.join('-')||slugifyPart(r.mls||'listing');
 };
 const listingSlugs=rows=>{
   const bases=new Map();
   rows.forEach(r=>{
     const mls=String(r.mls||'').trim();
     if(!mls)return;
     const base=listingBaseSlug(r);
     if(!bases.has(base))bases.set(base,[]);
     bases.get(base).push(mls);
   });
   const mapping={}, used=new Set();
   rows.forEach(r=>{
     const mls=String(r.mls||'').trim();
     if(!mls)return;
     const base=listingBaseSlug(r);
     let slug=base;
     if((bases.get(base)||[]).length>1){
       const suffix=slugifyPart(mls);
       slug=suffix?`${base}-${suffix}`:base;
     }
     if(used.has(slug)){
       const suffix=slugifyPart(mls)||'listing';
       slug=`${base}-${suffix}`;
       let n=2;
       while(used.has(slug)){slug=`${base}-${suffix}-${n}`;n+=1;}
     }
     used.add(slug);
     mapping[mls]=slug;
   });
   return mapping;
 };
 let slugMap={};
 const path=r=>{
   const slug=slugMap[r.mls];
   return slug?('/listings/'+slug+'.html'):('/property.html?mls='+encodeURIComponent(r.mls));
 };
 const address=r=>[r.address,r.city,r.state,r.zip].filter(Boolean).join(', ');
 const facts=r=>[r.status,money(amount(r)),r.propertyType,r.beds!=null?r.beds+' beds':'',r.bathsFull!=null||r.baths!=null?baths(r)+' baths':'',r.sqft?Number(r.sqft).toLocaleString()+' sq ft':''].filter(Boolean).join(' · ');
 function photo(r,src){
   if(r.photoAllowed!==true || typeof src!=='string'||!src.trim())return;
   const url=new URL(src.charAt(0)==='/'?src:('/'+src.replace(/^\.\//,'')),location.origin);
   if(url.protocol!=='https:' && url.origin!==location.origin)return;
   const picture=document.createElement('picture');
   const stem=url.pathname.replace(/\.(jpe?g)$/i,'');
   const source=document.createElement('source');
   source.type='image/webp';
   source.srcset=stem+'-480.webp 480w, '+stem+'-800.webp 800w, '+stem+'.webp 1280w';
   source.sizes='(max-width: 640px) 92vw, 360px';
   const im=new Image();im.src=url.href;im.alt=r.imageAlt||address(r);im.loading='lazy';im.decoding='async';im.width=1280;im.height=854;im.referrerPolicy='no-referrer';
   picture.append(source,im);
   return picture;
 }
 function identify(r){
   if(!r)return;
   form.elements.mls.value=r.mls;
   document.title=address(r)+' | Adam Druck Group';
   document.querySelector('h1').textContent=address(r);
   document.querySelector('link[rel=canonical]').href='https://adamdruckgroup.com'+path(r);
   detail.append(create('h2',facts(r)));
   const gallery=create('div','','photos');
   for(const src of new Set([r.image,...(Array.isArray(r.gallery)?r.gallery:[])])){
     const im=photo(r,src);if(im)gallery.append(im);
   }
   detail.append(gallery);
   if(Array.isArray(r.agents)&&r.agents.length)detail.append(create('p','ADG · '+r.agents.join(', ')));
   if(r.brokerage)detail.append(create('p',r.brokerage));
   if(r.url && /^https:\/\//i.test(r.url))detail.append(link('Listing source',r.url));
   if(['Active','Coming Soon'].includes(r.status)){
     if(query.get('open')==='1')form.elements.request.value='Open house sign-in';
     el('inquiry').hidden=false;
     detail.append(link('Ask about this property','#request'));
   }else detail.append(create('p','This listing is no longer available for registration.'));
   if(typeof window.qrcode==='function'){
     const qr=qrcode(0,'M');qr.addData('https://adamdruckgroup.com'+path(r)+'&utm_source=flyer');qr.make();
     const img=new Image();img.src=qr.createDataURL(5,20);img.alt='Scan to open the listing';
     const download=link('Download flyer QR',img.src);download.download=r.mls+'.gif';
     detail.append(img,download);
   }
 }
 function search(rows,date){
   const filters=el('filters'),f=filters.elements;
   for(const type of [...new Set(rows.map(r=>r.propertyType).filter(Boolean))].sort())f.type.add(new Option(type,type));
   f.place.value=(query.get('place')||'').slice(0,80);
   function update(){
     const place=f.place.value.trim().toLowerCase(),state=f.status.value;
     const matches=rows.filter(r=>
       (state==='available'?['Active','Coming Soon'].includes(r.status):state==='Pending'?['Pending','Under Contract'].includes(r.status):r.status===state) &&
       (!place||[r.city,r.zip].some(x=>String(x||'').toLowerCase().includes(place))) &&
       (!f.type.value||f.type.value===r.propertyType) &&
       (!f.price.value||(amount(r)>0 && amount(r)<=Number(f.price.value))) &&
       (!f.beds.value||r.beds>=Number(f.beds.value)) && (!f.baths.value||baths(r)>=Number(f.baths.value)));
     form.elements.criteria.value=new URLSearchParams(new FormData(filters)).toString();
     results.replaceChildren();status.textContent=matches.length+' matching listings · Updated '+date;
     for(const r of matches){
       const card=create('article','','listing-card'),a=create('a','','listing-card__link');
       a.href=path(r);const im=photo(r,r.image);if(im){const media=create('div','','listing-card__media');media.append(im);a.append(media);}
       const body=create('div','','listing-card__body');
       body.append(create('h2',address(r),'listing-card__address'),create('p',facts(r)));
       a.append(body);card.append(a);results.append(card);
     }
   }
   filters.oninput=update;filters.onsubmit=e=>{e.preventDefault();update()};
   filters.onreset=()=>setTimeout(update,0);update();el('inquiry').hidden=false;
 }
 if(view==='investors'){status.textContent='';el('inquiry').hidden=false;return;}
 fetch('/listings.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(data=>{
   const rows=data.listings.filter(r=>/^[A-Z0-9-]{3,32}$/.test(r.mls||'')&&['Active','Coming Soon','Pending','Under Contract','Sold'].includes(r.status));
   slugMap=listingSlugs(rows);
   if(view==='search')return search(rows,data.updated);
   const matches=rows.filter(r=>r.mls===query.get('mls'));
   if(matches.length===1 && slugMap[matches[0].mls]){
     location.replace('/listings/'+slugMap[matches[0].mls]+'.html');
     return;
   }
   status.textContent=matches.length===1?'Updated '+data.updated:'Listing unavailable. Please contact the team or search current listings.';
   if(matches.length===1)identify(matches[0]);
 }).catch(()=>{status.textContent='Unable to load listings. Please try again or use full market search.'});
})();
