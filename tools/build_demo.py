# Builds the Solar System Drive expanded demo (static site) from data/boards.json and the page templates below.
import os,re,json,html,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=HERE+'/site'
esc=html.escape
LIVE='https://darkskyhub.github.io/solar-system-drive/'
BASE='/ssd-expanded-demo/'
DEMO_URL='https://darkskyhub.github.io/ssd-expanded-demo/'
from demo_content import ZONES,KNOW,LIVE as _L
KB={k['page']:k for k in KNOW}

# ---------------------------------------------------------------- data
def load_data():
    return json.load(open(HERE+'/data/boards.json'))

LEGS=[('east','East','Mudgee road to Western Sydney Airport'),('south','South','Dubbo, Parkes, West Wyalong'),('north','North','Narrabri, Moree, Goondiwindi'),('west','West','Bugaldie to Bourke, Lightning Ridge spur'),('farwest','Far West','Nyngan, Cobar, Wilcannia'),('newengland','New England','Oxley to Armidale, Port Macquarie spur'),('hunter','Hunter','Merriwa to Newcastle Airport')]
LEGN={a:b for a,b,c in LEGS}
PLANET_IMG={'saturn':'saturn.png','uranus':'uranus.png','neptune':'neptune.png','pluto':'pluto.png','sun':'sun-board.png'}
BTN_BASE="inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-md text-sm font-medium transition-[color,background-color,transform,opacity] duration-150 ease-[var(--ease-out)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring/70 disabled:pointer-events-none disabled:opacity-50 active:scale-[0.98]"
BTN_PRI=BTN_BASE+" bg-primary text-primary-foreground hover:bg-primary/90 h-11 min-h-11 px-4"
BTN_OUT=BTN_BASE+" border border-border bg-transparent text-foreground hover:bg-secondary h-11 min-h-11 px-4"
H2='text-3xl'
UL='divide-y divide-border rounded-xl bg-card shadow-[var(--shadow-border)]'
ARROW_R='<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-arrow-right size-4" aria-hidden="true"><path d="M5 12h14"></path><path d="m12 5 7 7-7 7"></path></svg>'
ARROW_L='<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-arrow-left size-4" aria-hidden="true"><path d="m12 19-7-7 7-7"></path><path d="M19 12H5"></path></svg>'

# ---------------------------------------------------------------- chrome (header and footer copied from the live app, links made absolute)
chrome=open(HERE+'/chrome_src.html').read()
header=chrome[chrome.find('<header'):chrome.find('</header>')+9]
footer=chrome[chrome.find('<footer'):chrome.find('</footer>')+9]
header=re.sub(r'<a class="hidden items-center gap-2 rounded-full border border-border.*?</a>','',header,flags=re.S)
def absolutise(h):
    h=h.replace('href="/solar-system-drive/"','href="'+BASE+'"') if False else h
    h=h.replace('"/solar-system-drive/','"'+LIVE)
    return h
header=absolutise(header).replace(' text-foreground active"',' text-muted-foreground"').replace(' data-status="active" aria-current="page"','')
# the logo returns to the demo home
header=header.replace('aria-label="Solar System Drive home" href="'+LIVE+'"','aria-label="Expanded demo home" href="'+BASE+'"',1)
footer=absolutise(footer).replace('aria-label="Solar System Drive home" href="'+LIVE+'"','aria-label="Expanded demo home" href="'+BASE+'"',1)
footer=footer.replace('Telescope \u2014 the heart','Telescope, the heart')
MENU_JS='''<script>(function(){var b=document.querySelector('button[aria-controls="mobile-nav"]');if(!b)return;var L="@LIVE@";var H="@BASE@";var items=[["Journey","journey"],["Routes","scenic"],["Country","country"],["The Park","park"],["Tips","tips"]];var menu=b.innerHTML;var x='<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-x" aria-hidden="true"><path d="M18 6 6 18"></path><path d="m6 6 12 12"></path></svg>';b.addEventListener('click',function(){var n=document.getElementById('mobile-nav');if(n){n.remove();b.setAttribute('aria-expanded','false');b.setAttribute('aria-label','Open menu');b.innerHTML=menu;return}n=document.createElement('nav');n.id='mobile-nav';n.className='border-t border-border px-4 py-3 lg:hidden';n.setAttribute('aria-label','Mobile');var d=document.createElement('div');d.className='mx-auto flex max-w-6xl flex-col';var h=document.createElement('a');h.href=H;h.className='flex min-h-11 items-center text-sm';h.textContent='Expanded demo';d.appendChild(h);items.forEach(function(i){var a=document.createElement('a');a.href=L+i[1];a.className='flex min-h-11 items-center text-sm';a.textContent=i[0]+' (current app)';d.appendChild(a)});n.appendChild(d);document.querySelector('header').appendChild(n);b.setAttribute('aria-expanded','true');b.setAttribute('aria-label','Close menu');b.innerHTML=x})})();</script>'''.replace('@LIVE@',LIVE).replace('@BASE@',BASE)

