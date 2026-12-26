#!/usr/bin/python3
"""Modulo de SFX: le o catalogo, carrega sons e posiciona eventos numa faixa estereo 48 kHz.

Evento (lista em json): {"som": "click", "t": 12.3, "pico": -18, "pan": -0.2,
  "entrada": 0.0, "saida": 0.3, "corta_no_sync": false}
  t = segundos na linha do tempo onde cai o ATAQUE do som (o "sync" do catalogo).
SFX sao sugestao, nao regra. Sons proibidos sao recusados.
"""
import json, os, subprocess, numpy as np

SR = 48000
AQUI = os.path.dirname(os.path.abspath(__file__))
CATALOGO = os.path.join(AQUI, "sfx-catalogo.json")


def catalogo(caminho=None):
    caminho = caminho or CATALOGO
    if not os.path.exists(caminho):
        raise SystemExit('Catalogo nao encontrado: copie sfx-catalogo.exemplo.json para sfx-catalogo.json e aponte para os seus sons.')
    C = json.load(open(caminho))
    for k, s in C["aprovados"].items():
        a = s["arquivo"]
        for nome, p in C["pastas"].items():
            a = a.replace("$" + nome + "/", p if p.endswith("/") else p + "/")
        s["arquivo"] = a
    return C


def proibido(C, nome, arquivo=""):
    alvo = (nome + " " + os.path.basename(arquivo)).lower()
    for p in C.get("proibidos", []):
        if p.lower() in alvo:
            return p
    return None


def carregar(arquivo, de=0, ate=None, filtro=""):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(de)] + (["-to", str(ate)] if ate else []) + ["-i", arquivo]
    if filtro:
        cmd += ["-af", filtro]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode or not r.stdout:
        raise SystemExit("nao consegui ler o som: %s\n%s" % (arquivo, r.stderr.decode()[-300:]))
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def som(C, nome):
    if nome not in C["aprovados"]:
        b = proibido(C, nome)
        if b:
            raise SystemExit("'%s' esta na lista de proibidos (%s)" % (nome, b))
        raise SystemExit("som '%s' nao esta no catalogo. Opcoes: %s" % (nome, ", ".join(C["aprovados"])))
    s = C["aprovados"][nome]
    b = proibido(C, nome, s["arquivo"])
    if b:
        raise SystemExit("'%s' bate com proibido (%s)" % (nome, b))
    return s


def posicionar(C, faixa, ev, t0=0.0):
    """Mistura um evento em faixa (n,2 float32). t0 = segundo da linha onde a faixa comeca."""
    s = som(C, ev["som"])
    a = carregar(s["arquivo"], s.get("de", 0), s.get("ate"), s.get("filtro", ""))
    y = int(s.get("sync", 0) * SR)
    if ev.get("corta_no_sync"):
        a = a[:max(y, 1)]
        f = min(len(a), int(0.015 * SR)); a[-f:] *= np.linspace(1, 0, f)[:, None]
    if ev.get("entrada"):
        f = min(len(a), int(ev["entrada"] * SR)); a[:f] *= np.linspace(0, 1, f)[:, None]
    if ev.get("saida"):
        f = min(len(a), int(ev["saida"] * SR)); a[-f:] *= np.linspace(1, 0, f)[:, None]
    pk = np.abs(a).max()
    if pk > 0:
        a *= 10 ** (ev.get("pico", s.get("pico", -18)) / 20) / pk
    pan = ev.get("pan", 0)
    if pan:
        a[:, 0] *= 1 - max(pan, 0); a[:, 1] *= 1 + min(pan, 0)
    i = int(round((ev["t"] - t0) * SR)) - y
    j0 = max(0, -i); i = max(0, i)
    n = min(len(a) - j0, len(faixa) - i)
    if n > 0:
        faixa[i:i + n] += a[j0:j0 + n]
    return faixa


def escrever_wav(caminho, faixa):
    import wave
    w = wave.open(caminho, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(faixa, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
