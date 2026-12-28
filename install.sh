#!/bin/bash
# Installa la colonna a reparti in Herdr. Non cancella niente: ciò che c'è già viene messo da parte.
set -eu
QUI="$(cd "$(dirname "$0")" && pwd)"
APP="${HERDR_APP_HOME:-$HOME/.config/herdr-app}"
DATI="$HOME/.config/herdr-reparti"
[ -d "$APP" ] || { echo "Non trovo Herdr in $APP: installa e apri l'app Herdr una volta."; exit 1; }
QUANDO="$(date +%Y%m%d-%H%M%S)-$$"
COPIA="$APP/prima-di-reparti-$QUANDO"
mkdir -p "$COPIA" "$APP/mods" "$APP/layouts" "$DATI" "$HOME/Documents/ClaudeCode"
for m in sheet-side-colori sheet-tabs-colori; do
  [ -e "$APP/mods/$m" ] && mv "$APP/mods/$m" "$COPIA/$m"
  cp -R "$QUI/mods/$m" "$APP/mods/$m"
done
[ -e "$APP/layouts/reparti.json" ] && mv "$APP/layouts/reparti.json" "$COPIA/reparti.json"
cp "$QUI/layouts/reparti.json" "$APP/layouts/reparti.json"
cp "$QUI/config/elenco.py" "$DATI/elenco.py"
cp "$QUI/config/microfono.py" "$DATI/microfono.py"
[ -e "$DATI/reparti.json" ] || cp "$QUI/config/reparti.esempio.json" "$DATI/reparti.json"
[ -e "$DATI/icone.json" ] || cp "$QUI/config/icone.esempio.json" "$DATI/icone.json"
if [ -e "$APP/keys.json" ]; then
  cp "$APP/keys.json" "$COPIA/keys.json"
  python3 - "$APP/keys.json" <<'PY'
import json, sys
p = sys.argv[1]
k = json.load(open(p))
k.setdefault("global", {}).update({"ctrl-tab": "sheet-tabs-colori.next", "ctrl-shift-tab": "sheet-tabs-colori.prev"})
json.dump(k, open(p, "w"), indent=2)
PY
fi
echo "Fatto. In Herdr premi Cmd+Shift+L e scegli il layout 'reparti'."
echo "Le versioni di prima sono in $COPIA"
