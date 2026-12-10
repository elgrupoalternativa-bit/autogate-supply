# Cuentas de contratista de verdad (Nayra, 10-dic-2026: «lo ideal es que vea su precio en su cuenta»).
# Se carga desde build_v1.py con exec (despues de movimiento_v3.py). El servidor vive en server.mjs.
#  - La solicitud se manda al servidor (/api/solicitud), que guarda la cuenta y le manda a Nayra el boton «Aprobar».
#  - En la pestaña «Contratistas» hay un recuadro «Ya tengo mi cuenta»: correo + codigo -> /api/entrar.
#  - Al cargar, la pagina pregunta /api/yo: si hay sesion, cada producto muestra el precio de contratista.
#  - Con la cuenta abierta: pedido rapido por codigo y boton para salir.

# 1) la solicitud va al servidor (que avisa a Nayra con el boton de aprobar)
rep("sendCopy(body).then(okc=>{$('#aMsg').innerHTML=`<div class=\"okmsg\">${t('fSent')}</div><a class=\"wabtn\" style=\"margin-top:12px\" href=\"${waLink(txt)}\" target=\"_blank\" rel=\"noopener\">${t('lastBtn')}</a>`})};",
    "const hp=$('#hpA');if(hp&&hp.value)body.hp=hp.value;"
    "fetch('/api/solicitud',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}).then(r=>r.json()).catch(()=>({ok:false})).then(j=>{"
    "if(j.yaAprobado){$('#aMsg').innerHTML=`<div class=\"okmsg\">${t('yaCuenta')}</div>`;e.submitter&&(e.submitter.disabled=false);return}"
    "$('#aMsg').innerHTML=(j.ok?`<div class=\"okmsg\">${t('fSent')}</div>`:`<div class=\"alert\">${t('fFail')}</div>`)+`<a class=\"wabtn\" style=\"margin-top:12px\" href=\"${waLink(txt)}\" target=\"_blank\" rel=\"noopener\">${t('lastBtn')}</a>`})};")
# el correo ahora es obligatorio (es con lo que entra)
rep("const ok=$('#aCo').value.trim()&&$('#aNm').value.trim()&&$('#aSel').value.trim()&&",
    "const ok=$('#aCo').value.trim()&&$('#aNm').value.trim()&&$('#aSel').value.trim()&&/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test($('#aMl').value.trim())&&")
rep('        <div id="aMsg"></div>', '        <input id="hpA" class="sr" tabindex="-1" autocomplete="off" aria-hidden="true">\n        <div id="aMsg"></div>')

# 1b) tipo de cuenta (Nayra, 10-dic: los instaladores tambien tienen cuenta y ven el precio de QuickBooks)
rep('        <div class="field"><label for="aCo">${t(\'fCo\')}</label>',
    '        <div class="field"><label for="aTp">${t(\'fTipo\')}</label><select class="inp" id="aTp"><option value="contratista">${t(\'tCon\')}</option><option value="instalador">${t(\'tIns\')}</option></select></div>\n        <div class="field"><label for="aCo">${t(\'fCo\')}</label>')
rep("const body={tipo:'contratista',lang:L,", "const body={tipo:'contratista',cuenta:($('#aTp')||{}).value||'contratista',lang:L,")

# 2) recuadro «Ya tengo mi cuenta» debajo de las ventajas
rep('<ul class="perks">${perks}</ul></div>\n      <form class="box" id="apply" novalidate>',
    '<ul class="perks">${perks}</ul>'
    '<form id="login" class="login" novalidate><h3>${t(\'lgT\')}</h3><p class="sub">${t(\'lgS\')}</p>'
    '<div class="field"><label for="lgMl">${t(\'fMail\')}</label><input class="inp" id="lgMl" type="email" autocomplete="email" required></div>'
    '<div class="field"><label for="lgCd">${t(\'lgCd\')}</label><input class="inp" id="lgCd" autocomplete="one-time-code" autocapitalize="characters" placeholder="ABCD-1234" required></div>'
    '<div id="lgMsg"></div><div class="actions"><button class="btn pay" type="submit">${t(\'lgBtn\')}</button></div></form></div>\n      <form class="box" id="apply" novalidate>')
