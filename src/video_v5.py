# Videos de Nayra de fondo en el inicio (Ricardo, 10-dic-2026: «difuminados en el fondo, que se vean bien bonitos,
# darle más color y más vivencia a la pagina»). Los videos son de ella: carpeta de Drive «AUTOGATE MATERIAL» que mando
# el 10-dic (copia en material-autogate/drive-2026-12-10). Se armo un fondo de 24 s con 6 tomas: portones abriendo, cielo.
# Son de celular (480x848), por eso van difuminados y con un velo azul de la marca: dan color sin que se note la calidad.
# Se carga desde build_v1.py con exec (despues de cuentas_v4.py).

rep('''  <div class="hero">
   <div class="heroG"><div>''', '''  <div class="hero vhero">
   <div class="hbg" aria-hidden="true"><video src="assets/video/fondo.mp4" poster="assets/video/fondo.jpg" autoplay muted loop playsinline preload="metadata"></video></div>
   <div class="heroG"><div>''')

rep('</style>\n</head>', """
/* ---- inicio con video de fondo (v5) ---- */
html,body{overflow-x:clip}
.vhero{position:relative;isolation:isolate;padding-block:44px 30px;color:#fff}
.hbg{position:absolute;z-index:-1;top:0;bottom:0;left:50%;width:100vw;transform:translateX(-50%);overflow:hidden;background:#0d1a38}
.hbg video{position:absolute;inset:-40px;width:calc(100% + 80px);height:calc(100% + 80px);object-fit:cover;filter:blur(5px) saturate(1.35) brightness(.95)}
.hbg::after{content:"";position:absolute;inset:0;background:linear-gradient(100deg,rgba(9,18,42,.86) 0%,rgba(13,30,74,.7) 40%,rgba(20,55,154,.28) 100%)}
.vhero h1{color:#fff;text-shadow:0 2px 24px rgba(0,0,0,.35)}
.vhero h1 em{color:#ff9a9a}
.vhero .heroG>div>p{color:#e4eaf7}
.vhero .stat{background:rgba(255,255,255,.96)}
.vhero .trust li{background:#fff;color:var(--ink)}
.vhero .stats,.vhero .marquee,.vhero .stage{color:var(--ink)}
.vhero .marquee{margin-bottom:4px}
.vhero .stage{border-color:rgba(255,255,255,.35);box-shadow:0 30px 70px -30px rgba(0,0,0,.6)}
@media (max-width:860px){.vhero{padding-block:26px 22px}.hbg::after{background:linear-gradient(180deg,rgba(9,18,42,.8) 0%,rgba(13,30,74,.68) 50%,rgba(20,55,154,.45) 100%)}}
@media (prefers-reduced-motion:reduce){.hbg video{display:none}.hbg{background:#0d1a38 url(assets/video/fondo.jpg) center/cover}}
</style>
</head>""")

rep('</body>', """<script>(()=>{const v=document.querySelector('.hbg video');if(!v)return;if(matchMedia('(prefers-reduced-motion: reduce)').matches){v.removeAttribute('autoplay');v.pause();return}const p=v.play&&v.play();if(p&&p.catch)p.catch(()=>{})})();</script>
</body>""")
