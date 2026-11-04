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
 window.interviewReady=true;
});