rep("    let sp=null;try{sp=window.SelectorPais&&SelectorPais.crear($('#aWa'),{pais:'US'})}catch(e){}",
    "    let sp=null;try{sp=window.SelectorPais&&SelectorPais.crear($('#aWa'),{pais:'US'})}catch(e){}\n"
    "    $('#login').onsubmit=e=>{e.preventDefault();const b=e.submitter||$('#login .btn');b.disabled=true;"
    "fetch('/api/entrar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({correo:$('#lgMl').value.trim(),codigo:$('#lgCd').value})})"
    ".then(r=>r.json()).catch(()=>({ok:false,error:''})).then(j=>{b.disabled=false;if(j.ok){cargarCuenta(true)}else{$('#lgMsg').innerHTML=`<div class=\"alert\">${esc(j.error||t('lgErr'))}</div>`}})};")

# 3) vista de la cuenta abierta: quien es, pedido rapido por codigo y salir
rep("function renderPros(){", r"""let YO=null;
function cargarCuenta(avisar){
  return fetch('/api/yo',{credentials:'same-origin'}).then(r=>r.json()).catch(()=>({ok:false})).then(j=>{
    if(!j.ok){if(avisar)toast(t('lgErr'));return}
    YO=j;T.es.proL=j.tipo==='instalador'?'Tu precio de instalador':'Tu precio de contratista';T.en.proL=j.tipo==='instalador'?'Your installer price':'Your contractor price';T.es.cuS=j.tipo==='instalador'?'Ves tu precio de instalador en cada producto. Tu pedido igual se confirma por WhatsApp.':T.es.cuS;T.en.cuS=j.tipo==='instalador'?'You see your installer price on every product. Your order is still confirmed on WhatsApp.':T.en.cuS;P.forEach(p=>{const v=j.precios&&j.precios[p.id];p.pro=(typeof v==='number')?v:undefined});PRO=true;
    i18n();try{renderGrid()}catch(e){}try{renderPros()}catch(e){}try{renderCart()}catch(e){}
    if(avisar){toast(t('lgOk'));goTab('shop')}
  })}
function salirCuenta(){fetch('/api/salir',{method:'POST'}).finally(()=>location.reload())}
function renderCuenta(){
  const ex='811LMX, 10\n850LM, 4\nKPW5, 2';
  $('#prosOut').innerHTML=`<div class="pgrid"><div class="box"><h2>${t('cuT')}</h2><p class="sub"><b>${esc(YO.empresa||YO.nombre)}</b><br>${t('cuS')}</p>
      <div class="actions"><button class="btn pay" data-tabgo="shop">${t('cuShop')}</button><button class="btn ghost" id="cuOut">${t('proBtnOn')}</button></div></div>
    <div class="box"><h2>${t('qoTitle')}</h2><p class="sub">${t('qoSub')}</p>
      <textarea class="inp" id="qoIn" aria-label="${t('qoTitle')}">${ex}</textarea><div id="qoMsg"></div>
      <div class="actions"><button class="btn pay" id="qoBtn">${t('qoBtn')}</button></div></div></div>`;
  $('#cuOut').onclick=salirCuenta;
  $('#qoBtn').onclick=()=>{let n=0;const miss=[];$('#qoIn').value.split('\n').forEach(l=>{const m=l.split(/[,;\t]| x /i).map(s=>s.trim()).filter(Boolean);if(!m.length)return;const p=bySku(m[0]);const q=Math.max(1,parseInt(m[1])||1);if(p){addItem(p.id,q);n+=q}else miss.push(m[0])});
    $('#qoMsg').innerHTML=`<div class="${miss.length?'alert':'okmsg'}">${t('qoOk',n,miss.join(', '))}</div>`;if(n)openCart()};
}
function renderPros(){if(PRO&&YO)return renderCuenta();""")

