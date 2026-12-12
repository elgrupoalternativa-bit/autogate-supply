// Servidor de autogatesupply.net (web, 10-dic-2026).
// Sirve la pagina estatica y las CUENTAS DE CONTRATISTA que pidio Nayra:
//   1. el contratista pide su cuenta en la pagina           -> POST /api/solicitud
//   2. a Nayra le llega un correo con el boton «Aprobar»     -> GET/POST /aprobar?t=...
//   3. al aprobarlo, al contratista le llega su codigo        (correo via n8n; Nayra tambien puede mandarlo por WhatsApp)
//   4. el contratista entra con su correo y su codigo         -> POST /api/entrar
//   5. la pagina le pide sus precios                          -> GET /api/yo
// El precio de contratista (QuickBooks + 17,4 %) NUNCA va en la pagina publica: solo sale de /api/yo con sesion.
// Sin dependencias: solo modulos de Node.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const PUBLICO = AQUI;   // solo se sirven index.html y assets/ (lista blanca abajo); nunca server.mjs ni privado/
const PUERTO = Number(process.env.PORT || 80);
const DATOS = process.env.DATA_DIR || '/data';
const BASE = process.env.BASE_URL || 'https://autogatesupply.net';
const PRUEBA = process.env.PRUEBA === '1';                  // local: los correos van a Ricardo con [PRUEBA]
const N8N = process.env.N8N_WEBHOOK || 'https://n8n-n8n.jhvkj6.easypanel.host/webhook/autogate-pedidos-6996070c';
const N8N_CLAVE = 'ags-63434f5481015a20';                   // la publica de la pagina (el flujo tambien exige el Origin)
// Correo con el codigo: el servidor NO le manda el codigo a n8n. Le manda un «ticket» de un solo uso y n8n se lo
// cambia aqui (/api/ticket) por el correo y el codigo. Asi nadie puede usar el flujo para mandar correos falsos,
// y no hace falta ninguna llave secreta en EasyPanel.
const PANEL_URL = process.env.PANEL_CATALOGO_URL || 'https://panel.vendeportusredes.com/api/cotizador/catalogo?cliente=f8ec2b67-d61d-4e3a-a9a8-8b3d57b30b91';
const PANEL_SECRET = process.env.PANEL_CATALOGO_SECRET || '';
const PCT_CONTRATISTA = 17.4;                               // Nayra, 10-dic: QuickBooks + 17,4 %

fs.mkdirSync(DATOS, { recursive: true });
const ARCH = path.join(DATOS, 'contratistas.json');

// ---------- datos ----------
let db = { contratistas: [] };
try { db = JSON.parse(fs.readFileSync(ARCH, 'utf8')); } catch { /* primera vez */ }
function guardar() {
  const tmp = ARCH + '.tmp';
  fs.writeFileSync(tmp, JSON.stringify(db, null, 1));
  fs.renameSync(tmp, ARCH);
}
const hash = s => crypto.createHash('sha256').update(String(s)).digest('hex');
const azar = n => crypto.randomBytes(n).toString('hex');
const ALFA = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';   // sin 0/O ni 1/I/L
function nuevoCodigo() {
  const b = crypto.randomBytes(8); let c = '';
  for (let i = 0; i < 8; i++) c += ALFA[b[i] % ALFA.length];
  return c.slice(0, 4) + '-' + c.slice(4);
}
const normCodigo = c => String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
const normCorreo = c => String(c || '').trim().toLowerCase();

