# Pagina REAL de AutoGate Supply (autogatesupply.net), version 1 — 8-dic-2026, sesion `web`.
# Sale de la misma plantilla de la demo (autogate-tienda-demo/src/plantilla.html) mas estos cambios de produccion:
#  - sin aviso de DEMO, indexable, ingles por defecto (se recuerda el idioma, como la pagina anterior);
#  - SIN precios (ni de ejemplo) hasta que Nayra mande los porcentajes: «Pide tu precio»;
#  - el pedido se manda de verdad: copia al correo (n8n OxPCGb533A9blCZP) + boton para enviarlo por WhatsApp;
#  - la cuenta de contratista es solo una solicitud (Nayra verifica el permiso y manda el estimado);
#  - su logo oficial y la cinta de las marcas que distribuye.
# Uso: python src/build_v1.py   (desde autogate-supply/) -> index.html
import os, sys, re
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
DEMO = r'C:/Users/123ju/CREADOR DE PAGINAS WEB/autogate-tienda-demo/src'
sys.path.insert(0, DEMO)
import build as B

WEBHOOK = 'https://n8n-n8n.jhvkj6.easypanel.host/webhook/autogate-pedidos-6996070c'
CLAVE = 'ags-63434f5481015a20'   # publica a proposito: el flujo ademas exige el Origin de autogatesupply.net
MARCAS = ['liftmaster', 'all-o-matic', 'doorking', 'ramset', 'nice', 'linear', 'lockey', 'cartell', 'platinum', 'seco-larm',
          'emx', 'aes', 'access-one', 'diablo', 'locinox', 'bd-loops', 'mk-battery', 'ameresco', 'nationwide', 'torxun']

