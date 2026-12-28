"""Toglie il fruscio fisso da una voce, senza toccare chi parla: misura il fondo nelle pause e lo sottrae banda per banda.
Uso (col Python dello studio): python manifesto/studio/pulisci.py entra.wav esce.wav [--forza 1.6] [--resta -26]
Serve soprattutto per i campioni: un campione con il fruscio fa registrare battute con il fruscio (successo con zio_4, 28/12/2026)."""
import sys, numpy as np, soundfile as sf, librosa


def pulisci(y, sr, forza=1.6, resta=-26):
    n, h = 2048, 512; S = librosa.stft(y, n_fft=n, hop_length=h); A = np.abs(S); e = 20 * np.log10(np.sqrt((A ** 2).mean(0)) + 1e-9); vivi = e > e.max() - 70; q = np.percentile(e[vivi], 12)
    fondo = np.sqrt((A[:, vivi & (e <= q)] ** 2).mean(1, keepdims=True)); g = np.sqrt(np.maximum(0, 1 - (forza * fondo / np.maximum(A, 1e-9)) ** 2)); k = np.ones((5, 3)) / 15      # Wiener morbido: niente gorgoglii
    from scipy.ndimage import convolve; g = np.maximum(convolve(g, k, mode="nearest"), 10 ** (resta / 20)); return librosa.istft(S * g, hop_length=h, length=len(y))


if __name__ == "__main__":
    o = dict(zip(sys.argv[3::2], sys.argv[4::2])); y, sr = sf.read(sys.argv[1]); y = y if y.ndim == 1 else y.mean(1); sf.write(sys.argv[2], pulisci(y, sr, float(o.get("--forza", 1.6)), float(o.get("--resta", -26))), sr, subtype="PCM_16")
