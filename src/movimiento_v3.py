# Movimiento de la pagina real (Ricardo, 10-dic-2026: «bien bonito, con motion graphics, una animacion sorprendente»).
# Se carga desde build_v1.py con exec, despues de diseno_v2.py. Usa rep() y s de build_v1.
#  - Logo de AutoGate redibujado en vectores (el original solo existe a 368x132) y animado al cargar:
#    entra el bloque rojo, pasan las tres franjas, se abre el bloque azul, sube el texto y el porton se desliza
#    siguiendo la flecha; los faroles quedan encendidos. Cada tanto el porton vuelve a abrirse.
#  - El dibujo del inicio se cambia por un escenario con FOTOS OFICIALES de productos que flotan (se puede tocar cada uno).
#    El video de sus portones se descarto: Ricardo, 10-dic, «se ve de mala calidad».
# Todo respeta prefers-reduced-motion.

def logo_svg(cls, uid):
    """Logo AUTOGATE SUPPLY en vectores. viewBox 368x132, igual de proporcion que el original."""
    barras = ''.join(f'<rect x="{38 + i * 9}" y="66" width="3.2" height="36"/>' for i in range(6))
    return f'''<svg class="{cls}" viewBox="0 0 368 132" role="img" aria-label="AutoGate Supply" xmlns="http://www.w3.org/2000/svg">
<defs><clipPath id="lgc{uid}"><rect width="368" height="132" rx="6"/></clipPath></defs>
<g clip-path="url(#lgc{uid})">
<rect class="lg-blue" x="110" width="258" height="132" fill="#1f3f9a"/>
<path class="lg-red" d="M0 0H120L146 66L120 132H0Z" fill="#d7192a"/>
<g class="lg-chev" fill="#fff"><path class="c1" d="M126 0H135L161 66L135 132H126L152 66Z"/><path class="c2" d="M141 0H150L176 66L150 132H141L167 66Z"/><path class="c3" d="M156 0H165L191 66L165 132H156L182 66Z"/></g>
<g class="lg-icon" fill="#fff">
<rect x="12" y="52" width="13" height="58" rx="2"/><rect x="9" y="106" width="19" height="6" rx="1.5"/>
<path class="lamp" d="M11 34h15l-2 15H13z"/><rect x="14" y="28" width="9" height="5" rx="1.5"/>
<rect x="96" y="52" width="13" height="58" rx="2"/><rect x="93" y="106" width="19" height="6" rx="1.5"/>
<path class="lamp" d="M95 34h15l-2 15H97z"/><rect x="98" y="28" width="9" height="5" rx="1.5"/>
<g class="lg-gate"><rect x="31" y="60" width="58" height="5" rx="1.5"/><rect x="31" y="100" width="58" height="5" rx="1.5"/>{barras}<rect x="31" y="60" width="4" height="45"/><rect x="85" y="60" width="4" height="45"/></g>
<g class="lg-arrow"><rect x="40" y="40" width="30" height="4.5" rx="2"/><path d="M68 33L80 42.2L68 51.5Z"/></g>
</g>
<g class="lg-text" fill="#fff" font-family="Archivo,Inter,sans-serif" font-weight="900" font-style="italic">
<text class="t1" x="198" y="62" font-size="40" textLength="156" lengthAdjust="spacingAndGlyphs" transform="skewX(-8)" transform-origin="198 62">AUTOGATE</text>
<text class="t2" x="214" y="106" font-size="40" textLength="128" lengthAdjust="spacingAndGlyphs" transform="skewX(-8)" transform-origin="214 106">SUPPLY</text>
</g></g></svg>'''

# ---------- logo animado en el encabezado ----------
rep('<img class="logo" src="assets/logo.webp" alt="AutoGate Supply" width="368" height="132"><span class="sr">AutoGate Supply</span>',
    logo_svg('logo lg-anim', 'h') + '<span class="sr">AutoGate Supply</span>')