CSS_EXTRA='''
.obj-aspect{aspect-ratio:4/3}.obj-wrap{white-space:normal;height:auto;padding-top:.5rem;padding-bottom:.5rem;line-height:1.25}
.demo-banner{background:#3a2a05;border-bottom:1px solid #b8860b;color:#ffe9b0}
.demo-banner strong{letter-spacing:.14em;text-transform:uppercase;font-size:.75rem}
.wrap{max-width:72rem;margin:0 auto;padding-left:1rem;padding-right:1rem}
.sec{padding-top:2.5rem;padding-bottom:2.5rem}
.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:1px}
.stats>div{padding:1.25rem 1rem}
.chips{display:flex;gap:.5rem;overflow-x:auto;padding:.5rem 0;-webkit-overflow-scrolling:touch;scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;min-height:2.75rem;padding:0 1rem;border-radius:999px;border:1px solid var(--color-border);background:transparent;color:inherit;font-size:.875rem;cursor:pointer}
.chip[aria-pressed=true]{background:var(--color-primary);color:var(--color-primary-foreground);border-color:var(--color-primary)}
.sticky-chips{position:sticky;top:4rem;z-index:30;background:rgba(7,9,15,.94);backdrop-filter:blur(8px);border-bottom:1px solid var(--color-border)}
.mapbox{position:relative;border-radius:.75rem;overflow:hidden;background:#0b1019;box-shadow:var(--shadow-border)}
#map{display:block;width:100%;height:auto;aspect-ratio:1090/690;touch-action:pan-y;cursor:grab;user-select:none}
#map.zoomed{touch-action:none}
.land path{fill:#1b2231;stroke:#3a455c;stroke-width:.8}
.band path{fill:#ffd966;fill-opacity:.22;stroke:#c99a00;stroke-opacity:.7;stroke-width:.8}
.leg{fill:none;stroke-linecap:round;stroke-linejoin:round;stroke-width:var(--lw,3);transition:opacity .15s}
.z0{stroke:#9aa3ad}.z1{stroke:#10c9a0}.z2{stroke:#ff8c2a}.z3{stroke:#a56be0}.z4{stroke:#e05dd6}
.dim{opacity:.12}
.mk{cursor:pointer}.mk .hit{fill:transparent}
.mk.ex .sh{fill:#6aa5ff;stroke:#fff}.mk.nw .sh{fill:#ff5a52;stroke:#fff}
.mk.sel .sh{stroke:#ffd966;stroke-width:2.2}
.mk.hide{display:none}
.mklab{font:600 10px system-ui,sans-serif;fill:#fff;paint-order:stroke;stroke:#07090f;stroke-width:3px;pointer-events:none}
.mbtns{display:flex;gap:.5rem;margin-top:.75rem}
.mbtns button{min-width:2.75rem;height:2.75rem;padding:0 1rem;border-radius:.5rem;border:1px solid var(--color-border);background:transparent;color:#fff;font-size:.875rem;cursor:pointer}
.legend{display:flex;flex-wrap:wrap;gap:.5rem 1rem;font-size:.75rem}
.legend i{display:inline-block;width:1.5rem;height:.25rem;border-radius:2px;vertical-align:middle;margin-right:.375rem}
.legend b{display:inline-block;width:.75rem;height:.75rem;vertical-align:middle;margin-right:.375rem;border:1px solid #fff}
.panel{border-radius:.75rem;background:var(--color-card);box-shadow:var(--shadow-border);padding:1rem}
.tag{display:inline-block;font-size:.6875rem;letter-spacing:.12em;text-transform:uppercase;padding:.125rem .5rem;border-radius:999px;border:1px solid var(--color-border)}
.tag.ex{border-color:#6aa5ff;color:#9fc3ff}.tag.nw{border-color:#ff5a52;color:#ff9a95}
.bcard{border-radius:.75rem;background:var(--color-card);box-shadow:var(--shadow-border)}
.bcard[hidden]{display:none}
.bsum{list-style:none;display:flex;gap:.75rem;align-items:center;min-height:4.5rem;padding:.75rem 1rem;cursor:pointer}
.bsum::-webkit-details-marker{display:none}
.bthumb{width:3.25rem;height:3.25rem;flex:0 0 auto;border-radius:.5rem;object-fit:cover;background:#10151f}
.bchev{transition:transform .15s;flex:0 0 auto}
details[open]>.bsum .bchev{transform:rotate(90deg)}
.bbody{padding:0 1rem 1rem}
.kgrid{display:grid;gap:.75rem;grid-template-columns:1fr}
.kfacts{display:grid;grid-template-columns:repeat(2,1fr);gap:1px}
.kfacts>div{padding:1.25rem 1rem}
.cols2{display:grid;gap:2.5rem;grid-template-columns:1fr}
@media(min-width:48rem){.stats{grid-template-columns:repeat(4,1fr)}.kfacts{grid-template-columns:repeat(3,1fr)}.kgrid{grid-template-columns:repeat(2,1fr)}.wrap{padding-left:1.5rem;padding-right:1.5rem}}
@media(min-width:64rem){.cols2{grid-template-columns:1fr 1fr}.maprow{display:grid;grid-template-columns:2fr 1fr;gap:1.5rem}}
.footnote{font-size:.75rem;color:var(--color-muted-foreground)}
.kcard{display:block;border-radius:.75rem;background:var(--color-card);box-shadow:var(--shadow-border);overflow:hidden}
.kcard img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block}
.kcard div{padding:1rem}
'''

def head(title,desc,path,hero=None):
    url=DEMO_URL+path
    og=f'<meta property="og:image" content="{LIVE}og.jpg"/>'
    return f'''<!DOCTYPE html><html lang="en-AU" class="dark"><head><meta charSet="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"/><meta name="robots" content="noindex"/><link rel="stylesheet" href="{BASE}assets/styles.css"/><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"/><meta property="og:title" content="{esc(title)}"/><meta property="og:description" content="{esc(desc)}"/><meta property="og:type" content="website"/><meta property="og:url" content="{url}"/>{og}<link rel="canonical" href="{url}"/><style>{CSS_EXTRA}</style><meta name="theme-color" content="#07090f"/><meta name="color-scheme" content="dark"/><link rel="icon" type="image/svg+xml" href="{BASE}favicon.svg"/><link rel="icon" type="image/png" sizes="32x32" href="{BASE}favicon-32.png"/><link rel="apple-touch-icon" href="{BASE}apple-touch-icon.png"/><link rel="manifest" href="{BASE}manifest.webmanifest"/></head>'''

