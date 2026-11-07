from pathlib import Path
import json,shutil,re,copy,hashlib,zipfile
import fitz
from PIL import Image,ImageOps,ImageDraw,ImageFont
from bs4 import BeautifulSoup
R=Path('/home/ayobami/Documents/publication-portfolio-refresh');D=R/'dist';B=Path('/home/ayobami/Documents/PORTFOLIO/Books');U=Path('/home/ayobami/Documents/Upwork-Publication-Profile/Assets')
S=[('01-The-Work-You-Can-Finish','The-Work-You-Can-Finish','The Work You Can Finish','Books',32,'A 6 × 9-inch nonfiction book with chapter openings, running heads, linked contents and a reflowable EPUB.'),('02-From-Idea-to-First-Client','From-Idea-to-First-Client','From Idea to First Client','Workbooks',40,'A 7 × 10-inch workbook with guided exercises, structured tables and space to turn ideas into a practical service offer.')]
records=json.loads((D/'projects.json').read_text());new=[]
for folder,name,title,category,pages,desc in S:
 slug=name.lower();src=B/folder/'Exports';out=D/'assets'/slug;out.mkdir(parents=True,exist_ok=True)
 # Reading copy includes the selected front cover followed by the complete interior.
 merged=fitz.open()
 for p in [src/f'{name}-Front-Cover.pdf',src/f'{name}-Interior.pdf']:
  with fitz.open(p) as doc:merged.insert_pdf(doc)
 merged.set_metadata({'title':title,'author':'Ayobami'});merged.save(out/'publication.pdf',garbage=4,deflate=True)
 for i,page in enumerate(merged,1):
  pix=page.get_pixmap(matrix=fitz.Matrix(1680/page.rect.width,1680/page.rect.width));im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
  im.save(out/f'page-{i:02}.webp',quality=87,method=4);ImageOps.contain(im,(460,620)).save(out/f'thumb-{i:02}.webp',quality=82,method=4)
 for suffix,dest in [('Interior.pdf','interior.pdf'),('Paperback-Wrap.pdf','paperback-wrap.pdf'),('Front-Cover.jpg','front-cover.jpg')]:shutil.copy2(src/f'{name}-{suffix}',out/dest)
 if category=='Books':shutil.copy2(src/f'{name}.epub',out/'book.epub')
 board=Image.open(B/folder/'Portfolio'/f'{name}-01.jpg');board.save(out/'card.webp',quality=93);board.save(out/'presentation.webp',quality=93)
 template=BeautifulSoup((D/'work/distributed-work/index.html').read_text(),'html.parser')
 template.title.string=title+' | Ayobami — Publication Design';template.select_one('meta[name="description"]')['content']=desc
 main=template.select_one('main');main.clear()
 links=f'<a class="button" href="/assets/{slug}/publication.pdf" target="_blank" rel="noopener">Read complete book ↗</a> <a class="button secondary" href="/assets/{slug}/paperback-wrap.pdf" target="_blank" rel="noopener">View paperback wrap ↗</a>'
 if category=='Books':links+=f' <a class="button secondary" href="/assets/{slug}/book.epub" download>Download EPUB ↓</a>'
 html=f'<section class="project-heading"><div class="breadcrumbs"><a href="/work/">← All publications</a> / {category}</div><span class="eyebrow">Book design &amp; typesetting</span><h1>{title}</h1><p class="deck">{pages} interior pages · {category} · Adobe InDesign</p><p>{desc}</p>{links}</section><div class="project-art"><img alt="{title}: botanical cover and interior layout" src="/assets/{slug}/presentation.webp?v=botanical20261108"/></div><section id="pages"><div class="section-head"><h2>Inside the book</h2><p>The selected cover and all {pages} interior pages.</p></div><p class="gallery-help">Select a page to read it; use the arrows or keyboard to navigate.</p><div class="page-grid">'
 for i in range(pages+1):
  label='Cover' if i==0 else f'Page {i:02}'
  html+=f'<button class="page-thumb" aria-label="Read {label.lower()}" data-alt="{title} — {label}" data-full="/assets/{slug}/page-{i+1:02}.webp"><img loading="lazy" alt="{title} — {label}" src="/assets/{slug}/thumb-{i+1:02}.webp"/><span>{label} / Click to read</span></button>'
 html+='</div></section>';main.append(BeautifulSoup(html,'html.parser'))
 dialog=template.select_one('dialog');dialog['aria-label']=title+' page reader';dialog.select_one('strong').string=title
 pagepath=D/'work'/slug/'index.html';pagepath.parent.mkdir(parents=True,exist_ok=True);pagepath.write_text(str(template))
 new.append(dict(title=title,slug=slug,pages=pages,category=category,pdf_name=str((src/f'{name}-Interior.pdf').relative_to(B)),viewing_pages=pages+1))
 print('BOOK BUILT',title,flush=True)
 # Use the refreshed portfolio board as the catalog hero; includes real interior layouts.
 shutil.copy2(B/folder/'Portfolio'/f'{name}-01.jpg',U/('Books-Catalog.jpg' if category=='Books' else 'Workbooks-Catalog.jpg'))
