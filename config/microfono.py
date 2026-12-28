#!/usr/bin/env python3
"""La dettatura di Claude Code (barra spaziatrice) anche quando Claude gira su un server Linux.

Claude Code registra dall'ingresso audio predefinito della macchina dove gira. Se è un server
raggiunto in ssh, il microfono che hai davanti non lo sente. Questo ponte crea sul server un
microfono virtuale, lo mette come predefinito e ci manda la voce del Mac.

  microfono.py accendi SERVER [--mic NOME]   accende il ponte (SERVER è il nome che usi con ssh)
  microfono.py spegni                        lo spegne e rimette sul server il microfono di prima
  microfono.py stato                         dice se è acceso, e l'ultimo errore

Il microfono del Mac si apre solo mentre un programma sul server registra; per il resto del tempo è chiuso.
Sul Mac serve ffmpeg. Sul server servono PipeWire o PulseAudio, pactl e pacat (pulseaudio-utils), python3.
Non installa niente sul server: la sua parte (SUL_SERVER) viaggia dentro il comando ssh.
Per le prove: HERDR_MIC_SSH e HERDR_MIC_CATTURA (liste JSON) sostituiscono i comandi ssh e ffmpeg.
"""
import json, os, shlex, shutil, signal, subprocess, sys, threading, time

DATI = os.path.expanduser(os.environ.get("HERDR_MIC_DATI", "~/.config/herdr-reparti"))
STATO = f"{DATI}/microfono.stato.json"
RITMO = 16000 * 2 // 50  # byte in 20 ms di PCM: 16 kHz, mono, 16 bit

# Gira sul server. Riceve PCM da stdin; scrive "pronto", poi "1" quando qualcuno registra e "0" quando smette.
SUL_SERVER = r'''
import fcntl, json, os, select, shutil, signal, subprocess, sys, threading
os.environ.setdefault("XDG_RUNTIME_DIR", "/run/user/%d" % os.getuid())
os.environ["LC_ALL"] = "C"
USCITA, VOCE = "herdr_voce_uscita", "herdr_voce"
def di(riga):
    print(riga, flush=True)
def fermo(motivo):
    di("errore " + motivo); sys.exit(3)
def pactl(*a):
    r = subprocess.run(["pactl", *a], capture_output=True, text=True, timeout=10)
    if r.returncode: raise RuntimeError(r.stderr.strip() or "pactl " + a[0])
    return r.stdout.strip()
if not (shutil.which("pactl") and shutil.which("pacat")):
    fermo("sul server mancano pactl e pacat: sudo apt install pulseaudio-utils")
try:
    pactl("info")
except Exception as e:
    fermo("sul server l'audio non risponde (PipeWire o PulseAudio): %s" % e)
chiave = open(os.path.join(os.environ["XDG_RUNTIME_DIR"], "herdr-voce.lock"), "w")
try:
    fcntl.flock(chiave, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError:
    fermo("c'e' gia' un altro ponte acceso su questo server")
def togli():
    # Anche i resti di un ponte morto senza ripulire.
    for riga in reversed(pactl("list", "short", "modules").splitlines()):
        if USCITA in riga: pactl("unload-module", riga.split("\t")[0])
def esci(*_):
    sys.exit(0)
for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT): signal.signal(s, esci)
togli()
prima = pactl("get-default-source")  # "@DEFAULT_SOURCE@" se non c'e' nessun ingresso
suona = ascolta = None
try:
    pactl("load-module", "module-null-sink", "sink_name=" + USCITA, "rate=16000", "channels=1",
          "sink_properties=device.description=Voce-dal-Mac-uscita")
    pactl("load-module", "module-remap-source", "source_name=" + VOCE, "master=" + USCITA + ".monitor",
          "source_properties=device.description=Voce-dal-Mac")
    pactl("set-default-source", VOCE)
    suona = subprocess.Popen(["pacat", "--playback", "--raw", "--format=s16le", "--rate=16000", "--channels=1",
                              "--latency-msec=40", "--device=" + USCITA], stdin=subprocess.PIPE)
    ascolta = subprocess.Popen(["pactl", "subscribe"], stdout=subprocess.PIPE, text=True)
    def registrano():
        mio = [r.split("\t")[0] for r in pactl("list", "short", "sources").splitlines() if r.split("\t")[1] == VOCE]
        return any(r.split("\t")[1] in mio for r in pactl("list", "short", "source-outputs").splitlines())
    def guarda():
        ultimo = None
        def dillo():
            nonlocal ultimo
            try: ora = registrano()
            except Exception: return
            if ora != ultimo: ultimo = ora; di("1" if ora else "0")
        dillo()
        for riga in ascolta.stdout:
            if "source-output" in riga: dillo()
    di("pronto")
    threading.Thread(target=guarda, daemon=True).start()
    # Il Mac manda sempre qualcosa, anche silenzio: 10 secondi di niente vogliono dire rete caduta.
    while select.select([0], [], [], 10)[0]:
        pezzo = os.read(0, 65536)
        if not pezzo: break
        suona.stdin.write(pezzo); suona.stdin.flush()
finally:
    for p in (suona, ascolta):
        if p: p.kill()
    # Se nel frattempo hai scelto a mano un altro microfono, resta quello.
    try:
        if pactl("get-default-source") == VOCE and prima and prima[0] != "@" and not prima.startswith("herdr_voce"):
            pactl("set-default-source", prima)
    finally:
        togli()
'''


