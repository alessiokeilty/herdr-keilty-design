# Herdr Keilty Design

Modifica personale dell'app desktop Herdr per Mac: la colonna Spaces è divisa in reparti
(Work, Life, Digital management), con riquadri, linguette, un'emoji e un colore per progetto.
I progetti si trascinano; un clic apre Claude Code nel progetto; Ctrl+Tab gira fra le schede.

![Prima e dopo: Herdr di serie e Herdr Keilty Design](immagini/prima-e-dopo.svg)

*Disegno schematico con nomi di esempio.*

## Cosa cambia rispetto a Herdr

Le proporzioni della finestra restano quelle di Herdr. Cambiano la colonna di sinistra e la barra delle schede.

### Colonna Spaces
- **Reparti**: i progetti stanno in riquadri arrotondati (Work, Life, Digital management), col titolo in una linguetta, come una cartellina.
- **Elenco fisso**: i progetti ci sono sempre, nello stesso ordine, anche se chiusi (più tenui).
- **Emoji e colore** per ogni progetto, con l'iniziale maiuscola.
- **Un clic** apre il progetto con Claude Code, o ti porta alla sessione già aperta.
- **Trascinamento** per riordinare i progetti, dentro un reparto o da uno all'altro.
- **Il "+"** offre una sessione di consultazione o un progetto nuovo in un reparto.
- **Tasto destro > Nuova sessione**: un'altra scheda sullo stesso progetto.

### Elenco Agents
- Nome del progetto con la sua emoji e il suo colore, senza doppioni.
- "Tocca a te" quando Claude aspetta una tua risposta.

### Barra delle schede
- Mostra insieme le schede di tutti i progetti al lavoro, non solo di quello aperto.
- Ogni scheda ha lo sfondo del colore del suo progetto.
- Ctrl+Tab e Ctrl+Shift+Tab le scorrono.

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

## Dettare quando Claude gira su un server
Claude Code registra dal microfono della macchina dove gira. Se è un server Linux raggiunto in ssh, la barra
spaziatrice non sente la tua voce. `microfono.py` la porta dal Mac al server:

    python3 ~/.config/herdr-reparti/microfono.py accendi NOME-DEL-SERVER
    python3 ~/.config/herdr-reparti/microfono.py stato
    python3 ~/.config/herdr-reparti/microfono.py spegni

- **Sul Mac**: `brew install ffmpeg`, l'accesso al server in ssh con la chiave (senza password) e il permesso
  Microfono per l'app da cui accendi il ponte.
- **Sul server**: PipeWire o PulseAudio (Ubuntu Desktop li ha già), `python3` e `sudo apt install pulseaudio-utils`.
- **In Claude Code sul server**: `/voice tap`, poi un tocco sulla barra per parlare e uno per inviare. Tenere premuta
  la barra può fermarsi a metà frase, se la rete ritarda i tasti.
- Il microfono del Mac si apre solo mentre un programma sul server registra. **A ponte acceso vale per qualunque
  programma del server**, quindi accendilo solo verso un server tuo e spegnilo quando non ti serve.
- Finché è acceso, il microfono predefinito del server è la voce del Mac. Da spento torna quello di prima.

## Tornare indietro
In Herdr scegli di nuovo il layout `main`.

## Licenza
Le cartelle in `mods/` e il layout derivano dall'app [Herdr](https://github.com/herdrdev/herdr-app), di Herdr, Inc.,
distribuita con licenza Apache 2.0 (file `LICENSE`), e sono state modificate. Questo progetto non è ufficiale
e non è collegato a Herdr, Inc.
