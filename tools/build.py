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
TV = 'https://www.tradingview.com/pricing/?aff_id=1174606'  # TradingView partner link (approved 2026-11-13; on the page since DROOSY '1A', 2026-12-31)
AUD = f'https://www.amazon.com/hz/audible/arya/mlp?tag={TAG}'  # Audible Standard trial: the page Amazon's fee table names for the bounty (read 2026-12-31)
SA = 'https://stockanalysis.com/?ref=networthclips'  # Stock Analysis referral link (made 2026-12-31, networthclipshq@gmail.com)
COUNT = 'https://hook.us2.make.com/ts9h1r0kvjco4w28o4uf3jx4rlj8r034'  # Make scenario 7673847 -> store 241332 (2026-12-31)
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
# Click counter (2026-12-31). Sends four labels: view or click, product, where the visitor came from, page. No cookie, no
# address, no device. The Buy links stay plain links straight to Amazon: the count goes out beside the tap, never in front of it.
# Not counted: ?at= previews, automated browsers, and any browser that opened the page once with ?me=1.
COUNTJS = '''(()=>{const Q=new URLSearchParams(location.search),L=localStorage,S=sessionStorage;let me=0,n=0;
try{if(Q.has('me'))L.setItem('nwc_me','1');me=L.getItem('nwc_me')}catch(e){}
if(me||Q.has('at')||navigator.webdriver||location.hostname!=='networthclips-links.onrender.com')return;
const a=navigator.userAgent+' '+document.referrer,src=/instagram/i.test(a)?'ig':/youtube|youtu\\.be/i.test(a)?'yt':/tiktok|musical_ly|bytedance/i.test(a)?'tt':/pinterest/i.test(a)?'pin':document.referrer?'web':'direct',g=location.pathname;
const send=(k,p)=>{const u='%s?k='+k+'&p='+encodeURIComponent(p)+'&s='+src+'&g='+encodeURIComponent(g);try{navigator.sendBeacon(u)||fetch(u,{method:'POST',mode:'no-cors',keepalive:true})}catch(e){}};
let seen=0;try{seen=S.getItem('v'+g);S.setItem('v'+g,'1')}catch(e){}
if(!seen)send('view',document.body.dataset.top||'none');
document.addEventListener('click',e=>{const l=e.target.closest('a[data-p]');if(l&&n++<10)send('click',l.dataset.p)},true)})();''' % COUNT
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
.pair{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0 auto;padding:0 12px;max-width:760px}.pair .merch{margin:0;align-items:flex-start}.pair .merch span{display:block}.pair .merch small{margin-top:2px}
.pair .wide{grid-column:1/-1}@media (min-width:640px){.pair{grid-template-columns:repeat(3,1fr)}.pair .wide{grid-column:auto}}
.note{margin:6px 0 8px;text-align:center;color:var(--mut);font-size:12px}@media (min-width:640px){.pair{gap:12px;padding:0 20px}}
footer{max-width:760px;margin:0 auto;padding:0 16px 40px;color:var(--mut);font-size:12px;text-align:center}
'''
# a book (kind 'book', 2026-12-31) shows its main title; its tile is our own drawing of the words, never the cover
name = lambda x: x.get('short') or x['link_title_30']
li = ''.join(f'''<li class="c" data-d="{x['date']}" data-s="{x['slug']}"><a class="pic" data-p="{x['slug']}" href="{url(x['asin'])}" {REL} tabindex="-1" aria-hidden="true"><img src="/img/{x['slug']}.webp" alt="" loading="lazy"></a><h2>{E(name(x))}</h2><p>{E(x['line'])}</p><a class="buy" data-p="{x['slug']}" href="{url(x['asin'])}" {REL} aria-label="Buy {E(name(x))} on Amazon">Buy on Amazon</a></li>''' for x in P)
# The Instagram profile links to this page, so the product in today's ad always comes first (same 06:00 CT switch as /now)
first = '''const q=new URLSearchParams(location.search).get('at'),t=q?Date.parse(q+'T18:00:00Z'):Date.now(),u=document.querySelector('ul');
let c=u.children[0];for(const l of u.children)if(Date.parse(l.dataset.d+'T12:00:00Z')<=t)c=l;u.prepend(c);document.body.dataset.top=c.dataset.s;'''
FOOT = AD.replace('#ad · ', '').replace('Product image is an AI render', 'Product images are AI renders').replace('photo.', 'photos.') + ' Book tiles are our own drawings, not the covers.'
open(f'{R}/public/index.html', 'w').write((HEAD % ('Net Worth Clips · Gear from our videos', css)).replace('<head>', '<head><link rel="icon" href="/img/logo.svg">') + f'<header><img src="/img/logo.svg" alt="Net Worth Clips"><h1>GEAR FROM OUR VIDEOS</h1><p>Tap a product to open it on Amazon.</p></header><a class="merch" data-p="merch" href="{SHOP}" rel="noopener"><span><b>Net Worth Clips merch</b><small>Tees, hoodies and hats in our own shop</small></span><i aria-hidden="true">→</i></a><nav class="pair" aria-label="Partner links"><a class="merch" data-p="audible" href="{AUD}" {REL}><span><b>Audible</b><small>Hear our story books. Trial for new members</small></span></a><a class="merch" data-p="tv" href="{TV}" {REL}><span><b>TradingView</b><small>Charts and stock screeners</small></span></a><a class="merch wide" data-p="sa" href="{SA}" {REL}><span><b>Stock Analysis</b><small>Free company numbers and financials. Pro is paid</small></span></a></nav><p class="note">Partner links: we may earn if you sign up or subscribe.</p><ul>{li}</ul><footer>{FOOT}</footer><script>{first}</script><script>{COUNTJS}</script></body></html>\n')
# today's product
css = '''main{max-width:480px;margin:0 auto;padding:20px 20px 40px;display:grid;gap:18px}
#im{height:min(38vh,300px);width:auto;max-width:86%;object-fit:contain;justify-self:center;display:block}
h1{font-size:19px;font-weight:700;line-height:1.35;margin:0;overflow-wrap:anywhere}
.all{justify-self:center;margin-top:36px;padding:10px;color:var(--mut);font-size:14px}
'''
f = P[0]
rows = json.dumps([[x['date'], x['slug'], x['asin'], x['title'], x['link_title_30'], x.get('kind') == 'book'] for x in P], ensure_ascii=False).replace('<', '\\u003c')
js = '''const P=%s,q=new URLSearchParams(location.search).get('at'),t=q?Date.parse(q+'T18:00:00Z'):Date.now();
let c=P[0];for(const p of P)if(Date.parse(p[0]+'T12:00:00Z')<=t)c=p;
document.getElementById('im').src='/img/'+c[1]+'.webp';document.getElementById('im').alt=c[4]+(c[5]?' (our drawing of the title)':' (AI render)');
if(c[5])document.querySelector('.ad').textContent='#ad · As an Amazon Associate we earn from qualifying purchases.';
document.getElementById('ti').textContent=c[3];document.getElementById('go').href='https://www.amazon.com/dp/'+c[2]+'?tag=%s';
document.getElementById('go').dataset.p=document.body.dataset.top=c[1];''' % (rows, TAG)
os.makedirs(f'{R}/public/now', exist_ok=True)
open(f'{R}/public/now/index.html', 'w').write(HEAD % ('Buy on Amazon: the product in our newest video', css) + f'''<main><p class="ad">{AD}</p><img id="im" src="/img/{f['slug']}.webp" alt="{E(f['link_title_30'])} (AI render)"><h1 id="ti">{E(f['title'])}</h1><a class="buy" id="go" href="{url(f['asin'])}" {REL}>{BTN}</a><a class="all" href="/">All products from our videos</a></main><script>{js}</script><script>{COUNTJS}</script></body></html>\n''')
print('built', len(P), 'products')
