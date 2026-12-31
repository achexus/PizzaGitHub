from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree
from settings import settings
from profile_snippet import generate
import json
from playwright.sync_api import sync_playwright

cfg = settings()
with patch.dict('os.environ', GITHUB_REPOSITORY_OWNER='Test-Owner'):
    from settings import owner_name
    assert owner_name('auto') == 'test-owner'
    assert owner_name('Custom') == 'custom'


cfg['owner'] = 'test-owner'
cfg['pizza'].update(dynamic_size=False, golden_plate=False)
cfg['cat'].update(name='Tom & Kit', color='gray')
base = 'https://test-owner.github.io/other-site/'
with TemporaryDirectory() as folder:
    directory = Path(folder)
    snippet = generate(directory, base, cfg['cat'])
    assert 'achexus' not in snippet and base+'orders/4.html' in snippet
    assert 'Pet Tom &amp; Kit' in snippet
    ElementTree.parse(directory/'pet.svg')
    cfg['cat']['enabled'] = False
    assert 'pet.svg' not in generate(directory, base, cfg['cat'])

data = json.loads(Path('data.json').read_text('utf8'))
data['config'] = cfg
with sync_playwright() as pw:
    page = pw.chromium.launch().new_page()
    page.set_content(Path('template.html').read_text('utf8').replace('DATAJSON', json.dumps(data).replace('<', r'\u003c')))
    page.evaluate('frame(1)')
    assert page.evaluate('!surprises.includes("snack") && catPosition===null && !goldWinner && projects.every(p=>signatures.get(p).scale===1)')
    assert page.title().startswith('test-owner')
print('Template settings and profile exports OK')
