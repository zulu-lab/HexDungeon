"""Controlli sui dati del blocco 1. Esce con codice 1 se trova errori."""
import json, os, sys

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "dati", "personaggio")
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

# ---------------------------------------------------------------- blocco 3: talenti
talenti = carica("talenti.json")
id_talenti = {t["id"] for t in talenti}
controlla(len(id_talenti) == len(talenti), "talenti: id duplicati")
SCUOLE_ID = {"abiurazione", "evocazione", "divinazione", "ammaliamento", "invocazione", "illusione", "necromanzia", "trasmutazione"}


def rif_talento(r, dove):
    base, _, scelta = r.partition(":")
    controlla(base in id_talenti, f"{dove}: talento {base} inesistente")
    if scelta and base == "abilita-focalizzata":
        controlla(scelta in id_abilita, f"{dove}: abilità {scelta} inesistente")
    if scelta and base.startswith("incantesimi-focalizzati"):
        controlla(scelta in SCUOLE_ID, f"{dove}: scuola {scelta} inesistente")


for t in talenti:
    controlla(t.get("fonte") in id_fonti and set(t["nome"]) == {"en", "it"}, f"talento {t['id']}: fonte o nome")
    pr = t["prerequisiti"]
    for r in pr.get("talenti", []) + pr.get("talentiUnoTra", []):
        rif_talento(r, f"talento {t['id']}")
    for a in pr.get("gradi", {}):
        controlla(a in id_abilita, f"talento {t['id']}: abilità {a} inesistente")
    for e in t.get("effetti", []):
        if e["tipo"] == "modificatore" and e["a"] in {a["id"].split("-")[0] for a in abilita} - {"conoscenze"}:
            controlla(e["a"] in id_abilita, f"talento {t['id']}: abilità {e['a']} inesistente")

# niente cicli nei prerequisiti
grafo = {t["id"]: [r.split(":")[0] for r in t["prerequisiti"].get("talenti", [])] for t in talenti}
def ciclo(nodo, visti):
    if nodo in visti:
        return True
    return any(ciclo(f, visti | {nodo}) for f in grafo.get(nodo, []))
for t in grafo:
    controlla(not ciclo(t, set()), f"talento {t}: prerequisiti circolari")
tipi = {}
for t in talenti:
    for x in t["tipi"]:
        tipi[x] = tipi.get(x, 0) + 1
controlla(tipi.get("creazione-oggetti") == 8 and tipi.get("metamagia") == 9, f"talenti: conteggi per tipo {tipi}")

# riferimenti a talenti da classi e razze
for c in classi:
    for p in c["privilegi"]:
        v = p.get("valori", {})
        if "talento" in v:
            rif_talento(v["talento"], f"{c['id']}/{p['id']}")
        for lista in v.get("lista", {}).values() if p["id"] == "talento-bonus" else []:
            for r in lista:
                rif_talento(r, f"{c['id']}/{p['id']}")
        for stile in v.get("stili", {}).values():
            for lista in stile.values():
                for r in lista:
                    rif_talento(r, f"{c['id']}/{p['id']}")
for r in razze:
    for tr in r["tratti"]:
        for e in tr.get("effetti", []):
            if e["tipo"] == "talento-bonus" and e["talento"] != "a-scelta":
                rif_talento(e["talento"], f"razza {r['id']}")

# ---------------------------------------------------------------- blocco 2: opzioni
domini = carica("domini.json")
controlla(len(domini["domini"]) == 33, f"domini attesi 33, trovati {len(domini['domini'])}")
id_domini = {d["id"] for d in domini["domini"]}
for d in domini["domini"]:
    controlla(len(d["incantesimi"]) == 9, f"dominio {d['id']}: incantesimi non 9")
    controlla(len(d["poteri"]) == 2, f"dominio {d['id']}: poteri non 2")
    for p in d["poteri"]:
        if "talento" in p:
            rif_talento(p["talento"], f"dominio {d['id']}")
    if isinstance(d.get("abilitaDiClasse"), list):
        for a in d["abilitaDiClasse"]:
            controlla(a in id_abilita, f"dominio {d['id']}: abilità {a}")
controlla(set(domini["dominiDruido"]) <= id_domini, "domini del druido inesistenti")

