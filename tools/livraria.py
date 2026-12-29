"""Cenário da livraria: prepara cada quadro da X6 antes da óptica (chamado por tools/video.py).

- Tela do celular: o texto gravado saiu fora do foco da câmera (~25 cm), então a tela é trocada por uma nítida, que
  acompanha a mão. O rastreio segue o texto original, quadro a quadro, contra um quadro-chave.
- Rosto da pessoa sentada ao fundo, à esquerda: desfocado, porque o site é público.
Trecho: trecho_livraria_78-91s.mp4, a partir de 2,0 s (1:20 do original), 10 s.
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTE = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
W, H, PX = 3800, 3600, 20.0                      # quadro do video.py
LON, LAT, CAMPO, N = -0.62, -0.76, 60, 1500      # vista plana em torno do celular: nela as bordas dele são retas
CHAVE = 5.0                                      # segundos após o início; os cantos abaixo são deste quadro
CANTOS = np.float32([(578, 466), (955, 497), (822, 1436), (414, 1388)])
TEXTO = np.int32([(560, 610), (935, 640), (815, 1430), (425, 1385)])  # sem o topo, onde a notificação aparece e some
AREA = (2100, 3400, 300, 1700)                   # y0, y1, x0, x1 do quadro onde o celular passa
ROSTO = ((660, 1790), (66, 80))                  # centro e semieixos (px do quadro)
TW, TH = 1080, 2520

F = N / 2 / np.tan(np.radians(CAMPO / 2))
C = np.array([np.cos(LAT) * np.cos(LON), np.sin(LAT), np.cos(LAT) * np.sin(LON)])
R = np.array([-np.sin(LON), 0, np.cos(LON)])
U = np.cross(R, C)
U = U if U[1] > 0 else -U


def mapa_vista():
    """Para cada pixel da vista plana, a posição no quadro equirretangular."""
    x, y = np.meshgrid(np.arange(N) + 0.5 - N / 2, N / 2 - np.arange(N) - 0.5)
    d = C * F + x[..., None] * R + y[..., None] * U
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    lon, lat = np.degrees(np.arctan2(d[..., 2], d[..., 0])), np.degrees(np.arcsin(d[..., 1]))
    return (lon * PX + W / 2 - 0.5).astype(np.float32), (H / 2 - lat * PX - 0.5).astype(np.float32)


def na_vista(x, y):
    """Posição na vista plana de pixels do quadro equirretangular."""
    lon, lat = np.radians((x + 0.5 - W / 2) / PX), np.radians((H / 2 - y - 0.5) / PX)
    d = np.stack([np.cos(lat) * np.cos(lon), np.sin(lat), np.cos(lat) * np.sin(lon)], -1)
    k = d @ C
    return np.stack([F * (d @ R) / k + N / 2 - 0.5, N / 2 - 0.5 - F * (d @ U) / k], -1).astype(np.float32)


def tela():
    """Tela nova (RGB), com letras do maior ao menor tamanho."""
    im = Image.new("RGB", (TW, TH), (238, 240, 242))
    d = ImageDraw.Draw(im)

    def t(y, s, tam, negrito=True):
        fonte = lambda k: ImageFont.truetype(FONTE % ("Bold" if negrito else "Regular"), k)
        tam = min(tam, int(100 * (TW - 200) / fonte(100).getlength(s)))  # nunca passa da largura
        d.text((100, y), s, font=fonte(tam), fill=(20, 24, 30))
    t(80, "10:30", 60)
    y = 230
    for tam, negrito, linhas in [
            (170, True, ["Bom dia!"]), (108, True, ["O livro que você", "pediu já chegou."]),
            (80, True, ["Retire na livraria até", "sábado, às 20 horas."]), (64, True, ["Procure o balcão do café,", "ao lado da escada."]),
            (50, False, ["Se preferir, enviamos para", "a sua casa sem custo."]),
            (40, False, ["Esta mensagem é automática. Para falar", "com um atendente, responda aqui."])]:
        for s in linhas:
            t(y, s, tam, negrito)
            y += int(tam * 1.3)
        y += int(tam * 0.6)
    d.rounded_rectangle([100, 2180, 980, 2360], 60, fill=(47, 128, 237))
    d.text((540, 2270), "Combinado!", font=ImageFont.truetype(FONTE % "Bold", 90), fill=(255, 255, 255), anchor="mm")
    return np.asarray(im)


def rastrear(quadros, fps=30000 / 1001):
    """Cantos da tela em cada quadro, na vista plana: (n, 4, 2)."""
    mx, my = mapa_vista()
    v = np.stack([cv2.remap(cv2.cvtColor(q, cv2.COLOR_RGB2GRAY), mx, my, cv2.INTER_LINEAR) for q in quadros])
    k = min(len(v) - 1, round(CHAVE * fps))
    m = np.zeros_like(v[k])
    cv2.fillPoly(m, [TEXTO], 255)
    p = cv2.goodFeaturesToTrack(v[k], 600, 0.02, 7, mask=m, blockSize=7).reshape(-1, 2)
    hs = {k: np.eye(3)}
    for passo in (1, -1):
        h, i = np.eye(3), k + passo
        while 0 <= i < len(v):  # alinha pelo quadro vizinho e mede contra o quadro-chave: o erro não se acumula
            w = cv2.warpPerspective(v[i], h, (N, N), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
            p2, ok, _ = cv2.calcOpticalFlowPyrLK(v[k], w, p, None, winSize=(31, 31), maxLevel=2)
            ok = ok.ravel() > 0
            d, firmes = cv2.findHomography(p[ok], p2[ok], cv2.RANSAC, 1.5)
            assert firmes.sum() > 0.8 * len(p), f"rastreio do celular perdido no quadro {i}: {firmes.sum()} de {len(p)} pontos"
            h = h @ d
            hs[i] = h = h / h[2, 2]
            i += passo
    return np.stack([cv2.perspectiveTransform(CANTOS[None], hs[i])[0] for i in range(len(v))])


class Preparo:
    def __init__(self, cantos):
        self.cantos = cantos
        y0, y1, x0, x1 = AREA
        self.p = na_vista(*np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)))
        reducao = np.linalg.norm(CANTOS[1] - CANTOS[0]) / TW * PX * 57.3 / F      # px da tela -> px do quadro
        self.tela = cv2.GaussianBlur(tela(), (0, 0), 0.45 / reducao)              # anti-serrilhado
        m = np.zeros((TH, TW), np.float32)
        cv2.rectangle(m, (25, 25), (TW - 25, TH - 25), 1, -1)
        self.mascara = cv2.GaussianBlur(m, (0, 0), 6)
        (cx, cy), (a, b) = ROSTO
        m = np.zeros((4 * b, 4 * a, 1), np.float32)
        cv2.ellipse(m, (2 * a, 2 * b), (a, b), 0, 0, 360, 1, -1)
        self.rosto = (slice(cy - 2 * b, cy + 2 * b), slice(cx - 2 * a, cx + 2 * a)), cv2.GaussianBlur(m, (0, 0), 8)[..., None]

    def __call__(self, i, q):
        q = q.copy()
        rec, m = self.rosto
        q[rec] = (q[rec] * (1 - m) + cv2.GaussianBlur(q[rec], (0, 0), 14) * m).astype(np.uint8)
        y0, y1, x0, x1 = AREA
        h = cv2.getPerspectiveTransform(self.cantos[i], np.float32([[0, 0], [TW, 0], [TW, TH], [0, TH]]))
        uv = cv2.perspectiveTransform(self.p.reshape(-1, 1, 2), h).reshape(self.p.shape)
        t = cv2.remap(self.tela, uv[..., 0], uv[..., 1], cv2.INTER_LINEAR)
        a = cv2.remap(self.mascara, uv[..., 0], uv[..., 1], cv2.INTER_LINEAR)[..., None]
        q[y0:y1, x0:x1] = (q[y0:y1, x0:x1] * (1 - a) + t * a).astype(np.uint8)
        return q

    def perto(self, i, v, vergencia):
        """O aparelho inteiro na mesma distância (o modelo de profundidade o inclina e deixa o topo macio)."""
        esc = v.shape[1] / W
        c = self.cantos[i]
        c = c.mean(0) + (c - c.mean(0)) * (1.06, 1.03)                            # inclui a borda do aparelho
        borda = np.concatenate([np.linspace(c[k], c[(k + 1) % 4], 20) for k in range(4)])
        x, y = borda[:, 0] + 0.5 - N / 2, N / 2 - borda[:, 1] - 0.5
        d = C * F + x[:, None] * R + y[:, None] * U
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        lon, lat = np.degrees(np.arctan2(d[:, 2], d[:, 0])), np.degrees(np.arcsin(d[:, 1]))
        cv2.fillPoly(v, [np.int32(np.stack([lon * PX + W / 2, H / 2 - lat * PX], 1) * esc)], float(vergencia))
        return v
