#!/usr/bin/env python3
"""Folha de quadros 9:16 com as zonas que o Instagram cobre. Não altera o vídeo.
Uso: zona-segura.py video.mp4 [--t 1.2,4,9] [--out folha.jpg]
Medidas aproximadas."""
import argparse, pathlib, subprocess, tempfile

a = argparse.ArgumentParser()
a.add_argument('video'); a.add_argument('--t'); a.add_argument('--out')
a = a.parse_args()
out = a.out or str(pathlib.Path(a.video).with_suffix('')) + '-zona.jpg'
if a.t:
    ts = [float(x) for x in a.t.split(',')]
else:
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video]))
    ts = [d * (i + 0.5) / 24 for i in range(24)]
caixa = lambda x, y, w, h: f'drawbox={x}:{y}:{w}:{h}:0xFF2D55@0.3:fill,drawbox={x}:{y}:{w}:{h}:0xFF2D55:2'
vf = ','.join(['scale=1080:1920:force_original_aspect_ratio=decrease', 'pad=1080:1920:-1:-1',
               caixa(0, 0, 1080, 210), caixa(0, 1520, 1080, 400), caixa(920, 960, 160, 560),
               'drawbox=0:240:1080:4:0xFACC15:fill', 'drawbox=0:1676:1080:4:0xFACC15:fill', 'scale=360:-2'])
cols = min(6, len(ts))
with tempfile.TemporaryDirectory() as tmp:
    for i, t in enumerate(ts):
        subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', a.video, '-frames:v', '1', '-vf', vf, f'{tmp}/{i:04d}.png'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/%04d.png', '-vf', f'tile={cols}x{-(-len(ts) // cols)}:padding=8:margin=8', '-frames:v', '1', '-q:v', '3', out], check=True)
print(out, len(ts), 'quadros')