def leggi():
    try:
        with open(STATO) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def scrivi(**dati):
    os.makedirs(DATI, exist_ok=True)
    with open(STATO + ".nuovo", "w") as f:
        json.dump(dati, f, ensure_ascii=False)
    os.replace(STATO + ".nuovo", STATO)


def acceso(s):
    """Il pid salvato vale solo se è ancora questo script: un pid può passare a un altro programma."""
    if not s.get("pid"):
        return False
    r = subprocess.run(["ps", "-o", "command=", "-p", str(s["pid"])], capture_output=True, text=True)
    return "microfono.py ponte" in r.stdout


def comando_ssh(server):
    base = os.environ.get("HERDR_MIC_SSH")
    ssh = json.loads(base) if base else ["ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
                                         "-o", "ServerAliveInterval=5", "-o", "ServerAliveCountMax=2", "--", server]
    return [*ssh, "exec python3 -u -c " + shlex.quote(SUL_SERVER)]


def comando_cattura(mic):
    if os.environ.get("HERDR_MIC_CATTURA"):
        return json.loads(os.environ["HERDR_MIC_CATTURA"])
    # aresample=async riempie i buchi che avfoundation lascia: senza, la voce arriva a scatti.
    return [ffmpeg(), "-loglevel", "error", "-fflags", "nobuffer", "-probesize", "32", "-analyzeduration", "0",
            "-f", "avfoundation", "-i", ":" + mic, "-af", "aresample=async=1000",
            "-ac", "1", "-ar", "16000", "-flush_packets", "1", "-f", "s16le", "-"]


def ffmpeg():
    return shutil.which("ffmpeg") or next(
        (p for p in ("/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg") if os.path.exists(p)), None)


