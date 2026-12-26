#!/usr/bin/python3
"""Monta o video a partir da linha.json, quadro a quadro, sem perder sincronia.

Uso:
  montar.py linha.json                 previa 540 a partir dos proxies (padrao)
  montar.py linha.json --final         final no tamanho da linha a partir do video original
  montar.py linha.json --final --master   tambem grava ProRes 422 HQ (.mov) - so quando pedirem
  opcoes: --saida arquivo.mp4  --pasta trabalho/  --de 30 --ate 45 (so um trecho, em segundos da linha)
          --sem-legenda  --sem-camadas

Regras embutidas:
  - a linha do tempo e em quadros; a voz e cortada em amostras exatas (2002 por quadro a 48 kHz e 23,976)
  - voz abaixo de 48 kHz e recusada (ex.: wav de 16 kHz da transcricao)
  - "a-roll com cor" e renderizado uma vez por pedaco e guardado em <pasta>/cache (reaproveita na proxima)
  - nunca usa /tmp; pasta padrao = <pasta da linha>/montagem
  - zoom so se a camada pedir ("zoom": 1.1); nunca automatico
  - MP4 por padrao; master so com --master
Campos extras aceitos na linha.json (alem dos documentados em linha.py):
  "sfx": [eventos do sfx.py]  (sugestao: so entra o que foi escolhido)
  camadas[].cor: true  aplica a mesma cor do a-roll na camada
"""
import argparse, hashlib, json, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import linha as LN

FF = "ffmpeg"; FP = "ffprobe"
ap = argparse.ArgumentParser()
ap.add_argument("linha")
ap.add_argument("--final", action="store_true"); ap.add_argument("--master", action="store_true")
ap.add_argument("--saida"); ap.add_argument("--pasta")
ap.add_argument("--de", type=float); ap.add_argument("--ate", type=float)
ap.add_argument("--sem-legenda", action="store_true"); ap.add_argument("--sem-camadas", action="store_true")
o = ap.parse_args()

L = LN.carregar(o.linha); R = L["_R"]; SPF = LN.amostras_por_quadro(R)
W0, H0 = L.get("tamanho", [1080, 1920])
W, H = (W0, H0) if o.final else (min(W0, 540), int(round(min(W0, 540) * H0 / W0 / 2) * 2))
pasta = o.pasta or os.path.join(L["_base"], "montagem")
cache = os.path.join(pasta, "cache"); os.makedirs(cache, exist_ok=True)
assert not os.path.abspath(pasta).startswith(("/tmp", "/private/tmp")), "nao usar /tmp"
nome = os.path.splitext(os.path.basename(o.linha))[0]
saida = o.saida or os.path.join(pasta, "%s-%s-%dx%d.mp4" % (nome, "final" if o.final else "previa", W, H))
CT = "-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv".split()

def sonda(arq):
    r = subprocess.run([FP, "-v", "error", "-show_entries", "stream=codec_type,r_frame_rate,sample_rate,start_time",
                        "-of", "json", arq], capture_output=True, text=True)
    return json.loads(r.stdout or "{}").get("streams", [])

def fonte_video(f):
    k = "video" if o.final else "proxy"
    p = L["fontes"][f].get(k) or (L["fontes"][f].get("proxy") if o.final else L["fontes"][f].get("video"))
    if not p or not os.path.exists(p):
        raise SystemExit("fonte %s sem arquivo de %s (procurei %s)" % (f, k, p))
    if o.final and p == L["fontes"][f].get("proxy"):
        print("AVISO: %s sem video original, usando proxy no final" % f)
    return p

luts = [x for x in (L.get("cor") or {}).get("luts", []) if x]
for x in luts:
    assert os.path.exists(x), "LUT nao encontrada: %s" % x
cor_fontes = set((L.get("cor") or {}).get("fontes") or L["fontes"].keys())