// ---------- precios de contratista ----------
// 1) el catalogo fresco del panel (misma funcion que el bot), cada 6 horas; necesita PANEL_CATALOGO_SECRET.
// 2) mientras tanto, o si el panel falla: se calcula desde el precio publico de la pagina (publico = QB + 30 %).
//    El repositorio es PUBLICO: por eso ningun archivo con precios de contratista vive en el repo.
const PCT_PUBLICO = 30;
let preciosPro = {}, preciosInst = {};   // contratista = QB +17,4 %; instalador = QB tal cual (Nayra, 10-dic)
let preciosFuente = 'calculado desde la pagina';
try {
  const pagina = fs.readFileSync(path.join(AQUI, 'index.html'), 'utf8');
  const P = JSON.parse(pagina.match(/const P=(\[.*?\]);/s)[1]);
  for (const q of P) if (typeof q.pub === 'number') { const qb = q.pub / (1 + PCT_PUBLICO / 100); preciosPro[q.id] = Math.round(qb * (1 + PCT_CONTRATISTA / 100) * 100) / 100; preciosInst[q.id] = Math.round(qb * 100) / 100; }
} catch (e) { console.error('no pude leer los precios de la pagina:', e.message); }
let paginaFresca = null;   // index.html con precios y existencia del dia (si hay llave del panel)
async function refrescarCatalogo() {
  if (!PANEL_SECRET) return;
  try {
    const r = await fetch(PANEL_URL, { headers: { 'x-catalogo-secret': PANEL_SECRET }, signal: AbortSignal.timeout(20000) });
    const j = await r.json();
    if (!j.ok || !Array.isArray(j.productos) || j.productos.length < 100) throw new Error('catalogo raro: ' + (j.error || j.productos?.length));
    const m = {}, mi = {}, porSku = {};
    for (const p of j.productos) if (p.sku) {
      porSku[String(p.sku).toLowerCase()] = p;
      if (typeof p.precio_contratista === 'number') m[String(p.sku).toLowerCase()] = p.precio_contratista;   // tal cual, sin recalcular
      if (typeof p.precio_instalador === 'number') mi[String(p.sku).toLowerCase()] = p.precio_instalador;
    }
    preciosPro = m; preciosInst = mi; preciosFuente = 'panel ' + (j.actualizado_at || '');
    // la pagina publica toma del mismo catalogo el precio publico y si hay existencia (sin cantidades)
    try {
      const base = fs.readFileSync(path.join(AQUI, 'index.html'), 'utf8');
      const mm = base.match(/const P=(\[.*?\]);/s);
      const P = JSON.parse(mm[1]); let n = 0;
      for (const q of P) {
        const c = porSku[String(q.qb || '').toLowerCase()]; if (!c) continue;
        if (typeof c.precio_publico === 'number') { q.pub = c.precio_publico; n++; }
        q.stock = c.disponible === true ? 1 : c.disponible === false ? 0 : null;
      }
      paginaFresca = base.slice(0, mm.index) + 'const P=' + JSON.stringify(P) + ';' + base.slice(mm.index + mm[0].length);
      console.log('pagina con el catalogo del panel:', n, 'precios publicos');
    } catch (e) { console.error('no pude armar la pagina fresca:', e.message); }
    console.log('catalogo del panel:', Object.keys(m).length, 'precios de contratista');
  } catch (e) { console.error('no pude leer el catalogo del panel:', e.message); }
}
refrescarCatalogo(); setInterval(refrescarCatalogo, 3600 * 1000);   // cada hora (12-dic: el panel cambio precios a .99 y la pagina tardo hasta 6 h en verlos)

// ---------- correo via n8n ----------
// Cuentas de PRUEBA: correo @example.com (nunca es real). Sus correos le llegan a Ricardo y se borran solas en 1 hora.
const esPrueba = correo => /@example\.com$/i.test(String(correo || ''));
function limpiarPruebas() {
  const n = db.contratistas.length;
  db.contratistas = db.contratistas.filter(c => !(esPrueba(c.correo) && Date.now() - c.creado > 3600e3));
  if (db.contratistas.length !== n) guardar();
}
setInterval(limpiarPruebas, 600e3).unref();

async function n8n(body) {
  const prueba = PRUEBA || esPrueba(body.correo);
  const headers = { 'Content-Type': 'application/json', 'x-ags-clave': N8N_CLAVE, origin: prueba ? 'http://localhost:3910' : 'https://autogatesupply.net' };
  try {
    const r = await fetch(N8N, { method: 'POST', headers, body: JSON.stringify({ ...body, prueba: prueba || undefined }), signal: AbortSignal.timeout(20000) });
    return r.ok;
  } catch (e) { console.error('n8n:', e.message); return false; }
}

const tickets = new Map();   // hash(ticket) -> { id, codigo, vence }; solo en memoria, 15 minutos, un uso

// ---------- limites contra robots y adivinanzas ----------
const golpes = new Map();
function limite(clave, max, ventanaMs) {
  const ahora = Date.now(); const l = (golpes.get(clave) || []).filter(t => ahora - t < ventanaMs);
  l.push(ahora); golpes.set(clave, l); return l.length > max;
}
setInterval(() => { const a = Date.now(); for (const [k, l] of golpes) if (!l.some(t => a - t < 3600e3)) golpes.delete(k); }, 600e3).unref();

