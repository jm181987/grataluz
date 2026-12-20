from bs4 import BeautifulSoup
import re,base64,json,pathlib
root=pathlib.Path('/mnt/data/grataluz-project')
html=pathlib.Path('/mnt/data/Grata Luz.html').read_text()
soup=BeautifulSoup(html,'html.parser')
script=soup.script.get_text(); a=script.index('var PRODUTOS=['); b=script.index('var CATS='); data=script[a:b]
# Extract javascript object literals safely matching balanced braces outside strings
start=data.index('[')+1; objs=[]; dep=0; begin=None; quote=None; esc=False
for i,c in enumerate(data[start:],start):
 if quote:
  if esc:esc=False
  elif c=='\\':esc=True
  elif c==quote:quote=None
  continue
 if c in "'\"`":quote=c;continue
 if c=='{':
  if dep==0:begin=i
  dep+=1
 elif c=='}':
  dep-=1
  if dep==0 and begin is not None:objs.append(data[begin:i+1])
products=[]
for z in objs:
 m=re.search(r"\bid:(\d+),cat:'([^']+)',nome:'([^']+)',desc:'([^']+)',preco:(\d+),img:'(data:image/[^']+)',tam:\[([^]]+)\]",z,re.S)
 if not m:raise ValueError(z[:180])
 id,cat,name,desc,price,img,sizes=m.groups(); mime,raw=img.split(',',1); ext='jpg' if 'jpeg' in mime else 'png'; nameimg=f'produto-{int(id):02d}.{ext}'
 (root/'public/assets'/nameimg).write_bytes(base64.b64decode(raw))
 sizes=re.findall(r"'([^']+)'",sizes)
 products.append({'id':int(id),'cat':cat,'nome':name,'desc':desc,'preco':int(price),'img':'/assets/'+nameimg,'tam':sizes,'ativo':True,'stock':{t:0 for t in sizes}})
# Replace inline data urls by extracted local assets. Preserve exact displayed content.
image_num=0
for img in soup.select('img'):
 src=img.get('src','')
 if src.startswith('data:image/'):
  mime,raw=src.split(',',1); ext='jpg' if 'jpeg' in mime else 'png'
  name=f'site-{image_num:02d}.{ext}'; image_num+=1
  (root/'public/assets'/name).write_bytes(base64.b64decode(raw))
  img['src']='/assets/'+name
# Replace JS source with identical content except image strings and a controlled bootstrap block.
for p in products:
 original_match=re.search(r"\{id:"+str(p['id'])+r",cat:.*?img:'(data:image/[^']+)'",script,re.S)
 if not original_match:raise Exception('missing '+str(p['id']))
 script=script.replace(original_match.group(1),p['img'],1)
# Keep original catalog in JS as offline fallback. Allow admin catalog to be read from DB with API.
bootstrap='''\n// Backend database catalog is optional: the original storefront remains the visual fallback.\n(async function(){\n try {\n  var r=await fetch('/api/catalog',{cache:'no-store'});\n  if(!r.ok)return;\n  var d=await r.json();\n  if(Array.isArray(d.products)&&d.products.length){\n   PRODUTOS=d.products.filter(function(p){return p.ativo!==false}).map(function(p){return {id:p.id,cat:p.cat,nome:p.nome,desc:p.desc,preco:Number(p.preco),img:p.img,tam:p.tam||[]}});\n   renderGrid();renderCart();\n  }\n  if(Array.isArray(d.categories)&&d.categories.length){CATS=[['todos','Tudo']].concat(d.categories.map(function(c){return [c.slug,c.name]}));renderFilters();renderGrid()}\n  if(d.settings){Object.keys(d.settings).forEach(function(k){document.querySelectorAll('[data-setting="'+k+'"]').forEach(function(el){el.textContent=d.settings[k]})})}\n } catch(e){console.warn('Catálogo offline: usando versão original');}\n})();\n'''
script=script.replace('renderFilters();renderGrid();renderCart();', 'renderFilters();renderGrid();renderCart();'+bootstrap,1)
soup.script.string=script
# Ensure every image src in html uses local assets; galerias as actual files
for n in ['09','13','16','15','27']:
 # Gallery image is not embedded separately; generated below from other original images.
 pass
# keep untouched markup style values, just add semantic data-setting to editable text nodes by exact text
for el in soup.find_all():
 if el.name in ['h2','h3','p','span','b'] and len(el.contents)==1 and isinstance(el.contents[0],str):
  val=el.contents[0].strip()
  for text,key in [('Na fronteira, para todo o Brasil','store_title'),('Novidades na loja','gallery_title'),('Seu próximo jeans está aqui','final_title'),('Monte sua sacola','shop_title')]:
   if val==text:el['data-setting']=key
(root/'public/index.html').write_text(str(soup),encoding='utf-8')
(root/'lib/seed-products.json').write_text(json.dumps(products,ensure_ascii=False,indent=2),encoding='utf-8')
print('products',len(products),'assets',len(list((root/'public/assets').iterdir())),'html', (root/'public/index.html').stat().st_size)
