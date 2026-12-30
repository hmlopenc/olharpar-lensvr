"""Vídeo da introdução: troca o estúdio creme por branco, para o app multiplicar o vídeo pela sala branca suave.

Uso: python3 tools/introducao.py <original.mp4> <modnet.onnx> <voz.mp3> media/introducao.mp4
O modelo de recorte vem de https://huggingface.co/Xenova/modnet/resolve/main/onnx/model.onnx (Apache 2.0, 26 MB).
Precisa de numpy, opencv-python-headless e onnxruntime. Leva ~4 min. A sombra no chão fica; a da parede some.
"""
import os, subprocess, sys, tempfile, warnings
import cv2
import numpy as np
import onnxruntime as ort
from voz_sala import FIM, ritmo

CHAO = (0.585, 0.66)       # onde a parede vira chão, em fração da altura: a sombra só vale do chão para baixo
MARGEM = (0.08, 0.03, 0.035)  # o vídeo some no branco: lados, topo e base (estreita, para não apagar os sapatos)
FPS = 30
GANHO = 1.04              # a sala do app escurece um pouco o vídeo


def suave(e):
    e = np.clip(e, 0, 1)
    return e * e * (3 - 2 * e)


def quadros(arq):
    v = cv2.VideoCapture(arq)
    while True:
        ok, q = v.read()
        if not ok:
            return
        yield q


def no_ritmo(pares, fps, dura):
    """Quadros nos tempos do vídeo pronto. Entre dois originais, o movimento é interpolado pelo fluxo óptico."""
    pontos = ritmo()
    fim = pontos[-1][0] + FIM
    ts, os_ = zip(*pontos, (fim, dura - 1.001 / fps))
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    pares, i, atual, prox = iter(pares), 0, None, None
    atual, prox = next(pares), next(pares)
    fluxo = None
    for n in range(int(fim * FPS)):
        o = np.interp(n / FPS, ts, os_) * fps
        while i < int(o):
            atual, prox, i, fluxo = prox, next(pares), i + 1, None
        k = float(o - i)
        if k < 0.02:
            yield atual
            continue
        if fluxo is None:
            g = [cv2.cvtColor(p[0], cv2.COLOR_BGR2GRAY) for p in (atual, prox)]
            fluxo = dis.calc(g[0], g[1], None), dis.calc(g[1], g[0], None)
            yy, xx = np.mgrid[0:g[0].shape[0], 0:g[0].shape[1]].astype(np.float32)
        ida, volta = fluxo
        mexe = lambda im, f, q: cv2.remap(im, xx + f[..., 0] * q, yy + f[..., 1] * q, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        yield tuple(cv2.addWeighted(mexe(a, volta, k), 1 - k, mexe(b, ida, 1 - k), k, 0) for a, b in zip(atual, prox))


def fundo(arq, alfas):  # o estúdio vazio: mediana do que aparece fora do corpo; o que ele sempre cobre vem dos lados
    amostra = []
    for i, q in enumerate(quadros(arq)):
        if i % 12 == 0:
            a = cv2.dilate(alfas[i], np.ones((41, 41), np.uint8))
            q = cv2.resize(q, a.shape[::-1], interpolation=cv2.INTER_AREA).astype(np.float32)
            q[a > 5] = np.nan
            amostra.append(q)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # onde ele cobre sempre, a mediana é vazia de propósito
        f = np.nanmedian(np.stack(amostra), 0)
    x = np.arange(f.shape[1])
    for linha in f:
        bom = ~np.isnan(linha[:, 0])
        assert bom.sum() > 30, "faltou fundo à mostra para completar a linha"
        for c in range(3):
            linha[:, c] = np.interp(x, x[bom], linha[bom, c])
    return cv2.GaussianBlur(f, (0, 0), 3)


def main(arq, modelo, voz, saida):
    rede = ort.InferenceSession(modelo)
    alfas = []
    for q in quadros(arq):  # ~2 min
        e = cv2.resize(q, (576, 1024), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 127.5 - 1
        a = rede.run(None, {rede.get_inputs()[0].name: e.transpose(2, 0, 1)[None]})[0][0, 0]
        alfas.append((np.clip((a - 0.05) / 0.9, 0, 1) * 255).astype(np.uint8))
    h, w = q.shape[:2]
    fps = cv2.VideoCapture(arq).get(cv2.CAP_PROP_FPS)
    vazio = cv2.resize(fundo(arq, alfas), (w, h), interpolation=cv2.INTER_CUBIC)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = x / w, y / h
    chao = suave((y - CHAO[0]) / (CHAO[1] - CHAO[0]))
    borda = (suave(x / MARGEM[0]) * suave((1 - x) / MARGEM[0]) * suave(y / MARGEM[1]) * suave((1 - y) / MARGEM[2]))[..., None]
    with tempfile.TemporaryDirectory() as tmp:
        som = os.path.join(tmp, "voz.wav")
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "voz_sala.py"), voz, som], check=True)
        cod = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                                "-i", som, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                                "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-g", "50",
                                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
        inteiro = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
        for q, a in no_ritmo(((q, inteiro(a)) for q, a in zip(quadros(arq), alfas)), fps, len(alfas) / fps):
            q = q.astype(np.float32)
            a = a.astype(np.float32)[..., None] / 255
            sombra = cv2.GaussianBlur(np.clip(q.mean(-1) / vazio.mean(-1) / 0.98, 0, 1), (0, 0), 4)
            sombra = (1 - (1 - sombra) * chao)[..., None]
            perto = cv2.GaussianBlur(cv2.dilate(a, np.ones((9, 9), np.uint8)), (0, 0), 2)[..., None]
            novo = GANHO * (q - (1 - a) * vazio) * perto + (1 - a) * 255 * sombra  # tira o creme da borda do recorte e põe branco
            novo = 255 - (255 - np.clip(novo, 0, 255)) * borda
            cod.stdin.write(np.round(novo).astype(np.uint8).tobytes())
        cod.stdin.close()
        assert cod.wait() == 0, "o ffmpeg falhou"
    for i, q in enumerate(quadros(saida)):  # nas bordas não pode sobrar nada: apareceria um retângulo na sala
        beira = np.concatenate([q[:4].ravel(), q[-4:].ravel(), q[:, :4].ravel(), q[:, -4:].ravel()])
        assert beira.min() > 238, f"borda visível no quadro {i}: {beira.min()}"
    print(f"{saida}: {i + 1} quadros, {os.path.getsize(saida) / 1e6:.1f} MB")


if __name__ == "__main__":
    main(*sys.argv[1:])
