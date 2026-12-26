#!/usr/bin/env python3
"""Remove um trecho do master (imagem e voz juntas) contando QUADROS, e diz quanto deslocar o resto do projeto.

Uso:
  python3 -I remover_trecho.py --master M.mp4 --saida N.mp4 --tempo 54.40:56.82
  python3 -I remover_trecho.py --master M.mp4 --saida N.mp4 --quadros 1304:1362

Remove os quadros [A, B). Com --tempo, os segundos viram quadros inteiros (arredonda ao quadro mais próximo).
A imagem é cortada por `trim=end_frame/start_frame` e o áudio por `atrim` nos mesmos instantes (A/fps e B/fps), com 12 ms de fade
em cada lado da emenda. Cortar a imagem por tempo e o áudio por outro tempo dessincroniza.
Grava H.264 com keyframe a cada segundo (exigência do HyperFrames) e confere duração da imagem, do áudio e número de quadros.

Depois do corte, todo tempo posterior a B/fps desloca -(B-A)/fps (impresso no fim): legenda, beats, `data-start` do index.html,
automação da trilha e SFX. Tempos dentro do trecho removido deixam de existir. Rode a transcrição do master novo e confira contra o roteiro.
"""
import argparse
import json
import subprocess
import sys


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffprobe falhou: " + r.stderr[-300:])
    return json.loads(r.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--master", required=True)
    ap.add_argument("--saida", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--tempo", help="INICIO:FIM em segundos do trecho a remover")
    g.add_argument("--quadros", help="A:B, quadros [A,B) a remover")
    ap.add_argument("--crf", type=int, default=12)
    ap.add_argument("--fade", type=float, default=0.012, help="fade do áudio na emenda, em segundos")
    a = ap.parse_args()

    info = probe(a.master)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    fps = num / den
    total = round(float(info["format"]["duration"]) * fps)

    if a.quadros:
        qa, qb = (int(x) for x in a.quadros.split(":"))
    else:
        ta, tb = (float(x) for x in a.tempo.split(":"))
        qa, qb = round(ta * fps), round(tb * fps)
    if not (0 < qa < qb < total):
        sys.exit("trecho inválido: quadros %d:%d, o master tem %d" % (qa, qb, total))

    ta, tb = qa * den / num, qb * den / num
    f = a.fade
    filtro = (
        "[0:v]trim=end_frame=%d,setpts=PTS-STARTPTS[v1];"
        "[0:v]trim=start_frame=%d,setpts=PTS-STARTPTS[v2];"
        "[v1][v2]concat=n=2:v=1:a=0[v];"
        "[0:a]atrim=end=%.5f,asetpts=PTS-STARTPTS,afade=t=out:st=%.5f:d=%.3f[a1];"
        "[0:a]atrim=start=%.5f,asetpts=PTS-STARTPTS,afade=t=in:d=%.3f[a2];"
        "[a1][a2]concat=n=2:v=0:a=1[a]"
    ) % (qa, qb, ta, max(ta - f, 0), f, tb, f)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", a.master, "-filter_complex", filtro, "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-crf", str(a.crf), "-g", str(round(fps)), "-pix_fmt", "yuv420p",
           "-fps_mode", "cfr", "-r", "%d/%d" % (num, den),
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", a.saida]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg falhou: " + r.stderr[-600:])

    out = probe(a.saida)
    ov = next(s for s in out["streams"] if s["codec_type"] == "video")
    oa = next(s for s in out["streams"] if s["codec_type"] == "audio")
    dv, da = float(ov["duration"]), float(oa["duration"])
    esperado_q = total - (qb - qa)
    c = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames",
                        "-of", "csv=p=0", a.saida], capture_output=True, text=True)
    contados = int(c.stdout.strip())
    print("fps %.3f | quadros %d -> %d (esperado %d, removidos %d, %.3f s)" % (fps, total, contados, esperado_q, qb - qa, tb - ta))
    print("imagem %.3f s | áudio %.3f s | esperado %.3f s" % (dv, da, esperado_q / fps))
    if contados != esperado_q or abs(dv - da) > 1 / fps:
        print("ATENÇÃO: número de quadros ou duração do áudio fora do esperado. Não use este arquivo.")
        sys.exit(2)
    print("OK. Emenda em %.3f s. Desloque -%.3f s tudo o que vem depois de %.3f s (tempo do master antigo)." % (ta, tb - ta, tb))


if __name__ == "__main__":
    main()
