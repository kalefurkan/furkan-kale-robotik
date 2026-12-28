(() => {
 const toggle=document.querySelector('.menu-toggle'),nav=document.querySelector('.nav');
 function close(){nav.classList.remove('is-open');toggle.setAttribute('aria-expanded','false')}
 toggle.addEventListener('click',()=>{const open=toggle.getAttribute('aria-expanded')!=='true';toggle.setAttribute('aria-expanded',String(open));nav.classList.toggle('is-open',open)});
 nav.addEventListener('click',e=>{if(e.target.closest('a'))close()});document.addEventListener('keydown',e=>{if(e.key==='Escape')close()});document.addEventListener('click',e=>{if(!e.target.closest('.top'))close()});
 const meta={'Dear Door':['dusunme','Refleks · Tuzaklı platform'],PyLearn:['','Python · Türkçe dersler'],'MakersHub Studio':['','Arduino · Devre · 3B tasarım'],Tilely:['dusunme','Okul öncesi · Mozaik'],'Kod Noktası':['kod','Kod okuma · Mantık'],Sandly:['dusunme','Serbest keşif · Kum sanatı'],Cubo:['blok','5–10 yaş · 3B bulmaca'],'Şekil Ustası':['dusunme','3–10 yaş · Tangram'],PythonWardens:['kod','Python · Strateji'],'Web Warden':['kod','HTML · CSS · PHP'],Kodlandia:['blok','Anaokulu – 7. sınıf'],Pathly:['blok','Okul öncesi · İlkokul'],'Monkey Route':['kod','Python · JavaScript'],'Çizgi Peşinde':['dusunme','Fare ve dokunmatik · Çizim'],'Tuş Atölyesi':['dusunme','Ortaokul · Klavye ve belge düzenleme']};
 document.querySelectorAll('#oyunlar .tool, #araclar .tool').forEach(c=>{const m=meta[c.querySelector('h3').textContent.trim()]||['','Deneyerek öğren'];c.dataset.category=m[0];const el=document.createElement('div');el.className='app-audience';el.textContent=m[1];c.querySelector('.app-title').after(el)});
 document.querySelectorAll('.app-filters').forEach(bar=>{const cards=[...bar.closest('section').querySelectorAll('.tool')],count=bar.querySelector('[data-app-filter="all"] span');if(count)count.textContent=cards.length;
  bar.addEventListener('click',e=>{const b=e.target.closest('[data-app-filter]');if(!b)return;const v=b.dataset.appFilter;bar.querySelectorAll('[data-app-filter]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));cards.forEach(c=>{c.hidden=v!=='all'&&c.dataset.category!==v;c.classList.remove('reveal-card');if(!c.hidden){void c.offsetWidth;c.classList.add('reveal-card')}})})});
 const observer=new IntersectionObserver(entries=>{entries.forEach(e=>{if(e.isIntersecting){nav.querySelectorAll('a').forEach(a=>a.classList.toggle('current',a.hash==='#'+e.target.id))}})},{rootMargin:'-15% 0px -65% 0px',threshold:0});document.querySelectorAll('main section[id]').forEach(s=>observer.observe(s));
})();
(() => {
 const root=document.documentElement,button=document.querySelector('.theme-toggle'),system=matchMedia('(prefers-color-scheme: dark)');
 const sync=()=>{const dark=root.dataset.theme==='dark';button.setAttribute('aria-pressed',String(dark));button.setAttribute('aria-label',dark?'Açık temaya geç':'Koyu temaya geç');button.querySelector('.theme-label').textContent=dark?'Açık':'Koyu'};
 button.addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('fk-theme',root.dataset.theme)}catch{}sync()});
 system.addEventListener('change',e=>{let saved;try{saved=localStorage.getItem('fk-theme')}catch{}if(!saved){root.dataset.theme=e.matches?'dark':'light';sync()}});sync();
})();
