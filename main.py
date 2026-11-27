"""Cazador de zombis: apps you haven't touched for hours that still hold RAM
or CPU. Click one twice to close it (politely first: WM_CLOSE, so apps can ask
to save; it is only forced when no window is left, e.g. tray apps)."""
import datetime as dt
import os
import threading
import time

import psutil

import sys

import fenn

for _s in (sys.stdin, sys.stdout, sys.stderr):  # Fenn speaks UTF-8 JSON
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass
import win

app = fenn.Plugin()
cfg = {"minutos": 60, "min_mb": 150, "ignorar": [], **(app.load("config", {}) or {})}
OPTS = [30, 60, 120, 240]

PROTECTED = {
    "system", "registry", "smss", "csrss", "wininit", "winlogon", "services", "lsass", "lsaiso",
    "svchost", "dwm", "explorer", "fontdrvhost", "memory compression", "sihost", "ctfmon", "conhost",
    "runtimebroker", "searchhost", "searchindexer", "startmenuexperiencehost", "shellexperiencehost",
    "textinputhost", "taskmgr", "audiodg", "msmpeng", "nissrv", "mpdefendercoreservice",
    "securityhealthservice", "securityhealthsystray", "spoolsv", "wudfhost", "dllhost",
    "applicationframehost", "lockapp", "smartscreen", "widgets", "widgetservice", "phoneexperiencehost",
    "nvcontainer", "nvdisplay.container", "nvidia share", "nvidia web helper", "nvidia overlay",
    "amdrsserv", "fenn", "fenn-widgets", "python", "pythonw", "py", "pyw", "claude", "node",
    "windowsterminal", "openconsole", "powershell", "pwsh", "cmd", "bash", "wsl", "wslhost",
    "code", "devenv", "trustedinstaller", "tiworker", "msiexec", "wuauclt", "greenshot",
    "ctfmon", "rtkauduservice64", "igfxem", "onedrive", "steamwebhelper", "steamservice",
    "crossdeviceresume", "useroobebroker", "backgroundtaskhost", "gamebar", "gamebarftserver",
    "msedgewebview2", "searchprotocolhost", "searchfilterhost", "wmiprvse", "dashost",
}

lock = threading.Lock()
focus = app.load("foco", {})         # {"discord": last focused (epoch)}
started = app.load("inicio", None) or time.time()
app.save("inicio", started)
zombies = []
pending = {"name": "", "until": 0.0}
msg = {"text": "", "until": 0.0}
ME = None


def tracker():
    n = 0
    while True:
        time.sleep(1)
        try:
            fg = win.foreground()
            if fg and fg[3]:
                with lock:
                    focus[fg[3].lower()] = time.time()
            n += 1
            if n % 60 == 0:
                with lock:
                    app.save("foco", focus)
        except Exception as e:
            app.log(f"tracker: {e}", "error")


def scan():
    global ME
    if ME is None:
        try:
            ME = psutil.Process().username()
        except Exception:
            ME = ""
    ncpu = psutil.cpu_count() or 1
    agg = {}
    for p in psutil.process_iter(["name", "username", "memory_info"]):
        try:
            name = (p.info["name"] or "").removesuffix(".exe")
            key = name.lower()
            if not name or key in PROTECTED or key in cfg["ignorar"] or p.info["username"] != ME:
                continue
            a = agg.setdefault(key, {"name": name, "mem": 0, "cpu": 0.0, "pids": []})
            a["mem"] += p.info["memory_info"].rss if p.info["memory_info"] else 0
            a["cpu"] += p.cpu_percent(None) / ncpu
            a["pids"].append(p.pid)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    now = time.time()
    out = []
    for key, a in agg.items():
        last = focus.get(key, started)
        idle = now - last
        if idle < cfg["minutos"] * 60:
            continue
        if a["mem"] < cfg["min_mb"] * 1048576 and a["cpu"] < 1:
            continue
        out.append({**a, "key": key, "idle": idle, "known": key in focus})
    out.sort(key=lambda z: z["mem"], reverse=True)
    with lock:
        zombies[:] = out[:12]


def close_app(z):
    pids = set(z["pids"])
    wins = [w for w in win.app_windows() if w["pid"] in pids]
    for w in wins:
        win.close_window(w["hwnd"])
    deadline = time.time() + 6
    while time.time() < deadline:
        time.sleep(0.5)
        alive = [p for p in pids if psutil.pid_exists(p)]
        if not alive:
            break
    still_win = [w for w in win.app_windows() if w["pid"] in pids]
    if still_win:
        return "Está preguntando algo (¿guardar?). Contesta en su ventana."
    procs = []
    for pid in pids:
        try:
            procs.append(psutil.Process(pid))
        except psutil.NoSuchProcess:
            pass
    for p in procs:
        try:
            p.terminate()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    gone, alive = psutil.wait_procs(procs, timeout=4)
    try:
        with open(os.path.join(app.data_dir, "cerrados.log"), "a", encoding="utf-8") as f:
            f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M}  {z['name']}  "
                    f"{z['mem'] / 1048576:.0f} MB  sin usar {win.ago(z['idle'])}\n")
    except OSError:
        pass
    if alive:
        return f"{z['name']}: no se pudo cerrar del todo (necesita permisos)."
    return f"{z['name']} cerrado: +{win.size_txt(z['mem'])} de RAM libre."


