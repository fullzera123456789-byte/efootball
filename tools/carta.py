"""Acha uma carta no pesdb.net e coloca no "Meu time" do site (com foto e estilos).
Uso: python3 -I tools/carta.py <grupo> "<nome>" [geral] [posição] [tipo] ...
  grupo: titular | reserva | nao
  Ex.: python3 -I tools/carta.py titular "Erling Haaland" 101 CF epic
Vários de uma vez: python3 -I tools/carta.py --lote lista.json  (lista de {grupo,nome,ovr,pos,tipo})
Depois rode: python3 -I tools/carta.py --embutir   (coloca data/meu_time.json dentro do index.html)
Calma com o site: 1 requisição a cada 1,5 s."""
import sys, os, re, json, time, html, io, urllib.request, urllib.parse
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data/meu_time.json")
UA = "Mozilla/5.0 (personal non-commercial fan site)"
BASE = "https://pesdb.net"
POS = ["GK","CB","LB","RB","DMF","CMF","LMF","RMF","AMF","LWF","RWF","SS","CF"]
TYPE = {"Epic":"epic","Big Time":"bigtime","Show Time":"showtime","Highlight":"highlight","POTW":"potw","Legendary":"legend","Standard":"standard","Trending":"potw"}

def get(url, binary=False):
    time.sleep(1.5)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
        b = r.read()
    return b if binary else b.decode("utf-8", "replace")

def text(h):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S)
    t = re.sub(r"<[^>]+>", "|", t)
    return html.unescape(re.sub(r"\|[\s|]*", "|", t))

def after(t, label):
    m = re.search(r"\|" + re.escape(label) + r"\|([^|]+)\|", t)
    return m.group(1).strip() if m else None

def norm(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s or "")
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn").lower()).strip()

def search(name):
    url = f"{BASE}/efootball/players/?availability=dream_team&name={urllib.parse.quote(name)}&sort=overall_at_max_level&order=desc"
    h = get(url)
    out = []
    for art in re.findall(r'<article class="efootball-result-card">(.*?)</article>', h, re.S):
        m = re.search(r'href="(/efootball/players/[^"]+)"', art)
        a = re.search(r'alt="([^"]+)"', art)
        ty = re.search(r'<span class="card-type">([^<]+)</span>', art)
        if not (m and a): continue
        alt = html.unescape(a.group(1))
        am = re.match(r"(.+?) — (\w+), OVR (\d+), MAX (\d+)", alt)
        if not am: continue
        out.append({"href": m.group(1), "name": am.group(1), "pos": am.group(2), "ovr": int(am.group(3)), "max": int(am.group(4)),
                    "type": html.unescape(ty.group(1)) if ty else "Standard"})
    return out

def pick(cands, name, ovr=None, pos=None, tipo=None):
    def score(c):
        s = 0
        if norm(c["name"]) == norm(name): s += 50
        if pos and c["pos"] == pos: s += 30
        if tipo and TYPE.get(c["type"], "standard") == tipo: s += 25
        if ovr:
            if c["ovr"] <= ovr <= c["max"]: s += 30
            s -= min(abs(ovr - c["max"]), abs(ovr - c["ovr"])) * .5
        return s
    return max(cands, key=score) if cands else None

def card(grupo, name, ovr=None, pos=None, tipo=None):
    cands = search(name)
    if not cands and " " in name:  # tenta só o sobrenome
        cands = search(name.split()[-1])
    c = pick(cands, name, ovr, pos, tipo)
    if not c:
        print("NÃO ACHEI:", name); return None
    pid = re.search(r"-(\d+)$", c["href"]).group(1)
    t = text(get(BASE + c["href"]))
    sec = re.search(r"\|Secondary Positions\|(.*?)\|Player Details\|", t)
    alt = sorted(set(re.findall(r"\b(" + "|".join(POS) + r")\b", sec.group(1)))) if sec else []
    img = os.path.join(ROOT, f"assets/cards/{pid}.webp")
    os.makedirs(os.path.dirname(img), exist_ok=True)
    if not os.path.exists(img):
        try:
            Image.open(io.BytesIO(get(f"{BASE}/assets/img/card/f{pid}.png", True))).convert("RGBA").save(img, "WEBP", quality=82)
        except Exception as e:
            print("sem foto:", name, e)
    out = {"id": "p" + pid, "pesdb": pid, "name": c["name"], "ovr": ovr or c["max"], "base": c["ovr"], "max": c["max"],
           "pos": c["pos"], "alt": [a for a in alt if a != c["pos"]],
           "style": after(t, "Attacking Playing Style"), "defStyle": after(t, "Defensive Playing Style"),
           "type": TYPE.get(c["type"], "standard"), "typeName": c["type"], "club": after(t, "Club"),
           "img": f"assets/cards/{pid}.webp" if os.path.exists(img) else None, "grupo": grupo, "url": BASE + c["href"], "upd": int(time.time())}
    print(f'{grupo:8} {out["name"]} {out["pos"]} {out["base"]}->{out["max"]} {out["typeName"]} | {out["style"]} / {out["defStyle"]}')
    return out

def load():
    return json.load(open(DATA, encoding="utf-8")) if os.path.exists(DATA) else []

def save(lst):
    json.dump(lst, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def add(items):
    lst = load()
    for it in items:
        c = card(it["grupo"], it["nome"], it.get("ovr"), it.get("pos"), it.get("tipo"))
        if not c: continue
        lst = [x for x in lst if x["id"] != c["id"]] + [c]
    save(lst)

def embutir():
    idx = os.path.join(ROOT, "index.html")
    h = open(idx, encoding="utf-8").read()
    blob = json.dumps(load(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    h = re.sub(r"<!--TEAM-->.*?<!--/TEAM-->", lambda m: f'<!--TEAM--><script type="application/json" id="teamData">{blob}</script><!--/TEAM-->', h, flags=re.S)
    open(idx, "w", encoding="utf-8").write(h)
    print("index.html atualizado com", len(load()), "cartas")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--embutir": embutir()
    elif a and a[0] == "--lote": add(json.load(open(a[1], encoding="utf-8")))
    elif len(a) >= 2:
        add([{"grupo": a[0], "nome": a[1], "ovr": int(a[2]) if len(a) > 2 and a[2].isdigit() else None,
              "pos": a[3] if len(a) > 3 else None, "tipo": a[4] if len(a) > 4 else None}])
    else: print(__doc__)
