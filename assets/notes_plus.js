/* 舊結構網站的學習工具層：深色模式、記住位置、全站搜尋、畫重點與筆記、抽題練習。
   用法：<script defer src="…/notes_plus.js?v=雜湊" data-key="課程代號" data-off="不要的功能,以逗號分隔"></script>
   功能與鍵名照規則 14.12、14.14、14.15；資料只存在使用者自己的瀏覽器。 */
(function(){
var S=document.currentScript,KEY=S.getAttribute('data-key')||'notes',OFF=(S.getAttribute('data-off')||'').split(','),root=document.documentElement;
function on(f){return OFF.indexOf(f)<0}
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);return true}catch(e){return null}}
function J(k,d){try{return JSON.parse(ls(k)||'null')||d}catch(e){return d}}
function $$(s,r){return [].slice.call((r||document).querySelectorAll(s))}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
var PAGE=location.pathname.replace(/index\.html$/,'').replace(/^.*?\/(?=[^\/]*\/?$)/,'')||'index';
PAGE=location.pathname.split('/').slice(2).join('/').replace(/index\.html$/,'')||'index';
var title=(document.title||'').split('｜')[0];
var CSS='.katex{position:relative}.katex .katex-mathml{contain:strict}'+
':root[data-theme=dark]{filter:invert(.92) hue-rotate(180deg);background:#fff}'+
':root[data-theme=dark] img:not([src*=".svg"]),:root[data-theme=dark] video,:root[data-theme=dark] iframe,:root[data-theme=dark] .topbar,:root[data-theme=dark] .site-nav,:root[data-theme=dark] .course-switcher,:root[data-theme=dark] header.bar{filter:invert(1) hue-rotate(180deg)}'+
'.np-btn,.np-panel,.np-bar,.np-quiz,.np-toast{font-family:-apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans CJK TC","Microsoft JhengHei",sans-serif;box-sizing:border-box}'+
'.np-btn{position:fixed;left:18px;bottom:18px;z-index:58;padding:9px 14px;border:0;border-radius:20px;background:#0e1d30;color:#fff;font-size:13px;line-height:1.3;cursor:pointer;box-shadow:0 2px 10px #0003;margin:0;width:auto}'+
'.np-panel{position:fixed;left:18px;bottom:64px;z-index:70;width:min(420px,calc(100vw - 24px));max-height:min(72vh,620px);display:flex;flex-direction:column;background:#fff;color:#172033;border:1px solid #d3dde7;border-radius:12px;box-shadow:0 10px 34px #0003;font-size:14px;line-height:1.6}'+
'.np-panel[hidden],.np-bar[hidden],.np-quiz[hidden]{display:none}'+
'.np-tabs{display:flex;gap:4px;padding:8px;border-bottom:1px solid #e1e7ee;flex-wrap:wrap}'+
'.np-panel button,.np-quiz button,.np-bar button{font:inherit;font-size:13px;line-height:1.4;padding:7px 11px;border:1px solid #cdd7e2;border-radius:8px;background:#fff;color:#172033;cursor:pointer;margin:0;width:auto;min-height:0}'+
'.np-panel button[aria-selected=true],.np-quiz button.np-pri,.np-panel button.np-pri{background:#0e1d30;color:#fff;border-color:#0e1d30}'+
'.np-body{padding:12px;overflow:auto}.np-body p{margin:0 0 8px;font-size:14px;line-height:1.6}.np-body input[type=search],.np-body select,.np-body textarea{width:100%;max-width:none;box-sizing:border-box;font:inherit;font-size:16px;padding:8px 10px;border:1px solid #cdd7e2;border-radius:8px;margin:0 0 8px;background:#fff;color:#172033}'+
'.np-item{padding:8px 0;border-top:1px solid #eef2f6}.np-item a{color:#1d5f96;text-decoration:none;font-weight:600}.np-item small{display:block;color:#5a6878;font-size:12.5px;line-height:1.55}.np-row{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}'+
'.np-bar{position:absolute;z-index:80;display:flex;gap:5px;padding:6px;background:#0e1d30;border-radius:10px;box-shadow:0 6px 20px #0004}.np-bar button{padding:5px 9px}'+
'mark.np-y,mark.np-g,mark.np-p{color:inherit;padding:0 1px;border-radius:3px;cursor:pointer}mark.np-y{background:#ffe88a}mark.np-g{background:#bfeccb}mark.np-p{background:#ffcfe0}mark[data-note]{border-bottom:2px dotted #8a5a00}mark.np-find{background:#ffb84d;color:inherit}'+
'.np-toast{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:75;background:#0e1d30;color:#fff;padding:9px 14px;border-radius:20px;font-size:13px;box-shadow:0 4px 16px #0004;max-width:92vw}.np-toast button{font:inherit;margin-left:10px;padding:0;width:auto;border:0;background:none;color:#ffd98a;cursor:pointer}'+
'.np-quiz{position:fixed;inset:0;z-index:65;background:#f3f6f9;overflow:auto;padding:16px max(12px,calc((100vw - 900px)/2)) 90px}.np-qh{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:0 0 12px;font-size:14px;color:#172033}.np-qh b{flex:1;min-width:150px}.np-qslot{background:#fff;border-radius:12px;padding:14px;margin:0 0 12px;color:#172033}.np-qslot>*{display:block!important;margin-top:0}'+
'.np-ans{display:none}.np-ans.np-open{display:block}button.np-rev{font:inherit;font-size:14px;line-height:1.4;margin:10px 0;padding:8px 14px;border:1px solid #9fb0c2;border-radius:9px;background:#fff;color:#172033;cursor:pointer;width:auto}'+
'@media(max-width:650px){.np-btn{left:12px;bottom:12px}.np-panel{left:12px;bottom:56px}}'+
'@media print{:root[data-theme=dark]{filter:none!important}:root[data-theme=dark] img,:root[data-theme=dark] .topbar,:root[data-theme=dark] .site-nav,:root[data-theme=dark] .course-switcher,:root[data-theme=dark] header.bar{filter:none!important}.np-btn,.np-panel,.np-bar,.np-quiz,.np-toast,button.np-rev{display:none!important}.np-ans{display:block!important}mark.np-y,mark.np-g,mark.np-p{background:none;border:0}}';
var st=el('style');st.id='np-css';st.textContent=CSS;document.head.appendChild(st);
/* 深色模式：和新站共用 notes:theme */
function theme(t){root.setAttribute('data-theme',t)}
if(on('dark')){var sv=ls('notes:theme');theme(sv||(window.matchMedia&&matchMedia('(prefers-color-scheme:dark)').matches&&window.matchMedia('screen').matches?'dark':'light'))}
/* 題目來源：各站的題目結構不同，這裡統一成「節點＋怎麼打開解答」 */
function questions(){var out=[];
 function add(n,extra,label){out.push({n:n,x:extra||[],t:(label||n.textContent).replace(/\s+/g,' ').trim().slice(0,40),id:PAGE+'#'+(n.id||out.length)})}
 if(document.querySelector('.exbox'))$$('.exbox').forEach(function(b){var x=[],e=b.nextElementSibling;while(e&&(e.classList.contains('exans')||e.classList.contains('np-rev'))){x.push(e);e=e.nextElementSibling}var u=b.closest('.unit');add(b,x,(u&&u.querySelector('h2')?u.querySelector('h2').textContent:'練習'));out[out.length-1].id=PAGE+'#ex'+out.length});
 else if(document.querySelector('.answer-card'))$$('.answer-card').forEach(function(c){var h=c.querySelector('h2');add(c,[],h&&h.textContent)});
 else if(document.querySelector('.nt-q'))$$('.nt-q').forEach(function(c,i){add(c);out[out.length-1].id=PAGE+'#nt'+i});
 else if(document.querySelector('.exercise'))$$('.exercise').forEach(function(c){var h=c.querySelector('.ex-head');add(c,[],h&&h.textContent)});
 else if(document.querySelector('article.q'))$$('article.q').forEach(function(c){var h=c.querySelector('.q-text');add(c,[],h&&h.textContent)});
 return out}
