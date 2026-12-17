"""Normalizza i nomi inglesi degli incantesimi in id: 'Cure Light Wounds, Mass' e 'mass cure light wounds'
diventano entrambi 'cure-light-wounds-mass'. Le note tra parentesi (air only, ...) vanno in 'limite'."""
import re

SUFFISSI = ("mass", "greater", "lesser")


def separa(nome):
    """Restituisce (nome pulito, limite) togliendo le parentesi che non sono Greater/Mass/Lesser."""
    limite = None
    m = re.search(r"\(([^)]*)\)", nome)
    if m:
        dentro = m.group(1).strip()
        nome = (nome[:m.start()] + nome[m.end():]).strip()
        if dentro.lower() in SUFFISSI:
            nome = f"{nome}, {dentro}"
        else:
            limite = dentro
    return nome.strip(), limite


def slug(nome):
    nome, _ = separa(nome)
    n = nome.lower().strip()
    for s in SUFFISSI:
        if n.startswith(s + " "):
            n = n[len(s) + 1:] + ", " + s
            break
    n = n.replace("'", "").replace("/", " ").replace(",", " ")
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")


def rif(nome):
    nome_pulito, limite = separa(nome)
    r = {"id": slug(nome_pulito)}
    if limite:
        r["limite"] = limite
    return r
