"""Controlli sui dati del blocco 1. Esce con codice 1 se trova errori."""
import json, os, sys

D = os.path.join(os.path.dirname(__file__), "dati")
carica = lambda f: json.load(open(os.path.join(D, f), encoding="utf-8"))
errori = []


def controlla(cond, msg):
    if not cond:
        errori.append(msg)


regole, abilita, razze, classi = carica("regole.json"), carica("abilita.json"), carica("razze.json"), carica("classi.json")
equip, kit, fonti = carica("equipaggiamento.json"), carica("kit.json"), carica("fonti.json")

id_abilita = {a["id"] for a in abilita}
id_lingue = {l["id"] for l in regole["lingue"]}
id_allineamenti = {a["id"] for a in regole["allineamenti"]}
equip_id = {e["id"]: e for e in equip}
id_fonti = {f["id"] for f in fonti["fonti"]}

for nome, elenco in [("abilita", abilita), ("razze", razze), ("classi", classi), ("equipaggiamento", equip)]:
    ids = [x["id"] for x in elenco]
    controlla(len(ids) == len(set(ids)), f"{nome}: id duplicati")
    for x in elenco:
        controlla(x.get("fonte") in id_fonti, f"{nome}/{x['id']}: fonte mancante o sconosciuta")
        controlla(set(x["nome"]) == {"en", "it"}, f"{nome}/{x['id']}: nome senza en/it")

controlla(len(abilita) == 35, f"abilità attese 35 (26 con Conoscenze divise in 10), trovate {len(abilita)}")

# Point buy: 20 punti devono comprare un insieme valido, e i costi devono crescere
costi = {int(k): v for k, v in regole["caratteristiche"]["generazione"]["costi"].items()}
controlla(all(costi[s] < costi[s + 1] for s in range(7, 18)), "point buy: costi non crescenti")
controlla(costi[18] <= regole["caratteristiche"]["generazione"]["punti"], "point buy: 18 non acquistabile")

for traccia, soglie in regole["esperienza"]["tracce"].items():
    controlla(len(soglie) == 20 and soglie == sorted(soglie), f"esperienza {traccia}: soglie errate")

for r in razze:
    car = r["caratteristiche"]
    controlla(car == {"scelta": 2} or sum(car.values()) == 2, f"razza {r['id']}: modificatori non bilanciati")
    for l in r["lingue"]["iniziali"]:
        controlla(l in id_lingue, f"razza {r['id']}: lingua {l} sconosciuta")
    if isinstance(r["lingue"]["bonus"], list):
        for l in r["lingue"]["bonus"]:
            controlla(l in id_lingue, f"razza {r['id']}: lingua bonus {l} sconosciuta")
    controlla(r["taglia"] in regole["taglie"], f"razza {r['id']}: taglia sconosciuta")
    for t in r["tratti"]:
        for e in t.get("effetti", []):
            if e["tipo"] == "modificatore" and e["a"] in id_abilita | {"percezione"}:
                pass

# Valori di riferimento letti dalle tabelle di classe su d20pfsrd
RIF = {
    ("barbaro", 20): ([20, 15, 10, 5], 12, 6, 6), ("barbaro", 6): ([6, 1], 5, 2, 2),
    ("bardo", 8): ([6, 1], 2, 6, 6), ("bardo", 15): ([11, 6, 1], 5, 9, 9),
    ("chierico", 13): ([9, 4], 8, 4, 8), ("druido", 19): ([14, 9, 4], 11, 6, 11),
    ("guerriero", 16): ([16, 11, 6, 1], 10, 5, 5), ("monaco", 20): ([15, 10, 5], 12, 12, 12),
    ("paladino", 11): ([11, 6, 1], 7, 3, 7), ("ranger", 9): ([9, 4], 6, 6, 3),
    ("ladro", 15): ([11, 6, 1], 5, 9, 5), ("stregone", 19): ([9, 4], 6, 6, 11),
    ("mago", 12): ([6, 1], 4, 4, 8),
}
cl = {c["id"]: c for c in classi}
for (cid, L), (b, f, r, v) in RIF.items():
    riga = cl[cid]["tabella"][L - 1]
    controlla((riga["bab"], riga["tempra"], riga["riflessi"], riga["volonta"]) == (b, f, r, v),
              f"{cid} liv {L}: atteso {b} {f}/{r}/{v}, trovato {riga['bab']} {riga['tempra']}/{riga['riflessi']}/{riga['volonta']}")

