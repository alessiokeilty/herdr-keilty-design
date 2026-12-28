# Herdr Keilty Design

Modifica personale dell'app desktop Herdr per Mac: la colonna Spaces è divisa in reparti
(Work, Life, Digital management), con riquadri, linguette, un'emoji e un colore per progetto.
I progetti si trascinano; un clic apre Claude Code nel progetto; Ctrl+Tab gira fra le schede.

## Cosa serve
- Mac con l'app Herdr (provata con i componenti versione 0.1.21) e Claude Code.
- Python 3.

## Installare
1. Scarica la cartella (Code > Download ZIP) e aprila.
2. Nel Terminale: `bash install.sh`
3. In Herdr: Cmd+Shift+L e scegli il layout `reparti`.

Lo script non cancella niente: quello che sostituisce finisce in una cartella `prima-di-reparti-...`.

## I tuoi progetti
- `~/.config/herdr-reparti/reparti.json`: reparti e progetti. Ogni progetto è una cartella in `~/Documents/ClaudeCode`.
- `~/.config/herdr-reparti/icone.json`: le emoji.
- Il menu "+" propone i reparti Work, Life e Digital management: se li rinomini, cambiali anche in
  `mods/sheet-side-colori/menus.js`.
- Con il plugin Arturo metti `USE_ARTURO = true` in `mods/sheet-side-colori/spaces.js`.

## Tornare indietro
In Herdr scegli di nuovo il layout `main`.

## Licenza
Le cartelle in `mods/` e il layout derivano dall'app [Herdr](https://github.com/herdrdev/herdr-app), di Herdr, Inc.,
distribuita con licenza Apache 2.0 (file `LICENSE`), e sono state modificate. Questo progetto non è ufficiale
e non è collegato a Herdr, Inc.