/* 解答預設隱藏（規則第 0 部分 B.3）：補上沒有單題按鈕的舊站 */
function hideAnswers(){if(!on('hide'))return;
 function reveal(before,list,name){var b=el('button','np-rev','顯示'+name);b.type='button';b.setAttribute('aria-expanded','false');list.forEach(function(n){n.classList.add('np-ans')});
  b.onclick=function(){var o=b.getAttribute('aria-expanded')!=='true';b.setAttribute('aria-expanded',String(o));b.textContent=(o?'隱藏':'顯示')+name;list.forEach(function(n){n.classList.toggle('np-open',o)})};before.parentNode.insertBefore(b,before);return b}
 var made=[];
 $$('.exbox').forEach(function(b){var x=[],e=b.nextElementSibling;while(e&&e.classList.contains('exans')){x.push(e);e=e.nextElementSibling}if(x.length)made.push(reveal(x[0],x,'解答'))});
 $$('.answer-card').forEach(function(c){var a=c.querySelector('.say-answer');if(a)made.push(reveal(a,[a],'解答'))});
 var all=document.getElementById('toggle-spoken')||(document.querySelector('.exbox')&&document.getElementById('answers'));
 if(all&&made.length){var nb=all.cloneNode(false);nb.removeAttribute('aria-pressed');nb.textContent='顯示全部解答';all.replaceWith(nb);
  var any=function(){return made.some(function(b){return b.getAttribute('aria-expanded')==='true'})},sync=function(){nb.textContent=any()?'隱藏全部解答':'顯示全部解答'};
  nb.onclick=function(){var o=!any();made.forEach(function(b){if((b.getAttribute('aria-expanded')==='true')!==o)b.click()});sync()};made.forEach(function(b){b.addEventListener('click',sync)})}}
