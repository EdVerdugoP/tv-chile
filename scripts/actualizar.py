#!/usr/bin/env python3
"""Genera chile.m3u a partir de la lista pública de iptv-org (Chile),
quitando canales de cable pagados y streams caídos."""
import re, sys, urllib.request, concurrent.futures as cf

FUENTE = "https://iptv-org.github.io/iptv/countries/cl.m3u"
SALIDA = sys.argv[1] if len(sys.argv) > 1 else "chile.m3u"

# Canales de cable de pago: no se incluyen (requieren suscripción).
PAGADOS = re.compile(r"cartoon network|cinecanal|comedy central|discovery|disney|dsports|"
    r"\bE! |espn|food network|hgtv|lifetime|mtv|national geographic|nick|star channel|"
    r"\btcm\b|telemundo|\btlc\b|\btnt\b|tooncast|usa network|zona latina|via x", re.I)

# Retransmisiones no oficiales: servidores con IP desnuda o redes de operadores de cable.
NO_OFICIAL = re.compile(r"^https?://(\d{1,3}(\.\d{1,3}){3}(:\d+)?/|[^/]*(vtrplay|clarovtr|bitel\.com\.pe))", re.I)

ABIERTA = {"TVN (Chile)", "Mega (Chile)", "Canal 13 (Chile)", "ChileVision", "La Red",
           "TV+", "TV Chile", "TVN3", "Mega 2", "Mega Ficcion", "UCV TV", "Telecanal"}
NOTICIAS = {"News", "Business"}
# Señales que solo responden desde Chile: se conservan aunque la prueba falle
# (GitHub prueba desde servidores fuera de Chile).
SIEMPRE = ABIERTA | {"24 Horas (Chile)", "T13 En Vivo", "Meganoticias Ahora"}

def base(nombre):
    return re.sub(r"\s*\(\d+[pi]\).*|\s*\[.*", "", nombre).strip()

def grupo(nombre, cat):
    base = re.sub(r"\s*\(\d+[pi]\).*|\s*\[.*", "", nombre).strip()
    if base in ABIERTA: return "1. TV abierta nacional"
    if base.startswith("13") or base.startswith("Mega"): return "2. Señales digitales (13 / Mega)"
    if any(c in NOTICIAS for c in cat.split(";")) or base in ("24 Horas (Chile)", "T13 En Vivo", "Meganoticias Ahora"):
        return "3. Noticias"
    if "Music" in cat or base.lower().startswith("radio"): return "6. Radios con video y música"
    if "Religious" in cat: return "7. Religiosos"
    if "Kids" in cat or "Education" in cat or "Culture" in cat: return "5. Cultura y educación"
    return "4. Canales regionales y otros"

def vivo(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "VLC/3.0.20 LibVLC/3.0.20"})
        with urllib.request.urlopen(req, timeout=12) as r:
            return r.status < 400 and b"#EXTM3U" in r.read(4096)
    except Exception:
        return False

texto = urllib.request.urlopen(FUENTE, timeout=30).read().decode("utf-8")
lineas = texto.splitlines()
entradas = []
i = 0
while i < len(lineas):
    l = lineas[i]
    if l.startswith("#EXTINF"):
        extra, j = [], i + 1
        while j < len(lineas) and lineas[j].startswith("#"):
            extra.append(lineas[j]); j += 1
        if j < len(lineas):
            nombre = l.rsplit(",", 1)[1]
            cat = (re.search(r'group-title="([^"]*)"', l) or [None, ""])[1]
            if not PAGADOS.search(nombre) and not NO_OFICIAL.search(lineas[j].strip()):
                entradas.append((nombre, cat, l, extra, lineas[j].strip()))
        i = j + 1
    else:
        i += 1

with cf.ThreadPoolExecutor(24) as ex:
    estados = list(ex.map(vivo, [e[4] for e in entradas]))

salida = ['#EXTM3U x-tvg-url="https://iptv-org.github.io/epg/guides/cl.xml"']
ok = sorted([(grupo(n, c), n, l, x, u) for (n, c, l, x, u), s in zip(entradas, estados)
             if s or base(n) in SIEMPRE])
for g, n, l, x, u in ok:
    l = re.sub(r'group-title="[^"]*"', f'group-title="{g}"', l)
    salida += [l, *x, u]
open(SALIDA, "w", encoding="utf-8").write("\n".join(salida) + "\n")
if len(ok) < 40:
    sys.exit(f"Solo {len(ok)} canales: probable falla de la fuente, no se sobrescribe la lista.")
print(f"{len(ok)} canales activos de {len(entradas)} gratuitos revisados -> {SALIDA}")
