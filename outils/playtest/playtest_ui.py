import argparse
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
import wave
from pathlib import Path
from tkinter import ttk

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import archiver_transcriptions as at
import config
import moteur_voix as mv
import transcrire_playtest as tp

NO_WINDOW = 0x08000000
PYTHON = str(Path(sys.executable).with_name("python.exe"))
INPUT_WORDS = ("micro", "line in", "entr", "capture", "stereo mix", "interphone")
BOTH_WORDS = ("interphone",)


def run_hidden(command, timeout=60, env=None):
    result = subprocess.run(command, capture_output=True, timeout=timeout, creationflags=NO_WINDOW, env=env)
    return result.returncode, result.stdout.decode("utf-8", "replace"), result.stderr.decode("utf-8", "replace")


def powershell(script, timeout=60):
    return run_hidden(["powershell", "-NoProfile", "-NonInteractive", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + script], timeout)


_game_cache = [0.0, False]


def game_running(cfg):
    if time.time() - _game_cache[0] < 5.0:
        return _game_cache[1]
    noms = ", ".join("'%s'" % n for n in (cfg.exe.name, "godot.exe", "godot_console.exe"))
    _, out, _ = powershell("(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match '--playtest' -and ($_.Name -in %s) } | Measure-Object).Count" % noms, 30)
    _game_cache[1] = out.strip().isdigit() and int(out.strip()) > 0
    _game_cache[0] = time.time()
    return _game_cache[1]


def exe_stale(cfg):
    if not cfg.exe.exists():
        return True
    sources = (p for pattern in ("*.gd", "*.tscn") for p in cfg.projet.rglob(pattern) if "build" not in p.relative_to(cfg.projet).parts)
    newest = max((p.stat().st_mtime for p in sources), default=0.0)
    return cfg.exe.stat().st_mtime < newest


def transcription_wait_reason(starting, paused, session, recording, engine_loading):
    if starting:
        return "le jeu démarre"
    if paused:
        return "pause GPU active (bouton « Lever la pause GPU »)"
    if not session:
        return "aucun enregistrement"
    if not recording:
        return "l'enregistrement n'a pas commencé"
    if engine_loading:
        return "chargement du modèle de transcription"
    return ""


def gpu_status(cfg):
    if not cfg.verrou.exists():
        return None, "vram_lock.py introuvable"
    code, out, _ = run_hidden([PYTHON, str(cfg.verrou), "status"], 30)
    pause = None
    holder = ""
    for line in out.splitlines():
        if line.startswith("Pause utilisateur"):
            pause = "oui" in line
        elif line.startswith("Detenteur"):
            holder = line.split(":", 1)[1].strip()
    return pause, holder


def gpu_hold(cfg, on):
    env = dict(os.environ, VERTIA_SANS_REPRISE="1")
    _, out, err = run_hidden([PYTHON, str(cfg.verrou), "hold" if on else "unhold"], 30, env)
    return (out + err).strip()


class Audio:
    def __init__(self):
        self.module = False
        self.inputs = []
        self.outputs = []

    def refresh(self):
        code, out, _ = powershell("if (Get-Module -ListAvailable AudioDeviceCmdlets) { Import-Module AudioDeviceCmdlets; Get-AudioDevice -List | Select-Object Default,Type,Name,ID | ConvertTo-Json -Compress } else { 'NOMODULE' }", 90)
        text = out.strip()
        if code == 0 and text and text != "NOMODULE":
            try:
                data = json.loads(text)
                data = data if isinstance(data, list) else [data]
                self.inputs = [(d["Name"], d["ID"], bool(d.get("Default"))) for d in data if d.get("Type") == "Recording"]
                self.outputs = [(d["Name"], d["ID"], bool(d.get("Default"))) for d in data if d.get("Type") == "Playback"]
                self.module = True
                return
            except (ValueError, KeyError, TypeError):
                pass
        self.module = False
        _, out, _ = powershell("Get-PnpDevice -Class AudioEndpoint -Status OK | Select-Object -ExpandProperty FriendlyName", 60)
        names = sorted(set(line.strip() for line in out.splitlines() if line.strip()))
        prefix = lambda n: n.split(" (", 1)[0].lower()
        self.inputs = [(n, None, False) for n in names if any(w in prefix(n) for w in INPUT_WORDS)]
        self.outputs = [(n, None, False) for n in names if not any(w in prefix(n) for w in INPUT_WORDS) or any(w in prefix(n) for w in BOTH_WORDS)]

    def set_default(self, device_id):
        code, out, err = powershell("Import-Module AudioDeviceCmdlets; Set-AudioDevice -ID '%s' | Out-Null; 'OK'" % device_id.replace("'", "''"), 60)
        return code == 0 and "OK" in out, (out + err).strip()