/* 重點與筆記 */
var HK=KEY+':hl',MAIN;
function hls(){return J(HK,{})}
function saveH(d){ls(HK,JSON.stringify(d))}
function textNodes(r){var w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT,{acceptNode:function(n){var p=n.parentElement;return !n.nodeValue||!p||p.closest('.katex,script,style,button,select,textarea,.np-panel,.np-quiz,.np-bar')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}}),a=[];while(w.nextNode())a.push(w.currentNode);return a}
function anchorOf(n){var e=n.nodeType===1?n:n.parentElement;while(e&&e!==document.body){if(e.id&&!/^np-/.test(e.id))return e;e=e.parentElement}return MAIN}
function paint(h){var box=h.a?document.getElementById(h.a):MAIN;if(!box)return false;var T=textNodes(box),full=T.map(function(n){return n.nodeValue}).join(''),at=full.indexOf(h.pre+h.text);
 if(at>=0)at+=h.pre.length;else at=full.indexOf(h.text);if(at<0)return false;var end=at+h.text.length,p=0;
 T.forEach(function(n){var s=p,e=p+n.nodeValue.length;p=e;if(e<=at||s>=end)return;var r=document.createRange();r.setStart(n,Math.max(0,at-s));r.setEnd(n,Math.min(n.nodeValue.length,end-s));if(!r.toString().trim())return;
  var m=el('mark','np-'+h.c);m.dataset.h=h.id;if(h.note){m.dataset.note='1';m.title=h.note}r.surroundContents(m)});return true}