stirpi = carica("stirpi.json")
controlla(len(stirpi) == 10, "stirpi attese 10")
for s in stirpi:
    controlla(len(s["incantesimi"]) == 9 and len(s["poteri"]) == 5 and len(s["talenti"]) == 8, f"stirpe {s['id']}: incompleta")
    for r in s["talenti"]:
        rif_talento(r, f"stirpe {s['id']}")
    if s["abilitaDiClasse"] in {a for a in id_abilita} or "-" in s["abilitaDiClasse"]:
        controlla(s["abilitaDiClasse"] in id_abilita, f"stirpe {s['id']}: abilità {s['abilitaDiClasse']}")

scuole = carica("scuole-arcane.json")
controlla({s["id"] for s in scuole} == SCUOLE_ID | {"universalista"}, "scuole arcane incomplete")

poteri_ira = carica("poteri-ira.json")
controlla(len(poteri_ira) == 28, f"poteri d'ira attesi 28, trovati {len(poteri_ira)}")
id_ira = {p["id"] for p in poteri_ira}
for p in poteri_ira:
    if p.get("richiede") and " " not in p["richiede"]:
        controlla(p["richiede"] in id_ira, f"potere d'ira {p['id']}: richiede {p['richiede']}")

talenti_ladro = carica("talenti-ladro.json")
controlla(sum(not t["avanzato"] for t in talenti_ladro) == 15 and sum(t["avanzato"] for t in talenti_ladro) == 8,
          "talenti del ladro: attesi 15 normali e 8 avanzati")
id_tl = {t["id"] for t in talenti_ladro}
for t in talenti_ladro:
    if t.get("talento") not in (None, "a-scelta", "combattimento-a-scelta"):
        rif_talento(t["talento"], f"talento del ladro {t['id']}")
    for r in t.get("richiede", {}).get("talenti", []):
        controlla(r in id_tl, f"talento del ladro {t['id']}: richiede {r}")

comp = carica("compagni-animali.json")
controlla(len(comp["tabella"]) == 20, "tabella compagni incompleta")
for chiave in ("dadiVita", "bab", "tempra", "riflessi", "volonta", "armaturaNaturale", "forDes"):
    valori = [r[chiave] for r in comp["tabella"]]
    controlla(valori == sorted(valori), f"tabella compagni: {chiave} non crescente")
id_comp = {x["id"] for x in comp["compagni"]}
controlla(len(comp["compagni"]) == 17, f"compagni attesi 17, trovati {len(comp['compagni'])}")
controlla(set(comp["compagniRanger"]) <= id_comp, "compagni del ranger inesistenti")
famigli = carica("famigli.json")
controlla(len(famigli["famigli"]) == 11 and len(famigli["tabella"]) == 10, "famigli incompleti")

# ---------------------------------------------------------------- incantesimi (indice)
inc = carica("incantesimi.json")["incantesimi"]
id_inc = {v["id"] for v in inc}
controlla(len(id_inc) == len(inc), "incantesimi: id duplicati")
MAX_LIV = {"bardo": 6, "chierico": 9, "druido": 9, "paladino": 4, "ranger": 4, "stregone": 9, "mago": 9}
SCUOLE_TUTTE = SCUOLE_ID | {"universale"}
for v in inc:
    controlla(v["scuola"] in SCUOLE_TUTTE, f"incantesimo {v['id']}: scuola mancante")
    controlla(bool(v["livelli"]), f"incantesimo {v['id']}: nessuna classe")
    for c, l in v["livelli"].items():
        controlla(c in MAX_LIV and 0 <= l <= MAX_LIV[c], f"incantesimo {v['id']}: livello {c} {l} fuori scala")
    controlla(("mago" in v["livelli"]) == ("stregone" in v["livelli"]), f"incantesimo {v['id']}: mago e stregone non allineati")
    if v["livelli"].get("paladino", 9) == 0 or v["livelli"].get("ranger", 9) == 0:
        errori.append(f"incantesimo {v['id']}: paladino o ranger di livello 0")


def rif_inc(r, dove):
    controlla(r["id"] in id_inc, f"{dove}: incantesimo {r['id']} non nell'indice")


for d in domini["domini"]:
    for lv, r in d["incantesimi"].items():
        rif_inc(r, f"dominio {d['id']} {lv}°")
for s in stirpi:
    for lv, r in s["incantesimi"].items():
        rif_inc(r, f"stirpe {s['id']} {lv}°")