// ---------- utilidades http ----------
const SEG = {
  'Strict-Transport-Security': 'max-age=31536000', 'X-Frame-Options': 'SAMEORIGIN', 'Content-Security-Policy': "frame-ancestors 'self'",
  'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'strict-origin-when-cross-origin', 'Permissions-Policy': 'camera=(), microphone=(), geolocation=()'
};
function json(res, status, obj, extra = {}) {
  res.writeHead(status, { ...SEG, 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...extra });
  res.end(JSON.stringify(obj));
}
function html(res, status, cuerpo) {
  res.writeHead(status, { ...SEG, 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' });
  res.end(cuerpo);
}
function leer(req, max = 20000) {
  return new Promise((ok, mal) => {
    let d = ''; req.on('data', c => { d += c; if (d.length > max) { mal(new Error('muy grande')); req.destroy(); } });
    req.on('end', () => ok(d)); req.on('error', mal);
  });
}
async function cuerpo(req) {
  const t = await leer(req);
  if ((req.headers['content-type'] || '').includes('application/json')) { try { return JSON.parse(t || '{}'); } catch { return {}; } }
  return Object.fromEntries(new URLSearchParams(t));
}
const cookies = req => Object.fromEntries((req.headers.cookie || '').split(';').map(c => c.trim().split('=')).filter(x => x[0]).map(([k, ...v]) => [k, decodeURIComponent(v.join('='))]));
const ipDe = req => String(req.headers['x-forwarded-for'] || req.socket.remoteAddress || '').split(',')[0].trim();
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const t = (v, n = 200) => (v === undefined || v === null) ? '' : String(v).trim().slice(0, n);
const mismoOrigen = req => { const o = req.headers.origin; return !o || o === BASE || o === BASE.replace('://', '://www.') || (PRUEBA && o.startsWith('http://localhost')); };

function sesion(req) {
  const tok = cookies(req).ags_s; if (!tok) return null;
  const h = hash(tok);
  return db.contratistas.find(c => c.estado === 'aprobado' && (c.sesiones || []).some(s => s.h === h && s.vence > Date.now())) || null;
}
const COOKIE = (v, maxAge) => `ags_s=${v}; Path=/; Max-Age=${maxAge}; HttpOnly; SameSite=Lax${PRUEBA ? '' : '; Secure'}`;

// ---------- paginas de Nayra (aprobar) ----------
const marco = (titulo, dentro) => `<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>${esc(titulo)} · AutoGate Supply</title><style>body{margin:0;font:16px/1.5 Arial,sans-serif;background:#eef1f7;color:#0e1a34}main{max-width:560px;margin:0 auto;padding:28px 18px}
.c{background:#fff;border-radius:16px;padding:22px;border:1px solid #d9deea}h1{font-size:24px;margin:0 0 14px;color:#a50d15}td{padding:6px 12px 6px 0;vertical-align:top}td:first-child{color:#555}
.b{display:inline-block;border:0;border-radius:10px;padding:14px 20px;font:700 17px Arial,sans-serif;cursor:pointer;text-decoration:none;margin:6px 8px 0 0}.ok{background:#0b6634;color:#fff}.no{background:#fff;color:#a50d15;border:2px solid #a50d15}
.cod{font:700 30px monospace;letter-spacing:3px;background:#eef1f7;border-radius:10px;padding:12px 16px;display:inline-block;margin:8px 0}p.s{color:#555;font-size:15px}</style></head><body><main><div class="c">${dentro}</div></main></body></html>`;
function datosTabla(c) {
  const f = (k, v) => v ? `<tr><td>${k}</td><td><b>${esc(v)}</b></td></tr>` : '';
  return `<table>${f('Cuenta', c.tipo ? (c.tipo === 'instalador' ? 'Instalador' : 'Contratista') : '')}${f('Empresa', c.empresa)}${f('Nombre', c.nombre)}${f('Correo', c.correo)}${f('WhatsApp', c.wa)}${f('Licencia CSLB', c.licencia)}${f('Permiso de reventa', c.permiso)}${f('Pidió la cuenta', new Date(c.creado).toLocaleString('es-US', { timeZone: 'America/Los_Angeles', dateStyle: 'medium', timeStyle: 'short' }))}</table>`;
}
function textoWa(c, codigo) {
  const es = c.lang !== 'en';
  return es ? `Hola ${c.nombre}, ya aprobamos tu cuenta de contratista en AutoGate Supply.\nEntra a ${BASE} → «Contratistas» → «Ya tengo mi cuenta» con tu correo (${c.correo}) y este código: ${codigo}\nAhí ves tu precio de contratista en cada producto.`
    : `Hi ${c.nombre}, your AutoGate Supply contractor account is approved.\nGo to ${BASE} → "Contractors" → "I have an account" and sign in with your email (${c.correo}) and this code: ${codigo}\nYou'll see your contractor price on every product.`;
}

// ---------- rutas ----------
async function api(req, res, url) {
  const ruta = url.pathname;

  if (ruta === '/api/solicitud' && req.method === 'POST') {
    if (!mismoOrigen(req)) return json(res, 403, { ok: false, error: 'origen' });
    if (limite('sol:' + ipDe(req), 5, 3600e3)) return json(res, 429, { ok: false, error: 'demasiadas solicitudes' });
    const d = await cuerpo(req);
    if (d.hp) return json(res, 200, { ok: true });
    const c = { nombre: t(d.nombre, 120), empresa: t(d.empresa, 120), correo: normCorreo(t(d.correo, 160)), wa: t(d.wa, 30).replace(/[^\d+]/g, ''),
      licencia: t(d.licencia, 60), permiso: t(d.permiso, 60), lang: d.lang === 'en' ? 'en' : 'es', pide: d.cuenta === 'instalador' ? 'instalador' : 'contratista' };
    if (!c.nombre || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(c.correo) || c.wa.replace(/\D/g, '').length < 8) return json(res, 422, { ok: false, error: 'faltan datos' });
    let reg = db.contratistas.find(x => x.correo === c.correo);
    if (reg && reg.estado === 'aprobado') return json(res, 200, { ok: true, yaAprobado: true });
    if (!reg) { reg = { id: azar(6), creado: Date.now(), sesiones: [] }; db.contratistas.push(reg); }
    const tokA = azar(24);
    Object.assign(reg, c, { estado: 'pendiente', tokA: hash(tokA), actualizado: Date.now() });
    guardar();
    if (PRUEBA) fs.writeFileSync(path.join(DATOS, 'prueba-enlace.txt'), `${BASE}/aprobar?t=${tokA}`);   // solo en el computador
    const ok = await n8n({ tipo: 'contratista', ...c, cuenta: c.pide, aprobar_url: `${BASE}/aprobar?t=${tokA}` });
    return json(res, 200, { ok: true, correo: ok });
  }

  if (ruta === '/api/entrar' && req.method === 'POST') {
    if (!mismoOrigen(req)) return json(res, 403, { ok: false, error: 'origen' });
    const d = await cuerpo(req);
    const correo = normCorreo(d.correo), cod = normCodigo(d.codigo);
    if (limite('ent:' + ipDe(req), 20, 900e3) || limite('entc:' + correo, 6, 900e3)) return json(res, 429, { ok: false, error: 'demasiados intentos; espera 15 minutos' });
    const c = db.contratistas.find(x => x.correo === correo && x.estado === 'aprobado');
    if (!c || !c.codigo || !crypto.timingSafeEqual(Buffer.from(hash(cod)), Buffer.from(c.codigo))) return json(res, 401, { ok: false, error: 'correo o código incorrectos' });
    const tok = azar(32);
    c.sesiones = (c.sesiones || []).filter(s => s.vence > Date.now()).slice(-4);
    c.sesiones.push({ h: hash(tok), vence: Date.now() + 180 * 864e5 });
    c.ultimoIngreso = Date.now(); guardar();
    return json(res, 200, { ok: true, nombre: c.nombre, empresa: c.empresa }, { 'Set-Cookie': COOKIE(tok, 180 * 86400) });
  }

  if (ruta === '/api/yo' && req.method === 'GET') {
    const c = sesion(req);
    if (!c) return json(res, 200, { ok: false });
    const inst = c.tipo === 'instalador';
    return json(res, 200, { ok: true, nombre: c.nombre, empresa: c.empresa, tipo: inst ? 'instalador' : 'contratista', precios: inst ? preciosInst : preciosPro });
  }

  if (ruta === '/api/salir' && req.method === 'POST') {
    const c = sesion(req); const tok = cookies(req).ags_s;
    if (c && tok) { c.sesiones = c.sesiones.filter(s => s.h !== hash(tok)); guardar(); }
    return json(res, 200, { ok: true }, { 'Set-Cookie': COOKIE('', 0) });
  }

  if (ruta === '/api/ticket' && req.method === 'GET') {
    const h = hash(url.searchParams.get('t') || ''); const tk = tickets.get(h); tickets.delete(h);
    const c = tk && tk.vence > Date.now() && db.contratistas.find(x => x.id === tk.id && x.estado === 'aprobado');
    if (!c) return json(res, 404, { ok: false });
    return json(res, 200, { ok: true, correo: c.correo, nombre: c.nombre, empresa: c.empresa, lang: c.lang, codigo: tk.codigo });
  }

  if (ruta === '/api/salud') return json(res, 200, { ok: true, paginaFresca: !!paginaFresca, preciosInst: Object.keys(preciosInst).length, contratistas: db.contratistas.filter(c => c.estado === 'aprobado').length, precios: Object.keys(preciosPro).length, fuente: preciosFuente });
  return json(res, 404, { ok: false });
}

async function aprobar(req, res, url) {
  const tok = url.searchParams.get('t');
  const c = tok && db.contratistas.find(x => x.tokA && x.tokA === hash(tok));
  if (!c) return html(res, 404, marco('Enlace vencido', '<h1>Este enlace ya no sirve</h1><p>Puede que esa solicitud ya se haya aprobado o rechazado. Si tienes dudas, escríbenos.</p>'));
  {
    return html(res, 200, marco('Aprobar contratista', `<h1>Contratista que pide su cuenta</h1>${datosTabla(c)}
      <p>Pide cuenta de: <b>${c.pide === 'instalador' ? 'INSTALADOR' : 'CONTRATISTA'}</b></p>
      <p class="s">Antes de aprobarlo, verifica su licencia y su permiso de reventa en el registro de California. Elige con qué precio entra: <b>instalador</b> = precio de QuickBooks tal cual; <b>contratista</b> = QuickBooks + ${PCT_CONTRATISTA} %.</p>
      <form method="post"><input type="hidden" name="t" value="${esc(tok)}"><button class="b ok" name="accion" value="aprobar_instalador">Aprobar como instalador</button><button class="b ok" name="accion" value="aprobar">Aprobar como contratista</button><button class="b no" name="accion" value="rechazar">Rechazar</button></form>`));
  }
}

async function aprobarPost(req, res) {
  const d = await cuerpo(req);
  const c = d.t && db.contratistas.find(x => x.tokA && x.tokA === hash(d.t));
  if (!c) return html(res, 404, marco('Enlace vencido', '<h1>Este enlace ya no sirve</h1><p>Puede que esa solicitud ya se haya aprobado o rechazado.</p>'));
  if (d.accion === 'rechazar') {
    c.estado = 'rechazado'; c.tokA = null; c.decidido = Date.now(); guardar();
    return html(res, 200, marco('Rechazado', `<h1>Solicitud rechazada</h1>${datosTabla(c)}<p class="s">No le llega ningún aviso automático. Si quieres explicarle por qué, escríbele por WhatsApp.</p><a class="b ok" href="https://wa.me/${esc(c.wa.replace(/\D/g, ''))}">Escribirle por WhatsApp</a>`));
  }
  const codigo = nuevoCodigo();
  c.tipo = d.accion === 'aprobar_instalador' ? 'instalador' : 'contratista';
  c.estado = 'aprobado'; c.codigo = hash(normCodigo(codigo)); c.tokA = null; c.decidido = Date.now(); c.sesiones = []; guardar();
  const ticket = azar(24);
  tickets.set(hash(ticket), { id: c.id, codigo, vence: Date.now() + 15 * 60e3 });
  const enviado = await n8n(PRUEBA || esPrueba(c.correo) ? { tipo: 'acceso', lang: c.lang, nombre: c.nombre, wa: c.wa, correo: c.correo, codigo }
                                   : { tipo: 'acceso', lang: c.lang, nombre: c.nombre, wa: c.wa, ticket });
  const wa = `https://wa.me/${c.wa.replace(/\D/g, '')}?text=${encodeURIComponent(textoWa(c, codigo))}`;
  return html(res, 200, marco('Aprobado', `<h1 style="color:#0b6634">Cuenta aprobada</h1>${datosTabla(c)}
    <p>Su código de acceso:</p><div class="cod">${esc(codigo)}</div>
    <p>${enviado ? 'Ya le mandamos el código a su correo.' : '<b>No pudimos mandarle el correo.</b> Mándale el código por WhatsApp con el botón.'} También puedes mandárselo por WhatsApp:</p>
    <a class="b ok" href="${wa}">Mandarle el código por WhatsApp</a>
    <p class="s">Guárdalo si quieres: por seguridad no se vuelve a mostrar. Si lo pierde, que pida la cuenta otra vez y la apruebas de nuevo.</p>`));
}

// ---------- archivos estaticos ----------
const TIPOS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.txt': 'text/plain; charset=utf-8', '.xml': 'application/xml', '.json': 'application/json', '.mp4': 'video/mp4' };
function estatico(req, res, url) {
  let p = decodeURIComponent(url.pathname);
  if (p.endsWith('/')) p += 'index.html';
  const permitido = p === '/index.html' || p === '/robots.txt' || p === '/sitemap.xml' || p.startsWith('/assets/');
  const f = path.normalize(path.join(PUBLICO, permitido ? p : '/index.html'));
  if (!f.startsWith(PUBLICO + path.sep)) { res.writeHead(400); return res.end(); }
  fs.stat(f, (err, st) => {
    if ((err || !st.isFile()) && p.startsWith('/assets/')) { res.writeHead(404, { ...SEG, 'Cache-Control': 'no-store' }); return res.end(); }   // una imagen que falta no devuelve la pagina
    const archivo = (!err && st.isFile()) ? f : path.join(PUBLICO, 'index.html');
    if (paginaFresca && archivo === path.join(PUBLICO, 'index.html')) {
      res.writeHead(200, { ...SEG, 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-cache' });
      return res.end(req.method === 'HEAD' ? undefined : paginaFresca);
    }
    const ext = path.extname(archivo).toLowerCase();
    const cache = ext === '.html' ? 'no-cache' : 'public, max-age=604800';
    const tipo = TIPOS[ext] || 'application/octet-stream';
    const rango = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || '');
    if (rango && !err && st.isFile()) {   // el video en iPhone (Safari) exige pedir por partes
      let ini = rango[1] === '' ? Math.max(0, st.size - Number(rango[2])) : Number(rango[1]);
      let fin = rango[1] !== '' && rango[2] !== '' ? Math.min(Number(rango[2]), st.size - 1) : st.size - 1;
      if (ini > fin || ini >= st.size) { res.writeHead(416, { 'Content-Range': `bytes */${st.size}` }); return res.end(); }
      res.writeHead(206, { ...SEG, 'Content-Type': tipo, 'Cache-Control': cache, 'Accept-Ranges': 'bytes', 'Content-Range': `bytes ${ini}-${fin}/${st.size}`, 'Content-Length': fin - ini + 1 });
      if (req.method === 'HEAD') return res.end();
      return fs.createReadStream(archivo, { start: ini, end: fin }).pipe(res);
    }
    res.writeHead(200, { ...SEG, 'Content-Type': tipo, 'Cache-Control': cache, 'Accept-Ranges': 'bytes', ...(!err && st.isFile() ? { 'Content-Length': st.size } : {}) });
    if (req.method === 'HEAD') return res.end();
    fs.createReadStream(archivo).pipe(res);
  });
}

http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, BASE);
    if (url.pathname.startsWith('/api/')) return await api(req, res, url);
    if (url.pathname === '/aprobar') return req.method === 'POST' ? await aprobarPost(req, res) : await aprobar(req, res, url);
    if (req.method !== 'GET' && req.method !== 'HEAD') { res.writeHead(405); return res.end(); }
    return estatico(req, res, url);
  } catch (e) {
    console.error(e);
    if (!res.headersSent) json(res, 500, { ok: false, error: 'error interno' });   // nunca 502 (EasyPanel borra el cuerpo)
  }
}).listen(PUERTO, () => console.log('autogate-supply en el puerto', PUERTO, PRUEBA ? '(PRUEBA)' : ''));