def segment_index(wav):
    suffix = wav.stem.rsplit("_", 1)[-1]
    return int(suffix) if suffix.isdigit() else 0


def concatenate(wavs, target):
    with wave.open(str(target), "wb") as output:
        for rank, path in enumerate(wavs):
            with wave.open(str(path), "rb") as source:
                if rank == 0:
                    output.setparams(source.getparams())
                output.writeframes(source.readframes(source.getnframes()))


def wav_complete(path, stable=0.3):
    try:
        if time.time() - path.stat().st_mtime < stable:
            return False
        with wave.open(str(path), "rb") as source:
            return path.stat().st_size >= source.getnframes() * source.getnchannels() * source.getsampwidth()
    except (OSError, EOFError, wave.Error):
        return False


def contiguous(wavs):
    run = wavs[:1]
    for wav in wavs[1:]:
        if segment_index(wav) != segment_index(run[-1]) + 1:
            break
        run.append(wav)
    return run


class Transcriber(threading.Thread):
    def __init__(self, cfg, folder, session, live, log, voice, finished, engine=None):
        super().__init__(daemon=True)
        self.cfg = cfg
        self.folder = folder
        self.session = session
        self.live = live
        self.log = log
        self.voice = voice
        self.finished = finished
        self.stop_event = threading.Event()
        self.engine = engine
        self.results = {}
        self.waiting_logged = False
        self.last_new = 0.0

    def run(self):
        failed = True
        try:
            self._run()
            failed = False
        except Exception as error:
            self.log("Erreur de transcription : %s: %s" % (type(error).__name__, error))
            self.finished(None)
        finally:
            if failed or self.stop_event.is_set() or not game_running(self.cfg):
                self.release_engine()

    def release_engine(self):
        engine, self.engine = self.engine, None
        if engine is not None:
            engine.arreter()
            self.log("Moteur de transcription fermé, GPU libéré.")

    def process_local(self, wav):
        engine = self.engine
        if engine.pause:
            self.log("Pause GPU : transcription suspendue, l'audio est conservé.")
            self.stop_event.set()
            return
        if not engine.vivant():
            self.log("Moteur local indisponible (%s) : repli sur le portail." % (engine.erreur or "arrêté"))
            self.release_engine()
            return
        if not engine.pret.is_set():
            engine.pret.wait(0.5)
            return
        recorded = wav.stat().st_mtime
        try:
            segments, duration = engine.transcrire(wav)
        except mv.MoteurIndisponible:
            return
        segments = [(debut, texte) for debut, texte in segments if at.phrases_utiles(texte)]
        self.results[wav.name] = segments
        tp.ecrire_direct(self.cfg, self.session, wav, segments, "moteur", duration)
        self.voice(str(segment_index(wav)), segments, duration, time.time() - recorded if self.live else None)

    def process_portal(self, batch):
        label = str(segment_index(batch[0]))
        if len(batch) > 1:
            label += "-" + str(segment_index(batch[-1]))
        self.log("Transcription du segment %s par le portail ..." % label)
        started = time.time()
        result = self.transcribe(batch)
        if self.stop_event.is_set():
            return
        if result is None:
            self.log("Portail indisponible : nouvel essai dans 20 s, l'audio est conservé.")
            self.stop_event.wait(20.0)
            return
        for rank, wav in enumerate(batch):
            self.results[wav.name] = result if rank == 0 else []
        tp.ecrire_direct(self.cfg, self.session, batch[0], result, "portail", time.time() - started)
        self.voice(label, result, time.time() - started, None)

    def _run(self):
        while not self.stop_event.is_set():
            wavs = sorted(self.folder.glob(self.session + "_*.wav"), key=segment_index)
            pending = []
            for wav in wavs:
                if wav.name in self.results or not wav_complete(wav):
                    continue
                self.last_new = time.time()
                if mv.est_muet(wav):
                    self.results[wav.name] = []
                else:
                    pending.append(wav)
            if pending:
                if self.engine is not None:
                    self.process_local(pending[0])
                else:
                    self.process_portal(contiguous(pending)[:12])
            if self.stop_event.is_set():
                break
            if pending:
                continue
            if not self.live:
                if not wavs:
                    self.log("Aucun segment WAV pour la session %s." % self.session)
                    break
                if all(w.name in self.results for w in wavs):
                    break
                self.stop_event.wait(0.2)
                continue
            running = time.time() - self.last_new < 12.0 or (game_running(self.cfg) and tp.derniere_session(self.folder) == self.session)
            if not running and all(w.name in self.results for w in wavs):
                if not wavs:
                    self.log("Aucun segment WAV pour la session %s (jeu fermé)." % self.session)
                break
            if not wavs and not self.waiting_logged:
                self.waiting_logged = True
                self.log("En attente du premier segment (durée d'un segment : --segment, 6 s par défaut) ...")
            self.stop_event.wait(0.2)
        if self.stop_event.is_set():
            self.log("Transcription arrêtée.")
            self.finished(None)
            return
        evenements = tp.lire_journal(self.folder / (self.session + ".jsonl"))
        self.cfg.sortie.mkdir(parents=True, exist_ok=True)
        cible = self.cfg.sortie / (self.session + "_transcription.md")
        cible.write_text(tp.fusionner(self.session, evenements, self.results), encoding="utf-8")
        self.log("Fichier écrit : %s" % cible)
        subprocess.Popen([PYTHON, str(ICI / "archiver_transcriptions.py"), "--session", self.session, "--dossier", str(self.folder)] + self.cfg.arguments(), creationflags=NO_WINDOW)
        self.finished(cible)

    def transcribe(self, batch):
        nom = self.cfg.prefixe_portail + batch[0].name
        self.cfg.inbox.mkdir(parents=True, exist_ok=True)
        wav = batch[0]
        if len(batch) > 1:
            wav = self.cfg.inbox / ("lot_" + nom)
            concatenate(batch, wav)
        ffmpeg = shutil.which("ffmpeg") or "D:/ServOMorph/ffmpeg/bin/ffmpeg.exe"
        code, _, _ = run_hidden([ffmpeg, "-y", "-loglevel", "error", "-i", str(wav), "-af", "highpass=f=80,dynaudnorm=f=200:g=15:m=30", "-ac", "1", "-ar", "16000", str(self.cfg.inbox / nom)], 120)
        if code != 0:
            shutil.copy2(wav, self.cfg.inbox / nom)
        try:
            chemins = tp.demander_portail(self.cfg, nom, self.stop_event)
        except tp.ErreurPortail as error:
            if str(error) == "pause":
                self.log("Pause GPU active. Lever la pause (bouton GPU) puis relancer la transcription.")
            else:
                self.log("Échec du portail : %s" % str(error)[-400:])
            return None
        if chemins is None or self.stop_event.is_set():
            return None
        return [(debut, texte) for debut, texte in tp.lire_resultat(chemins) if texte.strip(" .…-_,;:!?'\"")]

    def stop(self):
        self.stop_event.set()
        engine = self.engine
        if engine is not None:
            threading.Thread(target=engine.arreter, daemon=True).start()


