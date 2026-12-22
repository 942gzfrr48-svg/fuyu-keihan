"""Build the public GitHub Pages copy of the trip app from the Claude artifact's index.html.
Usage: python3 make_pwa.py <artifact index.html> <out dir>
Booking numbers, guest name, payments and voucher images are removed from the public copy."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pwa_shared import patch

src, out = sys.argv[1], sys.argv[2]
s = patch(open(src, encoding='utf-8').read())

# scrub the private voucher fields
i = s.index('const VCH=')
j = s.index('let VCHC=', i)
block = s[i:j]
private = []
for f in ('conf', 'bk', 'guest', 'pay', 'img'):
    private += [v for v in re.findall(r"\b%s:'([^']*)'" % f, block) if v]
    block = re.sub(r"(\b%s:)'[^']*'" % f, r"\1''", block)
s = s[:i] + block + s[j:]
for v in private:
    assert v not in s, 'a private voucher value is still in the public copy'

s = s.replace('<!-- pwa:v1 -->', '<!-- pwa:v1 -->\n<meta name="robots" content="noindex,nofollow">', 1)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(s)

manifest = {
    "name": "冬日京阪 · Kyoto & Osaka",
    "short_name": "冬日京阪",
    "description": "Our 9-day winter trip: Kyoto, Osaka and Kobe, 25 Dec 2026 – 2 Jan 2027",
    "lang": "zh-Hans",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "portrait",
    "background_color": "#25306b",
    "theme_color": "#25306b",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        {"src": "icon-1024.png", "sizes": "1024x1024", "type": "image/png", "purpose": "any"}
    ]
}
open(os.path.join(out, 'manifest.webmanifest'), 'w', encoding='utf-8').write(json.dumps(manifest, ensure_ascii=False, indent=2))
open(os.path.join(out, '.nojekyll'), 'w').write('')
print('built', len(s))
