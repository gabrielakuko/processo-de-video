#!/usr/bin/env python3
"""Mixa voz, trilha e SFX de um vídeo curto e grava os stems separados.

Uso:
  python3 -I mixar_voz_trilha_sfx.py --voz MASTER.mp4 --trilha TRILHA.wav --saida PASTA \
      --dur 63.5 --fim-voz 58.5 [--html index.html --raiz PROJETO] [--base-db -8]

Grava em PASTA: voz.wav, trilha.wav, sfx.wav e mix.wav (48 kHz, estéreo, 16 bits).
Os SFX são lidos das tags <audio id="sfx-..." src data-start data-volume> do index.html do HyperFrames.
Cadeia e valores: ver SKILL.md desta pasta.
Depois de rodar, MEÇA (veja SKILL.md, seção "Verificação"): o script não ouve nada.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voz", required=True, help="vídeo ou áudio com a voz (já cortado)")
    ap.add_argument("--trilha", required=True, help="trilha em WAV ou MP3")
    ap.add_argument("--saida", required=True, help="pasta dos stems")
    ap.add_argument("--dur", type=float, required=True, help="duração total em segundos (inclui o encerramento sem voz)")
    ap.add_argument("--fim-voz", type=float, required=True, help="segundo em que a voz termina (a trilha sobe a partir daí)")
    ap.add_argument("--html", default=None, help="index.html com as tags <audio> dos SFX")
    ap.add_argument("--raiz", default=".", help="pasta que resolve os src dos SFX")
    ap.add_argument("--base-db", type=float, default=-8.0, help="nível da trilha antes do ducking (ajuste até ficar 12 a 14 dB abaixo da voz)")
    ap.add_argument("--lowpass-trilha", type=float, default=5000, help="corte passa-baixa da trilha em Hz (0 desliga); tira o brilho que briga com a voz.")
    ap.add_argument("--sfx-db", type=float, default=0.0, help="ajuste de nível de todos os SFX em dB (negativo abaixa)")
    ap.add_argument("--lift", type=float, default=2.0, help="fator de subida da trilha no encerramento (2,0 = +6 dB)")
    ap.add_argument("--alvo-voz", type=float, default=-16.0, help="LUFS integrado da voz")
    ap.add_argument("--perfil-voz", choices=["padrao", "eco"], default="padrao",
                    help="eco = para captação com eco de sala: redução de ruído leve, EQ que corta 300 Hz, "
                         "expansor (agate) em vez de compressão pesada, compressor 2,5:1. Compressão forte piora o eco")
    ap.add_argument("--voz-pronta", action="store_true", help="a voz de --voz já foi tratada (EQ, compressão, ruído): só normaliza, sem a cadeia padrão")
    a = ap.parse_args()

    out = Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    raiz = Path(a.raiz)
    dur = a.dur
    cues = []
    if a.html:
        html = Path(a.html).read_text(encoding="utf-8")
        for m in re.finditer(r'<audio id="(sfx-[^"]+)"[^>]*?src="([^"]+)"[^>]*?data-start="([\d.]+)"[^>]*?data-volume="([\d.]+)"', html):
            cues.append((m.group(1), m.group(2), float(m.group(3)), float(m.group(4))))
    print(len(cues), "SFX encontrados")

    entradas = ["-i", a.voz, "-i", a.trilha]
    for _, src, _, _ in cues:
        entradas += ["-i", str(raiz / src)]

    f = []
    # VOZ: passa-alta, EQ que corta (lama da lapela), compressão 3:1, de-esser leve, presença e ar, normalização
    cadeia_eco = ("highpass=f=75:p=2,afftdn=nr=12:nf=-45:tn=1,"
                  "equalizer=f=120:t=q:w=0.9:g=1.2,equalizer=f=300:t=q:w=1.8:g=-3.5,equalizer=f=500:t=q:w=1.2:g=-1,"
                  "agate=threshold=0.01:ratio=2.2:range=0.25:attack=10:release=150,"
                  "acompressor=threshold=0.063:ratio=2.5:attack=6:release=120:makeup=2,"
                  "deesser=i=0.4:m=0.6:f=0.5,equalizer=f=3200:t=q:w=0.9:g=1.8,highshelf=f=9000:g=1,")
    cadeia_voz = ("" if a.voz_pronta else cadeia_eco if a.perfil_voz == "eco" else
             "highpass=f=80:p=2,"
             "equalizer=f=250:t=q:w=1.4:g=-3,equalizer=f=500:t=q:w=1.2:g=-1.5,"
             "acompressor=threshold=0.063:ratio=3:attack=6:release=120:makeup=2,"
             "deesser=i=0.4:m=0.6:f=0.5,"
             "equalizer=f=3000:t=q:w=0.9:g=2.2,highshelf=f=10000:g=1.2,")
    f.append("[0:a]aresample=48000,aformat=channel_layouts=stereo," + cadeia_voz +
             "loudnorm=I=%.1f:TP=-1.5:LRA=7,aresample=48000,apad=whole_dur=%.3f,atrim=0:%.3f,asplit=2[voz][vk0]" % (a.alvo_voz, dur, dur))
    # chave do ducking: faixa da fala, adiantada 120 ms (antecipação)
    f.append("[vk0]highpass=f=200,lowpass=f=4000,atrim=start=0.12,asetpts=PTS-STARTPTS,apad=whole_dur=%.3f,atrim=0:%.3f[vk]" % (dur, dur))
    # TRILHA: limpa subgrave, abre espaço da voz (800 Hz a 5 kHz), alarga o estéreo para liberar o centro
    f.append("[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:%.3f,asetpts=PTS-STARTPTS,"
             "highpass=f=35,"
             "equalizer=f=300:t=q:w=0.8:g=-2,equalizer=f=1500:t=q:w=0.6:g=-4.5,equalizer=f=3500:t=q:w=1.0:g=-3,"
             "%sextrastereo=m=1.3,volume=%.1fdB[m0]" % (dur, ("lowpass=f=%d:p=2," % a.lowpass_trilha) if a.lowpass_trilha else "", a.base_db))
    f.append("[m0][vk]sidechaincompress=threshold=0.05:ratio=3:attack=40:release=700:makeup=1[m1]")
    f.append("[m1]volume='if(lt(t,%.3f),1,if(lt(t,%.3f),1+(%.2f-1)*(t-%.3f)/0.6,%.2f))':eval=frame,"
             "afade=t=in:d=0.8,afade=t=out:st=%.3f:d=1.5[mus]" % (a.fim_voz, a.fim_voz + 0.6, a.lift, a.fim_voz, a.lift, dur - 1.5))
    # SFX: abaixo da voz, leve deslocamento esquerda/direita (impactos e brilhos ficam no centro)
    rot = []
    for i, (_, src, t, v) in enumerate(cues):
        ms = int(round(t * 1000))
        ganho = v * 0.55 * (10 ** (a.sfx_db / 20)) * (0.7 if "cinematic" in src else 1.0)
        if "impact" in src or "sparkle" in src:
            pan = "c0=c0|c1=c1"
        elif i % 2 == 0:
            pan = "c0=1.0*c0|c1=0.7*c1"
        else:
            pan = "c0=0.7*c0|c1=1.0*c1"
        f.append("[%d:a]aresample=48000,aformat=channel_layouts=stereo,volume=%.3f,pan=stereo|%s,adelay=%d|%d[s%d]" % (i + 2, ganho, pan, ms, ms, i))
        rot.append("[s%d]" % i)
    if rot:
        f.append("%samix=inputs=%d:normalize=0,apad=whole_dur=%.3f,atrim=0:%.3f[sfx]" % ("".join(rot), len(rot), dur, dur))
    else:
        f.append("anullsrc=r=48000:cl=stereo,atrim=0:%.3f[sfx]" % dur)

    cmd = ["ffmpeg", "-v", "error", "-y"] + entradas + ["-filter_complex", ";".join(f),
           "-map", "[voz]", "-c:a", "pcm_s16le", str(out / "voz.wav"),
           "-map", "[mus]", "-c:a", "pcm_s16le", str(out / "trilha.wav"),
           "-map", "[sfx]", "-c:a", "pcm_s16le", str(out / "sfx.wav")]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("stems: código", r.returncode, r.stderr[-600:])
    if r.returncode:
        sys.exit(1)
    mix = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "voz.wav"), "-i", str(out / "trilha.wav"), "-i", str(out / "sfx.wav"),
                          "-filter_complex", "[0:a][1:a][2:a]amix=inputs=3:normalize=0,alimiter=limit=0.84:attack=5:release=60:level=0[o]",
                          "-map", "[o]", "-c:a", "pcm_s16le", str(out / "mix.wav")], capture_output=True, text=True)
    print("mix: código", mix.returncode, mix.stderr[-300:])
    sys.exit(mix.returncode)


if __name__ == "__main__":
    main()
