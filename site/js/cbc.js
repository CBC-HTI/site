/* Nov 24: Cloudflare Turnstile (anti-robot) loads only on pages with a form widget */
if(document.querySelector('.cf-turnstile')){const s=document.createElement('script');s.src='https://challenges.cloudflare.com/turnstile/v0/api.js';s.async=true;s.defer=true;document.head.appendChild(s)}
(()=>{
const b=document.querySelector('.burger'),n=document.getElementById('nav');
if(b)b.addEventListener('click',()=>{const o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)});
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
// reveal: timeline stops, blocks, generic .rv
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.2});
document.querySelectorAll('.st,.rv,.blk').forEach(x=>reduce?x.classList.add('in'):io.observe(x));
// count-up figures
const fmt=v=>v.toLocaleString(document.documentElement.lang==='en'?'en-US':'fr-FR').replace(/ | /g,' ');
const io2=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;io2.unobserve(e.target);const el=e.target,N=+el.dataset.n,s=el.dataset.s||'';if(reduce){el.textContent=fmt(N)+s;return}const t0=performance.now();const step=t=>{const p=Math.min(1,(t-t0)/1400),v=Math.round(N*(1-Math.pow(1-p,3)));el.textContent=fmt(v)+s;if(p<1)requestAnimationFrame(step)};requestAnimationFrame(step)}),{threshold:.6});
document.querySelectorAll('[data-n]').forEach(x=>io2.observe(x));
// video: YouTube loads only when someone presses play
document.querySelectorAll('.vid').forEach(v=>v.addEventListener('click',()=>{if(v.querySelector('iframe'))return;const f=document.createElement('iframe');f.src=v.dataset.embed;f.title=v.dataset.title;f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';v.appendChild(f)}));
// contact form (Oct 28): sends to /api/contact (_worker.js), which e-mails CBC
const f=document.querySelector('.form:not(.job-form) form');
if(f){const msg=f.querySelector('.msg'),btn=f.querySelector('button[type=submit]'),t0=Date.now();
  const L=document.documentElement.lang,T=({en:['Sending…','Thank you! Your message has been sent. We will get back to you shortly.','Sending did not work. Please try again or write to info@cbc.ht.','Sending did not work. Check your connection or write to info@cbc.ht.'],
    ht:['N ap voye…','Mèsi! Mesaj ou a byen pati. N ap reponn ou byento.','Mesaj la pa pati. Eseye ankò oswa ekri info@cbc.ht.','Mesaj la pa pati. Tcheke koneksyon ou oswa ekri info@cbc.ht.']})[L]
    ||['Envoi en cours…','Merci ! Votre message a bien été envoyé. Nous vous répondrons rapidement.',"L'envoi n'a pas fonctionné. Réessayez ou écrivez à info@cbc.ht.","L'envoi n'a pas fonctionné. Vérifiez votre connexion ou écrivez à info@cbc.ht."];
  const say=(t,bad)=>{msg.textContent=t;msg.className='msg '+(bad?'bad':'good')};
  f.addEventListener('submit',async e=>{e.preventDefault();if(!f.reportValidity())return;
    const d=new FormData(f);d.append('ms',String(Date.now()-t0));btn.disabled=true;say(T[0]);
    try{const r=await fetch(f.action,{method:'POST',body:d});const j=await r.json().catch(()=>({}));
      if(r.ok&&j.ok){f.reset();say(T[1])}
      else say((L==='fr'&&j.error)||T[2],1)}
    catch(_){say(T[3],1)}
    if(window.turnstile)try{turnstile.reset()}catch(_){};btn.disabled=false})}
})();
/* v5.2 dropdowns: chevron toggles (touch + keyboard), Esc and outside click close */
document.querySelectorAll('.dd-t').forEach(t=>t.addEventListener('click',e=>{e.stopPropagation();const d=t.parentElement,o=!d.classList.contains('open');document.querySelectorAll('.dd.open').forEach(x=>{x.classList.remove('open');x.querySelector('.dd-t').setAttribute('aria-expanded','false')});d.classList.toggle('open',o);t.setAttribute('aria-expanded',o)}));
document.addEventListener('click',e=>{if(!e.target.closest('.dd'))document.querySelectorAll('.dd.open').forEach(x=>{x.classList.remove('open');x.querySelector('.dd-t').setAttribute('aria-expanded','false')})});
document.addEventListener('keydown',e=>{if(e.key==='Escape')document.querySelectorAll('.dd.open').forEach(x=>{x.classList.remove('open');x.querySelector('.dd-t').setAttribute('aria-expanded','false')})});
document.querySelectorAll('nav.main a').forEach(a=>a.addEventListener('click',()=>{const n=document.getElementById('nav'),b=document.querySelector('.burger');if(n)n.classList.remove('open');if(b)b.setAttribute('aria-expanded','false')}));

/* Oct 26: job application form (Offre d'emploi). Sends to /api/candidature (_worker.js), which e-mails HR with the CV attached. */
(()=>{const f=document.querySelector('.job-form form');if(!f)return;
const msg=f.querySelector('.msg'),btn=f.querySelector('button[type=submit]'),t0=Date.now(),MAX=5*1024*1024,OK=/\.(pdf|docx?)$/i;
const say=(t,bad)=>{msg.textContent=t;msg.className='msg '+(bad?'bad':'good')};
const L=document.documentElement.lang,T=({en:[': please send a PDF or Word file.',' is larger than 5 MB.','Sending…','Thank you! Your application has been sent. Our human resources team will contact you.','Sending did not work. Please try again or write to ressourceshumaines@cbc.ht.','Sending did not work. Check your connection or write to ressourceshumaines@cbc.ht.'],
  ht:[': voye yon fichye PDF oswa Word.',' depase 5 Mo.','N ap voye…','Mèsi! Kandidati ou a byen pati. Ekip resous imèn nou an ap kontakte ou.','Kandidati a pa pati. Eseye ankò oswa ekri ressourceshumaines@cbc.ht.','Kandidati a pa pati. Tcheke koneksyon ou oswa ekri ressourceshumaines@cbc.ht.']})[L]
  ||[' : envoyez un fichier PDF ou Word.',' dépasse 5 Mo.','Envoi en cours…','Merci ! Votre candidature a bien été envoyée. Notre équipe des ressources humaines vous contactera.',"L'envoi n'a pas fonctionné. Réessayez ou écrivez à ressourceshumaines@cbc.ht.","L'envoi n'a pas fonctionné. Vérifiez votre connexion ou écrivez à ressourceshumaines@cbc.ht."];
f.addEventListener('submit',async e=>{e.preventDefault();
  if(!f.reportValidity())return;
  for(const id of ['c-cv','c-lm']){const x=f.querySelector('#'+id).files[0];if(!x)continue;
    if(!OK.test(x.name)){say('« '+x.name+' »'+T[0],1);return}
    if(x.size>MAX){say('« '+x.name+' »'+T[1],1);return}}
  const d=new FormData(f);d.append('ms',String(Date.now()-t0));
  btn.disabled=true;say(T[2]);
  try{const r=await fetch(f.action,{method:'POST',body:d});const j=await r.json().catch(()=>({}));
    if(r.ok&&j.ok){f.reset();say(T[3])}
    else say((L==='fr'&&j.error)||T[4],1)}
  catch(_){say(T[5],1)}
  if(window.turnstile)try{turnstile.reset()}catch(_){};btn.disabled=false});
})();
