import json
from playwright.sync_api import sync_playwright
from PIL import Image
P=[x for x in json.load(open('/home/claude/networthclips-links/products.json')) if x.get('kind')=='book']
L={'sb01':['The','Intelligent','Investor'],'sb02':['The Most','Important','Thing'],'sb03':['Rogue','Trader'],'sb04':['Winning on','Wall Street'],'sb05':['The Little Book','of Common','Sense Investing'],'sb06':['The','Psychology','of Money']}
SZ={'sb03':156,'sb05':74,'sb04':104,'sb02':108,'sb01':108,'sb06':102}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':640,'height':640})
    for x in P:
        k=x['slug']; ls=L[k]
        open('/home/claude/story/_t.html','w').write(f'''<style>@font-face{{font-family:BG;font-weight:800;src:url(node_modules/@fontsource/bricolage-grotesque/files/bricolage-grotesque-latin-800-normal.woff2)}}@font-face{{font-family:BG;font-weight:500;src:url(node_modules/@fontsource/bricolage-grotesque/files/bricolage-grotesque-latin-500-normal.woff2)}}
body{{margin:0;width:640px;height:640px;background:#0F1217;color:#F3F5F8;font-family:BG;display:flex;flex-direction:column;justify-content:center;box-sizing:border-box;padding:0 36px}}h1{{margin:0;font-weight:800;font-size:{SZ[k]}px;line-height:1.02;letter-spacing:-.025em}}h1 b{{color:#8CC4FF;font-weight:800}}p{{margin:26px 0 0;font-size:38px;font-weight:500;color:#A3ACB9}}</style><h1 style="white-space:nowrap">{'<br>'.join(ls[:-1])}<br><b>{ls[-1]}</b></h1><p>{x['author']}</p>''')
        pg.goto('file:///home/claude/story/_t.html'); pg.evaluate('document.fonts.ready'); w=pg.evaluate("Math.max(...[...document.querySelectorAll('h1,p')].map(e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect().right}))"); print(k,round(w))
        pg.screenshot(path='/tmp/t.png'); Image.open('/tmp/t.png').save(f'/home/claude/networthclips-links/public/img/{k}.webp',quality=88)
