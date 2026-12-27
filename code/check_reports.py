"""Compare both reports, including all text blocks, tables, figure pixels and links."""
from pathlib import Path
import re,html,base64,io
from PIL import Image,ImageChops
from pypdf import PdfReader
if not __debug__:raise RuntimeError('Assertions required')
pdf=PdfReader('report/Study.pdf')
web=Path('report/Study.html').read_text(encoding='utf8')
sections=re.findall(r'<section id="p\d+">(.+?)</section>',web,re.S)
assert len(pdf.pages)==len(sections)==len(pdf.outline)==21
figures=sorted(Path('figures').glob('*.png'))
def norm(s):return re.sub(r'\s+','',html.unescape(s))
n=blocks=links=0
for i,(pg,s) in enumerate(zip(pdf.pages,sections),1):
    page=norm(pg.extract_text())
    for match in re.finditer(r'<(p|h[123]|th|td|aside|figcaption|a)\b[^>]*>(.*?)</\1>',s,re.S):
        part=norm(match[2])
        assert part in page,(i,part[:95])
        blocks+=1
    uri=[obj.get_object()['/A']['/URI'] for obj in pg.get('/Annots',[])]
    assert uri==[html.unescape(u) for u in re.findall('href="(.*?)"',s)]
    links+=len(uri)
    embedded=re.findall(r'src="data:image/png;base64,([^"]+)"',s)
    assert len(embedded)==len(pg.images)<=1
    for img,src in zip(pg.images,embedded):
        binary=base64.b64decode(src)
        assert binary==figures[n].read_bytes()
        a=Image.open(io.BytesIO(binary)).convert('RGB')
        b=img.image.convert('RGB')
        assert a.size==b.size and ImageChops.difference(a,b).getbbox() is None
        n+=1
assert n==len(figures)==9 and links==15
print('PASS. Pages',len(sections),'text blocks',blocks,'identical figures',n,'matching URLs',links)

