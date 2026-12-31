"""Export a profile block using the actual URL configured by GitHub Pages."""
from html import escape
import json
import os
from pathlib import Path
from shutil import copyfile


def generate(site, base, cat):
    base = escape(base.rstrip('/') + '/')
    def link(path, image, title, width=99):
        return (f'<a href="{base}{path}"><img src="{base}{image}" '
                f'width="{width}%" alt="{escape(title)}" /></a>')

    actions = [('#join', 'eat-a-pizza.svg', 'Eat a pizza')]
    if cat['enabled']:
        label = 'Pet ' + cat['name']
        if cat['name'] == 'Lokum':
            copyfile('assets/pet-lokum.svg', site/'pet.svg')
        else:
            (site/'pet.svg').write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 42">'
                '<rect x="3" y="4" width="174" height="34" rx="6" fill="#aa3556" stroke="#ffacbe" stroke-width="3"/>'
                f'<text x="90" y="26" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="{min(17,240//len(label))}" fill="#fff5ce">{escape(label)}</text></svg>', encoding='utf8')
        actions.append(('', 'pet.svg', label))
    actions.append(('#pantry', 'pantry.svg', 'Pantry'))
    for image in ('eat-a-pizza.svg','pantry.svg'):
        copyfile(Path('assets')/image, site/image)
    lines = ['<div align="center">', link('', 'night.gif', 'Enter the pizzeria')+'<br />',
             ''.join(link(*action, 99//len(actions)) for action in actions)+'<br />',
             link('#join', 'orders/menu.png', 'Now serving')+'<br />']
    lines.extend(link(f'orders/{i}.html', f'orders/{i}.gif', f'Open repository served at table {i}')+'<br />'
                 for i in range(1,5))
    return '\n'.join(lines+['</div>',''])


if __name__ == '__main__':
    site = Path('site')
    cat = json.loads(Path('data.json').read_text('utf8'))['config']['cat']
    snippet = generate(site, os.environ['SITE_URL'], cat)
    (site/'profile.txt').write_text(snippet, encoding='utf8')
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf8') as summary:
            summary.write('## Copy into your profile README\n\n```html\n'+snippet+'```\n')