def say(text):
    msg.update(text=text, until=time.time() + 8)


def worker(z_list):
    for z in z_list:
        say(close_app(z))
        draw()
    scan()
    draw()


mode = 0  # 0: click closes, 1: click ignores


def draw():
    with lock:
        zs = list(zombies)
    total = sum(z["mem"] for z in zs)
    app.tile(fenn.row([
        fenn.icon("ghost", size=26, color="pink" if zs else "dim", fill=bool(zs)),
        fenn.column([
            fenn.text(f"{len(zs)} zombi{'s' if len(zs) != 1 else ''}" if zs else "Sin zombis", bold=True),
            fenn.text(f"{win.size_txt(total)} atrapados" if zs else "Todo en uso", size="small", color="dim"),
        ], gap=0),
    ], gap=8, align="center"))

    kids = [fenn.text(f"Apps que llevan más de {cfg['minutos']} min sin que las uses y siguen "
                      "gastando RAM o CPU.", size="small", color="dim", wrap=True)]
    if time.time() < msg["until"]:
        kids.append(fenn.card([fenn.text(msg["text"], size="small", wrap=True, color="accent")], padding=8))
    if zs:
        rows = []
        for z in zs:
            confirm = pending["name"] == z["key"] and time.time() < pending["until"]
            since = ("sin usar " + win.ago(z["idle"])) if z["known"] else \
                f"sin usar desde que empezó la vigilancia ({win.ago(z['idle'])})"
            sub = ("Pulsa otra vez para " + ("cerrarlo" if mode == 0 else "ignorarlo siempre")) if confirm \
                else f"{since} · {z['cpu']:.1f} % CPU"
            rows.append(fenn.item(z["key"], z["name"], subtitle=sub,
                                  icon="warning-circle" if confirm else "ghost",
                                  trailing=win.size_txt(z["mem"]), selected=confirm))
        kids.append(fenn.list_view(rows))
        confirm_all = pending["name"] == "*" and time.time() < pending["until"]
        kids.append(fenn.row([
            fenn.button("todos", label=("¿Seguro? Pulsa otra vez" if confirm_all else
                                        f"Cerrar todos (+{win.size_txt(total)})"),
                        icon="broom", primary=confirm_all),
            fenn.spacer(),
            fenn.chips("modo", ["Clic: cerrar", "Clic: ignorar"], mode),
        ], align="center"))
    else:
        kids.append(fenn.text("Nada dormido gastando memoria. 👻", color="faint"))
    kids.append(fenn.divider())
    kids.append(fenn.row([
        fenn.text("Zombi tras", size="small", color="dim"),
        fenn.chips("umbral", [f"{m // 60} h" if m >= 60 else f"{m} min" for m in OPTS],
                   OPTS.index(cfg["minutos"]) if cfg["minutos"] in OPTS else 1),
    ], align="center", gap=8))
    if cfg["ignorar"]:
        kids.append(fenn.row([
            fenn.text("Ignorados: " + ", ".join(cfg["ignorar"]), size="small", color="faint", wrap=True),
            fenn.spacer(),
            fenn.button("reset_ign", icon="arrow-counter-clockwise", tooltip="Dejar de ignorar"),
        ], align="center"))
    app.page(fenn.column(kids, gap=8, scroll=True), actions=[
        {"id": "refrescar", "icon": "arrow-clockwise", "tooltip": "Buscar ahora"}])


@app.on_message("event")
def _(e):
    global mode
    i = e.get("id")
    if i == "modo":
        mode = e["value"]["index"]
        pending["name"] = ""
        return draw()
    if i == "umbral":
        cfg["minutos"] = OPTS[e["value"]["index"]]
        app.save("config", cfg)
        scan()
        return draw()
    if i == "reset_ign":
        cfg["ignorar"] = []
        app.save("config", cfg)
        scan()
        return draw()
    if i == "refrescar":
        scan()
        return draw()
    if i == "todos":
        if pending["name"] == "*" and time.time() < pending["until"]:
            pending["name"] = ""
            with lock:
                zs = list(zombies)
            say("Cerrando…")
            threading.Thread(target=worker, args=(zs,), daemon=True).start()
        else:
            pending.update(name="*", until=time.time() + 5)
        return draw()
    with lock:
        z = next((z for z in zombies if z["key"] == i), None)
    if not z:
        return
    if pending["name"] == i and time.time() < pending["until"]:
        pending["name"] = ""
        if mode == 1:
            cfg["ignorar"].append(i)
            app.save("config", cfg)
            say(f"{z['name']} no volverá a salir aquí.")
            scan()
        else:
            say(f"Cerrando {z['name']}…")
            threading.Thread(target=worker, args=([z],), daemon=True).start()
    else:
        pending.update(name=i, until=time.time() + 5)
    draw()


@app.on_message("page_open")
def _(m):
    scan()
    draw()


def tick():
    scan()
    draw()


app.every(20, tick)
app.every(3, lambda: draw() if app.page_open else None)
threading.Thread(target=tracker, daemon=True).start()
for p in psutil.process_iter():
    try:
        p.cpu_percent(None)
    except Exception:
        pass
draw()
app.run()
