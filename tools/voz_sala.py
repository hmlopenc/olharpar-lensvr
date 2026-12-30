"""Põe a voz da introdução numa sala ampla: começa longe (mais eco, mais baixa, menos agudo) e chega perto.

Uso: python3 tools/voz_sala.py <voz.mp3> <saida.wav> [eco, padrão 1.0]
A saída tem 1,5 s de silêncio antes da fala, como o áudio que guiou o vídeo.
"""
import subprocess, sys
import numpy as np

SR, ANTES, DEPOIS = 48000, 1.5, 1.5
ANDA = (1.5, 9.0)      # começo e fim da caminhada no vídeo, em segundos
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
    x = np.concatenate([np.zeros(int(SR * ANTES)), voz, np.zeros(int(SR * DEPOIS))])
    t = np.arange(len(x)) / SR
    k = np.clip((t - ANDA[0]) / (ANDA[1] - ANDA[0]), 0, 1)
    k = k * k * (3 - 2 * k)  # 0 = longe, 1 = perto, sem solavanco
    db = lambda par: 10 ** ((par[0] + (par[1] - par[0]) * k) / 20)
    direto = (filtro(x, 9000) * (1 - k) + x * k) * db(DIRETO)
    y = np.stack([direto + eco * db(ECO) * convolver(x, sala(s)) for s in (1, 2)], 1)  # um eco por ouvido: abre o espaço
    fim = np.clip((t[-1] - t) / 0.3, 0, 1)[:, None]
    return y * fim * (0.89 / np.abs(y).max())


if __name__ == "__main__":
    voz = ler(sys.argv[1])
    y = processar(voz, float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
    rms = lambda a, b: 20 * np.log10(np.sqrt(np.mean(y[int(a * SR):int(b * SR)] ** 2)))
    assert np.abs(y).max() < 0.9 and np.abs(y[:int(1.4 * SR)]).max() < 1e-6, "estourou ou soou antes da fala"
    assert rms(10, 13) - rms(1.6, 4.5) > 2, "a voz devia crescer ao chegar perto"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", sys.argv[2]],
                   input=y.astype(np.float32).tobytes(), check=True)
    print(f"{len(y) / SR:.2f} s · longe {rms(1.6, 4.5):.1f} dB · perto {rms(10, 13):.1f} dB · eco nas pausas {rms(17.68, 17.85):.1f} dB")
