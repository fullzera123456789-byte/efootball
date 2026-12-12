"""Atualiza a aba Meta: top 10 cartas por posição (pesdb.net, ordenado por OVR máximo).
Uso: python3 -I tools/meta.py <pasta_temporaria>
Gera data/meta.json e assets/meta/<id>.webp. Calma com o site: 1 requisição a cada 1,5 s."""
import sys, os, re, json, time, html, urllib.request, io, datetime
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = sys.argv[1]; os.makedirs(TMP, exist_ok=True)
UA = "Mozilla/5.0 (personal non-commercial fan site)"
BASE = "https://pesdb.net"
POS = ["GK","CB","LB","RB","DMF","CMF","LMF","RMF","AMF","LWF","RWF","SS","CF"]

def get(url, binary=False):
    time.sleep(1.5)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        b = r.read()
    return b if binary else b.decode("utf-8", "replace")

def text(h):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S)
    t = re.sub(r"<[^>]+>", "|", t)
    return html.unescape(re.sub(r"\|[\s|]*", "|", t))

def after(t, label):
    m = re.search(r"\|" + re.escape(label) + r"\|([^|]+)\|", t)
    return m.group(1).strip() if m else None

out = {"source": "pesdb.net", "updatedAt": datetime.date.today().isoformat(), "positions": {}}
os.makedirs(os.path.join(ROOT, "assets/meta"), exist_ok=True)
for i, p in enumerate(POS):
    lst = get(f"{BASE}/efootball/players/?availability=dream_team&pos%5B%5D={i}&sort=overall_at_max_level&order=desc")
    cards, seen = [], set()
    for href, name in re.findall(r'<h2 class="efootball-result-name"><a href="(/efootball/players/[^"]+)">([^<]+)</a>', lst):
        name = html.unescape(name)
        if name in seen: continue
        seen.add(name); cards.append((href, name))
        if len(cards) == 10: break
    res = []
    for href, name in cards:
        pid = re.search(r"-(\d+)$", href).group(1)
        t = text(get(BASE + href))
        sec = re.search(r"\|Secondary Positions\|(.*?)\|Player Details\|", t)
        alt = sorted(set(re.findall(r"\b(" + "|".join(POS) + r")\b", sec.group(1)))) if sec else []
        c = {"id": pid, "name": name, "pos": p,
             "alt": [a for a in alt if a != p],
             "style": after(t, "Attacking Playing Style"),
             "defStyle": after(t, "Defensive Playing Style"),
             "type": after(t, "Card Type"), "ovr": int(after(t, "OVR") or 0), "max": int(after(t, "MAX") or 0),
             "club": after(t, "Club"), "nation": after(t, "Nationality"), "url": BASE + href}
        img = os.path.join(ROOT, f"assets/meta/{pid}.webp")
        if not os.path.exists(img):
            try:
                im = Image.open(io.BytesIO(get(f"{BASE}/assets/img/card/f{pid}.png", True))).convert("RGBA")
                im.save(img, "WEBP", quality=82)
            except Exception as e:
                print("sem imagem", name, e)
        c["img"] = f"assets/meta/{pid}.webp" if os.path.exists(img) else None
        res.append(c); print(p, c["name"], c["max"], c["style"], "/", c["defStyle"], flush=True)
    out["positions"][p] = res
json.dump(out, open(os.path.join(ROOT, "data/meta.json"), "w"), ensure_ascii=False, indent=1)
print("ok")

# coloca os dados dentro do index.html (funciona também sem servidor e no Claude)
idx = os.path.join(ROOT, "index.html")
h = open(idx, encoding="utf-8").read()
blob = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
h = re.sub(r"<!--META-->.*?<!--/META-->", lambda m: f'<!--META--><script type="application/json" id="metaData">{blob}</script><!--/META-->', h, flags=re.S)
open(idx, "w", encoding="utf-8").write(h)
print("index.html atualizado")
