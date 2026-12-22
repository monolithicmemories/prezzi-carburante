"""Scarica i dati del Ministero (MIMIT) e scrive docs/dati.json. Solo libreria standard."""
import json, math, sys, urllib.request
from pathlib import Path

BASE = "https://www.mimit.gov.it/images/exportCSV/"
ANAG = BASE + "anagrafica_impianti_attivi.csv"
PREZ = BASE + "prezzo_alle_8.csv"
OUT = Path(__file__).resolve().parent.parent / "docs" / "dati.json"


def scarica(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        testo = r.read().decode("utf-8", errors="replace")
    righe = testo.splitlines()
    if len(righe) < 1000:
        raise SystemExit("File troppo corto, non lo uso: " + url)
    return righe[0], righe[2:]  # prima riga: estrazione; seconda: intestazione


def numero(s):
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None


def main():
    estr, righe_a = scarica(ANAG)
    _, righe_p = scarica(PREZ)

    impianti = {}
    for riga in righe_a:
        c = riga.split("|")
        if len(c) < 10:
            continue
        # Dalla fine: lon, lat, provincia, comune, indirizzo; il nome può contenere "|"
        lon, lat = numero(c[-1]), numero(c[-2])
        if lat is None or lon is None or not (35 < lat < 48 and 6 < lon < 19):
            continue
        impianti[c[0]] = {"bandiera": c[2].strip(), "comune": c[-4].strip(), "prov": c[-3].strip(),
                          "ind": c[-5].strip(), "lat": round(lat, 5), "lon": round(lon, 5)}

    # Alcuni impianti hanno coordinate sbagliate: scarto quelli a più di 60 km dal centro del loro comune
    per_comune = {}
    for i, d in impianti.items():
        per_comune.setdefault((d["comune"], d["prov"]), []).append(d)
    scartati = 0
    for gruppo in per_comune.values():
        la = sorted(d["lat"] for d in gruppo)[len(gruppo) // 2]
        lo = sorted(d["lon"] for d in gruppo)[len(gruppo) // 2]
        for d in gruppo:
            if math.hypot((d["lat"] - la) * 111, (d["lon"] - lo) * 80) > 60:
                d["scarta"] = True
                scartati += 1
    impianti = {i: d for i, d in impianti.items() if not d.get("scarta")}
    print("Impianti con coordinate incoerenti scartati:", scartati)

    # (id, carburante, self) -> (data, prezzo): tengo il più recente
    prezzi = {}
    for riga in righe_p:
        c = riga.split("|")
        if len(c) < 5 or c[1] not in ("Gasolio", "Benzina") or c[0] not in impianti:
            continue
        p = numero(c[2])
        if p is None or not (0.5 < p < 4):
            continue
        try:
            d, o = c[4].split(" ")[0], c[4]
            iso = d[6:10] + "-" + d[3:5] + "-" + d[0:2]
        except Exception:
            continue
        k = (c[0], c[1], c[3])
        if k not in prezzi or o > prezzi[k][2]:
            prezzi[k] = (iso, p, o)

    imp = []
    for i, d in impianti.items():
        riga = [i, d["bandiera"], d["comune"], d["prov"], d["ind"], d["lat"], d["lon"]]
        trovato = False
        for carb in ("Gasolio", "Benzina"):
            val = [None, None, None]  # self, servito, data
            date = []
            for isself, pos in (("1", 0), ("0", 1)):
                x = prezzi.get((i, carb, isself))
                if x:
                    val[pos] = x[1]
                    date.append(x[0])
                    trovato = True
            val[2] = max(date) if date else None
            riga += val
        if trovato:
            imp.append(riga)

    dati = {"estrazione": estr.replace("Estrazione del", "").strip(),
            "campi": ["id", "bandiera", "comune", "prov", "indirizzo", "lat", "lon",
                      "g_self", "g_serv", "g_data", "b_self", "b_serv", "b_data"],
            "imp": imp}
    if len(imp) < 5000:
        raise SystemExit("Troppo pochi impianti (%d): non scrivo il file" % len(imp))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(dati, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("Estrazione", dati["estrazione"], "- impianti con prezzi:", len(imp), "-", OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
