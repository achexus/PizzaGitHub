"""Check the menu against a new repo, a new language and missing metadata."""
from datetime import datetime, timezone
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from catalog import prepare, summarize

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
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for projects in (data['projects'], extra, extra[-1:]):
        page=browser.new_page(viewport=dict(width=360,height=740))
        errors=[]
        page.on('pageerror',lambda err:errors.append(str(err)))
        fixture=dict(data,projects=projects,focus=projects[0])
        html=Path('template.html').read_text('utf8').replace('DATAJSON',json.dumps(fixture))
        page.route('https://achexus.github.io/PizzaGitHub/*', lambda route:route.fulfill(content_type='text/html; charset=utf-8',body=html))
        requests=[]
        page.on('request',lambda request:requests.append(request.url))
        page.goto('https://achexus.github.io/PizzaGitHub/')
        page.evaluate('pending')
        page.evaluate('''()=>{
            for(let i=0;i<Math.max(12,projects.length);i++){
                for(const t of [0,1,3.2,4.22,5.1,6.8,7.1,8.5,9.7])frame(i*10+t)
            }
        }''')
        assert page.evaluate('ranking.length===0')
        # Petting the cat must not open the order menu or count as an order.
        page.evaluate('frame(0.5)')
        page.evaluate('''()=>{
            const rect=c.getBoundingClientRect()
            const [x,y]=catPosition
            c.dispatchEvent(new MouseEvent('click',{
                clientX:rect.x+x*rect.width/384, clientY:rect.y+y*rect.height/264
            }))
        }''')
        assert page.evaluate('petDialog.open && petCount===0 && !menu.open && ranking.length===0')
        page.keyboard.press('Escape')
        page.click('#meetCat')
        assert page.evaluate('petDialog.open && petCount===0')
        page.click('#portrait')
        assert page.evaluate('petCount===1')
        page.click('#leaveCat')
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
        page.goto('https://achexus.github.io/PizzaGitHub/#join')
        page.wait_for_function('menu.open && !storage',timeout=3000)
        assert page.evaluate('ranking[0][0]===projects[0].name')
        if len(projects)>1:
            page.evaluate('projects[1].flavor=projects[0].flavor')
            page.locator('section button').nth(1).click()
            page.evaluate('pending')
            assert page.evaluate('ranking.length===2 && ranking.every(row=>row[1]===1)')
        page.goto('https://achexus.github.io/PizzaGitHub/#pantry')
        page.wait_for_function('storage && !menu.open',timeout=3000)
        for seat in range(1,5):
            page.goto(f'https://achexus.github.io/PizzaGitHub/#table-{seat}')
            page.wait_for_function(f'!storage && !menu.open && selectedSeat===seats[{seat-1}]',timeout=3000)
        page.goto('https://achexus.github.io/PizzaGitHub/#pet')
        page.wait_for_function('petDialog.open && !menu.open && !storage')
        assert page.evaluate('petCount===1 && filledHearts()===0')
        page.reload()
        assert page.evaluate('petDialog.open && petCount===1')
        page.goto('https://achexus.github.io/PizzaGitHub/?view=lokum')
        assert page.evaluate('petDialog.open && petCount===1')
        for total in [49,50,99,100,150,200,249,250,300]:
            actual=page.evaluate('''target=>{
                const button=document.querySelector('#petButton')
                for(let i=petCount;i<target;i++)button.click()
                return [petCount,filledHearts(),ranking.length]
            }''',total)
            assert actual==[total,min(total//50,5),min(2,len(projects))]
        page.click('#leaveCat')
        page.wait_for_function("location.hash==='' && location.search===''")
        page.reload()
        assert page.evaluate('!petDialog.open && petCount===300 && filledHearts()===5')
        assert not errors,errors
        page.close()
        print(len(projects),'projects OK')
