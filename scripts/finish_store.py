from bs4 import BeautifulSoup
import pathlib,re
p=pathlib.Path('/mnt/data/grataluz-project/public/index.html')
s=BeautifulSoup(p.read_text(),'html.parser')
# All existing CSS and visual structure retained; only metadata for controlled content.
imgs=s.select('img')
for im in imgs:
 if im.get('src','').startswith('/assets/site-'):
  n=int(re.search(r'site-(\d+)',im['src']).group(1))
  keys={0:'logo',1:'logo',2:'hero_image_1',3:'hero_image_2',4:'hero_image_3',5:'category_image_1',6:'category_image_2',7:'category_image_3',8:'category_image_4',9:'store_image_1',10:'store_image_2'}
  if n in keys:im['data-setting-img']=keys[n]
for el in s.select('a[href="https://www.instagram.com/grataluzz/"]'):el['data-setting-href']='instagram_url'
for el in s.select('.hero .kick'):el['data-setting']='hero_kicker'
for el in s.select('.herocopy p'):el['data-setting']='hero_description'
for el in s.select('.fact span'):
 if el.get_text(strip=True).startswith('Tamandaré'):el['data-setting']='store_address'
for el in s.select('.final .kick'):
 el['data-setting']='gallery_title'
for el in s.select('footer .fwrap'):
 for child in el.find_all():
  if child.name in ('span','small','p') and 'Tamandaré' in child.get_text(strip=True) and len(child.find_all())==0:child['data-setting']='store_address'
script=s.script.get_text();script=script.replace("var filtro='todos', sacola=[];","var filtro='todos', sacola=[]; var GL_SETTINGS={instagram_url:'https://www.instagram.com/grataluzz/'};")
script=script.replace("$('#mq').textContent=Array(3).join('Jeans que valorizam você ✦ Tamandaré, 1621 ✦ Enviamos para todo o Brasil ✦ @grataluzz ✦ ');", "$('#mq').textContent=Array(3).join('Jeans que valorizam você ✦ Tamandaré, 1621 ✦ Enviamos para todo o Brasil ✦ @grataluzz ✦ ');")
# Admin-controlled site content after public catalog loads
src="if(d.settings){Object.keys(d.settings).forEach(function(k){document.querySelectorAll('[data-setting=\"'+k+'\"]').forEach(function(el){el.textContent=d.settings[k]})})}"
dst="""if(d.settings){
   GL_SETTINGS=Object.assign(GL_SETTINGS,d.settings);
   Object.keys(d.settings).forEach(function(k){
    document.querySelectorAll('[data-setting="'+k+'"]').forEach(function(el){el.textContent=d.settings[k]});
    document.querySelectorAll('[data-setting-img="'+k+'"]').forEach(function(el){if(d.settings[k])el.src=d.settings[k]});
    document.querySelectorAll('[data-setting-href="'+k+'"]').forEach(function(el){if(d.settings[k])el.href=d.settings[k]});
   });
   if(d.settings.marquee)$('#mq').textContent=Array(3).join(d.settings.marquee);
   if(d.settings.gallery_images){var a=d.settings.gallery_images.split(',').map(function(x){return x.trim()}).filter(Boolean);$('#gal').innerHTML=a.map(function(url){return '<a href="'+GL_SETTINGS.instagram_url+'" target="_blank" rel="noopener"><img loading="lazy" src="'+url+'" alt="Vitrine Grata Luz"></a>'}).join('')}
  }"""
if src not in script:raise Exception('setting code not found')
script=script.replace(src,dst)
old="$('#checkout').onclick=function(){copiar(function(){window.open('https://www.instagram.com/grataluzz/','_blank')})};"
new="""$('#checkout').onclick=function(){
 if(!sacola.length){toast('Sua sacola está vazia');return}
 var payload={items:sacola.map(function(i){return {id:i.id,tam:i.tam,q:i.q}})};
 fetch('/api/index?route=orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}).catch(function(e){console.warn('Pedido não registrado',e)});
 copiar(function(){window.open(GL_SETTINGS.instagram_url,'_blank')});
};"""
if old not in script:raise Exception('checkout not found')
script=script.replace(old,new)
s.script.string=script
p.write_text(str(s),encoding='utf-8')
print('updated store',len(script))
