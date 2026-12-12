"""Baixa a base de cartas especiais do pesdb.net (nome, posição, geral, máximo, tipo e estilos) para data/cartas.json.
Uso: python3 -I tools/base.py   (demora uns 20 min de propósito: 1 página a cada 1,2 s)"""
import os, re, json, time, html, urllib.request, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (personal non-commercial fan site)"
B = "https://pesdb.net/efootball/players/?availability=featured&sort=overall_at_max_level&order=desc"
ATT = {0:"Basic",1:"Goal Poacher",2:"Dummy Runner",3:"Fox in the Box",4:"Prolific Winger",5:"Classic No. 10",6:"Hole Player",7:"Box-to-Box",8:"Anchor Man",
       10:"Extra Frontman",11:"Attacking Full-back",12:"Defensive Full-back",13:"Deep-lying Forward",14:"Creative Playmaker",15:"Build Up",18:"Roaming Flank",
       19:"Cross Specialist",20:"Orchestrator",21:"Full-back Finisher",22:"Target Man",34:"Build-up GK",35:"High Line GK"}
DEF = {7:"Box-to-Box",8:"Anchor Man",9:"The Destroyer",16:"Attacking GK",17:"Defensive GK",23:"Press Back",24:"Front Line Pressure",25:"Front Line Poacher",
       26:"Attack Outlet",27:"All-action Defender",28:"Pass Disruptor",29:"Covering Role",30:"High Line Master",31:"Tough Marker",32:"Deep Defender",33:"Sweeper GK"}
def get(u):
    for t in range(4):
        time.sleep(1.2 + t*5)
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=40) as r: return r.read().decode("utf-8","replace")
        except Exception as e: print("erro", e, u, flush=True)
    return ""
def pages(param, code):
    out, page, total = [], 1, 1
    while page <= total:
        h = get(f"{B}&{param}%5B%5D={code}&page={page}")
        m = re.search(r"Page \d+ of (\d+)", h); total = int(m.group(1)) if m else 0
        for art in re.findall(r'<article class="efootball-result-card">(.*?)</article>', h, re.S):
            a = re.search(r'href="/efootball/players/[^"]*-(\d+)".*?alt="([^"]+)"', art, re.S)
            ty = re.search(r'<span class="card-type">([^<]+)</span>', art)
            if not a: continue
            am = re.match(r"(.+?) — (\w+), OVR (\d+), MAX (\d+)", html.unescape(a.group(2)))
            if am: out.append((a.group(1), am.group(1), am.group(2), int(am.group(3)), int(am.group(4)), html.unescape(ty.group(1)) if ty else ""))
        page += 1
    return out
cards = {}
for code, st in ATT.items():
    got = pages("playing_style", code)
    for pid, name, pos, ovr, mx, ty in got: cards[pid] = [pid, name, pos, ovr, mx, ty, st, "Basic"]
    print("ataque", st, len(got), "total", len(cards), flush=True)
for code, st in DEF.items():
    got = pages("playing_style_2", code)
    for pid, *_ in got:
        if pid in cards: cards[pid][7] = st
    print("defesa", st, len(got), flush=True)
types = sorted({c[5] for c in cards.values()})
data = {"source": "pesdb.net", "updatedAt": datetime.date.today().isoformat(), "types": types,
        "cols": ["id","name","pos","ovr","max","type","style","defStyle"],
        "cards": [[c[0], c[1], c[2], c[3], c[4], types.index(c[5]), c[6], c[7]] for c in sorted(cards.values(), key=lambda c:-c[4])]}
json.dump(data, open(os.path.join(ROOT, "data/cartas.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("ok", len(cards))