s = open(os.path.join(DEMO, 'plantilla.html'), encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (old[:80], c)
    s = s.replace(old, new)

def cut(a, b, new):
    """reemplaza desde el texto a (incluido) hasta el texto b (sin incluir)"""
    global s
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + new + s[j:]

# ---------- cabecera ----------
rep('<meta name="robots" content="noindex,nofollow">', '')
rep('<title>AutoGate Supply Tienda</title>', '''<title>AutoGate Supply — Gate Operators, Access Control & Parts in Fresno, CA</title>
<meta name="description" content="Wholesale distributor of gate operators, remotes, access control and parts in Fresno, CA. LiftMaster, ALL-O-MATIC, DoorKing, Ramset and more. Check stock and send your order. English and Spanish.">
<link rel="canonical" href="https://autogatesupply.net/">
<link rel="icon" href="assets/icon-180.png"><link rel="apple-touch-icon" href="assets/icon-180.png">
<meta property="og:type" content="website"><meta property="og:url" content="https://autogatesupply.net/">
<meta property="og:title" content="AutoGate Supply — Fresno, CA"><meta property="og:description" content="Gate operators, access control and parts. Check stock and send your order on WhatsApp. English and Spanish.">
<meta property="og:image" content="https://autogatesupply.net/assets/icon-512.png">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Store","name":"AutoGate Supply LLC","url":"https://autogatesupply.net/","telephone":"+1-559-400-6928","image":"https://autogatesupply.net/assets/icon-512.png","address":{"@type":"PostalAddress","streetAddress":"1310 N Crystal Ave, Suite 203","addressLocality":"Fresno","addressRegion":"CA","postalCode":"93728","addressCountry":"US"},"openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"08:30","closes":"16:00"}],"sameAs":["https://www.instagram.com/autogatesupply/","https://www.facebook.com/AutoGateSupply"]}</script>''')
rep('<html lang="es">', '<html lang="en">')
cut('<div class="demo"><div class="wrap">', '<header>', '')

# ---------- logo oficial ----------
cut('<div class="mark" aria-hidden="true">', '<div>AutoGate Supply<small data-t="brandSub"></small></div>',
    '<img class="logo" src="assets/logo.webp" alt="AutoGate Supply" width="368" height="132"><span class="sr">AutoGate Supply</span>')
rep('<div>AutoGate Supply<small data-t="brandSub"></small></div>', '<small class="bsub" data-t="brandSub"></small>')

# ---------- cinta de marcas (movimiento continuo) ----------
cinta = ''.join(f'<img src="assets/brands/{m}.webp" alt="{m.replace("-", " ").title()}" loading="lazy" height="40">' for m in MARCAS)
rep('    <ul class="trust" id="trust"></ul>', f'''    <ul class="trust" id="trust"></ul>
    <div class="marquee" aria-label="Brands"><div class="mtrack">{cinta}{cinta.replace('alt="', 'aria-hidden="true" alt="')}</div></div>''')

# ---------- precios ----------
# 10-dic-2026, Ricardo: el precio PUBLICO (dueño de casa) = QuickBooks (instalador) + 30 %. Nayra dijo «30 o 35 %, lo vemos»;
# se usa 30 % y se le informa. El precio de CONTRATISTA (+17,4 %) NUNCA va en la pagina: llega solo a su cuenta.
PCT_PUBLICO = 30
CON_PRECIOS = True
if CON_PRECIOS:
    rep("const money=n=>'$'+n.toLocaleString(", "const money=n=>(n==null||isNaN(n))?t('askP'):'$'+n.toLocaleString(")
else:
    rep("<div class=\"price ${PRO?'pro':''}\"><small>${PRO?t('proL'):t('pubL')}</small>${money(price(p))}</div>",
        "<div class=\"price ask\"><small>${t('pubL')}</small>${t('askP')}</div>", 2)
    rep("<div class=\"sku\">${esc(l.p.sku||l.p.qb||'')} · ${money(price(l.p))}</div>", "<div class=\"sku\">${esc(l.p.sku||l.p.qb||'')}</div>")
    rep("<div class=\"totals\"><div class=\"t\"><span>${t('sub')}</span><span>${money(sub)}</span></div><p class=\"cnote\">${t('confirmNote')}</p></div>",
        "<div class=\"totals\"><p class=\"cnote\">${t('confirmNote')}</p></div>")
    rep("<div class=\"totals\"><div class=\"t\"><span>${t('sub')}</span><span>${money(tt.sub)}</span></div><p class=\"cnote\">${t('confirmNote')}</p></div>",
        "<div class=\"totals\"><p class=\"cnote\">${t('confirmNote')}</p></div>")
    rep("<b>${money(price(l.p)*l.q)}</b></li>", "</li>")
    rep("<span>${l.q} &times; ${esc(nm(l.p))}</span><b>${money(price(l.p)*l.q)}</b></div>", "<span>${l.q} &times; ${esc(nm(l.p))}</span></div>")
    rep("    <div class=\"li\"><span><b>${t('sub')}</b></span><b>${money(sub)}</b></div></div>", "    </div>")
    rep("    (es?'Subtotal: ':'Subtotal: ')+money(sub),\n", "")
rep("<span class=\"testtag\">DEMO</span>", "")
# Nayra (10-dic): «no manejo descuento por volumen» -> fuera de «Lo que debes saber»
rep("['Descuento por volumen','Desde 5 unidades del mismo producto en el mismo pedido.'],", "")
rep("['Volume discount','From 5 units of the same product in the same order.'],", "")

# ---------- quitar la cuenta simulada y el correo de cotizacion simulado ----------
rep("$('#proBtn').onclick=()=>{PRO=!PRO;i18n();if(PRO)toast(t('proOn'))};",
    "$('#proBtn').onclick=()=>{goTab('pros');document.querySelector('.tabs').scrollIntoView({behavior:'smooth'})};")
rep("      <button class=\"btn ghost\" id=\"qMail\">${t('mailQ')}</button></div>`;", "      </div>`;")
rep("  $('#qMail').onclick=()=>toast(L==='es'?'En la tienda real la cotización llega al correo del cliente en PDF.':'In the live store the quote arrives by email as a PDF.');\n", "")
rep("<div class=\"sku\" style=\"margin-top:4px\">${t('mDocNote')}</div>", "")

# ---------- envio real del pedido ----------
rep("const b=e.submitter||$('#ordF .paynow');b.disabled=true;b.textContent='...';setTimeout(()=>success(orderText(ls,d)),900)};",
    "const b=e.submitter||$('#ordF .paynow');b.disabled=true;b.textContent='...';sendCopy({tipo:'pedido',lang:L,nombre:d.name,wa:d.wa,correo:d.mail,entrega:d.ship?'envio':'recoge',direccion:d.addr,notas:d.notes,items:ls.map(l=>({codigo:l.p.sku||'',qb:l.p.qb,nombre:nm(l.p),cant:l.q,precio:price(l.p)??null}))}).then(ok=>success(orderText(ls,d),ok))};")
cut("function success(txt){", "/* ---------- pestañas ---------- */", r'''const HOOK='__WEBHOOK__',HKEY='__CLAVE__';
function sendCopy(body){const hp=$('#hpF');if(hp&&hp.value)body.hp=hp.value;
  return fetch(HOOK,{method:'POST',headers:{'Content-Type':'application/json','x-ags-clave':HKEY},body:JSON.stringify(body)}).then(r=>r.ok).catch(()=>false)}
function success(txt,ok){
  const link=waLink(txt);
  $('#co').innerHTML=`<div class="ok"><div class="tick"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" aria-hidden="true"><path d="M5 12l5 5 9-10"/></svg></div>
    <h2>${t('lastT')}</h2><p style="margin:10px 0 0;font-size:16px">${t('lastP')}</p>
    <div class="prev"><div class="wamsg">${esc(txt).replace(/\n/g,'<br>')}</div></div>
    <a class="wabtn big" href="${link}" target="_blank" rel="noopener"><svg width="22" height="22" viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2z"/></svg>${t('lastBtn')}</a>
    <p class="cnote" style="margin-top:14px">${ok?t('mailOk'):t('mailNo')}</p>
    <button class="btn ghost" style="margin-top:18px" id="again">${t('again')}</button></div>`;
  Object.keys(cart).forEach(k=>delete cart[k]);renderCart();
  $('#again').onclick=()=>{$('#co').hidden=true;document.body.style.overflow=''};
}

'''.replace('__WEBHOOK__', WEBHOOK).replace('__CLAVE__', CLAVE))
# trampa para robots dentro del formulario de pedido
rep("      <div id=\"oMsg\"></div>", "      <input id=\"hpF\" class=\"sr\" tabindex=\"-1\" autocomplete=\"off\" aria-hidden=\"true\">\n      <div id=\"oMsg\"></div>")

# ---------- contratistas: solo la solicitud, enviada de verdad ----------
rep("$('#aMsg').innerHTML=ok?`<div class=\"okmsg\">${t('fSent')}</div>`:`<div class=\"alert\">${t('fReq')}</div>`};",
    """if(!ok){$('#aMsg').innerHTML=`<div class="alert">${t('fReq')}</div>`;return}
      const wa=sp&&sp.valido()?'+'+String(sp.completo()).replace(/\\D/g,''):$('#aWa').value.trim();
      const body={tipo:'contratista',lang:L,nombre:$('#aNm').value.trim(),wa,correo:$('#aMl').value.trim(),empresa:$('#aCo').value.trim(),licencia:$('#aLic').value.trim(),permiso:$('#aSel').value.trim()};
      const txt=(L==='es'?'Hola, quiero abrir mi cuenta de contratista en AutoGate Supply.':'Hi, I would like to open a contractor account with AutoGate Supply.')+'\\n'+[body.empresa,body.nombre,body.licencia&&('CSLB: '+body.licencia),'Seller permit: '+body.permiso].filter(Boolean).join('\\n');
      e.submitter&&(e.submitter.disabled=true);
      sendCopy(body).then(okc=>{$('#aMsg').innerHTML=`<div class="okmsg">${t('fSent')}</div><a class="wabtn" style="margin-top:12px" href="${waLink(txt)}" target="_blank" rel="noopener">${t('lastBtn')}</a>`})};""")
cut("  }else{\n    const last=", "  }\n}\ndocument.addEventListener('click',e=>{\n  const r=e.target.closest('[data-re]')", "")

# ---------- textos de produccion ----------
TX = r'''
/* pagina real (v1) */
Object.assign(T.es,{brandSub:'Distribuidor mayorista · Fresno, CA',
  proOff:'¿Eres contratista? Pide tu cuenta: verificamos tu permiso de California y te damos tu precio.',proBtnOff:'Pedir mi cuenta',
  pubL:'Precio',askP:'Pide tu precio',
  confirmNote:'Te confirmamos por WhatsApp la existencia, el precio, el impuesto y el envío. No se cobra nada en línea.',
  lastT:'Último paso: envíalo por WhatsApp',lastP:'Toca el botón verde y manda el mensaje tal como está. Así tu pedido le llega a AutoGate Supply.',lastBtn:'Enviar por WhatsApp',
  mailOk:'También le llegó una copia al correo de AutoGate Supply.',mailNo:'Si el botón no te abre WhatsApp, escríbenos al +1 559 281 7238.',
  fSent:'Recibimos tu solicitud. AutoGate verifica tu permiso en el registro de California y te escribe por WhatsApp. Si quieres, mándala también por WhatsApp:',
  mDocNote:'',pk1s:'Cuando AutoGate verifica tu permiso en el registro de California, te damos tu precio de contratista.',
  shopNote:'AutoGate Supply vende equipo nuevo; no hace instalaciones. El impuesto y el envío se confirman por WhatsApp.'});
Object.assign(T.en,{brandSub:'Wholesale distributor · Fresno, CA',
  proOff:'Are you a contractor? Request your account: we verify your California permit and give you your pricing.',proBtnOff:'Request my account',
  pubL:'Price',askP:'Ask for your price',
  confirmNote:'We confirm stock, price, tax and shipping on WhatsApp. Nothing is charged online.',
  lastT:'Last step: send it on WhatsApp',lastP:'Tap the green button and send the message as it is. That is how your order reaches AutoGate Supply.',lastBtn:'Send on WhatsApp',
  mailOk:'A copy also went to AutoGate Supply’s email.',mailNo:'If the button does not open WhatsApp, message us at +1 559 281 7238.',
  fSent:'We got your request. AutoGate verifies your permit with the State of California and messages you on WhatsApp. You can also send it on WhatsApp:',
  mDocNote:'',pk1s:'Once AutoGate verifies your permit with the State of California, we give you your contractor pricing.',
  shopNote:'AutoGate Supply sells new equipment; we do not install. Tax and shipping are confirmed on WhatsApp.'});
for(const l of ['es','en']){T[l].pk5=T[l].pk6;T[l].pk5s=T[l].pk6s;T[l].pk4=l==='es'?'Pedido por código':'Order by part number';T[l].pk4s=l==='es'?'Búscalo por código o por tu motor y arma tu lista en segundos.':'Search by part number or by your operator and build your list in seconds.'}
'''
rep("let L='es',PRO=false", TX + "let L=(()=>{try{const v=localStorage.getItem('ags_lang');if(v)return v}catch(e){}return (navigator.language||'en').toLowerCase().startsWith('es')?'es':'en'})(),PRO=false")
rep("$$('[data-lang]').forEach(b=>b.onclick=()=>{L=b.dataset.lang;i18n()});",
    "$$('[data-lang]').forEach(b=>b.onclick=()=>{L=b.dataset.lang;try{localStorage.setItem('ags_lang',L)}catch(e){}i18n()});")
rep("const perks=['pk1','pk2','pk3','pk4','pk5','pk6']", "const perks=['pk1','pk2','pk3','pk4','pk5']")

# ---------- estilos de produccion ----------
rep('</style>\n</head>', r'''
/* pagina real (v1) */
.brand{gap:10px}
.brand .logo{height:46px;width:auto;display:block}
.bsub{display:block;font-family:Inter,sans-serif;font-weight:600;font-size:15px;color:var(--soft)}
@media (max-width:640px){.brand .logo{height:38px}.bsub{display:none}}
.price.ask{font-size:17px;color:var(--blue-ink)}
.marquee{margin-top:18px;overflow:hidden;-webkit-mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent);mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent)}
.mtrack{display:flex;gap:42px;align-items:center;width:max-content;animation:mq 48s linear infinite;padding-block:6px}
.marquee{background:#fff;border:1px solid var(--line);border-radius:14px}
.mtrack img{height:40px;width:auto;filter:grayscale(1);opacity:.8;mix-blend-mode:multiply;transition:filter .3s,opacity .3s}
.mtrack img:hover{filter:none;opacity:1}
.marquee:hover .mtrack{animation-play-state:paused}
@keyframes mq{to{transform:translateX(-50%)}}
.wabtn.big{margin-top:18px;font-size:18px;padding:16px 26px}
@media (prefers-reduced-motion:reduce){.mtrack{animation:none;flex-wrap:wrap;width:auto}}
</style>
</head>''')

exec(open(os.path.join(AQUI, 'diseno_v2.py'), encoding='utf-8').read())  # vista ancha + celular (8-dic)
exec(open(os.path.join(AQUI, 'movimiento_v3.py'), encoding='utf-8').read())  # logo animado + video real (10-dic)
exec(open(os.path.join(AQUI, 'cuentas_v4.py'), encoding='utf-8').read())  # cuentas de contratista (10-dic)
exec(open(os.path.join(AQUI, 'video_v5.py'), encoding='utf-8').read())  # videos de Nayra de fondo (10-dic)
exec(open(os.path.join(AQUI, 'marcas_v6.py'), encoding='utf-8').read())  # marcas segun Nayra (15-dic)

# ---------- fotos oficiales del fabricante + manual (8-dic) ----------
# El bloque «Documentos» de la demo mostraba dos botones de mentira: ahora solo sale si hay manual real.
rep("<div><b style=\"font-size:15px\">${t('mDocs')}</b><div class=\"docs\" style=\"margin-top:6px\"><span>${t('mManual')}</span><span>${t('mSheet')}</span></div></div>",
    "${p.man?`<div><b style=\"font-size:15px\">${t('mDocs')}</b><div class=\"docs\" style=\"margin-top:6px\"><a class=\"manual\" href=\"${esc(p.man)}\" target=\"_blank\" rel=\"noopener\">${t('mManual')}</a></div></div>`:''}")
# Solo fotos de la pagina del fabricante con el mismo numero de parte (o dudosas que Ricardo aprobo a ojo).
# Las fotos viven en assets/prod/qb-XXX.webp; los resultados de la busqueda en src/*-resultado.json.
rep("function ph(p){return p.img?",
    'function ph(p){if(p.foto)return `<img class="prod" src="assets/prod/${p.foto}" alt="${esc(nm(p))}" loading="lazy">`;return p.img?')
rep("<table class=\"spec\">${rows.map(r=>`<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join('')}</table>",
    "<table class=\"spec\">${rows.map(r=>`<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join('')}</table>")
rep('</style>\n</head>', '''
.card .ph img.prod,.mcard .mph img.prod,.sres .mini img.prod{object-fit:contain;background:#fff;padding:6%}
.card .ph:has(img.prod),.mcard .mph:has(img.prod){background:#fff}
.mcard .mph{overflow:hidden}.mcard .mph img.prod{height:300px;max-height:300px}
@media (max-width:860px){.mcard .mph img.prod{height:170px;max-height:170px}}
.manual{display:inline-flex;align-items:center;gap:8px;font-weight:700;font-size:15px;color:var(--blue-ink);text-decoration:underline;text-underline-offset:3px;min-height:44px}
</style>
</head>''')

B.main(tpl=s, salida=os.path.join(RAIZ, 'index.html'), sin_precios=not CON_PRECIOS, pct_publico=PCT_PUBLICO if CON_PRECIOS else None)
html = open(os.path.join(RAIZ, 'index.html'), encoding='utf-8').read()
import json, glob
fotos = {os.path.basename(f)[:-5] for f in glob.glob(os.path.join(RAIZ, 'assets', 'prod', '*.webp'))}
man = {}
for f in glob.glob(os.path.join(AQUI, '*-resultado.json')):
    for x in json.load(open(f, encoding='utf-8')):
        if x.get('manual') and (x.get('coincide') or x['qb'].lower() in fotos):
            man[x['qb'].lower()] = x['manual']
m = re.search(r'const P=(\[.*?\]);', html, re.S)
P = json.loads(m.group(1))
nf = nm_ = 0
for q in P:
    if q['brand'] in QUITADAS: q['brand'] = 'Otras marcas'   # Nayra no las maneja (15-dic): se venden sin nombrar la marca
    if q['id'] in fotos: q['foto'] = q['id'] + '.webp'; nf += 1
    if q['id'] in man: q['man'] = man[q['id']]; nm_ += 1
html = html[:m.start(1)] + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + html[m.end(1):]
open(os.path.join(RAIZ, 'index.html'), 'w', encoding='utf-8').write(html)
print('fotos', nf, 'manuales', nm_)
assert '"pro":' not in html, 'se colo el precio de contratista'
assert CON_PRECIOS or '"pub"' not in html, 'se colo un precio'
print('version 1 lista:', len(html) // 1024, 'KB')
