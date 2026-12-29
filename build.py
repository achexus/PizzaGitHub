import json,base64,io
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
p=Path('index.html')
p.write_text(Path('template.html').read_text('utf8').replace('DATAJSON',Path('data.json').read_text().replace('<',r'\u003c')),encoding='utf8')
with sync_playwright() as pw:
 b=pw.chromium.launch()
 page=b.new_page()
 page.on('pageerror',lambda e:print(e))
 page.goto(p.resolve().as_uri())
 page.click('#door')
 page.wait_for_function("labels.some(x=>x[2]==='Pizza rankings')")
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
 frames=[]
 for i in range(512):
  raw=page.evaluate('(i)=>{frame(clock(i/8));return c.toDataURL().split(",")[1]}',i)
  im=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB')
  frames.append(im.quantize(128).resize((768,528),0))
 frames[0].save('night.gif',save_all=True,append_images=frames[1:],duration=[120,130]*256,loop=0,optimize=True)