BANNER=f'<div class="demo-banner"><div class="wrap" style="padding-top:.75rem;padding-bottom:.75rem"><p class="text-sm"><strong>Proposed, demonstration only</strong><span class="mx-1.5">\u00b7</span>This is a pitch demo of a possible expansion. Only the boards marked Existing are on the road today. Nothing here is approved or committed.</p></div></div>'

def shell(body,js=''):
    return f'<body><div class="flex min-h-dvh flex-col star-wash"><a href="#main" class="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 focus:z-50 focus:rounded-md focus:bg-primary focus:px-3 focus:py-2 focus:text-primary-foreground">Skip to content</a>{header}{BANNER}<main id="main" class="flex-1">{body}</main>{footer}</div>{MENU_JS}{js}</body></html>'

def credit_line(c):
    t,a,u=c
    return f'{esc(t)}. Image: {esc(a)}. <a class="text-primary underline-offset-4 hover:underline" href="{u}" target="_blank" rel="noreferrer">Source</a>'

def p(t,cls='mt-3 text-muted-foreground'): return f'<p class="{cls}">{esc(t)}</p>'

# ---------------------------------------------------------------- knowledge pages
CREDITS={}
for k in KNOW: CREDITS.update(k['credits'])
EXTRA_CREDITS={'voyager-rocket':('A Titan IIIE-Centaur with Voyager 1 (Voyager 2 launched on the same type of rocket)','NASA','https://commons.wikimedia.org/wiki/File:Titan_3E_with_Voyager_1.jpg'),
 'newhorizons-craft':('New Horizons (artist concept)','NASA/Joseph Olmsted (STScI)','https://commons.wikimedia.org/wiki/File:Artist%27s_Illustration_of_New_Horizons_Spacecraft_(2021-001).png'),
 'newhorizons-rocket':('Atlas V 551 launching New Horizons, 19 January 2006','NASA/Ken Thornsley','https://commons.wikimedia.org/wiki/File:Atlas_V_551_launches_with_New_Horizons.jpg')}
CREDITS.update(EXTRA_CREDITS)
def img_src(k): return f'{BASE}img/{k}.svg'

def know_page(o,boards):
    title=o['title']; ttl=f"{title} | Solar System Drive, expanded demo"
    desc=o['lead'] if len(o['lead'])<200 else o['lead'][:197]+'...'
    hero=o['hero']; hc=CREDITS[hero]
    heroblk=f'''<div class="wrap" style="padding-top:2.5rem;padding-bottom:2.5rem"><div class="cols2"><div><div class="overflow-hidden rounded-xl"><img src="{img_src(hero)}" alt="{esc(title)}, image from NASA" class="img-frame w-full object-cover"/></div><p class="mt-3 text-xs text-muted-foreground">{credit_line(hc)}</p></div><div><p class="text-xs tracking-[0.22em] text-primary uppercase">{esc(o['kicker'])}</p><h1 class="mt-3 text-5xl sm:text-7xl">{esc(title)}</h1>{p(o['lead'],'mt-5 text-muted-foreground')}<div class="mt-8 flex flex-wrap gap-3"><a class="{BTN_PRI}" href="{BASE}#map-section">Back to the map</a><a class="{BTN_OUT}" href="{BASE}">Demo home</a></div></div></div></div>'''
    facts=[('Type',o['kind']),('Distance',o['au']),('On the Drive',o['drive']),('First reached',o['found']),('Spacecraft',o['moons']),('Note',o['diameter'] if o['diameter']!='Not applicable' else o['orbit'])]
    dl=''.join(f'<div><dt class="text-xs tracking-[0.16em] text-muted-foreground uppercase">{esc(k)}</dt><dd class="mt-2 text-sm">{esc(v)}</dd></div>' for k,v in facts)
    factsblk=f'<section class="border-y border-border bg-card"><dl class="wrap kfacts">{dl}</dl></section>'
    left=f'<h2 class="{H2}">What it is</h2>'+''.join(p(t) for t in o['what'])
    mis=''.join(f'<li class="px-4 py-3 text-sm"><span class="block text-foreground">{esc(n)}</span><span class="mt-1 block text-muted-foreground">{esc(d)}</span></li>' for n,d in o['missions'])
    left+=f'<h2 class="mt-10 {H2}">Spacecraft that studied it</h2><ul class="mt-3 {UL}">{mis}</ul>'
    hist=''.join(f'<li class="px-4 py-3 text-sm"><span class="block text-foreground">{esc(y)}</span><span class="mt-1 block text-muted-foreground">{esc(d)}</span></li>' for y,d in o['history'])
    left+=f'<h2 class="mt-10 {H2}">Discovery and exploration</h2><ul class="mt-3 {UL}">{hist}</ul>'
    right=f'<h2 class="{H2}">Why it matters</h2>'+''.join(p(t) for t in o['matters'])
    right+=f'<h2 class="mt-10 {H2}">Scale and real distance</h2><dl class="mt-3 grid gap-px rounded-xl bg-card shadow-[var(--shadow-border)]"><div class="px-4 py-4"><dt class="text-xs tracking-[0.16em] text-muted-foreground uppercase">On the Drive</dt><dd class="mt-2 text-sm">{esc(o["scale"])}</dd></div><div class="px-4 py-4"><dt class="text-xs tracking-[0.16em] text-muted-foreground uppercase">In space</dt><dd class="mt-2 text-sm">{esc(o["real"])}</dd></div><div class="px-4 py-4"><dt class="text-xs tracking-[0.16em] text-muted-foreground uppercase">Scale</dt><dd class="mt-2 text-sm">1 to 38 million. 1 AU, the distance from Earth to the Sun, is 3.94 km on the Drive.</dd></div></dl>'
    right+=f'<h2 class="mt-10 {H2}">Where to look</h2><p class="mt-3 text-sm text-muted-foreground">{esc(o["boards_note"])} These boards are proposed, and are shown here for demonstration only.</p>'
    fl=[b for b in boards if b['slug'] in o['flagship']]
    if fl:
        lis=''.join(f'<li><a href="{BASE}#{b["slug"]}" class="flex min-h-14 items-center justify-between gap-3 px-4 py-3 text-sm hover:bg-secondary"><span><span class="block text-foreground">{esc(b["name"])}</span><span class="text-xs text-muted-foreground">{b["km"]} km, {b["au"]} AU. {esc(LEGN[b["leg"]])} leg. {esc(b["eclipse_text"])}</span></span><span class="inline-flex shrink-0 items-center gap-1 text-xs text-primary">On the map{ARROW_R}</span></a></li>' for b in fl)
        right+=f'<ul class="mt-6 {UL}">{lis}</ul>'
    main_cols=f'<section class="wrap sec" style="padding-top:3.5rem;padding-bottom:3.5rem"><div class="cols2"><div>{left}</div><div>{right}</div></div></section>'
    fig=lambda k,cap:f'<figure class="overflow-hidden rounded-xl bg-card shadow-[var(--shadow-border)]"><img src="{img_src(k)}" alt="{esc(CREDITS[k][0])}" loading="lazy" class="img-frame obj-aspect w-full object-cover"/><figcaption class="px-4 py-3 text-xs text-muted-foreground"><span class="block text-sm text-foreground">{esc(cap)}</span>{credit_line(CREDITS[k])}</figcaption></figure>'
    imgs=f'<section class="wrap" style="padding-bottom:3.5rem"><h2 class="{H2}">The spacecraft and its rocket</h2><div class="kgrid mt-6">{fig(o["craft_k"],"Spacecraft: "+o["feat"])}{fig(o["rocket_k"],"Launch rocket: "+o["feat_rocket"])}</div></section>'
    i=KNOW.index(o); prv=KNOW[i-1] if i>0 else None; nxt=KNOW[i+1] if i<len(KNOW)-1 else None
    nb=lambda x,d:f'<a href="{BASE}{x["page"]}/" class="{BTN_OUT} obj-wrap">{ARROW_L+esc(x["short"]) if d=="p" else esc(x["short"])+ARROW_R}</a>'
    nav=f'<nav class="wrap flex items-center justify-between gap-4" style="padding-top:3rem;padding-bottom:3rem" aria-label="Adjacent cards">{nb(prv,"p") if prv else "<span></span>"}{nb(nxt,"n") if nxt else "<span></span>"}</nav>'
    cta=f'<section class="border-y border-border bg-card"><div class="wrap flex flex-col gap-4 md:flex-row md:justify-between" style="padding-top:2.5rem;padding-bottom:2.5rem"><div><h2 class="{H2}">The Solar System Drive today</h2><p class="mt-2 max-w-xl text-sm text-muted-foreground">The planets are on the road now, near Coonabarabran. The current app has every existing board.</p></div><a class="{BTN_PRI}" href="{LIVE}">Open the current app</a></div></section>'
    body=f'<article>{heroblk}{factsblk}{main_cols}{imgs}{cta}{nav}</article>'
    return head(ttl,desc,o['page']+'/')+shell(body)

