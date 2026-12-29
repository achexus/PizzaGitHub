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
          paper.width=768;paper.height=122
          const ctx=paper.getContext('2d')
          const rect=(x,y,w,h,color)=>{ctx.fillStyle=color;ctx.fillRect(x,y,w,h)}
          const txt=(s,x,y,color,size,max)=>{
            ctx.font='bold '+size+'px monospace';ctx.fillStyle=color
            ctx.fillText(s,x,y,max)
          }
          rect(0,0,768,122,ink)
          rect(4,6,760,68,white)
          for(let x=6;x<760;x+=12){
            rect(x,4,6,2,white);rect(x,74,6,3,white)
          }
          rect(14,14,104,50,rust)
          ctx.textAlign='center'
          txt('TABLE',66,32,white,15,92)
          txt('#0'+(slot+1),66,56,white,25,92)
          for(let y=10;y<70;y+=8)rect(129,y,2,4,oak)
          ctx.textAlign='left'
          const title=r.name.length>31?r.name.slice(0,18)+'…'+r.name.slice(-11):r.name
          txt(title,146,37,ink,23,418)
          txt([dish(r)[0],Object.keys(r.lang)[0],r.commits+(r.commits===1?' commit':' commits')].filter(Boolean).join(' · '),146,59,rust,16,418)
          for(let y=10;y<70;y+=8)rect(578,y,2,4,oak)
          ctx.textAlign='center'
          txt(projects.length+' REPOS',648,35,ink,22,122)
          txt('ON THE MENU',648,56,rust,16,122)
          const pixels=(rows,x,y,size,colors)=>rows.forEach((line,j)=>{
            [...line].forEach((code,i)=>{
              if(colors[code])rect(x+size*i,y+size*j,size,size,colors[code])
            })
          })
          // Mouse pointer with click rays beside the menu total.
          pixels([
            '...r..........',
            'r..r...r......',
            '.r....r.......',
            '...k..........',
            '...kk.........',
            'rr.kwk........',
            '...kwwk.......',
            '...kwwwk......',
            '...kwwwwk.....',
            '...kwwwwwk....',
            '...kwwwwwwk...',
            '...kwwwwwwwk..',
            '...kwwwkkkkkk.',
            '...kwkkkwk....',
            '...kk..kwwk...',
            '...k....kwk...',
            '........kk....'
          ],710,14,3,{k:ink,w:'#63e2c4',r:rust})
          return paper.toDataURL().split(',')[1]
        }""", slot)
        strips.append(Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB'))
    # The marker and the ticket share one clock, even when the GIF is paused.
    from PIL import ImageDraw
    pointer = [
        '...kkkkkkkk...',
        '...kmmmmmmk...',
        '...kkkkkkkk...',
        '..kwwwwwwwwk..',
        '..kwwwwwwwwwk.',
        '..kwwwwwwwwwwk',
        '..kwkwkwkwwwk.',
        '..kwkwkwkwwk..',
        '...kkkkwkwk...',
        '.......kwk....',
        '.......kwk....',
        '.......kwk....',
        '........k.....',
    ]
    colors = dict(k='#211929', w='#fff0ca', m='#53e2ba')
    frames, delays = [], []
    for ms in range(0, 64000, 1600):
        slot = active_slot(ms / 1000)
        x = 96 + 192 * slot
        for shift, delay in [(0, 950), (2, 100), (4, 450), (2, 100)]:
            frame = strips[slot].copy()
            draw = ImageDraw.Draw(frame)
            for side in (-1, 1):
                for j in range(3):
                    left = x + side * (30 + j * 10)
                    draw.rectangle((left-3, 94, left+2, 98), fill='#53e2ba')
            for row, line in enumerate(pointer):
                for column, pixel in enumerate(line):
                    if pixel in colors:
                        u, v = x - 24 + column * 3, 77 + shift + row * 3
                        draw.rectangle((u,v,u+2,v+2), fill=colors[pixel])
            frames.append(frame)
            delays.append(delay)
    assert sum(delays) == 64000
    frames[0].save('receipt.gif', save_all=True, append_images=frames[1:],
                   duration=delays, loop=0, disposal=1)
    with Image.open('receipt.gif') as receipt:
        assert receipt.n_frames == len(delays)
        for i,delay in enumerate(delays):
            receipt.seek(i)
            assert receipt.info['duration'] == delay