function unpaint(id){$$('mark[data-h="'+id+'"]').forEach(function(m){var p=m.parentNode;while(m.firstChild)p.insertBefore(m.firstChild,m);p.removeChild(m);p.normalize()})}
var bar,range;
function highlight(){if(!on('hl'))return;bar=el('div','np-bar');bar.hidden=true;document.body.appendChild(bar);
 [['y','黃'],['g','綠'],['p','粉'],['n','加筆記']].forEach(function(c){var b=el('button','',c[1]);b.type='button';b.onmousedown=function(e){e.preventDefault()};b.onclick=function(){make(c[0])};bar.appendChild(b)});
 function make(c){if(!range)return;var a=anchorOf(range.commonAncestorContainer),note='';if(c==='n'){note=prompt('筆記內容')||'';if(!note)return;c='y'}
  var T=textNodes(a),full='',start=-1,end=-1;T.forEach(function(n){if(range.intersectsNode(n)){var s=n===range.startContainer?range.startOffset:0,e=n===range.endContainer?range.endOffset:n.nodeValue.length;if(e>s){if(start<0)start=full.length+s;end=full.length+e}}full+=n.nodeValue});
  if(start<0||!full.slice(start,end).trim())return;var d=hls(),h={id:Date.now().toString(36),text:full.slice(start,end),pre:full.slice(Math.max(0,start-30),start),a:a===MAIN?'':a.id,c:c,note:note,t:title,d:new Date().toISOString().slice(0,10)};
  (d[PAGE]=d[PAGE]||[]).push(h);saveH(d);getSelection().removeAllRanges();bar.hidden=true;paint(h)}
 document.addEventListener('selectionchange',function(){var s=getSelection();if(!s.rangeCount||s.isCollapsed||s.toString().trim().length<2||s.toString().length>1500){bar.hidden=true;return}
  var r=s.getRangeAt(0);if(!MAIN.contains(r.commonAncestorContainer)||(r.commonAncestorContainer.parentElement||document.body).closest('.np-panel')){bar.hidden=true;return}
  range=r.cloneRange();var b=r.getBoundingClientRect();bar.hidden=false;bar.style.left=Math.max(8,Math.min(b.left+scrollX,scrollX+root.clientWidth-bar.offsetWidth-8))+'px';bar.style.top=(b.bottom+scrollY+8)+'px'});
 document.addEventListener('click',function(e){var m=e.target.closest&&e.target.closest('mark[data-h]');if(m&&getSelection().isCollapsed)open('hl',m.dataset.h)});
 (hls()[PAGE]||[]).forEach(function(h){try{paint(h)}catch(e){}})}
/* 記住讀到哪裡 */
function position(){if(!on('pos'))return;var K=KEY+':pos',d=J(K,{}),t,p=d[PAGE];
 if(!location.hash&&p&&p.y>500){setTimeout(function(){var e=p.a&&document.getElementById(p.a);scrollTo(0,e?e.getBoundingClientRect().top+scrollY+p.o:p.y);toast('已回到上次讀到的地方','回到最上面',function(){scrollTo(0,0)})},350)}
 addEventListener('scroll',function(){clearTimeout(t);t=setTimeout(function(){if(quiz&&!quiz.hidden)return;var ids=$$('[id]',MAIN),a=null,lo=0,hi=ids.length;for(var i=0;i<ids.length;i++){var top=ids[i].getBoundingClientRect().top;if(top<=90&&ids[i].offsetHeight)a=ids[i];if(top>600)break}
  var q=J(K,{});q[PAGE]={y:Math.round(scrollY),a:a?a.id:'',o:a?Math.round(-a.getBoundingClientRect().top):0};ls(K,JSON.stringify(q))},1000)},{passive:true})}