# ---------------------------------------------------------------- map
def map_block(boards):
    import map_gen as M
    X0,Y0,W,H=-570,-345,1090,690
    mk=[]
    key_labels={'wilcannia','western-sydney-airport','newcastle-airport','port-macquarie-observatory','goondiwindi-qld','bourke','west-wyalong'}
    sun=M.P(*M.SSO)
    for b in boards:
        x,y=M.P(b['lat'],b['lon'])
        b['_xy']=(x,y)
        cls='ex' if b['status']=='existing' else 'nw'
        lab=f'<text class="mklab" data-x="{1 if x>230 else 0}">{esc(b["name"].replace(" Observatory",""))}</text>' if b['slug'] in key_labels else f'<text class="mklab opt" data-x="{1 if x>230 else 0}">{esc(b["name"].replace(" Observatory",""))}</text>'
        shape='<rect class="sh" x="-4" y="-4" width="8" height="8" stroke-width="1.5"/>' if cls=='ex' else '<circle class="sh" r="4.5" stroke-width="1.5"/>'
        mk.append(f'<g class="mk {cls}" data-slug="{b["slug"]}" data-leg="{b["leg"]}" data-key="{1 if b["slug"] in key_labels else 0}" transform="translate({x:.1f},{y:.1f})" tabindex="0" role="button" aria-label="{esc(b["name"])}, {b["km"]} km"><circle class="hit" r="11"/><g class="shp">{shape}</g>{lab}</g>')
    sunm=f'<g class="mk sun" data-slug="sun-siding-spring" data-leg="all" data-key="1" transform="translate({sun[0]:.1f},{sun[1]:.1f})" tabindex="0" role="button" aria-label="The Sun, Siding Spring Observatory"><circle class="hit" r="12"/><g class="shp"><circle r="7" fill="#ffcc00" stroke="#111" stroke-width="1.5"/></g><text class="mklab" data-x="0">The Sun</text></g>'
    svg=f'<svg id="map" viewBox="{X0} {Y0} {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Map of the seven legs of the expanded Solar System Drive from Siding Spring Observatory"><g class="land">{M.land_svg()}</g><g class="band">{M.band_svg()}</g><g id="legs">{M.legs_svg()}</g><g id="mks">{"".join(mk)}{sunm}</g></svg>'
    return svg

