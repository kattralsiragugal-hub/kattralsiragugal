"""ஒவ்வொரு செய்திக்கும் n/<id>.html + n/<id>.jpg (share preview) உருவாக்கும்."""
import io, json, os, re, html, urllib.request
from PIL import Image

API = re.search(r"const API='(https://script\.google\.com/[^']+)'",
                open('index.html', encoding='utf-8').read()).group(1)
SITE = 'https://' + (open('CNAME').read().strip() if os.path.exists('CNAME') else 'www.kattralsiragugal.co.in') + '/'

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def save_image(files, out):
    """முதல் PDF (முதல் பக்கம்) அல்லது படத்தை 1200x630 JPG ஆகச் சேமிக்கும்."""
    for f in files:
        if f.get('ty') not in ('pdf', 'image'):
            continue
        try:
            im = Image.open(io.BytesIO(get(f"https://drive.google.com/thumbnail?id={f['d']}&sz=w1200"))).convert('RGB')
        except Exception as e:
            print('படம் கிடைக்கவில்லை:', f.get('n'), e)
            continue
        im.thumbnail((1200, 630))
        card = Image.new('RGB', (1200, 630), 'white')
        card.paste(im, ((1200 - im.width) // 2, (630 - im.height) // 2))
        card.save(out, 'JPEG', quality=82)
        return True
    return False

def page(p, image):
    pid = int(p['id'])
    esc = lambda s: html.escape(' '.join(str(s or '').split()), quote=True)
    title = esc(p.get('title'))
    desc = esc(' '.join(str(p.get('text') or '').split())[:200])
    size = '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">' if image.endswith(f'{pid}.jpg') else ''
    return f'''<!DOCTYPE html>
<html lang="ta"><head><meta charset="utf-8">
<title>{title}</title>
<meta property="og:type" content="article">
<meta property="og:site_name" content="கற்றல் சிறகுகள்">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}n/{pid}.html">
<meta property="og:image" content="{image}">
{size}
<meta name="twitter:card" content="summary_large_image">
<script>location.replace('/?news={pid}')</script>
</head><body><a href="/?news={pid}">{title}</a></body></html>'''

def main():
    data = json.loads(get(API))
    if not data.get('ok'):
        raise SystemExit('API பிழை: ' + str(data.get('err')))
    os.makedirs('n', exist_ok=True)
    for raw in data['data']['folders'].get('__news', []):
        p = json.loads(raw)
        pid = int(p['id'])
        jpg = f'n/{pid}.jpg'
        files = p.get('files') or []
        key = ','.join(f.get('d', '') for f in files)
        old = f'n/{pid}.key'
        same = os.path.exists(jpg) and os.path.exists(old) and open(old).read() == key
        ok = same or save_image(files, jpg)
        if ok:
            open(old, 'w').write(key)
        elif os.path.exists(jpg):
            os.remove(jpg)
        image = SITE + (jpg if ok else 'icons/icon-192.png')
        open(f'n/{pid}.html', 'w', encoding='utf-8').write(page(p, image))
        print(pid, 'படம் உண்டு' if ok else 'பொது icon')

if __name__ == '__main__':
    main()