function toast(m,b,f){$$('.np-toast').forEach(function(x){x.remove()});var t=el('div','np-toast',m);t.setAttribute('role','status');if(b){var x=el('button','',b);x.type='button';x.onclick=function(){f();t.remove()};t.appendChild(x)}document.body.appendChild(t);setTimeout(function(){t.remove()},6000)}
/* 搜尋：從選單列出的頁面抓內容；離線開檔案時只搜目前這一頁 */
var IDX;
function pages(){var s={};s[location.href.split('#')[0]]=title;$$('nav a[href],select option[value],main a[href]').forEach(function(a){var v=a.getAttribute('href')||a.value;if(!v||!/\.html(#|$)|\/$/.test(v)||/^https?:/.test(v)||/print-/.test(v))return;var u=new URL(v,location.href).href.split('#')[0];if(!s[u])s[u]=a.textContent.trim()});return s}
function blocks(doc,u){var m=doc.querySelector('main')||doc.body,out=[];$$('h1,h2,h3,h4,p,li,td',m).forEach(function(e){if(e.closest('.np-panel,.np-quiz'))return;var t=e.textContent.replace(/\s+/g,' ').trim();if(t.length<2)return;var c=e;while(c&&!c.id)c=c.parentElement;out.push([u,c?c.id:'',t])});return out}
function index(cb){if(IDX)return cb(IDX);var P=pages(),here=location.href.split('#')[0],us=Object.keys(P).filter(function(u){return u!==here});IDX=blocks(document,here);IDX.P=P;
 if(location.protocol==='file:'||!us.length)return cb(IDX);var n=us.length;us.forEach(function(u){fetch(u).then(function(r){return r.ok?r.text():''}).then(function(t){if(t){var d=new DOMParser().parseFromString(t,'text/html');P[u]=(d.title||P[u]).split('｜')[0];IDX.push.apply(IDX,blocks(d,u))}}).catch(function(){}).then(function(){if(!--n)cb(IDX)})})}
/* 抽題練習：把頁面上的題目搬進練習畫面，做完再放回原位 */
var quiz,run;
function startQuiz(n,only){var W=J(KEY+':weak-pick',{}),Q=questions().filter(function(q){return !only||W[q.id]});if(!Q.length){toast(only?'還沒有標記不會的題目':'這一頁沒有題目');return}
 for(var i=Q.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=Q[i];Q[i]=Q[j];Q[j]=t}
 run={q:n?Q.slice(0,n):Q,i:0,r:[]};if(!quiz){quiz=el('div','np-quiz');quiz.setAttribute('role','dialog');quiz.setAttribute('aria-label','抽題練習');MAIN.appendChild(quiz)}panel.hidden=true;quiz.hidden=false;document.body.style.overflow='hidden';show()}
function back(){if(!run||!run.h)return;run.h.forEach(function(p){p[0].replaceWith(p[1])});run.h=null}
function show(){back();quiz.textContent='';var h=el('div','np-qh'),end=el('button','','結束');end.type='button';end.onclick=close;
 if(run.i>=run.q.length){var ok=run.r.filter(Boolean).length;h.appendChild(el('b','','完成：會 '+ok+' 題，不會 '+(run.r.length-ok)+' 題'));h.appendChild(end);quiz.appendChild(h);var s=el('div','np-qslot'),l=run.q.filter(function(q,i){return !run.r[i]});s.appendChild(el('p','',l.length?'不會的題目已經記下來，可以用「只抽不會的」再練一次：':'這一輪全部都會。'));l.forEach(function(q){s.appendChild(el('p','','・'+q.t))});quiz.appendChild(s);return}
 var q=run.q[run.i];h.appendChild(el('b','','第 '+(run.i+1)+' 題，共 '+run.q.length+' 題'));h.appendChild(end);quiz.appendChild(h);var slot=el('div','np-qslot');run.h=[];
 var ns=[q.n];var e=q.n.nextElementSibling;while(e&&e.classList.contains('np-rev')||e&&q.x.indexOf(e)>=0){ns.push(e);e=e.nextElementSibling}
 ns.forEach(function(n){var c=document.createComment('np');n.replaceWith(c);run.h.push([c,n])});
 if(ns.length>1||!q.x.length){ns.forEach(function(n){if(n.classList.contains('np-ans')){var w=el('div');w.className='';slot.appendChild(n)}else slot.appendChild(n)})}
 quiz.appendChild(slot);var r=el('div','np-row');[['會',1],['不會',0]].forEach(function(o){var b=el('button',o[1]?'np-pri':'',o[0]+'，下一題');b.type='button';b.onclick=function(){var W=J(KEY+':weak-pick',{});if(o[1])delete W[q.id];else W[q.id]=1;ls(KEY+':weak-pick',JSON.stringify(W));run.r.push(o[1]);run.i++;show()};r.appendChild(b)});quiz.appendChild(r);quiz.scrollTop=0}
function close(){back();run=null;quiz.hidden=true;document.body.style.overflow=''}
/* 工具面板 */
var panel,btn,tab='';
function open(name,focus){panel.hidden=false;tab=name;$$('.np-tabs button',panel).forEach(function(b){if(b.dataset.t)b.setAttribute('aria-selected',String(b.dataset.t===name))});var B=panel.querySelector('.np-body');B.textContent='';
 if(name==='find'){var i=el('input');i.type='search';i.placeholder='搜尋所有頁面';i.setAttribute('aria-label','搜尋所有頁面');var o=el('div');B.appendChild(i);B.appendChild(o);i.focus();var t;i.oninput=function(){clearTimeout(t);t=setTimeout(function(){var q=i.value.trim().toLowerCase();o.textContent='';if(q.length<1)return;o.textContent='搜尋中…';index(function(X){if(i.value.trim().toLowerCase()!==q)return;o.textContent='';var n=0,seen={};X.some(function(r){var k=r[2].toLowerCase().indexOf(q);if(k<0||seen[r[0]+r[2]])return;seen[r[0]+r[2]]=1;var d=el('div','np-item'),a=el('a','',X.P[r[0]]||title);a.href=r[0]+(r[1]?'#'+r[1]:'');a.onclick=function(){panel.hidden=true};d.appendChild(a);d.appendChild(el('small','',(k>30?'…':'')+r[2].slice(Math.max(0,k-30),k+70)));o.appendChild(d);return ++n>=40});if(!n)o.textContent='找不到符合的內容。'})},250)}}
 if(name==='hl'){var D=hls(),n=0;B.appendChild(el('p','','選取文字就能畫重點或加筆記，只存在這台裝置。'));var R=el('div','np-row');
  var cp=el('button','','複製成文字');cp.type='button';cp.onclick=function(){var s=Object.keys(D).map(function(p){return D[p].map(function(h){return '【'+h.t+'】'+h.text+(h.note?'\n　筆記：'+h.note:'')}).join('\n')}).join('\n');navigator.clipboard?navigator.clipboard.writeText(s).then(function(){toast('已複製')},function(){prompt('請手動複製',s)}):prompt('請手動複製',s)};
  var ex=el('button','','匯出');ex.type='button';ex.onclick=function(){var a=el('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(D)],{type:'application/json'}));a.download=KEY+'-重點.json';a.click()};
  var im=el('button','','匯入');im.type='button';im.onclick=function(){var f=el('input');f.type='file';f.accept='.json';f.onchange=function(){f.files[0].text().then(function(t){var N;try{N=JSON.parse(t)}catch(e){toast('檔案格式不對');return}var c=0;Object.keys(N).forEach(function(p){if(!Array.isArray(N[p]))return;D[p]=D[p]||[];N[p].forEach(function(h){if(!h||typeof h.text!=='string'||!/^[a-z0-9]+$/.test(h.id||'')||!/^[ygp]$/.test(h.c)||D[p].some(function(x){return x.id===h.id}))return;D[p].push({id:h.id,text:h.text,pre:String(h.pre||''),a:String(h.a||''),c:h.c,note:String(h.note||''),t:String(h.t||''),d:String(h.d||'')});c++})});saveH(D);toast('匯入 '+c+' 筆，重新整理後顯示');open('hl')})};f.click()};
  [cp,ex,im].forEach(function(b){R.appendChild(b)});B.appendChild(R);
  Object.keys(D).sort(function(a){return a===PAGE?-1:1}).forEach(function(p){D[p].forEach(function(h){n++;var d=el('div','np-item');d.dataset.h=h.id;d.appendChild(el('small','',h.t+(p===PAGE?'（這一頁）':'')));d.appendChild(el('div','',h.text.slice(0,120)));if(h.note)d.appendChild(el('small','','筆記：'+h.note));var r=el('div','np-row');
   if(p===PAGE){var g=el('button','','前往');g.type='button';g.onclick=function(){var m=document.querySelector('mark[data-h="'+h.id+'"]');if(m){panel.hidden=true;m.scrollIntoView({block:'center'})}else toast('內容已更新，找不到原本的位置')};r.appendChild(g)}
   var e=el('button','','改筆記');e.type='button';e.onclick=function(){var v=prompt('筆記內容',h.note||'');if(v===null)return;h.note=v;saveH(D);if(p===PAGE){unpaint(h.id);paint(h)}open('hl')};var x=el('button','','刪除');x.type='button';x.onclick=function(){D[p]=D[p].filter(function(y){return y!==h});if(!D[p].length)delete D[p];saveH(D);unpaint(h.id);open('hl')};r.appendChild(e);r.appendChild(x);d.appendChild(r);B.appendChild(d)})});if(!n)B.appendChild(el('p','','還沒有重點。'));if(focus){var f=B.querySelector('[data-h="'+focus+'"]');if(f)f.scrollIntoView({block:'nearest'})}}
 if(name==='quiz'){var c=questions().length,w=J(KEY+':weak-pick',{}),wc=questions().filter(function(q){return w[q.id]}).length;B.appendChild(el('p','',c?'這一頁有 '+c+' 題。先自己回答，再打開解答，自己判斷會不會。':'這一頁沒有題目，請切到有題目的頁面。'));if(c){var r=el('div','np-row');[[5,'抽 5 題'],[10,'抽 10 題'],[20,'抽 20 題'],[0,'全部']].forEach(function(o){if(o[0]>=c)return;var b=el('button','',o[1]);b.type='button';b.onclick=function(){startQuiz(o[0])};r.appendChild(b)});var b=el('button','np-pri','只抽不會的（'+wc+'）');b.type='button';b.onclick=function(){startQuiz(0,true)};r.appendChild(b);B.appendChild(r)}}}
function ui(){btn=el('button','np-btn','學習工具');btn.type='button';btn.setAttribute('aria-expanded','false');panel=el('div','np-panel');panel.hidden=true;var T=el('div','np-tabs');
 [['find','搜尋'],['hl','重點與筆記'],['quiz','抽題練習']].forEach(function(t){if(!on(t[0]))return;var b=el('button','',t[1]);b.type='button';b.dataset.t=t[0];b.onclick=function(){open(t[0])};T.appendChild(b)});
 if(on('dark')){var d=el('button');d.type='button';var lab=function(){d.textContent=root.getAttribute('data-theme')==='dark'?'改成淺色':'改成深色'};lab();d.onclick=function(){var t=root.getAttribute('data-theme')==='dark'?'light':'dark';theme(t);ls('notes:theme',t);lab()};T.appendChild(d)}
 panel.appendChild(T);panel.appendChild(el('div','np-body'));document.body.appendChild(btn);document.body.appendChild(panel);
 btn.onclick=function(){if(panel.hidden){open(tab||(on('find')?'find':'hl'));btn.setAttribute('aria-expanded','true')}else{panel.hidden=true;btn.setAttribute('aria-expanded','false')}};
 document.addEventListener('keydown',function(e){if(e.key==='Escape'){if(quiz&&!quiz.hidden)close();else panel.hidden=true}})}
function go(){MAIN=document.querySelector('main')||document.body;hideAnswers();ui();highlight();position();window.notesPlus={questions:questions,close:close}}
if(document.readyState==='complete')setTimeout(go,60);else addEventListener('load',function(){setTimeout(go,60)});
})();