def card_for(b,objs):
    ob=b['object']; planet=ob in PLANET_IMG
    status='Existing' if b['status']=='existing' else 'Proposed'
    tag=f'<span class="tag {"ex" if b["status"]=="existing" else "nw"}">{status}</span>'
    if planet:
        img=f'<img class="bthumb" src="{LIVE}images/{PLANET_IMG[ob]}" alt="" loading="lazy" width="52" height="52"/>'
    elif b['page']:
        img=f'<img class="bthumb" src="{BASE}img/{KB[b["page"]]["hero"]}.svg" alt="" loading="lazy" width="52" height="52"/>'
    else:
        img=f'<span class="bthumb" style="display:flex;align-items:center;justify-content:center;font-size:.6875rem;color:var(--color-muted-foreground);text-align:center;line-height:1.1">{b["km"]} km</span>'
    z=objs.get(ob,{})
    title=z.get('title') or ob.title()
    body=''
    if planet:
        body+=p(f"The board shows {ob.title()}. This board is on the road today." if b['status']=='existing' else f"The board would show {ob.title()}.",'mt-1 text-sm text-muted-foreground')
    elif z:
        body+=f'<p class="mt-1 text-sm text-foreground">{esc(z["title"])}</p>'+p(z['lead'],'mt-2 text-sm text-muted-foreground')
    rows=[('Leg',LEGN[b['leg']]+' leg'),('Road distance from the Sun',f"{b['km']} km"),('Scale distance',f"{b['au']} AU"),('Eclipse, 22 July 2028',b['eclipse_text']),('Location',b['label'])]
    dl=''.join(f'<div class="py-2"><dt class="text-xs tracking-[0.14em] text-muted-foreground uppercase">{esc(k)}</dt><dd class="mt-1 text-sm">{esc(v)}</dd></div>' for k,v in rows)
    body+=f'<dl class="mt-3 grid" style="grid-template-columns:1fr 1fr;gap:0 1rem">{dl}</dl>'
    if b.get('note'): body+=p(b['note'],'mt-2 text-xs text-muted-foreground')
    links=[]
    for lk,lt in b.get('live_links',[]): links.append(f'<a class="{BTN_PRI}" href="{LIVE}objects/{lk}/">{esc(lt)}</a>')
    if b['page']: links.append(f'<a class="{BTN_PRI}" href="{BASE}{b["page"]}/">Read the full card{ARROW_R}</a>')
    links.append(f'<button type="button" class="{BTN_OUT}" data-show="{b["slug"]}">Show on map</button>')
    body+=f'<div class="mt-4 flex flex-wrap gap-2">{"".join(links)}</div>'
    # a photo dropped at photos/<slug>.jpg is shown first; otherwise the photo from the current app (if published); otherwise nothing
    live=(LIVE+b['photo_live']) if b.get('photo_live') else None
    onerr=(f"this.onerror=function(){{this.parentNode.remove()}};this.src='{live}'") if live else "this.parentNode.remove()"
    photo=f'<figure class="mt-4 overflow-hidden rounded-xl"><img src="{BASE}photos/{b["slug"]}.jpg" alt="The board at {esc(b["label"])}" loading="lazy" class="img-frame w-full object-cover" onerror="{onerr}"/></figure>'
    sub=f'{b["km"]} km \u00b7 {esc(z.get("short") or title) if not planet else ob.title()}'
    return f'''<li class="bcard" id="{b['slug']}" data-leg="{b['leg']}" data-km="{b['km']}"><details><summary class="bsum">{img}<span class="min-w-0 flex-1"><span class="block text-base text-foreground">{esc(b['name'])}</span><span class="block text-xs text-muted-foreground">{sub} \u00b7 {esc(LEGN[b['leg']])}</span><span class="mt-1 block">{tag}</span></span><svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="bchev size-4 text-muted-foreground" aria-hidden="true"><path d="m9 18 6-6-6-6"></path></svg></summary><div class="bbody">{body}{photo}</div></details></li>'''

