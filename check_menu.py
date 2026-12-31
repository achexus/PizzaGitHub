"""Check the menu against a new repo, a new language and missing metadata."""
from datetime import datetime, timezone
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from catalog import prepare, summarize, detect_toppings

now = datetime.now(timezone.utc)
data = json.loads(Path('data.json').read_text('utf8'))
extra = []
for i, lang in enumerate(({'TypeScript': 100}, {'NewLanguage': 120}, {})):
    repo = dict(name='example-' + str(i) + 'x'*50, url='https://example.com/',
                created=now.isoformat(), pushed=now.isoformat(), commits=1,
                topics=[], stars=100-i, lang=lang, desc=None)
    repo['summary'] = summarize(repo, 'A small game for two players.' if i==0 else '')
    extra.append(repo)
prepare(extra, now)
assert extra[0]['summary']=='A small game for two players.'
assert extra[0]['badges']==['NEW','Chef’s Special','House Favorite']
assert extra[0]['flavor']=='Verde' and extra[2]['flavor']=='Focaccia'
assert detect_toppings(extra[0], '', ['fastapi==0.1','"react": "18"']) == {'FastAPI':'olives','React':'red onion'}
assert not detect_toppings(extra[0], 'A reactive example', [])
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for projects in (data['projects'], extra, extra[-1:]):
        page=browser.new_page(viewport=dict(width=360,height=740))
        errors=[]
        page.on('pageerror',lambda err:errors.append(str(err)))
        fixture=dict(data,projects=projects,focus=projects[0])
        fixture['config']=json.loads(json.dumps(data['config']))
        fixture['config']['cat']['enabled']=True
        fixture['config']['pizza'].update(dynamic_size=True,golden_plate=True)
        if projects is extra:
            fixture['config']['owner']='example'
            fixture['config']['restaurant']['theme']='ocean'
            fixture['config']['cat'].update(name='Pepper',color='gray')
        html=Path('template.html').read_text('utf8').replace('DATAJSON',json.dumps(fixture).replace('<',r'\u003c'))
        page.route('https://example.github.io/pizza/*', lambda route:route.fulfill(content_type='text/html; charset=utf-8',body=html))
        requests=[]
        page.on('request',lambda request:requests.append(request.url))
        page.goto('https://example.github.io/pizza/')
        assert page.title()==fixture['config']['owner']+' • '+fixture['config']['restaurant']['name']
        page.evaluate('pending')
        page.evaluate('''()=>{
            for(let i=0;i<Math.max(12,projects.length);i++){
                for(const t of [0,1,3.2,4.22,5.1,6.8,7.1,8.5,9.7])frame(i*10+t)
            }
        }''')
        assert page.evaluate('ranking.length===0')
        assert page.evaluate('''()=>{
            const layouts=projects.map(r=>JSON.stringify(signatures.get(r).spots))
            if(new Set(layouts).size!==projects.length)return false
            const icons=[...document.querySelectorAll('section canvas')].map(c=>c.toDataURL())
            if(new Set(icons).size!==projects.length)return false
            const winner=projects.filter(p=>p.stars>0).sort((a,b)=>b.stars-a.stars||b.commits-a.commits||a.name.localeCompare(b.name,'en'))[0]
            if(projects.some(p=>(signatures.get(p).plate==='Gold')!==(p===winner)))return false
            const sample={...projects[0],name:'repeatable'}
            const sizes=[1,10,30,64,1000].map(commits=>signature({...sample,commits}).scale)
            return sizes[0]<sizes[1]&&sizes[1]<sizes[2]&&sizes[2]<sizes[3]&&sizes[3]===sizes[4]
                &&JSON.stringify(signature(sample).spots)===JSON.stringify(signature({...sample,stars:200}).spots)
                &&[0,1,3,10].map(stars=>signature({...sample,stars}).plate).join()==='Ivory,Copper,Jade,Sapphire'
        }''')
        # The shuffle bag covers every surprise and never repeats across refills.
        assert page.evaluate('''()=>{
            bag=[];service=-1;eventName=""
            const seen=[]
            for(let i=0;i<21;i++){
                frame(i*10+.1)
                seen.push(eventName)
                frame(i*10+5)
                if(seen[i]!==eventName || (i && seen[i-1]===eventName))return false
            }
            for(let i=0;i<21;i+=7)if(new Set(seen.slice(i,i+7)).size!==7)return false
            const moments={dough:3.8,slip:2.1,snack:6,birthday:5.3,blackout:4,critic:5.7,courier:5}
            for(const [key,at] of Object.entries(moments)){
                for(let i=0;i<4;i++){
                    service=i
                    eventName=''
                    frame(i*10+at)
                    const before=c.toDataURL(),links=JSON.stringify(hits)
                    eventName=key
                    frame(i*10+at)
                    if(before===c.toDataURL()||links!==JSON.stringify(hits))throw Error(key+' at table '+i)
                }
            }
            record=true
            frame(4)
            record=false
            return !eventName && ranking.length===0
        }''')
        # Petting the cat must not open the order menu or count as an order.
        page.evaluate('frame(0.5)')
        page.evaluate('''()=>{
            const rect=c.getBoundingClientRect()
            const [x,y]=catPosition
            c.dispatchEvent(new MouseEvent('click',{
                clientX:rect.x+x*rect.width/384, clientY:rect.y+y*rect.height/264
            }))
        }''')
        assert page.evaluate('petCount===1 && heartCount()===1 && !menu.open && ranking.length===0')
        assert page.locator('#lokum,#meetCat,#heartMeter').count()==0
        page.click('#open',timeout=3000)
        assert page.locator('section').count()==len(projects)
        assert page.evaluate('menu.scrollWidth===menu.clientWidth')
        page.locator('section button').first.click(timeout=3000)
        page.evaluate('pending')
        assert page.evaluate('ranking[0][1]===1')
        assert 'Best Seller' in page.locator('.tags').first.inner_text()
        page.click('#door')
        page.wait_for_function("labels.some(x=>x[2]==='Repo rankings')",timeout=3000)
        assert not any('/api/orders' in url for url in requests)
        page.keyboard.press('Escape')
        assert page.evaluate('!storage')
        page.reload()
        page.evaluate('pending')
        assert page.evaluate('ranking[0][1]===1')
        page.goto('https://example.github.io/pizza/#join')
        page.wait_for_function('menu.open && !storage',timeout=3000)
        assert page.evaluate('ranking[0][0]===projects[0].name')
        if len(projects)>1:
            page.evaluate('projects[1].flavor=projects[0].flavor')
            page.locator('section button').nth(1).click()
            page.evaluate('pending')
            assert page.evaluate('ranking.length===2 && ranking.every(row=>row[1]===1)')
        page.goto('https://example.github.io/pizza/#pantry')
        page.wait_for_function('storage && !menu.open',timeout=3000)
        for seat in range(1,5):
            page.goto(f'https://example.github.io/pizza/#table-{seat}')
            page.wait_for_function(f'!storage && !menu.open && selectedSeat===seats[{seat-1}]',timeout=3000)
        page.goto('https://example.github.io/pizza/?view=lokum')
        assert page.evaluate('!menu.open && !storage && petCount===1')
        for total in [49,50,51,99,100,150,199,200,250,300]:
            actual=page.evaluate('''target=>{
                const rect=c.getBoundingClientRect()
                const clicks=target-petCount
                for(let i=0;i<clicks;i++){
                    frame(5.4+i*.02)
                    const [x,y]=catPosition
                    c.dispatchEvent(new MouseEvent('click',{
                        clientX:rect.x+x*rect.width/384,clientY:rect.y+y*rect.height/264
                    }))
                }
                return [petCount,heartCount(),ranking.length,menu.open]
            }''',total)
            assert actual==[total,min(1+total//50,5),min(2,len(projects)),False]
        page.reload()
        assert page.evaluate('petCount===300 && heartCount()===5 && !menu.open')
        assert not errors,errors
        page.close()
        print(len(projects),'projects OK')