ricchezze = {"barbaro": 105, "bardo": 105, "chierico": 140, "druido": 70, "guerriero": 175, "monaco": 35,
             "paladino": 175, "ranger": 175, "ladro": 140, "stregone": 70, "mago": 70}
controlla(len(classi) == 11, "attese 11 classi")
for c in classi:
    controlla(c["ricchezzaIniziale"]["mediaMo"] == ricchezze[c["id"]], f"{c['id']}: ricchezza media errata")
    for a in c["abilitaDiClasse"]:
        controlla(a in id_abilita, f"{c['id']}: abilità di classe {a} sconosciuta")
    controlla(len(c["abilitaDiClasse"]) == len(set(c["abilitaDiClasse"])), f"{c['id']}: abilità di classe duplicate")
    al = c["allineamento"]
    for k in ("vietati", "ammessi"):
        for a in al.get(k, []):
            controlla(a in id_allineamenti, f"{c['id']}: allineamento {a} sconosciuto")
    for l in c.get("lingueBonus", []) + c.get("lingueAutomatiche", []):
        controlla(l in id_lingue, f"{c['id']}: lingua {l} sconosciuta")
    privs = [p["id"] for p in c["privilegi"]]
    controlla(len(privs) == len(set(privs)), f"{c['id']}: privilegi duplicati")
    for p in c["privilegi"]:
        controlla(all(1 <= L <= 20 for L in p["livelli"]), f"{c['id']}/{p['id']}: livelli fuori scala")
    inc = c.get("incantesimi")
    if inc:
        g = inc["giornalieri"]
        controlla(len(g) == 20, f"{c['id']}: tabella incantesimi senza 20 livelli")
        for L in range(1, 20):
            prima, dopo = g[L - 1], g[L]
            controlla(len(dopo) >= len(prima) and all(dopo[i] >= prima[i] for i in range(len(prima))),
                      f"{c['id']}: incantesimi al giorno in calo dal livello {L} al {L + 1}")
        if "conosciuti" in inc:
            controlla(len(inc["conosciuti"]["tabella"]) == 20, f"{c['id']}: tabella conosciuti incompleta")

# Kit: oggetti esistenti, costi entro la ricchezza media, competenze rispettate
def competente(classe, arma):
    comp = classe["competenze"]["armi"]
    return arma["id"] in comp or (arma["tipo"] == "semplice" and "semplici" in comp) or \
        (arma["tipo"] == "da-guerra" and "da-guerra" in comp)


def armatura_ok(classe, pezzo):
    comp = classe["competenze"]
    if pezzo["categoria"] == "scudo":
        return bool(comp["scudi"])
    return pezzo["tipo"] + "" in {"leggera": "leggere", "media": "medie", "pesante": "pesanti"} and \
        {"leggera": "leggere", "media": "medie", "pesante": "pesanti"}[pezzo["tipo"]] in comp["armature"]


controlla({k["classe"] for k in kit} == set(cl), "manca un kit per qualche classe")
for k in kit:
    c = cl[k["classe"]]
    for v in k["armi"] + k["oggetti"] + k["gratuiti"]:
        controlla(v["id"] in equip_id, f"kit {k['classe']}: oggetto {v['id']} inesistente")
    for v in k["armi"]:
        e = equip_id.get(v["id"])
        controlla(e and e["categoria"] == "arma", f"kit {k['classe']}: {v['id']} non è un'arma")
        if e:
            controlla(competente(c, e), f"kit {k['classe']}: nessuna competenza in {v['id']}")
    for pezzo in (k["armatura"], k["scudo"]):
        if pezzo:
            controlla(armatura_ok(c, equip_id[pezzo]), f"kit {k['classe']}: nessuna competenza in {pezzo}")
    controlla(k["oroAvanzatoMr"] >= 0, f"kit {k['classe']}: supera la ricchezza media di {-k['oroAvanzatoMr']} mr")
    if k["classe"] == "druido":
        for pezzo in (k["armatura"], k["scudo"]):
            controlla(pezzo in ("armatura-di-pelle", "armatura-di-cuoio", "scudo-leggero-di-legno",
                                "scudo-pesante-di-legno", None), f"kit druido: {pezzo} contiene metallo")

if errori:
    print(f"{len(errori)} errori:")
    for e in errori:
        print(" -", e)
    sys.exit(1)
print(f"Tutto ok: {len(abilita)} abilità, {len(razze)} razze, {len(classi)} classi, {len(equip)} oggetti, {len(kit)} kit")