# 4) el boton del encabezado: con cuenta abierta, sale; sin cuenta, lleva a «Contratistas»
rep("$('#proBtn').onclick=()=>{goTab('pros');document.querySelector('.tabs').scrollIntoView({behavior:'smooth'})};",
    "$('#proBtn').onclick=()=>{if(PRO){salirCuenta();return}goTab('pros');document.querySelector('.tabs').scrollIntoView({behavior:'smooth'})};")
# 5) el pedido de un contratista llega marcado
rep("sendCopy({tipo:'pedido',lang:L,nombre:d.name,", "sendCopy({tipo:'pedido',lang:L,cuenta:PRO&&YO?(YO.empresa||YO.nombre):'',nombre:d.name,")
rep("entrega:d.ship?'envio':'recoge',direccion:d.addr,notas:d.notes,", "entrega:d.ship?'envio':'recoge',direccion:d.addr,notas:(PRO&&YO?((L==='es'?'[Cuenta de contratista: ':'[Contractor account: ')+(YO.empresa||YO.nombre)+'] '):'')+(d.notes||''),")
# 6) al cargar, preguntar si hay sesion
rep('</body>', "<script>try{cargarCuenta(false)}catch(e){}</script>\n</body>")

TX4 = r'''
Object.assign(T.es,{fTipo:'Tipo de cuenta',tCon:'Contratista',tIns:'Instalador',pTitle:'Cuenta de instalador o contratista',proOff:'¿Eres instalador o contratista? Pide tu cuenta: verificamos tu permiso de California y ves tu precio.',pk1:'Tu precio de instalador o contratista',pk1s:'Cuando AutoGate verifica tu permiso en el registro de California, te llega tu código y ves tu precio en cada producto.',proL:'Tu precio de contratista',proOn:'Tu cuenta está abierta: ves tu precio en cada producto.',proBtnOn:'Salir de la cuenta',
  lgT:'¿Ya te aprobaron?',lgS:'Entra con tu correo y el código que te mandamos.',lgCd:'Código de acceso',lgBtn:'Entrar a mi cuenta',lgErr:'Correo o código incorrectos.',lgOk:'Listo: ya ves tu precio de contratista.',
  yaCuenta:'Ese correo ya tiene una cuenta aprobada. Entra arriba con tu código.',fFail:'No pudimos guardar tu solicitud. Mándala por WhatsApp con el botón:',
  cuT:'Tu cuenta',cuS:'Ves tu precio de contratista en cada producto. Tu pedido igual se confirma por WhatsApp.',cuShop:'Ver la tienda',
  qoTitle:'Pedido rápido por código',qoSub:'Un código por línea, con la cantidad después de una coma.',qoBtn:'Agregar al carrito'});
Object.assign(T.en,{fTipo:'Account type',tCon:'Contractor',tIns:'Installer',pTitle:'Installer or contractor account',proOff:'Are you an installer or contractor? Request your account: we verify your California permit and you see your price.',pk1:'Your installer or contractor price',pk1s:'Once AutoGate verifies your permit with the State of California, you get your code and see your price on every product.',proL:'Your contractor price',proOn:'Your account is open: you see your price on every product.',proBtnOn:'Sign out',
  lgT:'Already approved?',lgS:'Sign in with your email and the code we sent you.',lgCd:'Access code',lgBtn:'Sign in',lgErr:'Wrong email or code.',lgOk:'Done: you now see your contractor price.',
  yaCuenta:'That email already has an approved account. Sign in above with your code.',fFail:'We could not save your request. Send it on WhatsApp with the button:',
  cuT:'Your account',cuS:'You see your contractor price on every product. Your order is still confirmed on WhatsApp.',cuShop:'Go to the store',
  qoTitle:'Quick order by part number',qoSub:'One part number per line, with the quantity after a comma.',qoBtn:'Add to cart'});
'''
rep("let L=(()=>{try{", TX4 + "let L=(()=>{try{")

rep('</style>\n</head>', """
/* cuentas de contratista (v4) */
.login{margin-top:20px;padding-top:18px;border-top:1px solid var(--line)}
.login h3{font:800 20px Archivo,Inter,sans-serif;margin:0}
.login .sub{margin:4px 0 10px}
#lgCd{text-transform:uppercase;letter-spacing:.12em;font-weight:700}
</style>
</head>""")
