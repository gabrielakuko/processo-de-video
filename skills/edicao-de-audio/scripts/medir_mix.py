#!/usr/bin/env python3
"""Mede uma mistura feita por mixar_voz_trilha_sfx.py: níveis por faixa, inteligibilidade, mono e balanço de bandas da voz.

Uso:
  python3 -I medir_mix.py --stems PASTA --fim-voz 58.4 [--bruto MASTER.mp4]

--bruto é opcional: com ele mostra o que o EQ mudou na voz (tratada menos bruta, com o volume total igualado).
O script mede; não ouve. Diga isso no relatório.
"""
import argparse
import re
import subprocess
from pathlib import Path


def ff(path, ss, t, af):
    return subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(ss), "-t", str(t), "-i", str(path), "-af", af, "-f", "null", "-"],
                          capture_output=True, text=True).stderr


def lufs(path, ss, t, filtro=""):
    s = ff(path, ss, t, (filtro + "," if filtro else "") + "ebur128=peak=true")
    i = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", s)
    p = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", s)
    return (float(i[-1]) if i and i[-1] != "-inf" else None, float(p[-1]) if p and p[-1] != "-inf" else None)


def media(path, ss, t, lo=0, hi=0):
    af = ("highpass=f=%d,lowpass=f=%d," % (lo, hi) if lo else "") + "volumedetect"
    m = re.search(r"mean_volume: (-?[\d.]+)", ff(path, ss, t, af))
    return float(m.group(1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stems", required=True)
    ap.add_argument("--fim-voz", type=float, required=True)
    ap.add_argument("--bruto", default=None)
    a = ap.parse_args()
    S = Path(a.stems)
    f, t0, t1 = a.fim_voz, 2.0, a.fim_voz - 4.0
    dt = t1 - t0
    voz, tri = lufs(S / "voz.wav", 0, f), lufs(S / "trilha.wav", t0, dt)
    fim = lufs(S / "trilha.wav", f + 0.9, 2.5)
    sfx, mix = lufs(S / "sfx.wav", 0, f + 5), lufs(S / "mix.wav", 0, f + 5)
    print("voz (0 a %.0f s)        : %s LUFS, pico %s dBFS   [alvo -16, pico até -1,5]" % (f, voz[0], voz[1]))
    print("trilha durante a fala  : %s LUFS (%.1f dB abaixo da voz)   [alvo 12 a 14 dB abaixo]" % (tri[0], voz[0] - tri[0]))
    print("trilha no encerramento : %s LUFS" % fim[0])
    print("sfx                    : pico %s dBFS (%.1f dB abaixo do pico da voz)   [alvo uns 7 dB]" % (sfx[1], voz[1] - sfx[1]))
    print("mix                    : %s LUFS, pico %s dBFS   [alvo -14,7 a -16,2 e pico até -1,4]" % (mix[0], mix[1]))
    bv = lufs(S / "voz.wav", t0, dt, "highpass=f=500,lowpass=f=4000")[0]
    bt = lufs(S / "trilha.wav", t0, dt, "highpass=f=500,lowpass=f=4000")[0]
    print("faixa 500 Hz a 4 kHz   : voz %.1f | trilha %.1f | voz %.1f dB acima   [alvo 15 a 20 dB]" % (bv, bt, bv - bt))
    st = lufs(S / "trilha.wav", t0, dt)[0]
    mo = lufs(S / "trilha.wav", t0, dt, "pan=mono|c0=0.5*c0+0.5*c1")[0]
    print("trilha em mono (celular): %.1f LUFS contra %.1f em estéreo (queda de %.1f dB)" % (mo, st, st - mo))
    if a.bruto:
        rt, pt = media(a.bruto, t0, dt), media(S / "voz.wav", t0, dt)
        print("balanço da voz (tratada menos bruta, volume total igualado):")
        for lo, hi in [(60, 200), (200, 400), (400, 800), (800, 2000), (2000, 4500), (4500, 8000), (8000, 16000)]:
            d = (media(S / "voz.wav", t0, dt, lo, hi) - pt) - (media(a.bruto, t0, dt, lo, hi) - rt)
            print("  %5d a %5d Hz: %+.1f dB" % (lo, hi, d))


if __name__ == "__main__":
    main()
