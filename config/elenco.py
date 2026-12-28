#!/usr/bin/env python3
"""Colonna Spaces di Herdr: una riga "reparto<TAB>progetto<TAB>1 se ha una cartella" da reparti.json.
I progetti di numeri.json che non stanno in nessun reparto finiscono in "Altri"."""
import json, os, sys

H = os.path.expanduser("~")
FUORI = set()  # progetti da non mostrare


def leggi(nome):
    try:
        with open(f"{H}/.config/herdr-reparti/{nome}") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


reparti = leggi("reparti.json")


def sposta(nome, su):
    """Trascinamento in Spaces: mette "nome" al posto di "su" (o in fondo al reparto "su") e salva."""
    da = next((r for r, l in reparti.items() if nome in l), None)
    arrivo = su if su in reparti else next((r for r, l in reparti.items() if su in l), None)
    if arrivo is None or nome == su:
        return
    in_giu = da == arrivo and su in reparti[arrivo] and reparti[arrivo].index(nome) < reparti[arrivo].index(su)
    posto = reparti[arrivo].index(su) if su in reparti[arrivo] else None
    if da:
        reparti[da].remove(nome)
    if posto is None:
        reparti[arrivo].append(nome)
    else:  # scendendo va dopo, salendo (o da un altro reparto) va prima
        reparti[arrivo].insert(reparti[arrivo].index(su) + (1 if in_giu else 0), nome)
    f = f"{H}/.config/herdr-reparti/reparti.json"
    with open(f + ".nuovo", "w") as o:
        json.dump(reparti, o, ensure_ascii=False, indent=2)
    os.replace(f + ".nuovo", f)


if len(sys.argv) == 4 and sys.argv[1] == "sposta":
    sposta(sys.argv[2], sys.argv[3])
messi = {p for lista in reparti.values() for p in lista}
altri = [p for p in leggi("numeri.json").values() if p not in messi | FUORI]
icone = leggi("icone.json")
# Senza un'icona sua, un progetto nuovo prende quella del reparto.
DI_REPARTO = {"Work": "💼", "Life": "🌿", "Digital management": "⚙️"}
for reparto, lista in [*reparti.items(), ("Altri", altri)]:
    for p in lista:
        print(reparto, p, int(os.path.isdir(f"{H}/Documents/ClaudeCode/{p}")),
              icone.get(p) or DI_REPARTO.get(reparto, "📁"), sep="\t")
