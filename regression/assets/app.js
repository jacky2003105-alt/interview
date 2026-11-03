
document.addEventListener('DOMContentLoaded',()=>{
 window.mathErrors=[];
 renderMathInElement(document.body,{delimiters:[{left:'$',right:'$',display:false},{left:'\\[',right:'\\]',display:true}],throwOnError:false,errorCallback:(m,e)=>mathErrors.push(m)});
 const selector=document.querySelector('#section-select');
 selector.addEventListener('change',()=>{location.hash=selector.value;});
 const sync=()=>{if(document.querySelector(location.hash||'#s01'))selector.value=location.hash.slice(1)||'s01';};
 window.addEventListener('hashchange',sync);sync();
 document.querySelector('#answers').addEventListener('click',e=>{let hidden=e.currentTarget.getAttribute('aria-pressed')!=='true';document.querySelectorAll('.exans').forEach(x=>x.classList.toggle('answer-hidden',hidden));e.currentTarget.setAttribute('aria-pressed',hidden);e.currentTarget.textContent=hidden?'顯示參考解答':'隱藏答案，自我測驗';});
 const update=()=>{
  const phi=+document.querySelector('#phi-slider').value/100;
  document.querySelector('#phi-value').value=phi.toFixed(2);
  const svg=document.querySelector('#acf-plot');
  let g='<line x1="45" y1="125" x2="730" y2="125" stroke="#82928a"/><text x="5" y="30">1</text><text x="5" y="130">0</text><text x="5" y="230">−1</text>';
  for(let h=0;h<=15;h++){const x=55+h*44,y=125-100*phi**h;g+=`<line x1="${x}" y1="125" x2="${x}" y2="${y}" stroke="#24775c" stroke-width="3"/><circle cx="${x}" cy="${y}" r="4" fill="#24775c"/><text x="${x-5}" y="250" font-size="13">${h}</text>`;}svg.innerHTML=g;
  document.querySelector('#live-ar').textContent=`長期變異 ${(1/(1-phi*phi)).toFixed(4)}；一步預測誤差變異 1；兩步 ${(1+phi*phi).toFixed(4)}；第五期衝擊剩餘 ${(phi**5).toFixed(4)}。${phi<0?'負係數使影響正負交替，仍可平穩。':'係數越接近1，衝擊越持久；沒有把單根納入平穩公式。'}`;
 };
 document.querySelector('#phi-slider').addEventListener('input',update);update();
 window.notesReady=true;
});