MAP_JS=r'''<script>
(function(){
var svg=document.getElementById('map');if(!svg)return;
var DATA=JSON.parse(document.getElementById('bdata').textContent);
var FULL={x:-570,y:-345,w:1090,h:690},vb={x:FULL.x,y:FULL.y,w:FULL.w,h:FULL.h};
var legsG=document.getElementById('legs'),mks=[].slice.call(svg.querySelectorAll('.mk'));
var panel=document.getElementById('panel'),cur='all',selected=null;
function setvb(){svg.setAttribute('viewBox',vb.x+' '+vb.y+' '+vb.w+' '+vb.h);var pxw=svg.getBoundingClientRect().width||358;var u=vb.w/pxw;svg.style.setProperty('--lw',(2*u).toFixed(2));var zoomed=vb.w<FULL.w*0.6;
 mks.forEach(function(m){var sh=m.querySelector('.shp'),hit=m.querySelector('.hit'),l=m.querySelector('text');sh.setAttribute('transform','scale('+((zoomed?0.9:0.7)*u).toFixed(3)+')');hit.setAttribute('r',(11*u).toFixed(2));
  if(l){var fs=(zoomed?10.5:9)*u;l.style.fontSize=fs.toFixed(2)+'px';l.style.strokeWidth=(3*u).toFixed(2)+'px';var off=(8*u);if(l.dataset.x==='1'){l.setAttribute('text-anchor','end');l.setAttribute('x',-off)}else{l.removeAttribute('text-anchor');l.setAttribute('x',off)}l.setAttribute('y',(4*u).toFixed(2));
   var show=(m.dataset.key==='1')?(vb.w<FULL.w*0.97?true:true):zoomed;l.style.display=show?'':'none'}});
 svg.classList.toggle('zoomed',vb.w<FULL.w*0.97)}
function clamp(){vb.w=Math.min(FULL.w,Math.max(60,vb.w));vb.h=vb.w*FULL.h/FULL.w;vb.x=Math.min(FULL.x+FULL.w-vb.w*.5,Math.max(FULL.x-vb.w*.5,vb.x));vb.y=Math.min(FULL.y+FULL.h-vb.h*.5,Math.max(FULL.y-vb.h*.5,vb.y))}
function zoomAt(f,cx,cy){var nx=cx-(cx-vb.x)*f,ny=cy-(cy-vb.y)*f;vb.x=nx;vb.y=ny;vb.w*=f;clamp();setvb()}
function ctr(){return [vb.x+vb.w/2,vb.y+vb.h/2]}
document.getElementById('zin').onclick=function(){var c=ctr();zoomAt(.6,c[0],c[1])};
document.getElementById('zout').onclick=function(){var c=ctr();zoomAt(1/.6,c[0],c[1])};
function reset(){vb={x:FULL.x,y:FULL.y,w:FULL.w,h:FULL.h};setvb()}
document.getElementById('zreset').onclick=function(){setLeg('all')};
var drag=null,moved=0;
svg.addEventListener('pointerdown',function(e){if(!svg.classList.contains('zoomed')&&e.pointerType==='touch')return;drag={x:e.clientX,y:e.clientY,vx:vb.x,vy:vb.y};moved=0;svg.setPointerCapture(e.pointerId)});
svg.addEventListener('pointermove',function(e){if(!drag)return;var r=svg.getBoundingClientRect(),k=vb.w/r.width;var dx=e.clientX-drag.x,dy=e.clientY-drag.y;moved=Math.max(moved,Math.abs(dx)+Math.abs(dy));vb.x=drag.vx-dx*k;vb.y=drag.vy-dy*k;clamp();setvb()});
svg.addEventListener('pointerup',function(){drag=null});
svg.addEventListener('wheel',function(e){e.preventDefault();var r=svg.getBoundingClientRect();var cx=vb.x+(e.clientX-r.left)/r.width*vb.w,cy=vb.y+(e.clientY-r.top)/r.height*vb.h;zoomAt(e.deltaY<0?.8:1.25,cx,cy)},{passive:false});
function find(slug){for(var i=0;i<DATA.length;i++)if(DATA[i].slug===slug)return DATA[i]}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function show(slug,center){var b=find(slug);if(!b)return;selected=slug;mks.forEach(function(m){m.classList.toggle('sel',m.dataset.slug===slug)});
 var h='<p class="tag '+(b.status==='existing'?'ex':'nw')+'">'+(b.status==='existing'?'Existing':'Proposed')+'</p><h3 class="mt-2 text-2xl">'+esc(b.name)+'</h3><p class="mt-1 text-sm text-muted-foreground">'+esc(b.leg_name)+(b.leg_name?' leg. ':'')+esc(b.shows)+'</p><dl class="mt-3 grid" style="grid-template-columns:1fr 1fr;gap:.5rem 1rem"><div><dt class="text-xs tracking-[0.14em] text-muted-foreground uppercase">Road km</dt><dd class="text-sm">'+b.km+'</dd></div><div><dt class="text-xs tracking-[0.14em] text-muted-foreground uppercase">Scale AU</dt><dd class="text-sm">'+b.au+'</dd></div><div style="grid-column:1/3"><dt class="text-xs tracking-[0.14em] text-muted-foreground uppercase">Eclipse 22 July 2028</dt><dd class="text-sm">'+esc(b.eclipse_text)+'</dd></div></dl><div class="mt-3 flex flex-wrap gap-2"><a class="'+BTN+'" href="#'+b.slug+'" data-open="'+b.slug+'">Open the board card</a></div>';
 panel.innerHTML=h;
 if(center&&b.xy){var c=[b.xy[0],b.xy[1]];if(vb.w>520){vb.w=420;vb.h=vb.w*FULL.h/FULL.w}vb.x=c[0]-vb.w/2;vb.y=c[1]-vb.h/2;clamp();setvb()}}
var BTN=document.getElementById('bdata').dataset.btn;
mks.forEach(function(m){m.addEventListener('click',function(){if(moved>4)return;show(m.dataset.slug,false)});m.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();show(m.dataset.slug,false)}})});
panel.addEventListener('click',function(e){var a=e.target.closest('[data-open]');if(!a)return;e.preventDefault();openCard(a.dataset.open)});
function openCard(slug){var li=document.getElementById(slug);if(!li)return;if(li.hidden){setLeg('all')}var d=li.querySelector('details');d.open=true;li.scrollIntoView({behavior:'smooth',block:'start'});if(history.replaceState)history.replaceState(null,'','#'+slug)}
document.getElementById('cards').addEventListener('click',function(e){var b=e.target.closest('[data-show]');if(!b)return;var m=document.getElementById('map-section');m.scrollIntoView({behavior:'smooth',block:'start'});show(b.dataset.show,true)});
function bbox(leg){var xs=[],ys=[];DATA.forEach(function(b){if(leg==='all'||b.leg===leg){xs.push(b.xy[0]);ys.push(b.xy[1])}});if(!xs.length)return null;xs.push(0);ys.push(0);var x0=Math.min.apply(0,xs),x1=Math.max.apply(0,xs),y0=Math.min.apply(0,ys),y1=Math.max.apply(0,ys);return [x0,y0,x1,y1]}
function setLeg(leg){cur=leg;[].forEach.call(document.querySelectorAll('.chip'),function(c){c.setAttribute('aria-pressed',c.dataset.leg===leg?'true':'false')});
 [].forEach.call(legsG.children,function(p){p.classList.toggle('dim',leg!=='all'&&p.dataset.leg!==leg)});
 mks.forEach(function(m){var on=leg==='all'||m.dataset.leg===leg||m.dataset.leg==='all';m.classList.toggle('hide',!on)});
 var n=0;[].forEach.call(document.querySelectorAll('#cards .bcard'),function(li){var on=leg==='all'||li.dataset.leg===leg||li.dataset.leg==='all';li.hidden=!on;if(on)n++});
 document.getElementById('count').textContent=n+(n===1?' board':' boards');
 if(leg==='all'){reset()}else{var b=bbox(leg),pad=40;var w=b[2]-b[0]+2*pad,h=b[3]-b[1]+2*pad;var f=Math.max(w,h*FULL.w/FULL.h);vb.w=f;vb.h=f*FULL.h/FULL.w;vb.x=(b[0]+b[2])/2-vb.w/2;vb.y=(b[1]+b[3])/2-vb.h/2;clamp();setvb()}
 if(history.replaceState)history.replaceState(null,'',leg==='all'?location.pathname:'#leg-'+leg)}
[].forEach.call(document.querySelectorAll('.chip'),function(c){c.addEventListener('click',function(){setLeg(c.dataset.leg)})});
var h=location.hash.slice(1);if(h==='coolah')h='weetaliba';
window.addEventListener('resize',setvb);setvb();show('sun-siding-spring',false);setLeg('all');
if(h.indexOf('leg-')===0){setLeg(h.slice(4))}else if(h&&document.getElementById(h)){setTimeout(function(){openCard(h)},50)}
})();
</script>'''