# ---------- video real en el inicio ----------
i = s.index('</div><div class="scene" aria-hidden="true"><svg viewBox="0 0 480 330"')
j = s.index('<span id="sceneChip"></span></div></div></div>', i) + len('<span id="sceneChip"></span></div></div></div>')
PIEZAS = [  # (id del producto, clase de posicion, nombre corto) — fotos oficiales del fabricante en assets/prod
    ('qb-98', 'p-op1', 'CSW24UL'), ('qb-351', 'p-op2', 'SL-45DC PRO'), ('qb-134', 'p-rem', '811LMX'),
    ('qb-104', 'p-kp', 'KPW5')]
piezas = ''.join(f'<button class="pz {c}" data-open="{q}" style="--k:{n}"><span class="pzf"><img src="assets/hero/{q}.webp" alt="{t}" loading="eager"></span><b>{t}</b></button>'
                 for n, (q, c, t) in enumerate(PIEZAS))
s = s[:i] + '''</div><div class="stage">
    <div class="stg-bg" aria-hidden="true"></div>
    <div class="chip"><i></i><span id="sceneChip"></span></div>
    ''' + piezas + '''
    <div class="stgbrand">''' + logo_svg('lg-big lg-anim', 'b') + '''</div>
  </div></div>''' + s[j:]

rep("$('#sceneChip').textContent=L==='es'?'Abriendo con el control 811LMX':'Opening with the 811LMX remote';",
    "$('#sceneChip').textContent=L==='es'?'Equipo nuevo, con garantía de fábrica':'New, with factory warranty';")

