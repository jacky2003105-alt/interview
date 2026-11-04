#!/usr/bin/env python3
"""Build local, offline interview pages. Run after editing content/*.md. Requires markdown."""
from pathlib import Path
import re,html,json
import markdown
ROOT=Path(__file__).resolve().parents[1]
COURSES={'regression':'回歸與時間數列','derivatives':'衍生性金融商品','risk':'風險管理','insurance':'IFRS 17／保險經營'}

ORDERS=json.loads((ROOT/'content/reading-order.json').read_text())

def render(s):
    tokens=[]
    def stash(m):
        raw=m.group(0)
        if raw.startswith('$$'): raw='\\['+raw[2:-2]+'\\]'
        tokens.append(html.escape(raw));return f'MATHTOKEN{len(tokens)-1}END'
    s=re.sub(r'\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]|\$[^$\n]+\$',stash,s)
    out=markdown.markdown(s,extensions=['tables','sane_lists'])
    for i,t in enumerate(tokens):out=out.replace(f'MATHTOKEN{i}END',t)
    return out

def nav(course,mode='interview',home=False):
    pre='' if home else '../'
    options=('<option value="index.html" selected>選擇想讀的課程</option>' if home else '')+''.join(f'<option value="{pre}{c}/{"index" if mode=="notes" else "interview"}.html"'+(' selected' if c==course else '')+f'>{t}</option>' for c,t in COURSES.items())
    links='' if home else '<div class="mode-links">'+''.join(f'<a href="{f}.html"'+(' aria-current="page"' if m==mode else '')+f'>{label}</a>' for m,f,label in [('interview','interview','面試速讀'),('notes','index','完整筆記')])+'</div>'
    return f'<nav class="site-nav" aria-label="課程與閱讀模式"><a class="brand" href="{pre}index.html">面試學習筆記</a><a href="{pre}question-bank.html">題庫導覽</a><label for="course-select">課程<select id="course-select">{options}</select></label>{links}</nav>'

