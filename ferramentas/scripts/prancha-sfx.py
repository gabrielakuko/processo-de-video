#!/usr/bin/python3
"""Prancha de SFX: para cada momento, toca 2 s da fala/video com 3 opcoes de som, uma depois da outra.
Quem aprova ouve e escolhe; nada entra no video sem escolha. SFX sao sugestao, nao regra.

Uso:
  prancha-sfx.py momentos.json --voz FALA(.wav/.mp4) [--video VIDEO.mp4] [--saida pasta]
                 [--janela 2.0] [--catalogo sfx-catalogo.json]
  prancha-sfx.py --lista            (mostra sons aprovados e proibidos)

momentos.json: [{"t": 12.30, "nome": "foto entra", "opcoes": ["shutter", "click", "papel"],
                 "pico": -18 (opcional), "pan": 0 (opcional)}]
Saida: NN-nome.mp4 (com --video, rotulo "1 shutter" na tela) ou NN-nome.wav, e prancha.md com a ordem.
"""
import argparse, json, os, re, subprocess, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx

ap = argparse.ArgumentParser()
ap.add_argument("momentos", nargs="?")
ap.add_argument("--voz"); ap.add_argument("--video")
ap.add_argument("--saida", default="prancha-sfx")
ap.add_argument("--janela", type=float, default=2.0)
ap.add_argument("--catalogo"); ap.add_argument("--lista", action="store_true")
o = ap.parse_args()
C = sfx.catalogo(o.catalogo)

if o.lista:
    print("APROVADOS (sugestao):")
    for k, s in C["aprovados"].items():
        ok = "ok" if os.path.exists(s["arquivo"]) else "ARQUIVO SUMIU"
        print("  %-14s %-5s %s" % (k, s.get("pico", ""), s.get("uso", "")) + ("" if ok == "ok" else "  <- " + ok))
    print("PROIBIDOS:", ", ".join(C["proibidos"]))
    sys.exit()
if not (o.momentos and o.voz):
    ap.error("precisa de momentos.json e --voz")

M = json.load(open(o.momentos))
for m in M:
    for n in m["opcoes"]:
        sfx.som(C, n)  # recusa proibido/inexistente antes de renderizar
os.makedirs(o.saida, exist_ok=True)
GAP = 0.35
W = o.janela
md = ["# Prancha de SFX", "", "SFX sao sugestao. Cada arquivo toca as opcoes na ordem; responda com o numero.", ""]

def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:30]

def ass_rotulos(caminho, nomes, vw, vh):
    L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % vw, "PlayResY: %d" % vh, "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         "Style: R,Helvetica,%d,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,3,%d,0,8,10,10,%d,1" % (vh // 24, vh // 160, vh // 14),
         "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    def tc(x): return "%d:%02d:%05.2f" % (x // 3600, x % 3600 // 60, x % 60)
    for i, n in enumerate(nomes):
        a = i * (W + GAP)
        L.append("Dialogue: 0,%s,%s,R,,0,0,0,,%d  %s" % (tc(a), tc(a + W + GAP), i + 1, n))
    open(caminho, "w").write("\n".join(L) + "\n")

for k, m in enumerate(M, 1):
    t = m["t"]; a0 = max(0, t - W / 2)
    voz = sfx.carregar(o.voz, a0, a0 + W)
    n = int(W * sfx.SR); voz = np.pad(voz, ((0, max(0, n - len(voz))), (0, 0)))[:n]
    gap = np.zeros((int(GAP * sfx.SR), 2), np.float32)
    partes = []
    for nome in m["opcoes"]:
        f = voz.copy()
        ev = {"som": nome, "t": t}
        for c in ("pico", "pan"):
            if c in m: ev[c] = m[c]
        sfx.posicionar(C, f, ev, t0=a0)
        partes += [f, gap]
    faixa = np.concatenate(partes)
    base = os.path.join(o.saida, "%02d-%s" % (k, slug(m.get("nome", "momento"))))
    sfx.escrever_wav(base + ".wav", faixa)
    saida = base + ".wav"
    if o.video:
        pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                             "-of", "csv=p=0", o.video], capture_output=True, text=True).stdout.split()[0].split(",")
        vw, vh = int(pr[0]), int(pr[1])
        ass_rotulos(base + ".ass", m["opcoes"], vw, vh)
        cmd = ["ffmpeg", "-v", "error", "-y"]
        for _ in m["opcoes"]:
            cmd += ["-ss", "%.3f" % a0, "-t", "%.3f" % W, "-i", o.video]
        cmd += ["-i", base + ".wav"]
        fc = "".join("[%d:v]setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=%.2f[v%d];" % (i, GAP, i) for i in range(len(m["opcoes"])))
        fc += "".join("[v%d]" % i for i in range(len(m["opcoes"]))) + "concat=n=%d:v=1:a=0[c];[c]ass=%s[v]" % (len(m["opcoes"]), base + ".ass")
        cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "%d:a" % len(m["opcoes"]), "-c:v", "libx264", "-crf", "23",
                "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", base + ".mp4"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr[-600:])
        os.remove(base + ".wav"); os.remove(base + ".ass")
        saida = base + ".mp4"
    md.append("%d. **%s** (%.2f s): %s  \n   `%s`" % (k, m.get("nome", ""), t,
              " / ".join("%d %s" % (i + 1, n) for i, n in enumerate(m["opcoes"])), os.path.basename(saida)))
    print("ok", saida)

open(os.path.join(o.saida, "prancha.md"), "w").write("\n".join(md) + "\n")
print("prancha:", os.path.join(o.saida, "prancha.md"))
