"""Build English menu copy from public metadata without a model or API key."""
import re
from datetime import datetime, timedelta

SPECIALS = [
    (r'gamepad|controller mapping', 'Want to tune a gamepad?', 'Perfectly calibrated crust!'),
    (r'text.to.speech|sesli metin|speech synthesis', 'Can it read text aloud?', 'Even the crunch has subtitles!'),
    (r'zombie', 'Any zombies on the menu?', 'Survived another bite!'),
    (r'leet.?code', 'Any coding puzzles?', 'Solved in O(1) bites!'),
    (r'hot.?wheels', 'Got any Hot Wheels?', 'That slice went by fast!'),
    (r'chatbot', 'Can I try a chatbot?', 'It said to order seconds!'),
    (r'\bgame\b|gaming', 'Got a game to play?', 'Extra life, extra cheese!'),
    (r'\bapi\b', 'Can I try the API?', '200 OK, plate empty!'),
    (r'robot|arduino|esp32', 'Any hardware projects?', 'That hit the sweet circuit!'),
]

FLAVORS = {'Python':'Margherita','HTML':'Bianca','C#':'Pesto','C':'Diavola',
           'SystemVerilog':'Funghi','JavaScript':'Napoli','TypeScript':'Verde',
           'Rust':'Calabrese','Go':'Roma','C++':'Caprese','Java':'Oliva',
           'CSS':'Viola','Swift':'Alpine','Kotlin':'Siciliana','':'Focaccia'}


def summarize(project, readme):
    language = next(iter(project['lang']), '')
    name = project['name']
    topics = project['topics']
    description = project['desc'] or ''
    intro = readme.split('```')[0][:3000]
    source = ' '.join([name.replace('_',' '), description, *topics, intro[:600]]).lower()
    project['flavor'] = FLAVORS.get(language, 'Casa ' + language[:8])
    short = name if len(name) <= 19 else name[:18]+'…'
    project['question'] = f'What’s in {short}?'
    project['joke'] = f'{short} to go, please!'
    for pattern, question, joke in SPECIALS:
        if re.search(pattern, source):
            project.update(question=question, joke=joke)
            break
    if 'sesli metin' in source and 'markdown' in source:
        return 'Reads Turkish text and Markdown files aloud on Windows.'
    if 'leet' in source and 'code' in source and 'solutions' in name:
        return f'LeetCode solutions written in {language}.' if language else 'LeetCode solutions.'
    if description.strip().lower() == 'abandoned':
        return f'Inactive project · {language or "No language detected"}'
    for line in [description, *intro.splitlines()]:
        line = re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',line.strip()).replace('**','')
        if not 24 <= len(line) or not line[0].isalpha() or re.search(r'[<>|`]|https?://|wait for a description',line):
            continue
        if not re.search(r'\b(the|a|an|and|for|to|your|with|is|in|of|from|using|that|this)\b',line,re.I):
            continue
        if re.search('[ğışçüöĞİŞÇÜÖ]',line):
            continue
        line = re.split(r'(?<=[.!?])\s',line)[0]
        return line if len(line)<=120 else line[:117].rsplit(' ',1)[0]+'…'
    return ' · '.join([language or 'Project files', *topics[:3]]) if topics else (f'Explore the {language} source on GitHub.' if language else 'View the project files on GitHub.')


def prepare(projects, now):
    if not projects:
        raise ValueError('No eligible projects. Keeping the previous build.')
    projects.sort(key=lambda p:p['pushed'],reverse=True)
    top=max(p['stars'] for p in projects)
    for i,p in enumerate(projects):
        p['badges']=[]
        if now-datetime.fromisoformat(p['created'].replace('Z','+00:00')) < timedelta(days=14):
            p['badges'].append('NEW')
        if not i:
            p['badges'].append("Chef’s Special")
        if top and p['stars']==top:
            p['badges'].append('House Favorite')

# Framework names are matched as whole tokens so JavaScript never implies Java.
TECHNOLOGIES = {
    'FastAPI': 'olives', 'Streamlit': 'tomatoes', 'Django': 'spinach',
    'Flask': 'sweet corn', 'Next.js': 'mushrooms', 'React': 'red onion',
    'Vue': 'green peppers', 'Angular': 'chili', 'Svelte': 'tomatoes',
    'Express': 'olives', 'Spring Boot': 'spinach', 'Flutter': 'sweet corn',
    'WPF': 'green peppers', 'WinForms': 'red onion', 'ASP.NET': 'mushrooms',
    'Blazor': 'red onion', 'Laravel': 'chili', 'Rails': 'tomatoes',
    'PySide6': 'green peppers', 'PyQt6': 'spinach', 'Tkinter': 'mushrooms',
    'PyTorch': 'chili', 'TensorFlow': 'sweet corn', 'Playwright': 'olives',
    'edge-tts': 'red onion'
}
ALIASES = {'Vue': ['vuejs','vue.js'], 'Angular': ['@angular/core'],
           'Next.js': ['nextjs'], 'React': ['reactjs','react.js'],
           'Spring Boot': ['spring-boot'], 'ASP.NET': ['aspnetcore','asp.net core'],
           'WinForms': ['windows forms'], 'WPF': ['usewpf']}


def detect_toppings(project, readme, manifests):
    evidence = ' '.join([*project['topics'],project['desc'] or '',readme[:8000],*manifests])
    result = {}
    for tech, ingredient in TECHNOLOGIES.items():
        terms = [tech, *ALIASES.get(tech, [])]
        if any(re.search(r'(?<![\w-])'+re.escape(term)+r'(?![\w-])',evidence,re.I) for term in terms):
            result[tech] = ingredient
    if any(re.search(r'"next"\s*:',text) for text in manifests):
        result['Next.js'] = TECHNOLOGIES['Next.js']
    return result
