"""Voz da introdução: encaixa cada frase na boca do vídeo e põe um som de sala sutil, de longe para perto.

Uso: python3 tools/voz_sala.py <voz.mp3> <saida.wav> [eco, padrão 1.0; 0 = sem eco]
"""
import subprocess, sys
import numpy as np

SR = 48000
# O modelo de vídeo fala o texto em outro ritmo que a voz aprovada. Cada trecho, em segundos:
# (início na voz, duração na voz, início no vídeo original, duração no vídeo original). Medidos no introducao_video_v003.
TRECHOS = [(0.05, 3.21, 1.67, 3.30), (3.53, 2.98, 5.20, 3.01), (6.72, 2.73, 8.70, 2.86),
           (9.62, 2.61, 11.90, 2.60), (12.44, 2.73, 14.71, 2.42), (15.41, 0.73, 17.42, 0.73)]
ANTES, FIM = 1.5, 0.9  # ele em pé antes de falar; sorriso no fim
PAUSA = 0.9            # andamento da imagem entre os trechos: perto do que ela tem na fala, para não dar tranco
FOLGA = 0.06           # corta a voz um pouco antes de cada trecho, na pausa
ANDA = (1.5, 5.3)      # começo e fim da caminhada no vídeo pronto, em segundos


def ritmo():
    """Pontos (tempo no vídeo pronto, tempo no original): a voz fica como está e a imagem desacelera até ela."""
    t, pontos = ANTES, [(0, TRECHOS[0][2] - ANTES)]
    for k, (_, dv, o, do) in enumerate(TRECHOS):
        if k:
            t += (o - pontos[-1][1]) / PAUSA
        pontos += [(t, o), (t + dv, o + do)]
        t += dv
    return pontos  # depois do último ponto vem o fim do original, em FIM segundos


RT60 = 0.45            # sala com pouco eco: o Henrique achou 1,0 s "grotesco" (30/12/2026)
DIRETO = (-4.0, 0.0)   # voz direta, em dB: longe, perto
ECO = (-19.0, -25.0)   # eco, em dB em relação à voz de perto: longe, perto. Sutil: quase não se nota, só envolve


def ler(arq):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True)
    return np.frombuffer(pcm.stdout, np.float32).astype(np.float64)


def filtro(x, corte):  # passa-baixa suave de 1ª ordem, em frequência
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / corte) ** 2), len(x))


def convolver(x, h):
    n = len(x) + len(h)
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]


def sala(semente):  # resposta da sala num ouvido: reflexões das paredes e cauda que decai
    r = np.random.default_rng(semente)
    t = np.arange(int(SR * RT60 * 1.2)) / SR
    cauda = r.standard_normal(len(t)) * 10 ** (-3 * t / RT60) * np.clip((t - 0.025) / 0.03, 0, 1)
    h = filtro(cauda, 2500)
    h /= np.sqrt(np.sum(h ** 2))
    for ms in (19, 27, 38, 53):  # paredes a poucos metros
        h[int(SR * (ms + r.uniform(-2, 2)) / 1000)] += 0.12 * r.choice([-1, 1])
    return h / np.sqrt(np.sum(h ** 2))


def processar(voz, eco=1.0):
    pontos = ritmo()
    x = np.zeros(int(SR * (pontos[-1][0] + FIM)))
    cortes = [max(0, int(SR * (c[0] - FOLGA))) for c in TRECHOS] + [len(voz)]
    for (a, *_), (b, _), i, j in zip(TRECHOS, pontos[1::2], cortes, cortes[1:]):
        k = int(SR * (b - a)) + i
        parte = voz[i:j][:len(x) - k]
        x[k:k + len(parte)] += parte
    t = np.arange(len(x)) / SR
    k = np.clip((t - ANDA[0]) / (ANDA[1] - ANDA[0]), 0, 1)
    k = k * k * (3 - 2 * k)  # 0 = longe, 1 = perto, sem solavanco
    db = lambda par: 10 ** ((par[0] + (par[1] - par[0]) * k) / 20)
    direto = (filtro(x, 9000) * (1 - k) + x * k) * db(DIRETO)
    y = np.stack([direto + eco * db(ECO) * convolver(x, sala(s)) for s in (1, 2)], 1)  # um eco por ouvido: abre o espaço
    fim = np.clip((t[-1] - t) / 0.3, 0, 1)[:, None]
    return y * fim * (0.505 / np.abs(y).max())  # dá -16 LUFS, o volume das falas das lentes (tools/audio.sh)


if __name__ == "__main__":
    voz = ler(sys.argv[1])
    y = processar(voz, float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
    rms = lambda a, b: 20 * np.log10(np.sqrt(np.mean(y[int(a * SR):int(b * SR)] ** 2)))
    assert np.abs(y).max() < 0.9 and np.abs(y[:int(1.2 * SR)]).max() < 1e-6, "estourou ou soou antes da fala"
    assert rms(10, 13) - rms(1.6, 4.5) > 1, "a voz devia crescer ao chegar perto"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", sys.argv[2]],
                   input=y.astype(np.float32).tobytes(), check=True)
    print(f"{len(y) / SR:.2f} s · longe {rms(1.6, 4.5):.1f} dB · perto {rms(10, 13):.1f} dB · eco nas pausas {rms(len(y) / SR - 0.5, len(y) / SR - 0.35):.1f} dB")
