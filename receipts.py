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
    header = page.evaluate("""()=>{
      const paper=document.createElement('canvas')
      paper.width=768;paper.height=40
      const ctx=paper.getContext('2d')
      ctx.fillStyle=ink;ctx.fillRect(0,0,768,40)
      ctx.fillStyle=rust;ctx.fillRect(4,3,760,37)
      ctx.fillStyle=white;ctx.font='bold 20px monospace'
      ctx.fillText('NOW SERVING',20,29)
      ctx.textAlign='right'
      ctx.fillText(projects.length+' REPOS ON THE MENU',748,29)
      return paper.toDataURL().split(',')[1]
    }""")
    (folder/'menu.png').write_bytes(base64.b64decode(header))
    for slot in range(4):
        project = page.evaluate('(slot)=>get(slot)', slot)
        name = project['name']
        target = 'https://github.com/' + quote(page.evaluate('config.owner'), safe='') + '/' + quote(name, safe='')
        number = slot + 1
        html = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>{escape(name)} · GitHub</title>
<meta http-equiv="refresh" content="0;url={target}">
<a href="{target}">Open {escape(name)} on GitHub</a></html>"""
        (folder / f'{number}.html').write_text(html, encoding='utf8')
        variants = []
        for active in (False, True):
            raw = page.evaluate("""([slot,active])=>{
          const r=get(slot), paper=document.createElement('canvas')
          paper.width=768;paper.height=56
          const ctx=paper.getContext('2d')
          const rect=(x,y,w,h,color)=>{ctx.fillStyle=color;ctx.fillRect(x,y,w,h)}
          const txt=(s,x,y,color,size,max)=>{
            ctx.font='bold '+size+'px monospace';ctx.fillStyle=color
            ctx.fillText(s,x,y,max)
          }
          rect(0,0,768,56,ink)
          rect(4,0,760,56,active?'#ffe099':white)
          for(let x=4;x<764;x+=12)rect(x,54,6,2,oak)
          rect(4,0,7,54,active?'#15836d':cream)
          rect(18,8,93,38,active?'#156b59':rust)
          ctx.textAlign='center'
          txt('#0'+(slot+1),64,35,white,22,82)
          for(let y=2;y<54;y+=8){
            rect(125,y,2,4,oak);rect(568,y,2,4,oak)
          }
          ctx.textAlign='left'
          const title=r.name.length>30?r.name.slice(0,17)+'…'+r.name.slice(-11):r.name
          txt(title,143,36,active?'#115848':ink,24,360)
          ctx.textAlign='center'
          txt(dish(r)[0],667,23,ink,20,172)
          txt(r.commits+(r.commits===1?' commit':' commits'),667,43,rust,16,170)
          const pixels=(rows,x,y,size,colors)=>rows.forEach((line,j)=>{
            [...line].forEach((code,i)=>{
              if(colors[code])rect(x+size*i,y+size*j,size,size,colors[code])
            })
          })
          // Mouse pointer with click rays at the right edge of the project name column.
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
          ],521,10,2,{k:ink,w:active?'#53e2ba':'#fffaf0',r:rust})
          return paper.toDataURL().split(',')[1]
        }""", [slot, active])
            variants.append(Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGB'))
        # Each link keeps a fixed name. Only the highlight moves with service.
        changes = (0, 6400, 22400, 38400, 54400, 64000)
        frames, delays = [], []
        for start, end in zip(changes, changes[1:]):
            frames.append(variants[active_slot(start / 1000) == slot])
            delays.append(end - start)
        path = folder / f'{number}.gif'
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=delays, loop=0, disposal=1)
        with Image.open(path) as row:
            elapsed = 0
            for i in range(row.n_frames):
                row.seek(i)
                expected = variants[active_slot(elapsed / 1000) == slot]
                assert row.convert('RGB').getpixel((6,10)) == expected.getpixel((6,10))
                elapsed += row.info['duration']
            assert elapsed == 64000
    # Keep the table pointer on the same timeline as the serving highlights.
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
            frame = Image.new('RGB', (768, 44), '#211929')
            draw = ImageDraw.Draw(frame)
            for side in (-1, 1):
                for j in range(3):
                    left = x + side * (30 + j * 10)
                    draw.rectangle((left-3, 18, left+2, 22), fill='#53e2ba')
            for row, line in enumerate(pointer):
                for column, pixel in enumerate(line):
                    if pixel in colors:
                        u, v = x - 24 + column * 3, shift + row * 3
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
