# Compara ruido nas pausas, sobra depois das palavras (eco) e atraso. As pausas e finais de fala saem do bruto.
# Uso: python medir-cauda.py bruto versao [versao ...]
import subprocess, sys, numpy as np
def ler(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
H=480
def db(x): n=len(x)//H; return 10*np.log10((x[:n*H].reshape(n,H)**2).mean(1)+1e-12)
b=ler(sys.argv[1]); e=db(b); fala=e>np.percentile(e,95)-20
fins=[i for i in range(30,len(e)-30) if fala[i-10:i].mean()>.7 and not fala[i:i+25].any() and fala[i-1]]
quietos=np.argsort(e)[:len(e)//10]
print('finais de fala',len(fins))
ref=ler(sys.argv[2])
for f in sys.argv[2:]:
    x=ler(f); v=db(x); n=min(len(v),len(e))
    voz=10*np.log10(np.mean(10**(v[:n][fala[:n]]/10)))
    q=quietos[quietos<n]
    cauda=lambda a,z: np.median([10*np.log10(np.mean(10**(v[i+a:i+z]/10)))-voz for i in fins if i+z<n])
    m=min(len(x),len(ref),480000); c=np.fft.irfft(np.fft.rfft(x[:m],2*m)*np.conj(np.fft.rfft(ref[:m],2*m)))
    lag=int(np.argmax(c)); lag=lag-2*m if lag>m else lag
    print(f.split('voz-')[-1][-34:].ljust(34),'ruido',round(10*np.log10(np.mean(10**(v[q]/10)))-voz,1),'cauda 50-150ms',round(cauda(5,15),1),'150-250ms',round(cauda(15,25),1),'atraso_ms',round(lag/48,1),'dur',round(len(x)/48000,3))
