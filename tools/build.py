#!/usr/bin/env python3
"""Builds public/index.html (all products) and public/now/index.html (the product in today's ad) from products.json.
products.json: one row per ad: slug, asin, date (CT day the ad posts), title (Amazon's own title, exactly), link_title_30
(the start of that title, whole words, at most 30 characters, for the YouTube channel link), line (one plain fact).
/now changes by itself at 06:00 Central (12:00 UTC) on each row's date. No bot has to touch it.
Add an ad: put its cut-out in public/img/<slug>.webp, add its row, run this, commit, push. Render deploys main."""
import json, html, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = 'networthclips-20'
SHOP = 'https://networth-clips-hq-shop.fourthwall.com/'  # our own merch shop (Fourthwall), opened 2026-12-28; not an Amazon link
P = sorted(json.load(open(f'{R}/products.json')), key=lambda x: x['date'])
assert len({x['date'] for x in P}) == len(P), 'two ads share a date'
for x in P:
    assert len(x['link_title_30']) <= 30 and x['title'].startswith(x['link_title_30']), x['slug']
    assert os.path.exists(f"{R}/public/img/{x['slug']}.webp"), x['slug']
url = lambda a: f'https://www.amazon.com/dp/{a}?tag={TAG}'
E = html.escape
HEAD = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="robots" content="noindex"><meta name="theme-color" content="#0C0E12">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>
:root{color-scheme:dark;--bg:#0C0E12;--ink:#F3F5F8;--mut:#A3ACB9;--line:#20252E;--ice:#8CC4FF}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,sans-serif;overflow-x:clip}
.ad{margin:0;color:var(--mut);font-size:14px;line-height:1.45}
.buy{display:flex;align-items:center;justify-content:center;gap:10px;min-height:64px;border-radius:14px;background:var(--ice);color:#0C0E12;font-weight:900;font-size:21px;text-decoration:none}
.buy:active{transform:scale(.98)}
.buy:focus-visible,.all:focus-visible{outline:3px solid #fff;outline-offset:3px}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
%s</style></head><body>'''
AD = '#ad · As an Amazon Associate we earn from qualifying purchases. Product image is an AI render made from the maker\'s photo.'
BTN = 'Buy on Amazon <span aria-hidden="true">→</span>'
REL = 'rel="sponsored nofollow noopener"'
# all products (DROOSY 2026-12-26: 3 in a row, smaller images, logo, all-caps title, no disclosure line at the top; the statement stays in the footer because Amazon wants it on the site)
css = '''header{text-align:center;padding:32px 16px 20px}
header img{width:clamp(150px,42vw,200px);height:auto;aspect-ratio:1/1;display:block;margin:0 auto 18px}
header h1{margin:0;font-weight:900;font-size:clamp(22px,6vw,34px);letter-spacing:.06em;line-height:1.1}
header p{margin:8px 0 0;color:var(--mut);font-size:14px}
ul{list-style:none;margin:0 auto;padding:8px 12px 32px;max-width:760px;display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.c{background:#12161D;border:1px solid #1C222C;border-radius:14px;padding:8px;display:flex;flex-direction:column;gap:8px}
.pic{display:block;background:#0F1217;border-radius:10px;aspect-ratio:1/1;overflow:hidden}
.pic img{width:100%;height:100%;object-fit:contain;display:block}
.c h2{margin:0;font-size:13px;font-weight:600;line-height:1.25;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.c p{display:none;margin:0;color:var(--mut);font-size:13px}
.c .buy{margin-top:auto;min-height:40px;padding:0 4px;border-radius:10px;font-weight:800;font-size:clamp(11px,2.9vw,14px);white-space:nowrap}
@media (min-width:640px){ul{gap:16px;padding:12px 20px 40px}.c{padding:12px;gap:10px}.c h2{font-size:15px}.c p{display:block}.c .buy{min-height:46px}}
.merch{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 12px 16px;padding:12px;min-height:56px;border:1px solid rgba(140,196,255,.4);border-radius:14px;color:var(--ink);text-decoration:none}
.merch b{display:block;font-weight:700;font-size:15px;line-height:1.25}.merch small{display:block;margin-top:2px;color:var(--mut);font-size:13px}.merch i{font-style:normal;color:var(--ice);font-weight:800;font-size:20px}
.merch:active{transform:scale(.99)}.merch:focus-visible{outline:3px solid #fff;outline-offset:3px}
@media (min-width:640px){.merch{margin:0 20px 12px;min-height:48px}.merch span{display:flex;align-items:baseline;gap:12px}.merch small{margin:0}}@media (min-width:760px){.merch{max-width:720px;margin:0 auto 12px}}
footer{max-width:760px;margin:0 auto;padding:0 16px 40px;color:var(--mut);font-size:12px;text-align:center}
'''
li = ''.join(f'''<li class="c" data-d="{x['date']}"><a class="pic" href="{url(x['asin'])}" {REL} tabindex="-1" aria-hidden="true"><img src="/img/{x['slug']}.webp" alt="" loading="lazy"></a><h2>{E(x['link_title_30'])}</h2><p>{E(x['line'])}</p><a class="buy" href="{url(x['asin'])}" {REL} aria-label="Buy {E(x['link_title_30'])} on Amazon">Buy on Amazon</a></li>''' for x in P)
# The Instagram profile links to this page, so the product in today's ad always comes first (same 06:00 CT switch as /now)
first = '''const q=new URLSearchParams(location.search).get('at'),t=q?Date.parse(q+'T18:00:00Z'):Date.now(),u=document.querySelector('ul');
let c=u.children[0];for(const l of u.children)if(Date.parse(l.dataset.d+'T12:00:00Z')<=t)c=l;u.prepend(c);'''
FOOT = AD.replace('#ad · ', '').replace('Product image is an AI render', 'Product images are AI renders').replace('photo.', 'photos.')
open(f'{R}/public/index.html', 'w').write((HEAD % ('Net Worth Clips · Gear from our videos', css)).replace('<head>', '<head><link rel="icon" href="/img/logo.svg">') + f'<header><img src="/img/logo.svg" alt="Net Worth Clips"><h1>GEAR FROM OUR VIDEOS</h1><p>Tap a product to open it on Amazon.</p></header><a class="merch" href="{SHOP}" rel="noopener"><span><b>Net Worth Clips merch</b><small>Tees, hoodies and hats in our own shop</small></span><i aria-hidden="true">→</i></a><ul>{li}</ul><footer>{FOOT}</footer><script>{first}</script></body></html>\n')
# today's product
css = '''main{max-width:480px;margin:0 auto;padding:20px 20px 40px;display:grid;gap:18px}
#im{height:min(38vh,300px);width:auto;max-width:86%;object-fit:contain;justify-self:center;display:block}
h1{font-size:19px;font-weight:700;line-height:1.35;margin:0;overflow-wrap:anywhere}
.all{justify-self:center;margin-top:36px;padding:10px;color:var(--mut);font-size:14px}
'''
f = P[0]
rows = json.dumps([[x['date'], x['slug'], x['asin'], x['title'], x['link_title_30']] for x in P], ensure_ascii=False).replace('<', '\\u003c')
js = '''const P=%s,q=new URLSearchParams(location.search).get('at'),t=q?Date.parse(q+'T18:00:00Z'):Date.now();
let c=P[0];for(const p of P)if(Date.parse(p[0]+'T12:00:00Z')<=t)c=p;
document.getElementById('im').src='/img/'+c[1]+'.webp';document.getElementById('im').alt=c[4]+' (AI render)';
document.getElementById('ti').textContent=c[3];document.getElementById('go').href='https://www.amazon.com/dp/'+c[2]+'?tag=%s';''' % (rows, TAG)
os.makedirs(f'{R}/public/now', exist_ok=True)
open(f'{R}/public/now/index.html', 'w').write(HEAD % ('Buy on Amazon: the product in our newest video', css) + f'''<main><p class="ad">{AD}</p><img id="im" src="/img/{f['slug']}.webp" alt="{E(f['link_title_30'])} (AI render)"><h1 id="ti">{E(f['title'])}</h1><a class="buy" id="go" href="{url(f['asin'])}" {REL}>{BTN}</a><a class="all" href="/">All products from our videos</a></main><script>{js}</script></body></html>\n''')
print('built', len(P), 'products')
