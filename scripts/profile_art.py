"""Generate the profile's self-contained artwork.

Brand: warm paper + ink + serif, mirroring khafaji-ahmed.github.io.
Daily updates use only Python's standard library. Pillow is portrait-only.
"""
from datetime import date, timedelta
from html import escape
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
HAIRLINE = '#E3E0D8'
GREEN = '#2F4B3E'
SERIF = 'Didot,"Bodoni MT","Playfair Display",Georgia,"Times New Roman",serif'
SANS = '-apple-system,"Helvetica Neue",Helvetica,Arial,sans-serif'
MONO = 'ui-monospace,SFMono-Regular,Menlo,Consolas,monospace'


def frame(width, height, title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">', f'<title>{escape(title)}</title>', '<style>text{font-family:' + SANS + '}.mono{font-family:' + MONO + '}.serif{font-family:' + SERIF + '}@media(prefers-reduced-motion:reduce){animate{display:none}}</style>', f'<rect width="100%" height="100%" rx="14" fill="{PAPER}" stroke="{HAIRLINE}"/>']


def eyebrow(x, y, value, size=12):
    return f'<text x="{x}" y="{y}" font-size="{size}" letter-spacing="3" fill="{MUTED}" class="mono">{escape(value)}</text>'


def save(name, parts):
    (ROOT / name).write_text('\n'.join(parts + ['</svg>']) + '\n')
    print('Generated', name)


def hero():
    p = frame(1000, 360, 'Ahmed Khafaji — Crafting Digital Artifacts')
    p.append(eyebrow(56, 66, PROFILE['location'].upper()))
    p.append(f'<text x="52" y="168" font-size="88" fill="{INK}" class="serif">Crafting</text>')
    p.append(f'<text x="52" y="262" font-size="88" fill="{INK}" class="serif">Digital <tspan font-style="italic" fill="{GREEN}">Artifacts.</tspan></text>')
    p.append(f'<text x="56" y="314" font-size="15" fill="{MUTED}">{escape(PROFILE["display_name"])} — {escape(PROFILE["role"])} · {escape(PROFILE["philosophy"])}</text>')
    save('hero.svg', p)


def spec():
    p = frame(490, 360, 'Ahmed Khafaji — spec sheet')
    p.append(eyebrow(32, 48, 'SPEC SHEET'))
    p.append(f'<text x="30" y="92" font-size="30" fill="{INK}" class="serif">{escape(PROFILE["display_name"])}</text>')
    p.append(f'<text x="30" y="118" font-size="13" fill="{MUTED}">{escape(PROFILE["role"])}</text>')
    y = 150
    for label, values in (('CORE STACK', PROFILE['core_stack']), ('DISCIPLINES', PROFILE['disciplines'])):
        p.append(eyebrow(32, y, label, 11))
        y += 4
        for v in values:
            p.append(f'<text x="32" y="{y + 20}" font-size="13" fill="{INK}">{escape(v)}</text>')
            y += 22
        y += 8
    save('spec-sheet.svg', p)


def method():
    phases = [
        ('01', 'Archetype', 'Visual identity through', 'wireframing and strategy.'),
        ('02', 'Blueprint', 'The stack, chosen for scale', 'and longevity.'),
        ('03', 'Fabrication', 'Clean, type-safe,', 'high-performance code.'),
        ('04', 'Integration', 'Deployment and optimization,', 'everywhere.'),
    ]
    p = frame(1000, 210, 'The methodology — four phases')
    p.append(eyebrow(56, 52, 'THE METHODOLOGY'))
    for i, (num, name, line1, line2) in enumerate(phases):
        x = 56 + i * 232
        p.append(f'<text x="{x}" y="96" font-size="15" fill="{MUTED}" class="mono">{num}</text>')
        p.append(f'<text x="{x}" y="124" font-size="21" fill="{INK}" class="serif">{name}</text>')
        p.append(f'<text x="{x}" y="150" font-size="12" fill="{MUTED}">{line1}</text>')
        p.append(f'<text x="{x}" y="168" font-size="12" fill="{MUTED}">{line2}</text>')
    save('method.svg', p)


def portrait():
    from PIL import Image, ImageOps, ImageEnhance
    COLS, ROWS = 96, 44
    src = Image.open(ROOT / 'data/avatar.png').convert('RGB')
    # Isolate the subject: rembg cutout onto white, ellipse-mask fallback.
    try:
        from rembg import remove
        cut = remove(src)
        white = Image.new('RGB', cut.size, (255, 255, 255))
        white.paste(cut, mask=cut.split()[3])
        subject = white
    except Exception:
        import math
        w, h = src.size
        mask = Image.new('L', (w, h), 0)
        px = mask.load()
        cx, cy, rx, ry, feather = w / 2, h / 2, w * 0.44, h * 0.46, 14
        for y in range(h):
            for x in range(w):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1:
                    px[x, y] = 255
                elif d <= 1 + feather / min(rx, ry) * 2:
                    t = (math.sqrt(d) - 1) / (feather / min(rx, ry))
                    px[x, y] = int(255 * max(0.0, 1 - t))
        subject = Image.composite(src, Image.new('RGB', src.size, (255, 255, 255)), mask)
    gray = ImageOps.grayscale(subject)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.3)
    gray = ImageEnhance.Brightness(gray).enhance(1.04)
    tone = gray.resize((COLS, ROWS), Image.LANCZOS)
    ramp = '@%#*+=-:. '
    n = len(ramp)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="490" height="360" viewBox="0 0 490 360" role="img">', '<title>Fig. 01 — portrait study in ASCII</title>', '<style>text{font-family:' + MONO + '}@media(prefers-reduced-motion:reduce){animate{display:none}}</style>', f'<rect width="100%" height="100%" rx="14" fill="{PAPER}" stroke="{HAIRLINE}"/>']
    p.append(f'<text x="24" y="40" font-size="12" letter-spacing="3" fill="{MUTED}">FIG. 01 — PORTRAIT, ASCII STUDY</text>')
    for row in range(ROWS):
        line = ''.join(ramp[min(n - 1, tone.getpixel((col, row)) * n // 256)] for col in range(COLS))
        p += [f'<defs><clipPath id="row{row}"><rect width="490" height="360"><animate attributeName="width" from="0" to="490" dur="0.2s" begin="{row*.025}s" fill="freeze"/></rect></clipPath></defs>', f'<text x="24" y="{72+row*6:.1f}" font-size="6" textLength="442" lengthAdjust="spacingAndGlyphs" fill="{INK}" xml:space="preserve" clip-path="url(#row{row})">{escape(line)}</text>']
    save('portrait.svg', p)


def info():
    # Kept for the daily workflow: rebuild the spec sheet from profile.json.
    spec()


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
    longest = streak = 0; previous = None
    active = set()
    for d in days:
        dt = date.fromisoformat(d['date'])
        if d['count']:
            active.add(dt); streak = streak+1 if previous == dt-timedelta(days=1) else 1
            longest = max(longest, streak); previous = dt
    cursor = date.today()
    if cursor not in active: cursor -= timedelta(days=1)
    current = 0
    while cursor in active: current += 1; cursor -= timedelta(days=1)
    best = max(days, key=lambda d:d['count'])
    payload = dict(username=user, total_last_year=sum(d['count'] for d in days), days=days, stats=dict(current_streak=current, longest_streak=longest, best_day=best['date'], best_day_count=best['count']))
    (ROOT/'data/contributions.json').write_text(json.dumps(payload,indent=2)+'\n')
    print('Fetched', len(days), 'days;', payload['total_last_year'], 'contributions')


def heatmap():
    data = json.loads((ROOT/'data/contributions.json').read_text())
    days = data['days']; first = date.fromisoformat(days[0]['date'])
    origin = first-timedelta(days=(first.weekday()+1)%7)
    palette = ['#ECEAE4','#B7E4C7','#74C69D','#40916C','#2D6A4F']
    p = frame(1000, 280, 'GitHub contribution calendar for '+data['username'])
    p += [f'<text x="56" y="52" font-size="12" letter-spacing="3" fill="{MUTED}" class="mono">FIELD NOTES — CONTRIBUTIONS, LAST YEAR</text>']
    months = set()
    for d in days:
        dt = date.fromisoformat(d['date']); col = (dt-origin).days//7; row=(dt.weekday()+1)%7
        x=56+col*15.4; y=78+row*15.4
        if dt.day <= 7 and (dt.year,dt.month) not in months:
            months.add((dt.year,dt.month)); p.append(f'<text x="{x:.1f}" y="70" font-size="10" fill="{MUTED}">{dt.strftime("%b")}</text>')
        p += [f'<rect x="{x:.1f}" y="{y:.1f}" width="11" height="11" rx="2.5" fill="{palette[max(0,min(4,d["level"]))]}"><title>{d["date"]}: {d["count"]} contributions</title></rect>']
    for row,label in [(1,'Mon'),(3,'Wed'),(5,'Fri')]: p.append(f'<text x="20" y="{88+row*15.4:.1f}" font-size="10" fill="{MUTED}">{label}</text>')
    stats=data['stats']
    p += [f'<text x="56" y="232" font-size="22" fill="{INK}" class="serif">{data["total_last_year"]:,} contributions in the last year</text>', f'<text x="56" y="254" font-size="12" fill="{MUTED}">Current streak: {stats["current_streak"]} days  ·  Longest streak: {stats["longest_streak"]} days</text>',f'<text x="806" y="232" font-size="10" fill="{MUTED}">Less</text>']
    for i,color in enumerate(palette): p.append(f'<rect x="{838+i*19}" y="222" width="11" height="11" rx="2.5" fill="{color}"/>')
    p.append(f'<text x="936" y="232" font-size="10" fill="{MUTED}">More</text>')
    save('contrib-heatmap.svg',p)


if __name__ == '__main__':
    {'fetch':fetch,'heatmap':heatmap,'info':info,'spec':spec,'hero':hero,'method':method,'portrait':portrait}[sys.argv[1]]()
