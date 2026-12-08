# Cambios de vista de la pagina real (Ricardo, 8-dic-2026): se cargan desde build_v1.py con exec, antes de armar.
# - «se pierde mucho espacio a los lados»: el contenido pasa de 1180 a 1600 px de ancho.
# - En celular: catalogo en 2 columnas con foto grande, filtros y ventajas en una sola fila.
# - «Otras marcas» sale en ingles cuando la pagina esta en ingles, y no se cuenta como una marca.

rep("function brandsList(){", "function bn(b){return b==='Otras marcas'&&L!=='es'?'Other brands':b}\nfunction brandsList(){")
rep("[brandsList().length,L==='es'?'marcas':'brands']", "[brandsList().filter(b=>b!=='Otras marcas').length,L==='es'?'marcas':'brands']")
rep('aria-pressed="${BRAND===b}">${esc(b)}</button>', 'aria-pressed="${BRAND===b}">${esc(bn(b))}</button>')
rep("<p>${brandsList().join(' · ')}</p>", "<p>${brandsList().map(bn).join(' · ')}</p>")
rep('<span class="brandname">${esc(p.brand)}</span>', '<span class="brandname">${esc(bn(p.brand))}</span>')
rep("[[t('mBrand'),esc(p.brand)]", "[[t('mBrand'),esc(bn(p.brand))]")
rep('letter-spacing:.06em">${esc(p.brand)}</span>', 'letter-spacing:.06em">${esc(bn(p.brand))}</span>')

rep("<b>${t('c_'+c)}</b><small>", "<b>${t('c_'+c).replace('Intercomunicadores','Intercomuni\u00adcadores')}</b><small>")  # guion suave para el celular

CSS_V2 = """
.wrap{max-width:1600px;padding-left:max(clamp(16px,3vw,44px),env(safe-area-inset-left,0px));padding-right:max(clamp(16px,3vw,44px),env(safe-area-inset-right,0px))}
.grid{grid-template-columns:repeat(auto-fill,minmax(232px,1fr))}
.card .price.ask{font-size:15px;white-space:nowrap}
.card .add{flex:none}
.card{transition:border-color .2s,box-shadow .2s,transform .2s}
@media (hover:hover){.card:hover{border-color:#c9d1e3;box-shadow:0 10px 28px -14px rgba(16,28,60,.35);transform:translateY(-2px)}}
.card .ph img.prod{transition:transform .35s}
@media (hover:hover){.card:hover .ph img.prod{transform:scale(1.04)}}
@media (max-width:860px){
  .grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
  .card{flex-direction:column}
  .card .ph{width:100%;aspect-ratio:1/1;min-height:0}
  .card .ph svg{width:46%}
  .card .bd{padding:10px 12px 12px;gap:4px}
  .card .brandname{font-size:15px;letter-spacing:.03em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .card h3{font-size:15px;line-height:1.3;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
  .card .sku{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .card .fits{display:none}
  .card .row{flex-direction:column;align-items:stretch;gap:8px}
  .card .price.ask{font-size:15px}
  .card .price small{display:none}
  .ctiles{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
  .ctile{padding:10px 6px;gap:3px}
  .ctile svg{width:40px;height:40px}
  .ctile small{white-space:nowrap;font-size:15px}
  .ctile b,.ctile strong{font-size:15px;line-height:1.2;-webkit-hyphens:manual;hyphens:manual;max-width:100%}
  .card .add{width:100%;padding:12px 10px;min-height:44px}
  #cats .cchip[aria-pressed="false"]:not([data-cat=""]){display:none}
  .trust{display:flex;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-inline:-16px;padding-inline:16px;scroll-snap-type:x proximity}
  .trust::-webkit-scrollbar{display:none}
  .trust li{flex:none;border-radius:999px;scroll-snap-align:start}
}
"""
rep('</style>\n</head>', CSS_V2 + '</style>\n</head>')