class App(tk.Tk):
    def __init__(self, cfg, options):
        super().__init__()
        self.cfg = cfg
        self.options = options
        self.title("%s — Partie commentée" % cfg.jeu)
        self.geometry("1300x1000")
        self.minsize(900, 560)
        self.folder = options.dossier or cfg.sessions
        self.audio = Audio()
        self.events = queue.Queue()
        self.worker = None
        self.last_file = None
        self.game_on = False
        self.gpu_paused = False
        self.auto_follow = False
        self.followed = None
        self.engine = None
        self.releasing = None
        self.launching = False
        self.launched_at = 0.0
        self._build()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.after(200, self._pump)
        threading.Thread(target=self._refresh_devices, daemon=True).start()
        self._tick()
        if options.lancer:
            if options.auto:
                self.auto_follow = True
                self.followed = tp.derniere_session(self.folder) if self.folder.exists() else None
            self.after(1500, self.launch_game)
        elif options.auto:
            self.after(1500, self.start_transcription)

    def _build(self):
        pad = {"padx": 6, "pady": 3}
        game = ttk.LabelFrame(self, text="Jeu")
        game.pack(fill="x", padx=8, pady=4)
        self.game_label = ttk.Label(game, text="État : ...")
        self.game_label.grid(row=0, column=0, columnspan=6, sticky="w", **pad)
        ttk.Label(game, text="Micro au lancement").grid(row=1, column=0, sticky="w", **pad)
        self.micro_var = tk.StringVar(value=options_micro(self.options))
        self.micro_box = ttk.Combobox(game, textvariable=self.micro_var, width=42)
        self.micro_box.grid(row=1, column=1, columnspan=2, sticky="w", **pad)
        ttk.Label(game, text="Segment (s)").grid(row=1, column=3, sticky="e", **pad)
        self.segment_var = tk.StringVar(value="6")
        ttk.Spinbox(game, from_=4, to=600, increment=1, textvariable=self.segment_var, width=6).grid(row=1, column=4, sticky="w", **pad)
        ttk.Button(game, text="Lancer le jeu (partie commentée)", command=self.launch_game).grid(row=1, column=5, sticky="e", **pad)

        audio = ttk.LabelFrame(self, text="Audio Windows (entrée et sortie par défaut)")
        audio.pack(fill="x", padx=8, pady=4)
        ttk.Label(audio, text="Entrée").grid(row=0, column=0, sticky="w", **pad)
        self.in_var = tk.StringVar()
        self.in_box = ttk.Combobox(audio, textvariable=self.in_var, width=52, state="readonly")
        self.in_box.grid(row=0, column=1, sticky="w", **pad)
        self.in_button = ttk.Button(audio, text="Appliquer", command=lambda: self.apply_device(self.in_var.get(), self.audio.inputs))
        self.in_button.grid(row=0, column=2, **pad)
        ttk.Label(audio, text="Sortie").grid(row=1, column=0, sticky="w", **pad)
        self.out_var = tk.StringVar()
        self.out_box = ttk.Combobox(audio, textvariable=self.out_var, width=52, state="readonly")
        self.out_box.grid(row=1, column=1, sticky="w", **pad)
        self.out_button = ttk.Button(audio, text="Appliquer", command=lambda: self.apply_device(self.out_var.get(), self.audio.outputs))
        self.out_button.grid(row=1, column=2, **pad)
        self.audio_label = ttk.Label(audio, text="Lecture des périphériques ...")
        self.audio_label.grid(row=2, column=0, columnspan=2, sticky="w", **pad)
        buttons = ttk.Frame(audio)
        buttons.grid(row=2, column=2, columnspan=2, sticky="e", **pad)
        self.install_button = ttk.Button(buttons, text="Installer la bascule (AudioDeviceCmdlets)", command=self.install_module)
        self.install_button.pack(side="left", padx=2)
        ttk.Button(buttons, text="Rafraîchir", command=lambda: threading.Thread(target=self._refresh_devices, daemon=True).start()).pack(side="left", padx=2)
        ttk.Button(buttons, text="Paramètres son Windows", command=lambda: os.startfile("ms-settings:sound")).pack(side="left", padx=2)

        gpu = ttk.LabelFrame(self, text="GPU (VertIA)")
        gpu.pack(fill="x", padx=8, pady=4)
        self.gpu_label = ttk.Label(gpu, text="État : ...")
        self.gpu_label.pack(side="left", **pad)
        ttk.Button(gpu, text="Remettre la pause GPU", command=lambda: self.set_gpu(True)).pack(side="right", **pad)
        ttk.Button(gpu, text="Lever la pause GPU", command=lambda: self.set_gpu(False)).pack(side="right", **pad)

        trans = ttk.LabelFrame(self, text="Transcription")
        trans.pack(fill="both", expand=True, padx=8, pady=4)
        bar = ttk.Frame(trans)
        bar.pack(fill="x", **pad)
        ttk.Label(bar, text="Session").pack(side="left")
        self.session_var = tk.StringVar()
        self.session_box = ttk.Combobox(bar, textvariable=self.session_var, width=20, state="readonly")
        self.session_box.pack(side="left", padx=6)
        self.live_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(bar, text="En direct (texte quelques secondes après la parole ; le GPU est réservé avant le jeu)", variable=self.live_var).pack(side="left", padx=6)
        self.big_button = tk.Button(trans, font=("Segoe UI", 20, "bold"), fg="white", activeforeground="white", disabledforeground="white", relief="raised", bd=4, height=2, cursor="hand2", command=self.toggle_transcription)
        self.big_button.pack(fill="x", after=bar, padx=6, pady=6)
        self.show_button(False)
        ttk.Button(bar, text="Ouvrir le dossier des transcriptions", command=self.open_folder).pack(side="right", padx=2)
        body = ttk.Frame(trans)
        body.pack(fill="both", expand=True, **pad)
        self.text = tk.Text(body, wrap="word", font=("Segoe UI", 11), bg="#111418", fg="#d8dce2", insertbackground="#d8dce2")
        scroll = ttk.Scrollbar(body, command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        self.text.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.text.tag_configure("log", foreground="#8a93a0")
        self.text.tag_configure("voice", foreground="#f2f2f2", font=("Segoe UI", 17, "bold"))
        self.text.tag_configure("game", foreground="#f0a050")
        self.text.tag_configure("warn", foreground="#ff6b5b")
        self.log("Interface prête. Dossier des enregistrements : %s" % self.folder)

    def log(self, message, tag="log"):
        self.events.put((tag, time.strftime("%H:%M:%S") + "  " + message + "\n"))

    def _pump(self):
        try:
            while True:
                tag, line = self.events.get_nowait()
                self.text.insert("end", line, tag)
                self.text.see("end")
        except queue.Empty:
            pass
        self.update_button()
        self.after(200, self._pump)

    def update_button(self):
        if self.worker is not None and self.worker.is_alive():
            if self.worker.stop_event.is_set():
                self.big_button.configure(state="disabled", text="ARRÊT EN COURS ...", bg="#6b7078")
            else:
                self.big_button.configure(state="normal")
            return
        session = self.session_var.get()
        starting = self.launching or (not self.game_on and time.time() - self.launched_at < 90.0)
        recording = True
        if self.game_on and self.launched_at and session:
            journal = self.folder / (session + ".jsonl")
            recording = journal.exists() and journal.stat().st_mtime >= self.launched_at
        engine = self.engine
        loading = self.live_var.get() and engine is not None and engine.vivant() and not engine.pret.is_set()
        reason = transcription_wait_reason(starting, self.gpu_paused, session, recording, loading)
        if reason:
            self.big_button.configure(state="disabled", text="PAS ENCORE PRÊT : " + reason, bg="#6b7078")
            return
        slow = self.game_on and (engine is None or not engine.vivant())
        self.big_button.configure(state="normal", text="LANCER LA TRANSCRIPTION" + ("   (mode lent, 15 à 20 s)" if slow else ""), bg="#d32020", activebackground="#a81818")

    def _tick(self):
        threading.Thread(target=self._refresh_status, daemon=True).start()
        self.after(6000, self._tick)

    def _refresh_status(self):
        running = game_running(self.cfg)
        sessions = sorted((p.stem for p in self.folder.glob("*.jsonl")), reverse=True) if self.folder.exists() else []
        working = self.worker is not None and self.worker.is_alive()
        current = self.session_var.get() if (working or not sessions) else sessions[0]
        segments = len(list(self.folder.glob(current + "_*.wav"))) if current else 0
        micro_used = ""
        for event in tp.lire_journal(self.folder / (current + ".jsonl")) if current else []:
            if event.get("evenement") in ("enregistrement_debut", "micro"):
                micro_used = str(event.get("micro") or event.get("peripherique") or "")
            elif event.get("evenement") == "micro_echec":
                micro_used = "ÉCHEC, demandé %s, actif %s" % (event.get("demande"), event.get("peripherique"))
        pause, holder = gpu_status(self.cfg)
        exe_state = "exécutable périmé ou absent : lancement via Godot (--dev)" if exe_stale(self.cfg) else "exécutable à jour"

        def apply():
            self.game_on = running
            self.gpu_paused = bool(pause)
            self.game_label.configure(text="État : %s   |   session : %s   |   segments WAV : %d   |   micro du jeu : %s   |   %s" % ("EN COURS" if running else "arrêté", current or "aucune", segments, micro_used or "?", exe_state))
            self.session_box["values"] = sessions
            if current and self.session_var.get() != current:
                self.session_var.set(current)
            busy = self.worker is not None and self.worker.is_alive()
            if self.auto_follow and self.live_var.get() and running and not busy and current and current != self.followed:
                self.start_transcription()
            busy = self.worker is not None and self.worker.is_alive()
            idle = not running and not busy and not self.launching and time.time() - self.launched_at > 90.0
            if self.engine is not None and idle:
                self.drop_engine()
            if pause is None:
                self.gpu_label.configure(text="État : %s" % holder)
            else:
                holder_short = (holder or "personne").split(" (", 1)[0]
                warning = "   |   transcription impossible (code 7) tant que la pause est active" if pause else ""
                self.gpu_label.configure(text="Pause utilisateur : %s   |   jeton GPU : %s%s" % ("OUI" if pause else "non", holder_short, warning))
        self.after(0, apply)

    def _refresh_devices(self):
        self.audio.refresh()

        def apply():
            self.in_box["values"] = [n for n, _, _ in self.audio.inputs]
            self.out_box["values"] = [n for n, _, _ in self.audio.outputs]
            default_in = next((n for n, _, d in self.audio.inputs if d), None)
            default_out = next((n for n, _, d in self.audio.outputs if d), None)
            self.micro_box["values"] = [n for n, _, _ in self.audio.inputs]
            if self.audio.module:
                self.in_var.set(default_in or "")
                self.out_var.set(default_out or "")
                self.audio_label.configure(text="Module AudioDeviceCmdlets présent : les champs montrent le défaut Windows actuel ; « Appliquer » le change.")
                self.install_button.state(["disabled"])
                state = "!disabled"
            else:
                self.in_var.set("(défaut Windows inconnu sans le module)")
                self.out_var.set("(défaut Windows inconnu sans le module)")
                self.audio_label.configure(text="Sans module : défaut Windows illisible et non modifiable ici. Jeu : micro forcé au lancement (ci-dessus), sortie via Options > Son dans le jeu ; Windows : « Paramètres son ».")
                self.install_button.state(["!disabled"])
                state = "disabled"
            self.in_button.state([state])
            self.out_button.state([state])
        self.after(0, apply)

    def apply_device(self, name, devices):
        device_id = next((i for n, i, _ in devices if n == name), None)
        if device_id is None:
            self.log("Périphérique introuvable ou bascule indisponible : %s" % name, "warn")
            return

        def work():
            ok, detail = self.audio.set_default(device_id)
            self.log(("Périphérique par défaut : %s" % name) if ok else ("Échec de la bascule : %s" % detail), "log" if ok else "warn")
            self._refresh_devices()
        threading.Thread(target=work, daemon=True).start()

    def install_module(self):
        subprocess.Popen(["powershell", "-NoExit", "-Command", "Install-Module AudioDeviceCmdlets -Scope CurrentUser -Force; Import-Module AudioDeviceCmdlets; Get-AudioDevice -List | Format-Table Type, Default, Name"])
        self.log("Installation du module dans une fenêtre PowerShell ; cliquer « Rafraîchir » une fois terminée.")

    def set_gpu(self, on):
        def work():
            self.log(gpu_hold(self.cfg, on))
            self._refresh_status()
        threading.Thread(target=work, daemon=True).start()

    def ensure_engine(self):
        if self.engine is not None and self.engine.vivant():
            return self.engine
        previous = self.engine or self.releasing
        if previous is not None:
            previous.termine.wait(15.0)
        self.engine = self.releasing = None
        if not mv.disponible():
            self.log("Moteur local introuvable : transcription par le portail (latence élevée).", "warn")
            return None
        self.engine = mv.Moteur(self.log, journal=self.cfg.direct / "moteur.log", session=self.cfg.session_gpu).demarrer()
        return self.engine

    def drop_engine(self):
        engine, self.engine = self.engine, None
        if engine is not None:
            self.releasing = engine
            def work():
                engine.arreter()
                self.log("Moteur de transcription fermé, GPU libéré.")
            threading.Thread(target=work, daemon=True).start()

    def close(self):
        self.auto_follow = False
        if self.worker is not None and self.worker.is_alive():
            self.worker.stop()
            self.worker.join(20.0)
        if self.engine is not None:
            self.engine.arreter()
            self.engine = None
        self.destroy()

    def launch_game(self):
        if self.launching:
            return
        if self.game_on:
            self.log("Le jeu tourne déjà.", "warn")
            return
        try:
            segment = max(4, int(float(self.segment_var.get())))
        except ValueError:
            segment = 6
        args = [PYTHON, str(ICI / "run_playtest.py")] + self.cfg.arguments() + ["--segment=%d" % segment]
        if self.micro_var.get().strip():
            args.append("--micro=" + self.micro_var.get().strip())
        if self.options.position:
            args += ["--position", self.options.position]
        if exe_stale(self.cfg):
            args.append("--dev")
        message = "Jeu lancé : micro « %s », segments de %d s%s." % (self.micro_var.get().strip(), segment, " (via Godot, exécutable périmé)" if "--dev" in args else "")
        engine = self.ensure_engine() if self.live_var.get() else None
        self.launching = True

        def work():
            if engine is not None and not engine.pret.is_set():
                self.log("Réservation du GPU avant de lancer le jeu ...")
                limit = time.time() + 120.0
                while time.time() < limit and engine.vivant() and not engine.pret.wait(0.5) and engine.code_attente != 7:
                    pass
                if not engine.pret.is_set():
                    self.log("GPU non réservé : le jeu démarre quand même, la transcription risque d'attendre sa fermeture.", "warn")
            self.launched_at = time.time()
            subprocess.Popen(args, cwd=str(self.cfg.projet), creationflags=NO_WINDOW)
            self.log(message)
            self.launching = False
        threading.Thread(target=work, daemon=True).start()
        self.session_var.set("")

    def start_transcription(self):
        if self.worker is not None and self.worker.is_alive():
            return
        session = self.session_var.get() or tp.derniere_session(self.folder) if self.folder.exists() else None
        if not session:
            self.log("Aucune session enregistrée dans %s" % self.folder, "warn")
            return
        self.session_var.set(session)
        engine = self.engine if self.engine is not None and self.engine.vivant() else None
        if engine is None:
            if self.game_on or game_running(self.cfg):
                self.log("Jeu déjà lancé sans GPU réservé : transcription par le portail (15 à 20 s). Pour quelques secondes, lancer le jeu depuis cette fenêtre.", "warn")
            else:
                engine = self.ensure_engine()
        self.worker = Transcriber(self.cfg, self.folder, session, self.live_var.get(), self.log, self.show_voice, self.on_finished, engine)
        self.auto_follow = True
        self.followed = session
        self.worker.start()
        self.show_button(True)
        self.log("Transcription %s de la session %s." % ("en direct" if self.live_var.get() else "complète", session))

    def stop_transcription(self):
        self.auto_follow = False
        if self.worker is not None:
            self.worker.stop()
        self.show_button(False)

    def show_button(self, running):
        if running:
            self.big_button.configure(text="●  TRANSCRIPTION EN COURS   (cliquer pour arrêter)", bg="#1e8e3e", activebackground="#176d30")
        else:
            self.big_button.configure(text="LANCER LA TRANSCRIPTION", bg="#d32020", activebackground="#a81818")

    def toggle_transcription(self):
        if self.worker is not None and self.worker.is_alive() and not self.worker.stop_event.is_set():
            self.stop_transcription()
        elif self.worker is not None and self.worker.is_alive():
            self.log("Arrêt en cours, réessayer dans un instant.")
        else:
            self.start_transcription()

    def show_voice(self, label, segments, duration, delay=None):
        if segments is None:
            self.events.put(("warn", "   [segment %s] transcription indisponible\n" % label))
            return
        if not segments:
            return
        for _, texte in segments:
            self.events.put(("voice", "   %s\n" % texte))
        late = "" if delay is None else ", affiché %.1f s après la fin du segment" % delay
        self.events.put(("log", "          segment %s, calcul %.1f s%s\n" % (label, duration, late)))

    def on_finished(self, cible):
        self.last_file = cible

        def apply():
            self.show_button(False)
            if cible is not None:
                self.text.insert("end", "\n" + cible.read_text(encoding="utf-8") + "\n", "game")
                self.text.see("end")
        self.after(0, apply)

    def open_folder(self):
        self.cfg.sortie.mkdir(parents=True, exist_ok=True)
        os.startfile(str(self.cfg.sortie))


def options_micro(options):
    return options.micro


def analyser(arguments=None):
    parser = argparse.ArgumentParser(description="Fenetre de partie commentee : lancement du jeu, GPU, transcription en direct.")
    parser.add_argument("--lancer", action="store_true", help="lancer le jeu a l'ouverture de la fenetre")
    parser.add_argument("--auto", action="store_true", help="transcrire automatiquement la session en cours")
    parser.add_argument("--micro", default="", help="fragment du nom du micro propose au lancement")
    parser.add_argument("--position", help="position de la fenetre du jeu (x,y)")
    parser.add_argument("--dossier", type=Path, help="dossier des enregistrements (defaut : <userdata>/studio_playtest/sessions)")
    cfg, options = config.analyser(parser, arguments)
    return cfg, options


if __name__ == "__main__":
    App(*analyser()).mainloop()
