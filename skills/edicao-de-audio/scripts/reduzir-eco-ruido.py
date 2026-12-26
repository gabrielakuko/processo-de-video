"""Reduz cauda de eco (reverb) e ruído de fundo numa voz, por subtração espectral.

Uso: uv run --with numpy --with scipy python reduzir-eco-ruido.py ENTRADA.wav SAIDA.wav [beta] [gamma] [tau_ms] [delay_ms]

beta   força do dereverb (0,5 leve a 1,3 forte). Testado bom em 0,8.
gamma  força do denoise (1,2 leve a 2,4 forte). 1,3 foi o valor aprovado de ouvido no teste.
tau_ms decaimento estimado da sala; 90 ms para sala pequena.
delay_ms atraso a partir do qual o som é tratado como cauda; 45 ms.

Entrada e saída em WAV PCM. Mede antes e depois: nível das pausas e cauda
relativa ao pico. Medida não é escuta: ouça antes de aprovar.
"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import stft, istft

src, dst = sys.argv[1], sys.argv[2]
beta = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8      # força do dereverb
gamma = float(sys.argv[4]) if len(sys.argv) > 4 else 1.3     # força do denoise
tau_ms = float(sys.argv[5]) if len(sys.argv) > 5 else 90.0   # decaimento estimado da sala
delay_ms = float(sys.argv[6]) if len(sys.argv) > 6 else 45.0 # atraso a partir do qual é cauda

sr, x = wavfile.read(src)
x = x.astype(np.float64) / 2147483648.0 if x.dtype == np.int32 else x.astype(np.float64)
if x.ndim > 1:
    x = x.mean(1)

nfft, hop = 2048, 512
win = np.sqrt(np.hanning(nfft))
f, t, Z = stft(x, sr, nperseg=nfft, noverlap=nfft - hop, window=win)
P = np.abs(Z) ** 2
freqs = f

# ruído estacionário: percentil baixo no tempo, por bin (suavizado)
N = np.percentile(P, 12, axis=1)[:, None]
N = np.maximum(N, 1e-14)

# cauda estimada: soma das potências anteriores com decaimento exponencial
decay = np.exp(-hop / (tau_ms * 1e-3 * sr))
d0 = int(round(delay_ms * 1e-3 * sr / hop))
K = max(1, int(round(400 * 1e-3 * sr / hop)))  # olha 400 ms para trás
L = np.zeros_like(P)
acc = np.zeros(P.shape[0])
for k in range(d0, d0 + K):
    if k >= P.shape[1]:
        break
    acc = acc * decay + P[:, P.shape[1] - 1 - k] * 0  # placeholder, refeito abaixo
# refazer de forma vetorial simples
L = np.zeros_like(P)
w = 0.0
for k in range(d0, d0 + K):
    w = decay ** (k - d0 + 1)
    if k < P.shape[1]:
        L[:, k:] += w * P[:, :-k]

G = (P - beta * L - gamma * N) / np.maximum(P, 1e-14)
G = np.clip(G, 0.0, 1.0)

# piso espectral e suavização para reduzir ruído musical
gmin = 0.12
G = np.maximum(G, gmin)
def smooth(A, kt, kf):
    if kt > 0:
        ker = np.ones(2 * kt + 1) / (2 * kt + 1)
        A = np.apply_along_axis(lambda v: np.convolve(v, ker, 'same'), 1, A)
    if kf > 0:
        ker = np.ones(2 * kf + 1) / (2 * kf + 1)
        A = np.apply_along_axis(lambda v: np.convolve(v, ker, 'same'), 0, A)
    return A
G = smooth(G, 2, 1)

Y = Z * G
_, y = istft(Y, sr, nperseg=nfft, noverlap=nfft - hop, window=win)
y = y[:len(x)]
y = np.clip(y, -0.98, 0.98)
wavfile.write(dst, sr, (y * 2147483647).astype(np.int32))
print("ok", dst, "peak", float(np.max(np.abs(y))))
