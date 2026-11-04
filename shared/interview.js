document.addEventListener('DOMContentLoaded',()=>{
 const nav=document.querySelector('.site-nav');
 if(nav){const resize=()=>document.documentElement.style.setProperty('--coursebar-height',Math.ceil(nav.getBoundingClientRect().height)+'px');resize();new ResizeObserver(resize).observe(nav);}
 document.querySelector('#course-select')?.addEventListener('change',e=>{location.href=e.target.value;});
 const cards=[...document.querySelectorAll('.answer-card')];
 const picker=document.querySelector('#question-select');
 const show=id=>{cards.forEach(c=>c.hidden=id!=='all'&&c.id!==id);if(picker)picker.value=id;};
 picker?.addEventListener('change',e=>{const id=e.target.value;show(id);history.replaceState(null,'',id==='all'?location.pathname:('#'+id));(id==='all'?document.querySelector('.study-main'):document.getElementById(id))?.scrollIntoView({behavior:'instant'});});
 const sync=()=>{const id=decodeURIComponent(location.hash.slice(1));if(cards.some(c=>c.id===id)){show(id);setTimeout(()=>document.getElementById(id)?.scrollIntoView({behavior:'instant'}),0);}else if(!id)show('all');};
 window.addEventListener('hashchange',sync);sync();
 document.querySelector('#toggle-reasoning')?.addEventListener('click',e=>{const open=e.currentTarget.getAttribute('aria-pressed')!=='true';cards.forEach(c=>c.querySelector('details')?.toggleAttribute('open',open));e.currentTarget.setAttribute('aria-pressed',String(open));e.currentTarget.textContent=open?'收合推理與例子':'展開推理與例子';});
 document.querySelector('#toggle-spoken')?.addEventListener('click',e=>{const hide=document.body.classList.toggle('hide-spoken');e.currentTarget.setAttribute('aria-pressed',String(hide));e.currentTarget.textContent=hide?'顯示擬答':'隱藏擬答';});
 if(document.body.classList.contains('interview-page')){window.mathErrors=[];renderMathInElement(document.body,{delimiters:[{left:'\\[',right:'\\]',display:true},{left:'$',right:'$',display:false}],throwOnError:false,errorCallback:m=>window.mathErrors.push(m),strict:'ignore'});document.querySelectorAll('table').forEach(t=>{if(!t.parentElement.classList.contains('table-scroll')){const wrap=document.createElement('div');wrap.className='table-scroll';t.before(wrap);wrap.append(t);}});}
 // 名詞提示：滑過或點一下顯示定義；再點一次、點旁邊或按 Esc 關閉
 const gd=document.getElementById('glossary-data');
 if(gd){const G=JSON.parse(gd.textContent);let pop=null,cur=null,hideT=null;
  const esc=s=>s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
  const close=()=>{if(pop){pop.remove();pop=null;}if(cur){cur.classList.remove('on');cur=null;}};
  const open=el=>{const e=G[el.dataset.t];if(!e)return;close();cur=el;el.classList.add('on');pop=document.createElement('div');pop.className='term-pop';pop.setAttribute('role','tooltip');
   pop.innerHTML='<b>'+esc(e.n)+'</b>'+esc(e.w)+'<span class="why">為什麼用：'+esc(e.y)+'</span>'+(e.e?'<span class="eg">例：'+esc(e.e)+'</span>':'')+(e.s?'<a href="'+e.s+'">完整說明 →</a>':'');
   document.body.appendChild(pop);const r=el.getBoundingClientRect(),w=pop.offsetWidth;let x=r.left+window.scrollX;x=Math.max(8,Math.min(x,window.scrollX+document.documentElement.clientWidth-w-8));let y=r.bottom+window.scrollY+6;
   if(r.bottom+pop.offsetHeight+12>window.innerHeight&&r.top>pop.offsetHeight+12)y=r.top+window.scrollY-pop.offsetHeight-6;pop.style.left=x+'px';pop.style.top=y+'px';
   pop.addEventListener('mouseenter',()=>clearTimeout(hideT));pop.addEventListener('mouseleave',()=>{hideT=setTimeout(close,250);});};
  const hover=matchMedia('(hover:hover)').matches;
  document.querySelectorAll('.term').forEach(el=>{
   if(hover){el.addEventListener('mouseenter',()=>{clearTimeout(hideT);open(el);});el.addEventListener('mouseleave',()=>{hideT=setTimeout(close,250);});}
   el.addEventListener('click',ev=>{ev.stopPropagation();if(cur===el&&!hover)close();else open(el);});
   el.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();open(el);}});
  });
  document.addEventListener('click',ev=>{if(pop&&!pop.contains(ev.target))close();});
  document.addEventListener('keydown',ev=>{if(ev.key==='Escape')close();});
  window.addEventListener('resize',close);}
 window.interviewReady=true;
});
