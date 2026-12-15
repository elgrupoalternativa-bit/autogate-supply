# Marcas de AutoGate segun Nayra (15-dic-2026, por WhatsApp a Ricardo).
# Pidio quitar Elite, FAAC, Mighty Mule, Miller Edge, Optex, US Automatic y Viking, y mando su lista oficial.
# Decision de Ricardo (modo preguntas, 15-dic): el pie muestra SU lista tal cual; los productos de las marcas quitadas
# siguen a la venta pero pasan a «Otras marcas» (eso se hace en build_v1.py, sobre P, con QUITADAS).
# Se ejecuta con exec desde build_v1.py: usa rep() y la variable s de alli.
MARCAS_NAYRA = ['ALL-O-MATIC', 'DoorKing', 'LiftMaster', 'Ramset Automatic Gate Systems', 'Cartell',
                'Nice North America / Linear', 'Enforcer / Seco-Larm U.S.A.', 'Platinum Access Systems',
                'Advance Electronic Solutions', 'Access One Technologies', 'Diablo Controls', 'RENO', 'EDI',
                'EMX Industries', 'Locinox USA', 'MK Battery', 'Quik-Rok', 'Ameresco / Solartech', 'BD Loops',
                'Nation Wide Industries / Lockey USA', 'Torxun Vehicle Access Technologies']
QUITADAS = {'Elite', 'FAAC', 'Mighty Mule', 'Miller Edge', 'Optex', 'US Automatic', 'Viking'}
import json as _json
rep("function bn(b){", "const MARCAS_NAYRA=" + _json.dumps(MARCAS_NAYRA, ensure_ascii=False) + ";\nfunction bn(b){")
# pie: su lista tal cual, y al final «Otras marcas»
rep("<p>${brandsList().map(bn).join(' · ')}</p>", "<p>${MARCAS_NAYRA.concat([bn('Otras marcas')]).join(' · ')}</p>")
# la cifra de «marcas» del inicio cuenta su lista, no lo que el programa alcanzo a reconocer en QuickBooks
rep("[brandsList().filter(b=>b!=='Otras marcas').length,L==='es'?'marcas':'brands']", "[MARCAS_NAYRA.length,L==='es'?'marcas':'brands']")
