"""Generate one animated receipt and four matching Pages shortcuts."""
from html import escape
from pathlib import Path
from urllib.parse import quote
from PIL import Image
import base64
import io


def active_slot(seconds):
    # The first served dish arrives at animation time 14, then every 10 ticks.
    return int((seconds * 10 / 16 - 14) // 10) % 4


def make_receipts(page):
    folder = Path('orders')
    folder.mkdir(exist_ok=True)
    strips = []
    for slot in range(4):
        project = page.evaluate('(slot)=>get(slot)', slot)
        name = project['name']
        target = 'https://github.com/achexus/' + quote(name, safe='')
        number = slot + 1
        html = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>{escape(name)} · GitHub</title>
<meta http-equiv="refresh" content="0;url={target}">
<a href="{target}">Open {escape(name)} on GitHub</a></html>"""
        (folder / f'{number}.html').write_text(html, encoding='utf8')
        raw = page.evaluate("""slot=>{
          const r=get(slot), paper=document.createElement('canvas')
          paper.width=768;paper.height=86
          const ctx=paper.getContext('2d')
          const rect=(x,y,w,h,color)=>{ctx.fillStyle=color;ctx.fillRect(x,y,w,h)}
          const txt=(s,x,y,color,size,max)=>{
            ctx.font='bold '+size+'px monospace';ctx.fillStyle=color
            ctx.fillText(s,x,y,max)
          }
          rect(0,0,768,86,ink)
          rect(4,6,760,68,white)
          for(let x=6;x<760;x+=12){
            rect(x,4,6,2,white);rect(x,74,6,3,white)
          }
          rect(14,14,104,50,rust)
          ctx.textAlign='center'
          txt('ORDER',66,32,white,15,92)
          txt('#0'+(slot+1),66,56,white,25,92)
          for(let y=10;y<70;y+=8)rect(129,y,2,4,oak)
          ctx.textAlign='left'
          const title=r.name.length>31?r.name.slice(0,18)+'…'+r.name.slice(-11):r.name
          txt(title,146,37,ink,23,418)
          txt([dish(r)[0],Object.keys(r.lang)[0],r.commits+(r.commits===1?' commit':' commits')].filter(Boolean).join(' · '),146,59,rust,16,418)
          for(let y=10;y<70;y+=8)rect(578,y,2,4,oak)
          ctx.textAlign='center'
          txt('OPEN REPO',670,32,ink,19,156)
          txt('↓  0'+(slot+1)+'  ↓',670,56,rust,21,156)
          const x=96+slot*192
          rect(x-80,68,160,6,red)
          for(let i=0;i<6;i++)rect(x-18+i*3,74+i*2,36-i*6,2,red)
          return paper.toDataURL().split(',')[1]
        }""", slot)
        strips.append(Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB'))
    return strips
