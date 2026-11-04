from pathlib import Path
import os,json
from pypdf import PdfReader, PdfWriter
root=Path(__file__).resolve().parents[1]
tmp=Path(os.environ.get('PDF_TMP','/tmp/interview-pdf-pages'))
for name,target in [('answers',root/'pdf/跨課程_面試擬答與解析.pdf'),('insurance',root/'insurance/pdf/IFRS17_ICS_整合筆記.pdf')]:
    if os.environ.get('ANSWERS_ONLY')=='1' and name!='answers':continue
    writer=PdfWriter()
    # Match the website course sequence, not alphabetical file ordering.
    order=json.loads((root/'content/reading-order.json').read_text())
    files=([tmp/name/f'{c}-q{n:02}.pdf' for c,nums in order.items() for n in nums] if name=='answers' else sorted((tmp/name).glob('s*.pdf')))
    assert len(files)==(sum(map(len,order.values())) if name=='answers' else 31),(name,len(files))
    for p in files:
        r=PdfReader(p)
        assert len(r.pages)==1,(p,len(r.pages))
        writer.add_page(r.pages[0])
    writer.add_metadata({'/Title':'跨課程面試擬答與解析' if name=='answers' else 'IFRS 17 與 TW-ICS 整合筆記','/Author':'面試學習筆記'})
    target.parent.mkdir(exist_ok=True,parents=True)
    with target.open('wb') as f:writer.write(f)
    print(target, len(writer.pages))