CSS_V3 = """
/* ---- logo animado (v3) ---- */
.brand .logo{height:46px;width:auto;display:block;overflow:visible}
.lg-anim .lg-red{transform-box:fill-box;transform-origin:left center;animation:lgRed .55s cubic-bezier(.2,.8,.2,1) both}
.lg-anim .lg-chev path{animation:lgChev .5s cubic-bezier(.2,.8,.2,1) both}
.lg-anim .lg-chev .c1{animation-delay:.35s}.lg-anim .lg-chev .c2{animation-delay:.45s}.lg-anim .lg-chev .c3{animation-delay:.55s}
.lg-anim .lg-blue{animation:lgBlue .6s .5s cubic-bezier(.2,.8,.2,1) both}
.lg-anim .lg-text text{animation:lgTxt .55s cubic-bezier(.2,.8,.2,1) both}
.lg-anim .lg-text .t1{animation-delay:.8s}.lg-anim .lg-text .t2{animation-delay:.92s}
.lg-anim .lg-icon{animation:lgFade .4s .3s both}
.lg-anim .lg-arrow{animation:lgArrow .5s 1.1s cubic-bezier(.2,.8,.2,1) both}
.lg-anim .lg-gate{animation:lgGate 7s 1.4s ease-in-out infinite}
.lg-anim .lamp{animation:lgLamp 7s 1.4s ease-in-out infinite}
@keyframes lgRed{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes lgChev{from{transform:translateX(-40px);opacity:0}to{transform:none;opacity:1}}
@keyframes lgBlue{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
@keyframes lgTxt{from{transform:translateY(22px);opacity:0}to{transform:none;opacity:1}}
@keyframes lgFade{from{opacity:0}to{opacity:1}}
@keyframes lgArrow{from{transform:translateX(-14px);opacity:0}to{transform:none;opacity:1}}
@keyframes lgGate{0%,8%{transform:none}22%,58%{transform:translateX(13px)}72%,100%{transform:none}}
@keyframes lgLamp{0%,10%{fill:#fff}22%,58%{fill:#ffd35c}72%,100%{fill:#fff}}

/* ---- escenario de productos (v3): fotos oficiales que flotan ---- */
.stage{position:relative;border-radius:22px;overflow:hidden;aspect-ratio:1/1;max-height:640px;width:100%;max-width:600px;justify-self:end;isolation:isolate;border:1px solid var(--line)}
.stg-bg{position:absolute;inset:0;background:radial-gradient(60% 50% at 50% 42%,#ffffff 0%,#eef2fb 60%,#dfe6f5 100%)}
.stg-bg::after{content:"";position:absolute;inset:0;background-image:linear-gradient(#1f3f9a10 1px,transparent 1px),linear-gradient(90deg,#1f3f9a10 1px,transparent 1px);background-size:36px 36px;mask-image:radial-gradient(70% 60% at 50% 45%,#000 30%,transparent 100%)}
.stage .chip{position:absolute;left:14px;top:14px;z-index:3;background:#fff;border:1px solid var(--line);border-radius:999px;padding:6px 12px;font:700 15px Inter,sans-serif;display:flex;gap:8px;align-items:center;color:var(--ink)}
.stage .chip i{width:10px;height:10px;border-radius:50%;background:var(--ok);animation:pulse 1.6s infinite}
.pz{position:absolute;border:0;background:none;padding:0;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:4px;animation:pzIn .9s calc(.25s + var(--k)*.14s) cubic-bezier(.2,.8,.2,1) both}
.pzf{display:block;width:100%;animation:pzFloat calc(5s + var(--k)*.7s) calc(1.2s + var(--k)*.3s) ease-in-out infinite alternate}
.pz img{display:block;width:100%;height:auto;filter:drop-shadow(0 22px 20px rgba(14,26,52,.22))}
.pz b{font:800 15px Archivo,Inter,sans-serif;color:var(--ink);background:#fff;border:1px solid var(--line);border-radius:999px;padding:3px 10px;box-shadow:0 4px 12px -6px rgba(14,26,52,.3);transition:background .2s,color .2s}
.pz:hover b,.pz:focus-visible b{background:var(--blue-ink,#1f3f9a);color:#fff}
.p-op1{left:6%;top:12%;width:30%;z-index:2}
.p-op2{left:37%;top:21%;width:33%;z-index:2}
.p-rem{right:4%;top:9%;width:26%;z-index:1}
.p-kp{right:6%;top:37%;width:17%;z-index:1}
@keyframes pzIn{from{opacity:0;transform:translateY(40px) scale(.92)}to{opacity:1;transform:none}}
@keyframes pzFloat{from{transform:translateY(-6px) rotate(-.6deg)}to{transform:translateY(8px) rotate(.6deg)}}
.stgbrand{position:absolute;left:0;right:0;bottom:22px;z-index:3;display:flex;justify-content:center}
.stgbrand .lg-big{width:min(70%,380px);height:auto;filter:drop-shadow(0 14px 26px rgba(14,26,52,.35))}
.stage .lg-anim .lg-red{animation-delay:.9s}.stage .lg-anim .lg-chev .c1{animation-delay:1.25s}.stage .lg-anim .lg-chev .c2{animation-delay:1.35s}.stage .lg-anim .lg-chev .c3{animation-delay:1.45s}
.stage .lg-anim .lg-blue{animation-delay:1.4s}.stage .lg-anim .lg-text .t1{animation-delay:1.7s}.stage .lg-anim .lg-text .t2{animation-delay:1.82s}.stage .lg-anim .lg-icon{animation-delay:1.2s}.stage .lg-anim .lg-arrow{animation-delay:2s}
@media (max-width:860px){.stage{max-width:none;justify-self:stretch;aspect-ratio:4/5}.pz b{font-size:15px;padding:2px 8px;white-space:nowrap}.p-op1{top:16%}.p-op2{top:22%}.p-rem{top:14%}.p-kp{top:37%}.stgbrand{bottom:16px}}
.pz b{white-space:nowrap}
/* ---- titulo por lineas y numeros que cuentan (v3) ---- */
.hero h1 .ln{display:block;overflow:hidden}
.hero h1 .ln>span{display:inline-block;animation:lnUp .8s cubic-bezier(.2,.8,.2,1) both}
.hero h1 .ln:nth-child(2)>span{animation-delay:.12s}.hero h1 .ln:nth-child(3)>span{animation-delay:.24s}
@keyframes lnUp{from{transform:translateY(105%)}to{transform:none}}
@media (prefers-reduced-motion:reduce){.lg-anim *,.pz,.pzf,.hero h1 .ln>span{animation:none!important;transform:none!important;clip-path:none!important;opacity:1!important}}
"""
rep('</style>\n</head>', CSS_V3 + '</style>\n</head>')