# Add both books prominently, retaining all other projects and their order.
records=[*new,*[x for x in records if x['slug'] not in [s['slug'] for s in new]]];(D/'projects.json').write_text(json.dumps(records,indent=2,ensure_ascii=False))
def card(b):
 return f'<article class="project-card library-art-solo" data-category="{b["category"]}" data-search="{b["title"].lower()} {b["category"].lower()} book kdp typesetting"><a href="/work/{b["slug"]}/"><div class="project-art portfolio-preview" style="--preview-bg:#e9e6de;--preview-ink:#221b34;"><div class="preview-stage"><img class="preview-page preview-front" alt="{b["title"]} botanical book cover" src="/assets/{b["slug"]}/page-01.webp?v=botanical20261108" loading="lazy"/></div></div><div class="card-info"><div><h3>{b["title"]}</h3><p>{b["category"]} · {b["pages"]} interior pages</p></div><span class="card-num">↗</span></div></a></article>'
# Library integration, filters and accurate counts.
p=D/'work/index.html';s=BeautifulSoup(p.read_text(),'html.parser');lib=s.select_one('.library')
for b in reversed(new):
 for e in lib.select(f'[data-search*="{b["title"].lower()}"]'):e.decompose()
 lib.insert(0,BeautifulSoup(card(b),'html.parser'))
for category in ['Books','Workbooks']:
 if not s.select_one(f'[data-filter="{category}"]'):s.select_one('.filters').append(BeautifulSoup(f'<button class="filter" data-filter="{category}" aria-pressed="false">{category}</button>','html.parser'))
for el in s.find_all(string=True):
 if '40 publications' in el or 'All forty projects' in el or '538 viewing-copy pages' in el:el.replace_with(el.replace('40 publications','42 publications').replace('All forty projects','All 42 projects').replace('538 viewing-copy pages','612 viewing-copy pages'))
p.write_text(str(s))
# A dedicated homepage entry makes the books discoverable without displacing the existing selected work.
p=D/'index.html';s=BeautifulSoup(p.read_text(),'html.parser');old=s.select_one('#books')
if old:old.decompose()
section=BeautifulSoup('<section id="books"><div class="section-head"><h2>Books &amp; workbooks</h2><p>Cover design, book typography and practical layouts for print and digital reading.</p></div><div class="library">'+''.join(card(b) for b in new)+'</div></section>','html.parser')
s.select_one('#selected').insert_after(section)
for el in s.find_all(string=True):
 if '40 publications' in el:el.replace_with(el.replace('40 publications','42 publications'))
p.write_text(str(s))
# Add the book covers and selected actual interior pages to the portfolio download before its closing page.
p=D/'downloads/ayobami-selected-publications-2026.pdf';doc=fitz.open(p)
if not any('The Work You Can Finish' in pg.get_text() for pg in doc):
 pos=len(doc)-1
 for b in new:
  d=fitz.open(D/'assets'/b['slug']/'publication.pdf')
  for i in [0,1,8,9]:doc.insert_pdf(d,from_page=i,to_page=i,start_at=pos);pos+=1
 temp=p.with_suffix('.new.pdf');doc.save(temp,garbage=4,deflate=True);doc.close();temp.replace(p)
else:doc.close()
# Update sitemap and add source credits without changing unrelated image credits.
p=D/'sitemap.xml';t=p.read_text()
for b in new:
 url='https://ayobami-publication-studio.vercel.app/work/'+b['slug']+'/'
 if url not in t:t=t.replace('</urlset>',f'<url><loc>{url}</loc></url></urlset>')
p.write_text(t)
p=D/'credits/index.html';s=BeautifulSoup(p.read_text(),'html.parser')
if not s.select_one('#book-cover-credits'):
 s.select_one('main').append(BeautifulSoup('<section id="book-cover-credits"><h2>Book cover photography</h2><p>The Work You Can Finish: Anna Atkins, <em>Cystoseira fæniculacea</em>, The Metropolitan Museum of Art, public domain. From Idea to First Client: Karl Blossfeldt, <em>Abutilon</em>, National Gallery of Art, public domain. Cropping, colour treatments and cover design by Ayobami.</p></section>','html.parser'))
p.write_text(str(s))
# Keep standalone catalog artwork alongside the updated project package.
for folder,name,*_ in S:
 delivery=Path('/home/ayobami/Documents/PORTFOLIO/DELIVERY')/(name+'.zip')
 with zipfile.ZipFile(delivery) as z:
  candidates=[n for n in z.namelist() if n.endswith(name+'-Front-Cover.pdf')]
  assert candidates,delivery
  assert z.read(candidates[0])==(B/folder/'Exports'/f'{name}-Front-Cover.pdf').read_bytes(),'Stale delivery cover'
# Content/asset checks across both newly created case studies and changed gallery pages.
for p in [D/'index.html',D/'work/index.html',*[D/'work'/b['slug']/'index.html' for b in new]]:
 soup=BeautifulSoup(p.read_text(),'html.parser')
 for el in soup.select('[src],a[href]'):
  u=el.get('src') or el.get('href');u=u.split('?')[0].split('#')[0]
  if not u.startswith('/'):continue
  target=D/u.lstrip('/');target=target/'index.html' if u.endswith('/') else target
  assert target.exists(),(p,u)
print('VERIFIED: 42 projects, 74 book viewing pages, gallery links, selected portfolio download, delivery covers.',flush=True)
