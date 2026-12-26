# Junta correcao (Hald), LUT e saturacao numa tabela so e, se pedir, aplica no video com um unico encode.
# Uso: python aplicar-visual.py --hald saida.hald.png [--base correcao.hald.png] [--lut x.cube] [--forca 0.5] [--sat 0.25]
#      [--video corte.mp4 --saida novo.mp4]
# Material Rec.709. Nunca sobrescreve. Log ou HDR: converter antes.
import argparse, os, shutil, subprocess, sys, tempfile, numpy as np
from PIL import Image
p = argparse.ArgumentParser()
p.add_argument('--hald', required=True); p.add_argument('--base'); p.add_argument('--lut')
p.add_argument('--forca', type=float, default=0.5); p.add_argument('--sat', type=float, default=0.0)
p.add_argument('--video'); p.add_argument('--saida')
a = p.parse_args()
if bool(a.video) != bool(a.saida): sys.exit('--video e --saida andam juntos')
for f in (a.hald, a.saida):
    if f and os.path.exists(f): sys.exit(f'ja existe, nao sobrescrevo: {f}')

def run(c): return subprocess.run(c, check=True, capture_output=True, text=True).stdout
def ff(*c): run(['ffmpeg', '-v', 'error', '-nostdin', *c])
def probe(v):
    o = run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
             'stream=nb_read_frames,color_range,color_space', '-of', 'default=nw=1', v])
    return dict(l.split('=', 1) for l in o.split())
def audio(v): return run(['ffmpeg', '-v', 'error', '-i', v, '-map', '0:a?', '-c', 'copy', '-f', 'md5', '-']) if run(
    ['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', v]) else 'sem audio'

if a.video:
    i = probe(a.video)
    if i.get('color_space') != 'bt709' or i.get('color_range') not in ('pc', 'tv'):
        sys.exit(f'material fora do previsto, conferir antes: {i}')

with tempfile.TemporaryDirectory() as t:
    base = os.path.join(t, 'base.png')
    if a.base: shutil.copy(a.base, base)
    else: ff('-f', 'lavfi', '-i', 'haldclutsrc=level=8', '-vf', 'format=rgb24', '-frames:v', '1', base)
    m = np.array(Image.open(base).convert('RGB'), float)
    if a.lut:
        shutil.copy(a.lut, os.path.join(t, 'l' + os.path.splitext(a.lut)[1].lower()))  # nome sem espaco para o filtro
        l = os.path.join(t, 'l' + os.path.splitext(a.lut)[1].lower()); o = os.path.join(t, 'lut.png')
        ff('-i', base, '-vf', f'format=rgb48le,lut3d=file={l},format=rgb24', o)
        m = np.round(m * (1 - a.forca) + np.array(Image.open(o).convert('RGB'), float) * a.forca)
    y = (m @ np.array([.2126, .7152, .0722]))[..., None]
    Image.fromarray(np.clip(np.round(y + (m - y) * (1 + a.sat)), 0, 255).astype(np.uint8)).save(a.hald)
print('tabela:', a.hald)

if a.video:
    ff('-n', '-i', a.video, '-i', a.hald, '-filter_complex',
       f"[0:v]scale=in_color_matrix=bt709:in_range={i['color_range']}:flags=accurate_rnd+full_chroma_int,format=rgb48le[x];"
       "[1:v]format=rgb48le[l];[x][l]haldclut,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,"
       "format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[v]",
       '-map', '[v]', '-map', '0:a?', '-c:v', 'libx264', '-crf', '16', '-colorspace', 'bt709', '-color_primaries', 'bt709',
       '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'copy', a.saida)
    s = probe(a.saida)
    ok = s['nb_read_frames'] == i['nb_read_frames'] and audio(a.saida) == audio(a.video)
    print('video:', a.saida, '| quadros', s['nb_read_frames'], '| quadros e audio iguais:', ok)
    sys.exit(0 if ok else 1)
