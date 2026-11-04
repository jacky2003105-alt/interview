// One-pass PDF export: every answer card becomes its own page (1280px wide, height fitted to the card).
// Fonts are embedded once for the whole document, so the file is far smaller than merging 144 single-page PDFs.
// Usage: PREVIEW_URL=http://127.0.0.1:8771/ CHROME_PATH=... node tools/export_pdf_single.cjs [print-interviews.html] [pdf/跨課程_面試擬答與解析.pdf]
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const path=require('path');
const root=path.resolve(__dirname,'..');
const base=process.env.PREVIEW_URL||'http://127.0.0.1:8771/';
const page=process.argv[2]||'print-interviews.html';
const out=path.resolve(root,process.argv[3]||'pdf/跨課程_面試擬答與解析.pdf');
(async()=>{
  const opts={headless:true};if(process.env.CHROME_PATH)opts.executablePath=process.env.CHROME_PATH;
  const b=await chromium.launch(opts);const p=await b.newPage({viewport:{width:1280,height:1000}});
  await p.goto(base+page);await p.waitForFunction(()=>window.interviewReady);
  await p.addStyleTag({content:`@font-face{font-family:NotesPDF;src:url('${base}shared/pdf-font.ttf')}body.print-mode{font:20px/1.85 NotesPDF,sans-serif;background:white!important;margin:0!important;padding:0!important}.print-mode .site-nav,.print-mode .study-footer{display:none!important}.print-mode .card-heading h2{font-size:29px}.print-mode .card-heading{padding:30px 44px 20px}.print-mode .say-answer{padding:22px 44px;border:0;font-size:20px}.print-mode .reasoning{font-size:19px}.print-mode .answer-card details{padding:0 44px 30px}.print-mode .full-body{padding:10px 44px 30px;font-size:20px}.print-mode .katex .text,.print-mode .katex .text *{font-family:NotesPDF,sans-serif!important}.print-mode .answer-card{border:0;margin:0!important;box-shadow:none!important;border-radius:0!important}.print-mode .answer-card table{font-size:18px}.print-mode .question-number{font-size:15px}.print-mode .answer-label{font-size:15px}.print-mode .study-main{padding:0!important;width:1280px!important;max-width:none!important;margin:0!important}`});
  await p.evaluate(()=>{document.body.classList.add('print-mode');document.querySelectorAll('details').forEach(d=>d.open=true);document.querySelectorAll('a').forEach(a=>{if(!a.getAttribute('href')?.startsWith('http'))a.removeAttribute('href');});});
  await p.evaluate(()=>document.fonts.ready);await p.emulateMedia({media:'screen'});
  const over=await p.locator('.katex-display').evaluateAll(xs=>xs.filter(x=>x.scrollWidth>x.clientWidth+2).map(x=>x.textContent.slice(0,60)));
  if(over.length)throw Error('math overflow: '+over.join(' | '));
  const n=await p.evaluate(()=>{const cards=[...document.querySelectorAll('.answer-card')];let css='';
    cards.forEach((c,i)=>{const h=Math.ceil(c.getBoundingClientRect().height)+6;css+=`@page p${i}{size:1280px ${h}px;margin:0}`;c.style.page='p'+i;c.style.breakAfter='page';});
    const s=document.createElement('style');s.textContent=css;document.head.appendChild(s);return cards.length;});
  await p.pdf({path:out,preferCSSPageSize:true,printBackground:true});
  console.log('wrote',out,n,'cards');await b.close();
})();