for r in razze:
    for t in r["tratti"]:
        for e in t.get("effetti", []):
            for i in e.get("incantesimi", []):
                rif_inc({"id": i}, f"razza {r['id']}")
# ogni classe incantatrice deve avere incantesimi a ogni livello che la sua tabella usa
for c in classi:
    if c.get("incantesimi"):
        chiave = "stregone" if c["id"] == "stregone" else c["id"]
        massimo = max(len(r) for r in c["incantesimi"]["giornalieri"]) - 1 + c["incantesimi"]["livelloMinimo"]
        for l in range(c["incantesimi"]["livelloMinimo"], massimo + 1):
            controlla(any(v["livelli"].get(chiave) == l for v in inc), f"{c['id']}: nessun incantesimo di livello {l}")

# ---------------------------------------------------------------- incantesimi (schede MVP)
MVP = ["guidance", "resistance", "stabilize", "light", "detect-magic", "virtue", "bless", "bane", "cure-light-wounds",
       "inflict-light-wounds", "divine-favor", "shield-of-faith", "command", "doom", "protection-from-evil", "sanctuary",
       "remove-fear", "cure-moderate-wounds", "inflict-moderate-wounds", "bulls-strength", "bears-endurance", "hold-person",
       "spiritual-weapon", "sound-burst", "aid", "restoration-lesser", "find-traps", "resist-energy", "delay-poison",
       "acid-splash", "ray-of-frost", "daze", "disrupt-undead", "flare", "touch-of-fatigue", "magic-missile", "burning-hands",
       "shocking-grasp", "color-spray", "sleep", "grease", "ray-of-enfeeblement", "chill-touch", "mage-armor", "shield",
       "enlarge-person", "true-strike", "expeditious-retreat", "identify", "scorching-ray", "acid-arrow", "flaming-sphere",
       "glitterdust", "web", "hideous-laughter", "scare", "blindness-deafness", "mirror-image", "blur", "invisibility",
       "false-life", "protection-from-arrows", "cats-grace", "knock"]
schede = {v["id"]: v for v in inc if v.get("scheda") == "completa"}
controlla(set(schede) == set(MVP), f"schede complete diverse dalla lista MVP: {set(schede) ^ set(MVP)}")
PRIMITIVE = {"modificatore", "danno", "cura", "condizione", "regola", "pf-temporanei", "immunita", "danno-caratteristica"}
TIPI_TS = {"tempra", "riflessi", "volonta"}
for i, v in schede.items():
    for campo in ("lancio", "componenti", "gittata", "bersagli", "durata", "resistenzaIncantesimi", "effetti", "testo"):
        controlla(campo in v, f"incantesimo {i}: manca {campo}")
    controlla(bool(v["effetti"]), f"incantesimo {i}: nessun effetto")
    for e in v["effetti"]:
        controlla(e["tipo"] in PRIMITIVE, f"incantesimo {i}: primitiva {e['tipo']} sconosciuta")
    if v["tiroSalvezza"]:
        controlla(v["tiroSalvezza"]["tipo"] in TIPI_TS, f"incantesimo {i}: tiro salvezza {v['tiroSalvezza']}")
    controlla(v["gittata"]["tipo"] in {"contatto", "personale", "vicina", "media", "lunga", "fissa"}, f"incantesimo {i}: gittata")
    controlla(set(v["componenti"]) <= {"V", "S", "M", "F", "FD", "M/FD", "F/FD"}, f"incantesimo {i}: componenti {v['componenti']}")
    controlla(len(v["testo"]) <= 160, f"incantesimo {i}: testo troppo lungo")

if errori:
    print(f"{len(errori)} errori:")
    for e in errori:
        print(" -", e)
    sys.exit(1)
print(f"Tutto ok: {len(abilita)} abilità, {len(razze)} razze, {len(classi)} classi, {len(equip)} oggetti, {len(kit)} kit, "
      f"{len(talenti)} talenti {tipi}, {len(domini['domini'])} domini, {len(stirpi)} stirpi, {len(scuole)} scuole, "
      f"{len(poteri_ira)} poteri d'ira, {len(talenti_ladro)} talenti del ladro, {len(comp['compagni'])} compagni, {len(famigli['famigli'])} famigli, "
      f"{len(inc)} incantesimi ({len(schede)} con scheda completa)")