def shell(title,body,course=None,mode='interview',home=False):
    pre='' if home else '../'
    return f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><title>{html.escape(title)}｜面試學習筆記</title><link rel="stylesheet" href="{pre}shared/interview.css"><link rel="stylesheet" href="{pre}derivatives/assets/katex/katex.min.css"><script defer src="{pre}derivatives/assets/katex/katex.min.js"></script><script defer src="{pre}derivatives/assets/katex/auto-render.min.js"></script><script defer src="{pre}shared/interview.js"></script></head><body class="interview-page">{nav(course,mode,home)}{body}<footer class="study-footer">參考擬答與教學試算。實際經歷請依自己完成的課程或專案回答。制度與時事查核日：2026/11/04。</footer></body></html>'''

def parse(course):
    s=(ROOT/'content'/f'{course}.md').read_text()
    intro=s.split('\n\n',1)[1].split('\n## ',1)[0]
    qs=[]
    for block in re.split(r'^## ',s,flags=re.M)[1:]:
        title,body=block.split('\n',1);number=title[:2]
        answer,reason=body.split('### 理解與追問',1)
        answer=answer.replace('### 可以直接回答','').strip()
        qs.append((number,title[3:],answer,reason.strip()))
    by_id={int(q[0]):q for q in qs}
    assert set(by_id)==set(ORDERS[course]), course
    return intro,[by_id[n] for n in ORDERS[course]]

def toolbar(qs,notes=False):
    return '<div class="study-toolbar"><label class="sr-label" for="question-select">'+('章節' if notes else '題目')+'</label><select id="question-select"><option value="all">'+('全部章節' if notes else '全部擬答')+'</option>'+''.join(f'<option value="{n}">{html.escape(t)}</option>' for n,t in qs)+'</select>'+('' if notes else '<button id="toggle-reasoning" aria-pressed="false">展開推理與例子</button><button id="toggle-spoken" aria-pressed="false">隱藏擬答</button>')+'</div>'

allcards=[]
for c,t in COURSES.items():
    (ROOT/c).mkdir(exist_ok=True)
    intro,qs=parse(c);cards=[]
    for position,(num,title,answer,reason) in enumerate(qs,1):
        card=f'<article class="answer-card" id="q{num}"><div class="card-heading"><span class="question-number">{t} · {position:02}</span><h2>{html.escape(title)}</h2></div><div class="say-answer"><span class="answer-label">可以直接回答 · 先講結論，再講理由</span>{render(answer)}</div><details><summary>理解這個答案：定義、推理、例子與追問</summary><div class="reasoning">{render(reason)}</div></details></article>'
        cards.append(card)
        pdfcard=card.replace(f'id="q{num}"',f'id="{c}-q{num}"').replace('<details>','<details open>')
        pdfcard=re.sub(r'href="([^":#]+\.html[^" ]*)"',lambda m:f'href="{c}/{m[1]}"',pdfcard)
        # Local question anchors in the combined artifact must be unique by course.
        pdfcard=re.sub(r'href="#q(\d+)"',lambda m:f'href="#{c}-q{m[1]}"',pdfcard)
        allcards.append(pdfcard)
    hero=f'<header class="study-hero"><div class="eyebrow">INTERVIEW PRACTICE · {len(qs):02d} ANSWERS</div><h1>{t}<br>面試時，可以這樣回答。</h1>{render(intro)}<div class="hero-actions"><a href="index.html">需要完整推導？讀完整筆記</a><a href="../pdf/四門課_面試擬答與解析.pdf">下載四門課擬答 PDF</a></div></header>'
    page=shell(t+'面試速讀',hero+toolbar([(f'q{q[0]}',f'{i:02} '+q[1]) for i,q in enumerate(qs,1)])+'<main class="study-main">'+''.join(cards)+'</main>',c)
    (ROOT/c/'interview.html').write_text(page)

# Build the corrected 31-section IFRS notes in the same offline mathematical renderer.
s=(ROOT/'content'/'insurance-notes.md').read_text();blocks=re.split(r'^## ',s,flags=re.M)[1:];cards=[];titles=[]
for b in blocks:
    title,body=b.split('\n',1);num=title[:2];titles.append(('s'+num,title));cards.append(f'<article class="answer-card" id="s{num}"><div class="card-heading"><span class="question-number">IFRS 17／TW-ICS · {num}</span><h2>{html.escape(title[3:])}</h2></div><div class="full-body">{render(body)}</div></article>')
hero='<header class="study-hero"><div class="eyebrow">INSURANCE · 31 CHAPTERS</div><h1>IFRS 17 與 TW-ICS<br>從保單承諾到風險資本。</h1><p>沿著現金流、RA、CSM、財務報導與資產負債管理建立理解。保留原課程的 31 節主題，計算例列出假設，制度與公司資訊附來源。</p><div class="hero-actions"><a href="interview.html">先讀保險面試擬答</a><a href="pdf/IFRS17_ICS_整合筆記.pdf">下載完整筆記 PDF</a></div></header>'
(ROOT/'insurance'/'index.html').write_text(shell('IFRS 17 與 TW-ICS 完整筆記',hero+toolbar(titles,True)+'<main class="study-main">'+''.join(cards)+'</main>','insurance','notes'))

# Enhance existing complete courses without replacing their chapters or figures.
for c in ['regression','derivatives','risk']:
    path=ROOT/c/'index.html'
    if not path.exists():continue
    page=path.read_text()
    page=re.sub(r'<style id="course-navigation-style">[\s\S]*?</style>','',page)
    page=re.sub(r"<script>document.addEventListener\('DOMContentLoaded',\(\)=>\{const b=document.querySelector\('\.course-switcher'\);[\s\S]*?</script>",'',page)
    page=re.sub(r'<div class="course-switcher"[\s\S]*?</div></div>','',page)
    page=re.sub(r'<!-- INTERVIEW NAV START -->[\s\S]*?<!-- INTERVIEW NAV END -->','',page)
    page=re.sub(r'<!-- INTERVIEW ASSETS START -->[\s\S]*?<!-- INTERVIEW ASSETS END -->','',page)
    assets='<!-- INTERVIEW ASSETS START --><link rel="stylesheet" href="../shared/interview.css"><script defer src="../shared/interview.js"></script><!-- INTERVIEW ASSETS END -->'
    page=page.replace('</head>',assets+'</head>')
    entry=f'<aside class="entry-callout">趕時間準備面試：<a href="interview.html">直接讀完整口述擬答</a>，需要時再展開推理與例子。</aside>'
    page=page.replace('<body>','<body><!-- INTERVIEW NAV START -->'+nav(c,'notes')+entry+'<!-- INTERVIEW NAV END -->')
    if c=='derivatives':
        # Keep the full-course answers in sync with the new direct oral answers.
        for num,title,answer,reason in parse(c)[1]:
            sid=f's{45+int(num):02}'
            pat=r'(<article class="unit" id="'+sid+r'">[\s\S]*?<div class="exans">)[\s\S]*?(</div>)'
            page,n=re.subn(pat,lambda m:m[1]+render(answer)+f'<p><a href="interview.html#q{num}">讀例子與面試追問</a></p>'+m[2],page,count=1)
            if n!=1:raise ValueError('missing oral answer '+sid)
    path.write_text(page)

counts={c:len(parse(c)[1]) for c in COURSES}
hero='<header class="study-hero"><div class="eyebrow">INTERVIEW FIELDNOTES · '+str(sum(counts.values()))+' ANSWERS</div><h1>把理解，說成答案。</h1><p>先讀能直接說出口的擬答，再按需要展開定義、原因、例子和追問。四門課共用一套閱讀方式，隨時用上方下拉選單切換。</p><div class="hero-actions"><a href="pdf/四門課_面試擬答與解析.pdf">下載四門課擬答與解析 PDF</a></div></header>'
desc={'regression':'從回歸假設到平穩性、ACF、GARCH：每個假設究竟在保護什麼結論？','derivatives':'從平價與套利到 B–S、IV：把契約付款、複製與風險預測連起來。','risk':'從 VaR、CTE 到效用與風險趨避：風險有多大，和人願意承擔多少。','insurance':'從保費、負債到 CSM、TW-ICS：利率、匯率與長期承諾怎麼管理。'}
body=hero+'<main class="study-main"><div class="home-grid">'+''.join(f'<section class="course-card"><div class="eyebrow">{counts[c]:02d} 個完整口述回答</div><h2>{t}</h2><p>{desc[c]}</p><a class="primary" href="{c}/interview.html">開始面試速讀 →</a><a href="{c}/index.html">完整筆記</a></section>' for c,t in COURSES.items())+'</div><section class="reading-path"><h2>如果面試就在眼前</h2><p>保險職缺先讀：<a href="insurance/interview.html#q02">公司如何運作</a> → <a href="insurance/interview.html#q04">IFRS 17 與 ICS</a> → <a href="insurance/interview.html#q01">升息影響</a> → <a href="insurance/interview.html#q08">ALM 與避險</a>。</p><p>再補工具：<a href="risk/interview.html#q03">VaR／CTE</a> → <a href="derivatives/interview.html#q02">無套利</a> → <a href="regression/interview.html#q10">波動率預測</a>。這些工具回答同一件事：怎麼看見風險、衡量風險，再決定怎麼處理。</p></section></main>'
(ROOT/'index.html').write_text(shell('四門課面試準備',body,home=True))
# A self-contained print source, no network calls or dynamic fetching.
printpage=shell('四門課面試擬答與解析','<main class="study-main">'+''.join(allcards)+'</main>',home=True)
(ROOT/'print-interviews.html').write_text(printpage)
print('Built',sum(counts.values()),'answers; IFRS full chapters:',len(titles))

# Source questions are grouped by concept; historical question wording is not current policy.
guide=render((ROOT/'content/question-bank.md').read_text())
(ROOT/'question-bank.html').write_text(shell('考古題分類與閱讀順序','<main class="study-main"><article class="answer-card"><div class="full-body">'+guide+'</div></article></main>',home=True))