def index_page(data,boards):
    objs=data['objects']
    mapsvg=map_block(boards)
    nex=sum(1 for b in boards if b['status']=='existing'); nnew=len(boards)-nex
    ntotal=sum(1 for b in boards if b['eclipse_text'].startswith('Total'))
    stats=[('Legs','7'),('Board stops',f'{len(boards)+1}'),('Existing, with the Sun',f'{nex+1}'),('Proposed',str(nnew))]
    sdl=''.join(f'<div><dt class="text-xs tracking-[0.16em] text-muted-foreground uppercase">{esc(k)}</dt><dd class="mt-2 text-3xl font-display">{esc(v)}</dd></div>' for k,v in stats)
    chips=''.join(f'<button type="button" class="chip" data-leg="{k}" aria-pressed="false">{esc(n)}</button>' for k,n,_ in LEGS)
    chips=f'<button type="button" class="chip" data-leg="all" aria-pressed="true">All legs</button>'+chips
    legnote=''.join(f'<li class="px-4 py-3 text-sm"><span class="block text-foreground">{esc(n)}</span><span class="mt-1 block text-muted-foreground">{esc(d)}</span></li>' for k,n,d in LEGS)
    cards=''.join(card_for(b,objs) for b in boards)
    sun=f'''<li class="bcard" id="sun-siding-spring" data-leg="all"><details><summary class="bsum"><img class="bthumb" src="{LIVE}images/sun-board.png" alt="" loading="lazy" width="52" height="52"/><span class="min-w-0 flex-1"><span class="block text-base text-foreground">The Sun, Siding Spring Observatory</span><span class="block text-xs text-muted-foreground">0 km \u00b7 the hub of every leg</span><span class="mt-1 block"><span class="tag ex">Existing</span></span></span><svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="bchev size-4 text-muted-foreground" aria-hidden="true"><path d="m9 18 6-6-6-6"></path></svg></summary><div class="bbody">{p("The dome of the Anglo-Australian Telescope is the Sun of the model. Every leg starts here. In the 2028 eclipse the dome is in totality.","mt-1 text-sm text-muted-foreground")}<div class="mt-4 flex flex-wrap gap-2"><a class="{BTN_PRI}" href="{LIVE}objects/sun-siding-spring/">View the Sun card</a></div></div></details></li>'''
    know=''.join(f'<a class="kcard" href="{BASE}{k["page"]}/"><img src="{img_src(k["hero"])}" alt="" loading="lazy"/><div><p class="text-xs tracking-[0.18em] text-primary uppercase">{esc(k["kicker"])}</p><h3 class="mt-1 text-2xl">{esc(k["short"])}</h3><p class="mt-2 text-sm text-muted-foreground">{esc(k["lead"])}</p><p class="mt-3 inline-flex items-center gap-1 text-sm text-primary">Read the card{ARROW_R}</p></div></a>' for k in KNOW)
    bdata=[dict(slug=b['slug'],name=b['name'],leg=b['leg'],leg_name=LEGN[b['leg']],km=b['km'],au=b['au'],shows=b['shows_text'],status=b['status'],eclipse_text=b['eclipse_text'],xy=[round(b['_xy'][0],1),round(b['_xy'][1],1)]) for b in boards]
    import map_gen as M
    sx,sy=M.P(*M.SSO)
    bdata.append(dict(slug='sun-siding-spring',name='The Sun, Siding Spring Observatory',leg='all',leg_name='',km=0,au=0,shows='The Anglo-Australian Telescope dome',status='existing',eclipse_text='Total 1m54s',xy=[round(sx,1),round(sy,1)]))
    bjson=json.dumps(bdata,ensure_ascii=False).replace('</','<\\/')
    hero=f'''<section class="wrap" style="padding-top:2.5rem;padding-bottom:2.5rem"><p class="text-xs tracking-[0.22em] text-primary uppercase">Solar System Drive, expanded</p><h1 class="mt-3 text-5xl sm:text-7xl">The Drive, out to the edge of the Sun\u2019s reach</h1>{p("Seven roads leave Siding Spring Observatory. The boards that stand today stay where they are. New boards take the model out through the Kuiper Belt, past the termination shock and the heliopause, to the distance of Voyager 1. At 1 to 38 million, 653 km is the far end.","mt-5 max-w-2xl text-muted-foreground")}<div class="mt-8 flex flex-wrap gap-3"><a class="{BTN_PRI}" href="#map-section">Explore the map</a><a class="{BTN_OUT}" href="{LIVE}">Open the current app</a></div></section>'''
    stat=f'<section class="border-y border-border bg-card"><dl class="wrap stats">{sdl}</dl></section>'
    eclipse=f'''<section class="wrap sec" id="eclipse"><div class="panel"><p class="text-xs tracking-[0.22em] text-primary uppercase">22 July 2028</p><h2 class="mt-2 text-4xl">Coonabarabran is in the path of totality.*</h2>{p("On 22 July 2028 the Sun of our model itself goes dark. The dome of the Anglo-Australian Telescope at Siding Spring, the drive\u2019s virtual Sun, is in totality under the real eclipse, with close to two minutes from about 1:56 pm AEST. The Drive gives visitors who come for that moment a reason to arrive early, drive further and stay longer.","mt-4 text-muted-foreground")}{p(f"Totality reaches {ntotal} of the {len(boards)} boards on the map. Each board card shows its own eclipse result.","mt-3 text-muted-foreground")}<p class="footnote mt-4">* The town centre sits just outside the northern edge of the path; totality is a short drive south and west, including Siding Spring Observatory and public viewing spots nearby.</p></div></section>'''
    mapsec=f'''<section id="map-section" class="wrap" style="padding-top:1rem"><h2 class="text-4xl">Map of the seven legs</h2>{p("Squares are existing boards. Circles are proposed boards. The gold band is the path of totality for 22 July 2028. Line colour shows how far the model has taken the journey.","mt-3 max-w-2xl text-muted-foreground")}</section>
<div class="sticky-chips"><div class="wrap"><div class="chips" role="group" aria-label="Filter by leg">{chips}</div></div></div>
<section class="wrap" style="padding-top:1rem"><div class="maprow"><div><div class="mapbox">{mapsvg}</div><div class="mbtns"><button type="button" id="zin" aria-label="Zoom in">Zoom in</button><button type="button" id="zout" aria-label="Zoom out">Zoom out</button><button type="button" id="zreset" aria-label="Reset the map">Whole map</button></div><div class="legend mt-3"><span><i style="background:#9aa3ad"></i>Planets, to 120 km</span><span><i style="background:#10c9a0"></i>Kuiper Belt</span><span><i style="background:#ff8c2a"></i>Termination shock</span><span><i style="background:#a56be0"></i>Heliosheath</span><span><i style="background:#e05dd6"></i>Heliopause and beyond</span><span><b style="background:#6aa5ff"></b>Existing</span><span><b style="background:#ff5a52;border-radius:50%"></b>Proposed</span></div><p class="footnote mt-2">Zoom with the buttons or the leg filter. When zoomed, drag the map to move it.</p></div><div id="panel" class="panel mt-4" aria-live="polite"></div></div></section>'''
    list_sec=f'''<section class="wrap" style="padding-top:2.5rem;padding-bottom:2.5rem" id="boards"><div class="flex items-end justify-between gap-4"><h2 class="text-4xl">Every board</h2><p class="text-sm text-muted-foreground" id="count"></p></div>{p("Use the leg filter above to narrow the list. Tap a board to open its card.","mt-2 text-sm text-muted-foreground")}<ul class="mt-4 grid gap-3" id="cards">{sun}{cards}</ul></section>'''
    knowsec=f'''<section class="border-y border-border bg-card"><div class="wrap sec"><h2 class="text-4xl">Knowledge cards</h2>{p("The outer boards carry real science. These four cards show how a proposed board would read.","mt-3 max-w-2xl text-muted-foreground")}<div class="kgrid mt-6">{know}</div></div></section>'''
    legsec=f'''<section class="wrap sec"><h2 class="text-4xl">The seven legs</h2><ul class="mt-4 {UL}">{legnote}</ul>{p("Every leg starts at the Sun. Drive out through the planets to the heliopause, or arrive at the far end and travel inward.","mt-4 text-sm text-muted-foreground")}</section>'''
    about=f'''<section class="border-t border-border"><div class="wrap sec"><h2 class="text-3xl">About this demo</h2>{p("This page shows how an expanded Solar System Drive could look and work. It is built from one data file, data/boards.json, and one page template, the same way as the current app. A new board is one new entry in that file.","mt-3 max-w-2xl text-sm text-muted-foreground")}{p("Boards marked Existing link to their cards in the current app. Distances are road km from Siding Spring Observatory at 38 million to 1. Eclipse durations are calculated for the board position and are indicative only. This page is a proposal for discussion, with no approvals, funding or commitments from any party.","mt-3 max-w-2xl text-sm text-muted-foreground")}</div></section>'''
    body=hero+stat+eclipse+mapsec+list_sec+knowsec+legsec+about+f'<script type="application/json" id="bdata" data-btn="{BTN_PRI}">{bjson}</script>'
    return head('Solar System Drive, expanded | Proposed demo','A proposed, demonstration-only expansion of the Solar System Drive: seven legs, existing and proposed boards, and the full journey to the edge of the Sun\u2019s reach.','')+shell(body,MAP_JS)

# ---------------------------------------------------------------- main
def main():
    data=load_data()
    boards=data['boards']
    for b in boards:
        z=data['objects'].get(b['object'],{})
        b['shows_text']=b.get('shows') or z.get('title') or b['object'].title()
        b['eclipse_text']=b['eclipse_text']
    os.makedirs(OUT,exist_ok=True)
    pages={}
    pages['index.html']=index_page(data,boards)
    for k in KNOW: pages[k['page']+'/index.html']=know_page(k,boards)
    for path,h in pages.items():
        assert '\u2014' not in h, path
        fp=OUT+'/'+path; os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w',encoding='utf-8').write(h)
    open(OUT+'/.nojekyll','w').write('')
    print('built',len(pages),'pages,',len(boards),'boards')
if __name__=='__main__': main()
