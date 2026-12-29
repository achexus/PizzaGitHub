import json,base64,io
from pathlib import Path
from receipts import active_slot, make_receipts
from PIL import Image, ImageChops, GifImagePlugin
from playwright.sync_api import sync_playwright
p=Path('index.html')
p.write_text(Path('template.html').read_text('utf8').replace('DATAJSON',Path('data.json').read_text().replace('<',r'\u003c')),encoding='utf8')
with sync_playwright() as pw:
 b=pw.chromium.launch()
 page=b.new_page()
 page.on('pageerror',lambda e:print(e))
 page.goto(p.resolve().as_uri())
 page.click('#door')
 page.wait_for_function("labels.some(x=>x[2]==='Repo rankings')")
 page.locator('main canvas').screenshot(path='depo.png')
 page.click('#door')
 page.evaluate('record=true')
 page.evaluate('frame(0)')
 page.click('#open',timeout=2000)
 page.locator('dialog').screenshot(path='menu.png')
 page.locator('section button').first.click(timeout=2000)
 assert page.evaluate('get(1)===projects[0] && !menu.open')
 for sec in (24.5,):
  raw=page.evaluate('(sec)=>{frame(sec);return c.toDataURL().split(",")[1]}',sec)
  Path('katilim.png').write_bytes(base64.b64decode(raw))

 assert page.evaluate('hits.some(h=>h[2]===projects[0].url)')
 page.evaluate('jobs.clear();until=0;window.open=url=>window.testURL=url;record=false;frame(25)')
 x,y,url=page.evaluate('()=>{let [x,y,url,w]=hits.find(h=>h[2]===get(1).url),r=c.getBoundingClientRect();return [r.x+(x+w-10)*r.width/384,r.y+(y+23)*r.height/264,url]}')
 page.mouse.click(x,y)
 assert page.evaluate('window.testURL')==url
 page.evaluate("record=true")
 print(url)
 raw=page.evaluate('''()=>{
 t=.45;B(0,0,384,142,"#231d30")
 const sheet=document.createElement('canvas');sheet.width=1536;sheet.height=568
 for(let j=0;j<15;j++){
 let x=24+(j%8)*48+(j>=8?24:0),y=49+Math.floor(j/8)*69,i=[0,1,2,3,4,5,6,7,9,10,11,12,13,14,8][j]
 O(x,y,16,5,"#362a3d");actor(x,y,i,false);if(i===8)playerArrow(x,y)
 }
 let ctx=sheet.getContext('2d');ctx.imageSmoothingEnabled=false;ctx.drawImage(low,0,0,384,142,0,0,1536,568)
 ctx.font="bold 20px monospace";ctx.textAlign="center";ctx.fillStyle=cream
 ;["Chef","Waiter","Arda","İpek","Can","Ece","Rıza","Ada","Efe","Nil","Elif","Bora","Derya","Ata","You"].forEach((name,j)=>ctx.fillText(name,(24+j%8*48+(j>=8?24:0))*4,247+Math.floor(j/8)*276))
 return sheet.toDataURL().split(',')[1]}''')
 Path('kadro.png').write_bytes(base64.b64decode(raw))
 print(page.evaluate('''()=>{let times=[];for(let i=0;i<320;i++){let st=performance.now();frame(clock(i/5));times.push(performance.now()-st)}times.sort((a,b)=>a-b);return [times[160],times[304],clock(12)-clock(11),clock(4)-clock(3)]}'''))
 # Encode only changed pixels. Index 255 is reserved for transparency.
 strips=make_receipts(page)
 for sec in range(64):
  slot=active_slot(sec)
  assert page.evaluate('([sec,slot])=>{frame(clock(sec));return hits.some(hit=>hit[2]===get(slot).url)}',[sec,slot])
 preview=Path('night.gif')
 for fps in (16,15,14,12,8):
  previous=None
  animation=io.BytesIO()
  for i in range(64*fps):
   raw=page.evaluate('(sec)=>{frame(clock(sec));return c.toDataURL().split(",")[1]}',i/fps)
   scene=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
   im=Image.new('RGB',(768,614))
   im.paste(scene)
   im.paste(strips[active_slot(i/fps)],(0,528))
   if i==0:
    palette=im.quantize(255)
    colors=palette.getpalette()[:765]
    palette.putpalette(colors+colors[:3])
    animation.writelines(GifImagePlugin.getheader(palette,info={'loop':0})[0])
   current=im.quantize(palette=palette,dither=Image.Dither.NONE)
   indices=Image.frombytes('L',current.size,current.tobytes()).point(list(range(255))+[0])
   current=indices.copy()
   current.putpalette(palette.getpalette())
   offset=(0,0)
   if previous is not None:
    diff=ImageChops.difference(indices,previous)
    box=diff.getbbox() or (0,0,1,1)
    offset=box[:2]
    current=current.crop(box)
    current.paste(255,mask=diff.crop(box).point([255]+[0]*255))
   previous=indices
   delay=10*(round((i+1)*100/fps)-round(i*100/fps))
   animation.writelines(GifImagePlugin.getdata(current,offset=offset,duration=delay,disposal=1,transparency=255))
   if animation.tell()>=4_500_000:
    break
  else:
   animation.write(b';')
   animation.seek(0)
   with Image.open(animation) as check:
    assert check.n_frames==64*fps and check.info['loop']==0
    check.seek(check.n_frames-1)
    indices.putpalette(palette.getpalette())
    assert check.convert('RGB').tobytes()==indices.convert('RGB').tobytes()
   preview.write_bytes(animation.getvalue())
   print('Profile GIF:',fps,'fps,',preview.stat().st_size,'bytes')
   break
 else:
  raise RuntimeError('Profile GIF exceeds the preview budget')