class Ponte:
    def __init__(self, server, mic):
        self.server, self.mic = server, mic
        self.cattura = None
        self.chiave = threading.Lock()  # una sola scrittura per volta verso il server

    def stato(self, stato, motivo=""):
        scrivi(pid=os.getpid(), server=self.server, stato=stato, motivo=motivo)

    def manda(self, pezzo):
        with self.chiave:
            self.ssh.stdin.write(pezzo)
            self.ssh.stdin.flush()

    def apri(self):
        if self.cattura:
            return
        self.cattura = c = subprocess.Popen(comando_cattura(self.mic), stdout=subprocess.PIPE,
                                            stderr=subprocess.PIPE, stdin=subprocess.DEVNULL)

        def copia():
            arrivati = 0
            try:
                while pezzo := c.stdout.read(RITMO):
                    arrivati += len(pezzo)
                    self.manda(pezzo)
            except (OSError, ValueError):
                pass
            if not arrivati and self.cattura is c:
                errore = c.stderr.read().decode(errors="replace").strip().splitlines()
                self.stato("acceso", "il microfono del Mac non si apre: " + (errore[-1] if errore else "nessun audio"))
        threading.Thread(target=copia, daemon=True).start()

    def chiudi(self):
        c, self.cattura = self.cattura, None
        if c:
            c.kill()
            c.wait()

    def silenzio(self, ssh):
        # Tiene vivo il ponte: il server chiude da solo se per 10 secondi non arriva niente.
        while ssh.poll() is None:
            try:
                if not self.cattura:
                    self.manda(bytes(RITMO))
            except (OSError, ValueError):
                return
            time.sleep(2)

    def giro(self):
        """Un collegamento. Torna (era_pronto, errore_da_non_riprovare)."""
        self.ssh = subprocess.Popen(comando_ssh(self.server), stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        pronto = False
        try:
            for riga in self.ssh.stdout:
                riga = riga.decode(errors="replace").strip()
                if riga.startswith("errore "):
                    return pronto, riga[7:]
                if riga == "pronto":
                    pronto = True
                    self.stato("acceso")
                    threading.Thread(target=self.silenzio, args=(self.ssh,), daemon=True).start()
                elif riga == "1":
                    self.apri()
                elif riga == "0":
                    self.chiudi()
            return pronto, None
        finally:
            self.chiudi()
            try:
                self.ssh.stdin.close()  # il server vede la fine e rimette il microfono di prima
                self.ssh.wait(timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                self.ssh.kill()

    def vivi(self):
        def basta(*_):
            raise SystemExit(0)
        for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(s, basta)
        attesa = 2
        try:
            while True:
                self.stato("mi collego")
                pronto, errore = self.giro()
                if errore:
                    self.stato("spento", errore)
                    return 1
                attesa = 2 if pronto else min(attesa * 2, 60)
                self.stato("mi ricollego", f"{self.server} non risponde: riprovo fra {attesa} secondi")
                time.sleep(attesa)
        except SystemExit:
            self.stato("spento")
            raise


def spegni():
    s = leggi()
    if not acceso(s):
        return False
    os.kill(s["pid"], signal.SIGTERM)
    for _ in range(80):
        if not acceso(s):
            return True
        time.sleep(0.1)
    sys.exit("Il ponte non si chiude: riprova fra qualche secondo.")


def accendi(server, mic):
    if server.startswith("-"):
        sys.exit("Il nome del server non può cominciare con un trattino.")
    if not os.environ.get("HERDR_MIC_CATTURA"):
        if sys.platform != "darwin":
            sys.exit("Il ponte si accende dal Mac che hai davanti.")
        if not ffmpeg():
            sys.exit("Manca ffmpeg: brew install ffmpeg")
    spegni()
    scrivi()
    with open(f"{DATI}/microfono.log", "w") as log:
        p = subprocess.Popen([sys.executable, os.path.abspath(__file__), "ponte", server, mic],
                             stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    for _ in range(150):
        s = leggi()
        if s.get("stato") == "acceso":
            print(f"Acceso: la voce del Mac arriva su {server}. Lì, in Claude Code, usa /voice tap.")
            return
        if s.get("stato") in ("spento", "mi ricollego") or p.poll() is not None:
            break
        time.sleep(0.1)
    if p.poll() is None:
        p.terminate()
        p.wait()
    motivo = s.get("motivo") if s.get("stato") == "spento" else None
    if not motivo:  # ssh non è entrato: il perché lo ha scritto lui
        with open(f"{DATI}/microfono.log") as log:
            motivo = (log.read().strip().splitlines() or [f"{server} non risponde"])[-1]
    sys.exit("Non acceso: " + motivo)


def main(a):
    if a[:1] == ["accendi"] and len(a) in (2, 4) and (len(a) == 2 or a[2] == "--mic"):
        return accendi(a[1], a[3] if len(a) == 4 else "default")
    if a == ["spegni"]:
        print("Spento." if spegni() else "Era già spento.")
    elif a == ["stato"]:
        s = leggi()
        print(f"{s['stato']} · {s['server']}" if acceso(s) else "spento", s.get("motivo") or "", sep="\n" if s.get("motivo") else "")
    elif a[:1] == ["ponte"] and len(a) == 3:
        return Ponte(a[1], a[2]).vivi()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