def cadeia_cor(entrada, n_lut0, luts):
    """filtro: escala, 10 bits, LUTs hald em rgb48le. n_lut0 = indice do primeiro input de LUT"""
    f = "[%s]scale=%d:%d:flags=lanczos:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1," \
        "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=rgb48le[c0];" % (entrada, W, H, W, H)
    for i in range(len(luts)):
        f += "[%d:v]format=rgb48le[l%d];[c%d][l%d]haldclut[c%d];" % (n_lut0 + i, i, i, i, i + 1)
    f += "[c%d]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le[v]" % len(luts)
    return f

# ---------- 1. a-roll com cor, um arquivo por pedaco, em cache ----------
segs, total = LN.aroll_em_quadros(L, permitir_vazio=True)
q_ini = LN.quadro(o.de, R) if o.de is not None else 0
q_fim = min(total, LN.quadro(o.ate, R)) if o.ate is not None else total
assert q_fim > q_ini, "trecho vazio"
rate_ok = {}
def mezanino(s):
    src = fonte_video(s["fonte"])
    if src not in rate_ok:
        v = [x for x in sonda(src) if x["codec_type"] == "video"][0]
        rate_ok[src] = v["r_frame_rate"] == str(R.numerator) + "/" + str(R.denominator)
        if not rate_ok[src]:
            print("AVISO: %s esta em %s, convertendo para %s" % (os.path.basename(src), v["r_frame_rate"], R))
    usa = luts if s["fonte"] in cor_fontes else []
    chave = json.dumps([src, os.path.getmtime(src), s["q0"], s["n"], [(x, os.path.getmtime(x)) for x in usa], W, H])
    arq = os.path.join(cache, "aroll-%s.mkv" % hashlib.sha1(chave.encode()).hexdigest()[:12])
    if os.path.exists(arq):
        return arq
    cmd = [FF, "-nostdin", "-v", "error", "-y", "-ss", "%.6f" % max(0, (s["q0"] - 0.5) / R), "-i", src]
    for x in usa: cmd += ["-i", x]
    fc = cadeia_cor("0:v" if rate_ok[src] else "f", 1, usa)
    if not rate_ok[src]: fc = "[0:v]fps=%s[f];" % R + fc
    cmd += ["-filter_complex", fc, "-map", "[v]", "-frames:v", str(s["n"]), "-an", "-dn", *CT,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "8" if o.final else "16", arq + ".part.mkv"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit("falhou a-roll %s: %s" % (s, r.stderr[-500:]))
    n = int(subprocess.run([FP, "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames", "-of", "csv=p=0", arq + ".part.mkv"], capture_output=True, text=True).stdout.strip())
    assert n == s["n"], "pedaco %s veio com %d quadros, esperava %d" % (s["fonte"], n, s["n"])
    os.replace(arq + ".part.mkv", arq)
    return arq

usados = [s for s in segs if s["n"] > 0 and s["em"] < q_fim and s["em"] + s["n"] > q_ini]
vazios = [s for s in segs if s["n"] == 0]
if vazios: print("AVISO: %d pedaco(s) vazio(s) ignorado(s) na linha" % len(vazios))
print("a-roll: %d pedacos (cache em %s)" % (len(usados), cache))
for i, s in enumerate(usados, 1):
    s["mez"] = mezanino(s); print("  %d/%d" % (i, len(usados)), end="\r")
print()

# ---------- 2. audio: voz cortada em amostras exatas ----------
def voz_wav(f):
    fo = L["fontes"][f]; src = fo.get("voz") or fonte_video(f)
    st = sonda(src); a = [x for x in st if x["codec_type"] == "audio"]
    if not a: raise SystemExit("fonte %s sem audio em %s" % (f, src))
    if int(a[0]["sample_rate"]) < 48000:
        raise SystemExit("voz de %s esta em %s Hz: use a fonte de 48 kHz (nunca o wav da transcricao)" % (f, a[0]["sample_rate"]))
    v = [x for x in st if x["codec_type"] == "video"]
    desloc = float(a[0].get("start_time") or 0) - (float(v[0].get("start_time") or 0) if (v and not fo.get("voz")) else 0)
    arq = os.path.join(cache, "voz-%s-%s.wav" % (f, hashlib.sha1((src + str(os.path.getmtime(src))).encode()).hexdigest()[:8]))
    if not os.path.exists(arq):
        subprocess.run([FF, "-nostdin", "-v", "error", "-y", "-i", src, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le",
                        arq + ".part.wav"], check=True)
        os.replace(arq + ".part.wav", arq)
    return arq, int(round(desloc * 48000))

n_amostras = (q_fim - q_ini) * SPF
if L.get("audio"):
    r = subprocess.run([FF, "-v", "error", "-ss", "%.6f" % (q_ini / R), "-i", L["audio"], "-ac", "2", "-ar", "48000", "-f", "f32le", "-"],
                       capture_output=True, check=True)
    mix = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
    mix = np.pad(mix, ((0, max(0, n_amostras - len(mix))), (0, 0)))[:n_amostras]
else:
    mix = np.zeros((n_amostras, 2), np.float32); abertos = {}
    for s in usados:
        if s["fonte"] not in abertos: abertos[s["fonte"]] = voz_wav(s["fonte"])
        arq, desloc = abertos[s["fonte"]]
        a = max(s["em"], q_ini); b = min(s["em"] + s["n"], q_fim)
        ini = (s["q0"] + a - s["em"]) * SPF - desloc; n = (b - a) * SPF
        w = wave.open(arq); w.setpos(max(0, ini)); x = np.frombuffer(w.readframes(n), "<i2").reshape(-1, 2).astype(np.float32) / 32768; w.close()
        x = np.pad(x, ((0, n - len(x)), (0, 0)))
        f = min(48, n // 2)  # 1 ms de rampa so para nao estalar; o respiro vem da decupagem
        x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        p = (a - q_ini) * SPF; mix[p:p + n] += x
if L.get("sfx"):
    import sfx as SF
    C = SF.catalogo()
    for ev in L["sfx"]:
        SF.posicionar(C, mix, ev, t0=q_ini / R)
fade = L.get("fade_saida")
if fade and q_fim == total:
    f = int(fade * 48000); mix[-f:] *= np.linspace(1, 0, f)[:, None]
pk = np.abs(mix).max()
if pk > 1: print("AVISO: audio passou de 0 dBFS (%.1f dB); limitei" % (20 * np.log10(pk)))
arq_audio = os.path.join(pasta, nome + "-audio.wav")
w = wave.open(arq_audio, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000)
w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes()); w.close()

# ---------- 3. camadas, legenda, fade e codificacao ----------
dur = (q_fim - q_ini) / R
entradas = ["-f", "rawvideo", "-pix_fmt", "yuv420p10le", "-s", "%dx%d" % (W, H), "-framerate", str(R), "-i", "-", "-i", arq_audio]
fc = "[0:v]setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[b0];"
k = 0; nin = 2
for c in ([] if o.sem_camadas else L.get("camadas", [])):
    a = LN.quadro(c["em"], R); n = LN.quadro(c["em"] + c["dur"], R) - a
    if a + n <= q_ini or a >= q_fim: continue
    corta = max(0, q_ini - a)
    entradas += ["-ss", "%.6f" % (c.get("de", 0) + corta / R), "-t", "%.6f" % ((n - corta) / R + 0.1), "-i", c["arquivo"]]
    z = float(c.get("zoom") or 1) if not isinstance(c.get("zoom"), bool) else 1.0
    zw, zh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
    alfa = c.get("alfa")
    fmt = "yuva444p10le" if alfa else "yuv420p10le"
    t0 = (max(a, q_ini) - q_ini) / R
    fc += "[%d:v]fps=%s,scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1,format=%s,setpts=PTS-STARTPTS+%.6f/TB[k%d];" % (
        nin, R, zw, zh, W, H, fmt, t0, k)
    if c.get("cor") and luts:
        print("AVISO: cor em camada ainda nao suportada no montar; aplique antes (camada %s)" % os.path.basename(c["arquivo"]))
    fc += "[b%d][k%d]overlay=eof_action=pass:enable='between(t,%.6f,%.6f)':format=auto[b%d];" % (k, k, t0, t0 + (n - corta) / R - 0.5 / float(R), k + 1)
    k += 1; nin += 1
fim = "[b%d]" % k
leg = L.get("legenda")
if leg and not o.sem_legenda:
    esc = lambda p: p.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    sh = "setpts=PTS+%.6f/TB," % (q_ini / R) if q_ini else ""
    vol = "setpts=PTS-STARTPTS" if q_ini else ""
    fd = (":fontsdir='%s'" % esc(L["pasta_fontes"])) if L.get("pasta_fontes") else ""
    fc += "%s%sass='%s'%s%s[l];" % (fim, sh, esc(leg), fd, ("," + vol) if vol else "")
    fim = "[l]"
if fade and q_fim == total:
    fc += "%sfade=t=out:st=%.5f:d=%.3f[f];" % (fim, dur - fade, fade); fim = "[f]"
fc += "%sformat=yuv420p[mp4]" % fim
mp4 = ["-map", "[mp4]", "-map", "1:a", "-t", "%.6f" % dur, "-c:v", "libx264", "-preset", "medium" if o.final else "veryfast",
       "-crf", "17" if o.final else "23", "-profile:v", "high", "-movflags", "+faststart", *CT, "-c:a", "aac", "-b:a", "320k", saida]
if o.master:
    fc = fc.replace("format=yuv420p[mp4]", "split[m1][m2];[m1]format=yuv420p[mp4];[m2]format=yuv422p10le[pr]")
    mp4 += ["-map", "[pr]", "-map", "1:a", "-t", "%.6f" % dur, "-c:v", "prores_ks", "-profile:v", "3", "-vendor", "apl0", *CT,
            "-c:a", "pcm_s24le", os.path.splitext(saida)[0] + "-master.mov"]
enc = subprocess.Popen([FF, "-nostdin", "-v", "error", "-y", *entradas, "-filter_complex", fc, *mp4], stdin=subprocess.PIPE)
FB = W * H * 3  # yuv420p10le = 1,5 amostra x 2 bytes
preto = np.concatenate([np.full(W * H, 64, "<u2"), np.full(W * H // 2, 512, "<u2")]).tobytes()
q = q_ini
for s in usados:
    while q < s["em"]:  # buraco na linha: preto
        enc.stdin.write(preto); q += 1
    a = max(s["em"], q_ini); b = min(s["em"] + s["n"], q_fim)
    p = subprocess.Popen([FF, "-v", "fatal", "-i", s["mez"], "-vf", "select=gte(n\\,%d)" % (a - s["em"]), "-frames:v", str(b - a),
                          "-fps_mode", "passthrough", "-pix_fmt", "yuv420p10le", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, bufsize=FB)
    for _ in range(b - a):
        x = p.stdout.read(FB); assert len(x) == FB, "faltou quadro em %s" % s["mez"]; enc.stdin.write(x)
    p.stdout.close(); p.wait(); q = b
while q < q_fim:
    enc.stdin.write(preto); q += 1
enc.stdin.close()
assert enc.wait() == 0, "codificacao falhou"
n = int(subprocess.run([FP, "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames",
                        "-of", "csv=p=0", saida], capture_output=True, text=True).stdout.strip())
print("%s  %d quadros (esperado %d)%s" % (saida, n, q_fim - q_ini, "" if n == q_fim - q_ini else "  <- CONFERIR"))
