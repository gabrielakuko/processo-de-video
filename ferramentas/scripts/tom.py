"""Estima o tom (tônica e maior/menor) de música ou SFX. Uso: tom.py arquivo [--ini s --fim s] [...]
Cromagrama por FFT (55 Hz a 2 kHz) e correlação com perfis Krumhansl-Kessler. Mostra as 3 melhores e a confiança."""
import sys,subprocess,numpy as np,os
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
MA=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]);MI=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
def load(p,ini=None,fim=None):
  a=['ffmpeg','-v','error']+(['-ss',str(ini)] if ini else [])+(['-to',str(fim)] if fim else [])+['-i',p,'-ac','1','-ar','22050','-f','f32le','-']
  return np.frombuffer(subprocess.run(a,capture_output=True).stdout,np.float32)
def chroma(x,sr=22050,n=8192,h=4096):
  w=np.hanning(n);f=np.fft.rfftfreq(n,1/sr);ok=(f>55)&(f<2000);pc=(np.round(12*np.log2(f[ok]/440))+9)%12
  c=np.zeros(12)
  for i in range(0,max(1,len(x)-n),h):
    s=np.abs(np.fft.rfft(x[i:i+n]*w))[ok]
    if s.sum()<1e-6: continue
    np.add.at(c,pc.astype(int),s**2/ (s**2).sum())
  return c/(c.sum()+1e-12)
def tom(c):
  r=[]
  for k in range(12):
    r.append((np.corrcoef(c,np.roll(MA,k))[0,1],N[k]+' maior'));r.append((np.corrcoef(c,np.roll(MI,k))[0,1],N[k]+' menor'))
  return sorted(r,reverse=True)
if __name__=='__main__':
  a=sys.argv[1:];ini=fim=None
  if '--ini' in a: i=a.index('--ini');ini=float(a[i+1]);del a[i:i+2]
  if '--fim' in a: i=a.index('--fim');fim=float(a[i+1]);del a[i:i+2]
  for p in a:
    c=chroma(load(p,ini,fim));t=tom(c)
    print(f"{os.path.basename(p)[:45]:45s} {t[0][1]:9s} r={t[0][0]:.2f} | {t[1][1]} {t[1][0]:.2f} | {t[2][1]} {t[2][0]:.2f} | notas fortes: {' '.join(N[i] for i in np.argsort(c)[::-1][:4])}")
