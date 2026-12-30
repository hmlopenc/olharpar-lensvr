"""Completa o sapato que o Seedance deixou sair pela base do quadro: aumenta a tela para baixo e continua o sapato.

Uso: python3 tools/sapato.py <original.mp4> <completo.mp4>   (depois, tools/introducao.py com o completo)
O sapato vem do último quadro em que aparece inteiro e segue o cadarço, quadro a quadro. As medidas abaixo são do
introducao_video_v003 em 480 x 854 e crescem com a resolução. Precisa de numpy e opencv-python-headless. Leva ~10 s; em 4K, alguns minutos.
"""
import subprocess, sys
import cv2
import numpy as np
from introducao import quadros

INTEIRO = 337                       # quadro com o sapato inteiro; ele começa a sair 4 quadros depois
CADARCO = (270, 322, 782, 806)      # x e y do cadarço nesse quadro: o que se rastreia
SAPATO = (262, 346, 770)            # x e topo do sapato nesse quadro
CRESCE = 80                         # linhas a mais na base


def couro(q):  # marrom ou escuro; o chão é cinza-claro
    return (q[..., 2].astype(int) - q[..., 0] > 22) | (q.mean(-1) < 95)


def solas(tela, h, e, livre):
    """A sola encosta na última linha e termina reta: arredonda a ponta em poucas linhas abaixo dela."""
    linha = (tela[h - round(2 * e)].mean(-1) < 125) & livre
    n, rot, st, _ = cv2.connectedComponentsWithStats(linha.astype(np.uint8)[None])
    for x, _, larg, _, _ in st[1:]:
        if larg < 6 * e:
            continue
        a, alto = np.zeros(tela.shape[:2], np.float32), 3 * e
        cv2.ellipse(a, (round((x + larg / 2) * 16), round((h - 2 * e) * 16)), (round(larg * 8), round(alto * 16)), 0, 0, 180, 1, -1, cv2.LINE_AA, 4)
        a[:h - round(2 * e)] = 0
        a = cv2.GaussianBlur(a, (0, 0), 0.6 * e) * (np.arange(len(a)) >= h - round(2 * e))[:, None]
        tela = tela * (1 - a[..., None]) + np.float32([28, 30, 38]) * a[..., None]
    return tela


def main(arq, saida):  # duas passadas, sem guardar o vídeo na memória: em 4K seriam 11 GB
    r = None
    for i, q in enumerate(quadros(arq)):
        if r is None:
            h, w = q.shape[:2]
            e = h / 854
            r = min(e, 2)   # o rastreio usa no máximo o dobro das medidas de base
            peq = lambda q, x0, x1, y0, y1: cv2.resize(q[round(y0 * e):round(y1 * e), round(x0 * e):round(x1 * e)],
                                                       (round((x1 - x0) * r), round((y1 - y0) * r)), interpolation=cv2.INTER_AREA)
            (x0, x1, y0, y1), passo = CADARCO, []
        if i == INTEIRO:
            ref, alvo = q, peq(q, *CADARCO)
        if i >= INTEIRO + 4:
            jan = peq(q, x0 - 20, x1 + 30, y0 - 20, 854)
            def nota(s):
                c = cv2.matchTemplate(jan, cv2.resize(alvo, None, fx=s, fy=s), cv2.TM_CCOEFF_NORMED)
                _, v, _, p = cv2.minMaxLoc(c)
                return v, s, (p[0] / r - 20) * e, (p[1] / r - 20) * e
            passo.append(max(nota(s) for s in np.arange(0.92, 1.021, 0.02)))
    passo = np.array(passo)
    assert passo[:, 0].min() > 0.8, f"perdi o cadarço: {passo[:, 0].min():.2f}"
    # caminho do cadarço: tamanho e posição, alisados
    liso = np.stack([np.convolve(np.pad(c, 4, "edge"), np.hanning(11)[1:-1] / np.hanning(11).sum(), "valid") for c in passo[:, 1:].T], 1)
    x0, y0, mais = x0 * e, y0 * e, 2 * round(CRESCE * e / 2)
    ref = solas(np.concatenate([ref, np.repeat(ref[-1:] * 0 + 200, mais, 0)]).astype(np.float32), h, e, np.ones(w, bool)).astype(np.uint8)
    m = couro(ref)
    m[:round(SAPATO[2] * e)] = m[:, :round(SAPATO[0] * e)] = m[:, round(SAPATO[1] * e):] = False
    n, rot, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    m = cv2.morphologyEx((rot == 1 + st[1:, 4].argmax()).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((round(5 * e) | 1,) * 2, np.uint8))
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.7 * e)
    cod = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h + mais}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "8", "-preset", "fast", "-pix_fmt", "yuv420p", saida], stdin=subprocess.PIPE)
    xs = np.arange(w)
    for i, q in enumerate(quadros(arq)):
        base = q[h - round(3 * e):].astype(np.float32).mean(0)  # o chão novo repete a última linha, sem os sapatos
        pe = cv2.dilate(couro(q[h - round(6 * e):]).any(0).astype(np.uint8)[None], np.ones((1, round(9 * e) | 1), np.uint8))[0] > 0
        for c in range(3):
            base[:, c] = np.interp(xs, xs[~pe], base[~pe, c])
        base = cv2.GaussianBlur(base[None], (0, 0), 4 * e)[0]
        claro = np.broadcast_to(np.percentile(base, 85, 0), base.shape)  # e clareia para baixo, senão a sombra viraria uma faixa
        k = np.clip(np.arange(mais) / (45 * e), 0, 1)[:, None, None]
        tela = np.concatenate([q.astype(np.float32), base[None] * (1 - k) + np.maximum(base, claro)[None] * k])
        j = i - INTEIRO - 4
        tela = solas(tela, h, e, xs < x0 - round(30 * e) if j >= 0 else xs >= 0)
        if j >= 0:
            s, dx, dy = liso[j]
            M = np.float32([[s, 0, x0 + dx - s * x0], [0, s, y0 + dy - s * y0]])
            pos = lambda im: cv2.warpAffine(im, M, (w, h + mais), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
            a = np.clip(pos(m), 0, 1)
            a *= np.clip((np.arange(h + mais) - (h - 4 * e)) / (4 * e), 0, 1)[:, None]  # só abaixo do que o vídeo já tem
            cor = cv2.warpAffine(ref, M, (w, h + mais), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            tela = tela * (1 - a[..., None]) + cor * a[..., None]
        cod.stdin.write(np.clip(np.round(tela), 0, 255).astype(np.uint8).tobytes())
    cod.stdin.close()
    assert cod.wait() == 0, "o ffmpeg falhou"
    print(f"{saida}: {i + 1} quadros, {w}x{h + mais}; o sapato desceu {liso[-1, 2]:.0f} linhas")


if __name__ == "__main__":
    main(*sys.argv[1:])
