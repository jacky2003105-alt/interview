# 依網站全部頁面用字，從 Noto Sans CJK TC 取子集並轉成 TrueType，輸出 shared/pdf-font.ttf。用法：python3 tools/make_pdf_font.py [NotoSansCJK-Regular.ttc 路徑]
import re,html,glob,sys
from fontTools.ttLib import TTFont, TTCollection, newTable
from fontTools import subset
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from pathlib import Path
root=str(Path(__file__).resolve().parents[1])
chars=set()
for p in [root+'/print-interviews.html',root+'/insurance/index.html']+glob.glob(root+'/*/interview.html'):
    s=open(p,encoding='utf-8').read()
    s=re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>','',s)
    chars|=set(html.unescape(re.sub(r'<[^>]+>',' ',s)))
chars|=set(chr(c) for c in range(32,127))
chars|=set('，。、；：？！「」『』（）《》〈〉…—–─・·％＋－×÷＝＜＞≤≥≈→←↑↓★☆●○■□▲△◆◇')
ttc=TTCollection(sys.argv[1] if len(sys.argv)>1 else '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
idx=None
for i,f in enumerate(ttc.fonts):
    names=[n.toUnicode() for n in f['name'].names if n.nameID==1]
    if any('CJK TC' in n for n in names): idx=i;break
print('TC index',idx)
font=ttc.fonts[idx]
opts=subset.Options(); opts.layout_features=['*']; opts.name_IDs=['*']; opts.notdef_outline=True; opts.glyph_names=False
sub=subset.Subsetter(opts); sub.populate(unicodes=[ord(c) for c in chars]); sub.subset(font)
# CFF -> TrueType glyf
glyphOrder=font.getGlyphOrder(); gs=font.getGlyphSet()
glyf=newTable('glyf'); glyf.glyphOrder=glyphOrder; glyf.glyphs={}
for g in glyphOrder:
    pen=TTGlyphPen(gs); gs[g].draw(Cu2QuPen(pen,1.0,reverse_direction=True)); glyf.glyphs[g]=pen.glyph()
font['glyf']=glyf; font['loca']=newTable('loca')
del font['CFF ']
if 'VORG' in font: del font['VORG']
font['maxp']=newTable('maxp'); m=font['maxp']; m.tableVersion=0x00010000
for a in ['maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions','maxComponentElements','maxPoints','maxContours','maxCompositePoints','maxCompositeContours','maxComponentDepth']: setattr(m,a,0)
m.maxZones=1; m.numGlyphs=len(glyphOrder)
font['head'].indexToLocFormat=0; font['head'].glyphDataFormat=0
font['post'].formatType=3.0
font.sfntVersion='\x00\x01\x00\x00'
font.save(root+'/shared/pdf-font.ttf')
f2=TTFont(root+'/shared/pdf-font.ttf'); cm=f2.getBestCmap()
miss=[c for c in chars if ord(c)>32 and ord(c) not in cm]
print('glyphs',len(f2.getGlyphOrder()),'missing',len(miss),''.join(sorted(miss))[:100])
