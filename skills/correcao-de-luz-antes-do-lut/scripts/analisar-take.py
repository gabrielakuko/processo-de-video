# Analisa a faixa de brilho de cada take: etiqueta do arquivo x valores gravados.
# Uso: python analisar-take.py video1 [video2 ...]  (so le, nao altera nada)
import subprocess, json, sys, os, numpy as np
def sh(a): return subprocess.run(a,check=True,capture_output=True).stdout
for p in sys.argv[1:]:
    j=json.loads(sh(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,pix_fmt,color_range,color_transfer:format=duration','-of','json',p]))
    s=j['streams'][0]; dur=float(j['format']['duration']); w,h=s['width'],s['height']
    pf=s['pix_fmt']; faixa=s.get('color_range','unknown'); trc=s.get('color_transfer','unknown')
    dez='10' in pf; q=[]
    for i in range(24):
        raw=sh(['ffmpeg','-v','error','-noautorotate','-ss',f'{dur*(i+.5)/24:.3f}','-i',p,'-map','0:v:0','-frames:v','1','-f','rawvideo','-'])
        y=np.frombuffer(raw,np.uint16 if dez else np.uint8)[:w*h]
        if y.size==w*h: q.append(y/4 if dez else y.astype(float))
    baixo=np.array([(y<16).mean()*100 for y in q]); alto=np.array([(y>235).mean()*100 for y in q])
    fora=baixo.mean()+alto.mean()
    if trc in ('arib-std-b67','smpte2084'): v='HDR: converter para Rec.709 antes de tudo'
    elif faixa=='unknown': v='sem etiqueta: confirmar a origem antes de decidir'
    elif faixa=='tv': v='limitada de verdade: manter' if fora<1 else 'etiqueta diz limitada, mas ha valores fora: conferir a origem'
    else: v='completa com conteudo nos extremos: entregar convertida para limitada e conferir degraus nas sombras' if fora>=1 else 'completa quase sem conteudo nos extremos: ler errado mudaria pouco'
    print(f"{os.path.basename(p)}\n  etiqueta: {faixa} | {pf} | {trc} | quadros lidos: {len(q)}\n  abaixo de 16: media {baixo.mean():.1f}% (pior quadro {baixo.max():.1f}%) | acima de 235: media {alto.mean():.1f}% (pior {alto.max():.1f}%)\n  leitura: {v}")
