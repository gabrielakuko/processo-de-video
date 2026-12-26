# Diagnostico de locucao em numeros: nivel, ruido, zumbido, equilibrio por faixa, sibilancia, estalos de grave, eco.
# Uso: python medir-voz.py arquivo [arquivo_com_pausas_para_ruido]
import json, subprocess, sys, re, numpy as np
SR = 48000; N = 4096; HOP = 960  # 20 ms
def load(p):
    r = subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(float)
def frames(x):
    n = 1 + (len(x)-N)//HOP
    f = np.lib.stride_tricks.sliding_window_view(x, N)[::HOP][:n]
    P = np.abs(np.fft.rfft(f*np.hanning(N), axis=1))**2 / (np.hanning(N)**2).sum() / N * 2
    c = np.lib.stride_tricks.sliding_window_view(x, HOP)[::HOP][:n + 2]
    rms = 10*np.log10((c[:n]**2).mean(1)+1e-12)
    return P, rms
F = np.fft.rfftfreq(N, 1/SR)
db = lambda v: 10*np.log10(v+1e-20)
def band(P, a, b): return P[:, (F>=a)&(F<b)].sum(1)
def ebur(p):
    e = subprocess.run(['ffmpeg','-hide_banner','-i',p,'-vn','-af','ebur128=peak=true','-f','null','-'], capture_output=True, text=True).stderr
    e = e[e.rindex('Summary:'):]
    g = lambda k: float(re.search(rf'\n\s+{k}:\s+(-?[\d.]+)', e).group(1))
    return {'lufs': g('I'), 'variacao_lra': g('LRA'), 'pico_dbtp': g('Peak')}

x = load(sys.argv[1]); P, rms = frames(x)
y = load(sys.argv[2]) if len(sys.argv) > 2 else x; Q, qrms = frames(y)
teto = np.percentile(rms, 95)
fala = rms > teto - 20
wq = db((np.lib.stride_tricks.sliding_window_view(y, N)[::HOP][:len(Q)]**2).mean(1))  # nivel da janela inteira
quieto = (wq <= np.percentile(wq, 10)) & (wq > -100)
bandas = [('20-80 (estrondo)',20,80),('80-160 (grave)',80,160),('160-350 (corpo/lama)',160,350),('350-700 (caixa)',350,700),
          ('700-2000 (medios)',700,2000),('2000-5000 (presenca)',2000,5000),('5000-9000 (sibilancia)',5000,9000),('9000-16000 (ar)',9000,16000)]
total = band(P[fala], 20, 20000).mean()
total_q = band(Q[quieto], 20, 20000).mean()
out = ebur(sys.argv[1])
out['voz_rms_db'] = round(float(np.median(rms[fala])),1)
out['ruido_rms_db'] = round(float(np.median(wq[quieto])),1)
out['voz_menos_ruido_db'] = round(out['voz_rms_db']-out['ruido_rms_db'],1)
out['bandas_db_relativo_ao_total'] = {n: round(float(db(band(P[fala],a,b).mean()/total)),1) for n,a,b in bandas}
out['ruido_por_banda_db'] = {n: round(float(db(band(Q[quieto],a,b).mean())),1) for n,a,b in bandas}
# zumbido: FFT longa so das pausas
q = np.concatenate([y[i*HOP:i*HOP+HOP] for i in np.where(quieto)[0]])  # pausas emendadas
M = 48000
if len(q) <= M: raise SystemExit('Pouca pausa para medir o ruido: use um arquivo com 15 s ou mais, ou passe outro com pausas no segundo argumento.')
S = np.mean([np.abs(np.fft.rfft(q[i:i+M]*np.hanning(M)))**2 for i in range(0, len(q)-M, M//2)], axis=0)
out['zumbido_db_acima_do_vizinho'] = {h: round(float(db(S[h-1:h+2].max()/np.median(S[h-15:h+16]))),1) for h in (50,60,100,120,180)}
# sibilancia: quanto os "s" passam do nivel tipico da fala
s = band(P[fala],5000,9000); t = band(P[fala],20,20000)
forte = t > np.percentile(t, 30)
r = db(s[forte]/t[forte]); chiado = r > -6
out['sibilancia'] = {'quadros_com_s_pct': round(float(chiado.mean()*100),1),
  'nivel_s_p95_menos_mediana_da_voz_db': round(float(np.percentile(db(s),99) - np.median(db(t))),1),
  'pico_s_hz': int(F[(F>=3500)&(F<11000)][np.argmax(P[fala][forte][chiado][:, (F>=3500)&(F<11000)].mean(0))]) if chiado.any() else None}
g = db(band(P[fala],20,100)); out['plosivas_grave_p99_menos_mediana_db'] = round(float(np.percentile(g,99)-np.median(g)),1)
# nivel por trecho de 3 s
nv = []
for i in range(0, len(rms), 150):
    k = fala[i:i+150]
    if k.sum() > 40: nv.append((i*HOP/SR, round(float(db(np.mean(10**(rms[i:i+150][k]/10)))),1)))
out['nivel_por_trecho_3s'] = nv
print(json.dumps(out, ensure_ascii=False))
