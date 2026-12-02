"""Profile data refresh: fetch contributions, update the README live line.

The README artwork is a single masthead SVG, regenerated only by hand.
"""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PROFILE = json.loads((ROOT / 'profile.json').read_text())

PAPER = '#F8F7F3'
INK = '#1A1A1A'
MUTED = '#8A8781'
GREEN = '#2F4B3E'
SERIF = 'Didot,"Bodoni MT","Playfair Display",Georgia,"Times New Roman",serif'
MONO = 'ui-monospace,SFMono-Regular,Menlo,Consolas,monospace'


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__(); self.days = {}; self.target = None; self.words = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'td' and a.get('data-date'):
            self.days[a.get('id', a['data-date'])] = dict(date=a['data-date'], level=int(a.get('data-level',0)), count=0)
        if tag == 'tool-tip':
            self.target = a.get('for'); self.words = []
    def handle_data(self, value):
        if self.target: self.words.append(value)
    def handle_endtag(self, tag):
        if tag == 'tool-tip':
            match = re.search(r'([\d,]+) contributions?', ' '.join(self.words))
            if match and self.target in self.days:
                self.days[self.target]['count'] = int(match[1].replace(',',''))
            self.target = None


def fetch():
    user = PROFILE['username']
    if not re.fullmatch(r'[A-Za-z0-9-]{1,39}', user): raise ValueError('Invalid username')
    req = Request(f'https://github.com/users/{user}/contributions', headers={'User-Agent':'profile-art','Accept':'text/html'})
    with urlopen(req, timeout=30) as response: body = response.read().decode()
    parser = Calendar(); parser.feed(body)
    days = sorted(parser.days.values(), key=lambda d:d['date'])
    if len(days) < 350: raise ValueError('Incomplete contribution calendar; refusing to overwrite')
    if any(d['level'] > 0 and d['count'] == 0 for d in days): raise ValueError('Missing contribution counts')
    payload = dict(username=user, total_last_year=sum(d['count'] for d in days), days=days)
    (ROOT/'data/contributions.json').write_text(json.dumps(payload,indent=2)+'\n')
    print('Fetched', len(days), 'days;', payload['total_last_year'], 'contributions')


def line():
    data = json.loads((ROOT/'data/contributions.json').read_text())
    md = (ROOT/'README.md').read_text()
    new = f"{data['total_last_year']:,} contributions in the last year"
    md2 = re.sub(r'<!-- live:start -->.*?<!-- live:end -->', f'<!-- live:start -->{new}<!-- live:end -->', md, flags=re.S)
    if md2 == md: raise SystemExit('live block not found in README.md')
    (ROOT/'README.md').write_text(md2)
    print('Updated live line:', new)


def hero():
    p = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="540" viewBox="0 0 1000 540" role="img">', '<title>Ahmed Khafaji — masthead</title>', '<style>text{font-family:' + SERIF + '}@media(prefers-reduced-motion:reduce){animate{display:none}}</style>', f'<rect width="100%" height="100%" rx="14" fill="{PAPER}"/>']
    p.append(f'<text x="60" y="76" font-size="15" letter-spacing="4" fill="{MUTED}" font-family="{MONO}">BASED IN TORONTO — SOFTWARE ENGINEER</text>')
    p.append(f'<text x="52" y="254" font-size="172" fill="{INK}">Ahmed</text>')
    p.append(f'<text x="52" y="420" font-size="172" font-style="italic" fill="{INK}">Khafaji<tspan fill="{GREEN}">.</tspan></text>')
    p.append(f'<text x="60" y="494" font-size="15" letter-spacing="2" fill="{MUTED}" font-family="{MONO}">FOUNDER &amp; SENIOR ARCHITECT</text>')
    (ROOT / 'hero.svg').write_text('\n'.join(p + ['</svg>']) + '\n')
    print('Generated hero.svg')


if __name__ == '__main__':
    {'fetch':fetch,'line':line,'hero':hero}[sys.argv[1]]()
