
document.addEventListener('DOMContentLoaded',()=>{
 window.mathErrors=[];
 renderMathInElement(document.body,{delimiters:[{left:'$',right:'$',display:false},{left:'\\[',right:'\\]',display:true}],throwOnError:false,errorCallback:(m,e)=>mathErrors.push(m)});
 const selector=document.querySelector('#section-select');
 selector.addEventListener('change',()=>{location.hash=selector.value;});
 const sync=()=>{if(document.querySelector(location.hash||'#s01'))selector.value=location.hash.slice(1)||'s01';};
 window.addEventListener('hashchange',sync);sync();
 document.querySelector('#answers').addEventListener('click',e=>{let hidden=e.currentTarget.getAttribute('aria-pressed')!=='true';document.querySelectorAll('.exans').forEach(x=>x.classList.toggle('answer-hidden',hidden));e.currentTarget.setAttribute('aria-pressed',hidden);e.currentTarget.textContent=hidden?'顯示參考解答':'隱藏答案，自我測驗';});
 const normal=x=>{let t=1/(1+0.2316419*Math.abs(x));let p=1-Math.exp(-x*x/2)/Math.sqrt(2*Math.PI)*(0.319381530*t-0.356563782*t*t+1.781477937*t**3-1.821255978*t**4+1.330274429*t**5);return x>=0?p:1-p;};
 const update=()=>{let s=+document.querySelector('#spot-slider').value,d1=(Math.log(s/100)+.07)/.2,d2=d1-.2;document.querySelector('#spot-value').value=s;document.querySelector('#live-greeks').textContent=`買權價格 ${(s*normal(d1)-100*Math.exp(-.05)*normal(d2)).toFixed(4)}　｜　Delta ${normal(d1).toFixed(4)}　｜　Gamma ${(Math.exp(-d1*d1/2)/Math.sqrt(2*Math.PI)/(s*.2)).toFixed(5)}`;};
 document.querySelector('#spot-slider').addEventListener('input',update);update();
 window.notesReady=true;
});
