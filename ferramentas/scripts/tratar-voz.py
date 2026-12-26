# Gera versoes da locucao no mesmo volume para comparar de ouvido. Nunca sobrescreve.
# Uso: python tratar-voz.py video_ou_audio pasta_saida prefixo
# Os valores de EQ sao de um take com lapela e voz masculina: medir com medir-voz.py e ajustar antes de reaproveitar.
import os, re, subprocess, sys
src, out, pre = sys.argv[1:4]
# Sem reducao de ruido: afftdn=nr=12:nf=-50 foi reprovado de ouvido. O afftdn tambem atrasa 25 ms.
EQ_CORTE = 'highpass=f=80:p=2,equalizer=f=250:t=q:w=1.4:g=-1.5,equalizer=f=500:t=q:w=1.1:g=-3'
COMP = 'acompressor=threshold=0.063:ratio=3:attack=6:release=120'
def soma(presenca, ar): return f'equalizer=f=3500:t=q:w=0.8:g={presenca},highshelf=f=9000:g={ar}'
V = {'4-presenca-media': f'{EQ_CORTE},{COMP},{soma(5, 2)}',
     '5-presenca-forte': f'{EQ_CORTE},{COMP},{soma(7, 2.5)}'}
ALVO = -16.0
def lufs(af):
    e = subprocess.run(['ffmpeg','-hide_banner','-i',src,'-vn','-af',af+',ebur128','-f','null','-'], capture_output=True, text=True, check=True).stderr
    return float(re.search(r'\n\s+I:\s+(-?[\d.]+)', e[e.rindex('Summary:'):]).group(1))
os.makedirs(out, exist_ok=True)
for nome, cad in V.items():
    saida = f'{out}/{pre}-voz-{nome}.m4a'
    if os.path.exists(saida): print('ja existe, mantido:', saida); continue
    base = 'aformat=sample_fmts=fltp' + (',' + cad if cad else '')
    fim = lambda g: f'{base},volume={g:.2f}dB,alimiter=limit=0.794:attack=5:release=60:level=0:latency=1,aresample=48000'
    g = ALVO - lufs(base)
    for _ in range(3): g += ALVO - lufs(fim(g))
    subprocess.run(['ffmpeg','-v','error','-n','-i',src,'-vn','-af',fim(g),'-c:a','aac','-b:a','256k','-ar','48000',saida], check=True)
    print(nome, 'ganho', round(g,2), saida)
