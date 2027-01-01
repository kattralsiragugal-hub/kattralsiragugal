# ஒவ்வொரு செய்திக்கும் n/<id>.html (WhatsApp preview பக்கம்) உருவாக்கும்
import json, glob, os, html, time, urllib.request

API = 'https://script.google.com/macros/s/AKfycbyqrAT8LhsjmJ7Eic3EgV31bEEhpMXH-9SQlgFCEicgwb_x-2zudsUadKjq4uevMEBlIA/exec'
SITE = 'https://www.kattralsiragugal.co.in/'

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.headers.get('Content-Type', '')

data = json.loads(get(API + '?t=%d' % time.time())[0])
if not data.get('ok'):
    raise SystemExit('Server error: ' + str(data.get('err')))
posts = [json.loads(s) for s in data['data']['folders'].get('__news', [])]
os.makedirs('n', exist_ok=True)
keep = set()

for p in posts:
    pid = int(p['id'])
    image = SITE + 'icons/icon-192.png'
    f = next((f for f in p.get('files', []) if f.get('ty') in ('image', 'pdf')), None)
    if f:
        name = 'n/%d-%s.jpg' % (pid, ''.join(c for c in f['d'] if c.isalnum())[-10:])
        if not os.path.exists(name):
            try:
                body, kind = get('https://drive.google.com/thumbnail?id=%s&sz=w800' % f['d'])
                if kind.startswith('image/'):
                    open(name, 'wb').write(body)
            except Exception as e:
                print('image failed', pid, e)
        if os.path.exists(name):
            image = SITE + name
            keep.add(name)
    title = html.escape(p.get('title', ''))
    text = html.escape(' '.join(str(p.get('text', '')).split())[:150])
    page = f'''<!doctype html>
<html lang="ta"><head><meta charset="utf-8"><title>{title}</title>
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{text}">
<meta property="og:url" content="{SITE}n/{pid}.html">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="noindex">
</head><body><a href="/?news={pid}">{title}</a>
<script>location.replace('/?news={pid}')</script></body></html>
'''
    path = 'n/%d.html' % pid
    open(path, 'w', encoding='utf-8').write(page)
    keep.add(path)

# நீக்கப்பட்ட செய்திகளின் பக்கங்களை நீக்கு
for old in glob.glob('n/*.html') + glob.glob('n/*.jpg'):
    if old.replace(os.sep, '/') not in keep:
        os.remove(old)
print(len(posts), 'posts')
