"""Gera um vídeo por lente a partir de um trecho da Insta360 X6 (só a lente da frente, sem costura).

Uso: python3 tools/video.py <trecho.mp4> <início_s> [duração_s=10] [folha.jpg]
Grava media/livraria-{lente}.mp4 (190° × 180°, 3800 × 3600, HEVC) e a folha de contato do quadro do meio.

A distância de cada pixel vem do Depth Anything V2 (ONNX, CPU), quadro a quadro. O modelo dá a profundidade
relativa; as três referências medidas na gravação a convertem em vergência (dioptrias), e uma mediana no
tempo tira a tremulação. A óptica é a mesma do bake.py (tools/lentes.py), aplicada por faixas de vergência.
"""
import os, shutil, sys, subprocess, tempfile, time, urllib.request
import numpy as np
import cv2
import onnxruntime as ort
import bake
import livraria
from lentes import LENTES, PUPILA_MM

# Lente da frente da X6 (projeção equidistante), calibrada em 01/11/2026 pela sobreposição com a lente de trás.
F_PX_GRAU, CENTRO, LADO = 19.75, (1919.0, 1919.9), 3840
CAMPO, W, H = 190, 3800, 3600   # 20 px/grau, a resolução da própria lente; passa do teto do H.264, por isso HEVC
PX_GRAU = W / CAMPO
FPS = "30000/1001"
MODELO = os.path.join(bake.CACHE, "modelos", "da2-small.onnx")  # ponytail: o small; o base tem bordas melhores e custa 2,5x
URL_MODELO = "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx"

# Referências do trecho da livraria (caixas x0, y0, x1, y1 num quadro de 3040 × 2880) e vergências (D), nos papéis que
# o Dr. Henrique deu a cada objeto (29/12/2026): estantes do fundo = longe, computador = intermediário da tabela (67 cm;
# medido pelo tamanho na imagem, ~60 cm), celular = perto do app (40 cm). O celular estava a ~25 cm, mas nada fica mais
# perto que 2,5 D: assim as lentes de perto o mostram nítido (mesma regra do livro, de 01/11/2026).
REF_W, REF_H = 3040, 2880
REFS = [([(1344, 1296, 2040, 1440)], 0.05),
        ([(1240, 1640, 1700, 1910)], 1.5),
        ([(750, 2070, 1090, 2400)], 2.5)]
FAIXAS = np.float32([0.0, 0.75, 1.5, 2.5])  # centros das faixas de vergência (D): a 3ª é o computador, a última é o celular
REGIOES = {r: (x * W // REF_W, y * H // REF_H)  # centros dos recortes da folha de contato
           for r, (x, y) in {"longe": (1690, 1440), "intermediário": (1400, 1760), "perto": (940, 2170)}.items()}


def mapas():
    """Quadro olho-de-peixe -> equirretangular parcial: centro = frente, +x à direita, +y para cima."""
    lon = ((np.arange(W) + 0.5) / W - 0.5) * np.radians(CAMPO)
    lat = (0.5 - (np.arange(H) + 0.5) / H) * np.pi
    lon, lat = np.meshgrid(lon, lat)
    dx, dy, dz = np.cos(lat) * np.cos(lon), np.sin(lat), np.cos(lat) * np.sin(lon)
    th = np.degrees(np.arccos(np.clip(dx, -1, 1)))
    s = np.sqrt(np.maximum(1 - dx * dx, 1e-12))
    return (CENTRO[0] + F_PX_GRAU * th * dz / s).astype(np.float32), (CENTRO[1] - F_PX_GRAU * th * dy / s).astype(np.float32)


def quadros(trecho, inicio, n):
    """Quadros RGB 8 bits da lente da frente (fluxo 0), já em equirretangular."""
    mx, my = mapas()
    cmd = ["ffmpeg", "-v", "error", "-threads", "1", "-ss", str(inicio), "-i", trecho, "-map", "0:0", "-frames:v", str(n),
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=LADO * LADO * 3) as p:
        for _ in range(n):
            buf = p.stdout.read(LADO * LADO * 3)
            if len(buf) < LADO * LADO * 3:
                return
            yield cv2.remap(np.frombuffer(buf, np.uint8).reshape(LADO, LADO, 3), mx, my, cv2.INTER_CUBIC)


def vergencia(sessao, rgb):
    """Profundidade relativa do Depth Anything V2 convertida em vergência pelas referências (interpolação linear)."""
    h, w = 518, int(round(518 * W / H / 14)) * 14
    x = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - (0.485, 0.456, 0.406)) / (0.229, 0.224, 0.225)).transpose(2, 0, 1)[None].astype(np.float32)
    disp = sessao.run(None, {sessao.get_inputs()[0].name: x})[0].reshape(h, w)
    ref = [float(np.median(np.concatenate([disp[y0 * h // REF_H:y1 * h // REF_H, x0 * w // REF_W:x1 * w // REF_W].ravel()
                                           for x0, y0, x1, y1 in caixas]))) for caixas, _ in REFS]
    assert ref[0] < ref[1] < ref[2], f"referências fora de ordem na profundidade estimada: {ref}"
    return np.interp(disp, ref, [v for _, v in REFS]).astype(np.float32)  # além das pontas, fica no valor da ponta


def nucleos():
    """Borrão de cada lente em cada faixa, por escala (1, 2 ou 4): componente de borrão grande dispensa resolução, e o
    componente nítido de uma multifocal fica na escala 1. Cada núcleo já vem pesado pela fração da luz.
    Lente seletiva (lentes.py): onde uma das imagens está em foco, só ela conta."""
    out = {}
    for nome, lente in LENTES.items():
        for i, v in enumerate(FAIXAS):
            borrao = lambda c: bake.psf({**lente, "componentes": [(*c[:2], 1.0)]}, v, PUPILA_MM["dia"], PX_GRAU)
            comps = lente["componentes"]
            if lente.get("seletiva"):
                foco = [c for c in comps if borrao(c) is None]
                comps = [(*c[:2], 1 / len(foco)) for c in foco] or comps
            grupos = {}
            for c in comps:
                k = borrao(c)
                grupos.setdefault(1 if k is None or k.shape[0] < 7 else 2 if k.shape[0] < 11 else 4, []).append(c)
            out[nome, i] = []
            for esc, g in grupos.items():
                k = bake.psf({**lente, "componentes": g}, v, PUPILA_MM["dia"], PX_GRAU / esc)
                out[nome, i].append((esc, np.float32([[sum(c[2] for c in g)]]) if k is None else k))
    for nome in ("multifocal", "perto"):  # decisão de 29/12/2026: as duas leem o computador e o celular nítidos
        for i in (2, 3):
            assert [(e, k.tolist()) for e, k in out[nome, i]] == [(1, [[1.0]])], f"{nome}: borrado a {FAIXAS[i]} D"
    nitida = [[(e, k.tolist()) for e, k in out["bifocal", i]] == [(1, [[1.0]])] for i in range(len(FAIXAS))]
    assert nitida == [True, False, False, True], f"bifocal: nítida só longe e no celular, veio {nitida}"
    return out


def lentes_do_quadro(rgb8, v, nuc, lut, grupo):
    """Soma normalizada das faixas borradas (preenche o que o objeto da frente escondia). Gera (lente, rgb linear), uma por vez.
    Cada escala acumula à parte e só amplia no fim: ampliar é linear, então uma ampliação por lente basta."""
    rgb = lut[rgb8]
    k = np.clip(np.searchsorted(FAIXAS, v) - 1, 0, len(FAIXAS) - 2).astype(np.int8)
    f = np.clip((v - FAIXAS[k]) / (FAIXAS[k + 1] - FAIXAS[k]), 0, 1)
    soma = {}
    for i in range(len(FAIXAS)):
        peso = np.where(k == i, 1 - f, 0) + np.where(k + 1 == i, f, 0)
        if peso.max() == 0:
            continue
        c1 = np.empty((H, W, 4), np.float32)
        np.multiply(rgb, peso[..., None], out=c1[..., :3])
        c1[..., 3] = peso
        camada = {1: c1}
        for n in grupo:
            for esc, nk in nuc[n, i]:
                if esc not in camada:
                    camada[esc] = cv2.resize(camada[1], (W // esc, H // esc), interpolation=cv2.INTER_AREA)
                b = cv2.filter2D(camada[esc], -1, nk, borderType=cv2.BORDER_REFLECT)
                if (n, esc) in soma:
                    soma[n, esc] += b
                else:
                    soma[n, esc] = b
    for n in grupo:
        s = sum(soma.pop((n, e)) if e == 1 else cv2.resize(soma.pop((n, e)), (W, H), interpolation=cv2.INTER_LINEAR)
                for e in (1, 2, 4) if (n, e) in soma)
        yield n, bake.catarata(s[..., :3] / np.maximum(s[..., 3:], 1e-4), LENTES[n], PX_GRAU)


# Saída: linear -> sRGB 8 bits por tabela (o vídeo de origem já é SDR, sem curva ACES), com o degradê das bordas.
SAIDA = np.round(255 * np.where(np.linspace(0, 1, 4096) <= 0.0031308, 12.92 * np.linspace(0, 1, 4096),
                                1.055 * np.linspace(0, 1, 4096) ** (1 / 2.4) - 0.055)).astype(np.uint8)
FADE4095 = (bake.degrade(np.ones((1, W, 1), np.float32), CAMPO) * 4095).astype(np.float32)


def oito_bits(img):
    x = img * FADE4095
    np.clip(x, 0, 4095, out=x)
    return SAIDA[x.astype(np.uint16)]


def recortes(img):
    return {r: img[y - 150:y + 150, x - 200:x + 200].copy() for r, (x, y) in REGIOES.items()}


def comprimir(entrada, saida, n=300):
    """HEVC final em laço: o app repete o vídeo enquanto o paciente olha, então o fim se funde no começo, sem salto.
    Os quadros 15 a 29 entram por cima dos 15 últimos, e o vídeo abre no 30: é o par em que a mão mais coincide
    (rastreio de 29/12/2026). De 300 quadros saem 270 (9 s).
    O pix_fmt é obrigatório: o xfade trabalha em 4:4:4, que o celular não decodifica."""
    d = 15 * 1001 / 30000
    fc = (f"[0:v]trim=start_frame=30:end_frame={n},setpts=PTS-STARTPTS,settb=1/30000[x];"
          "[1:v]trim=start_frame=15:end_frame=30,setpts=PTS-STARTPTS,settb=1/30000[y];"
          f"[x][y]xfade=duration={d}:offset={(n - 45) * 1001 / 30000}[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *entrada, *entrada, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx265",
                    "-preset", "fast", "-crf", "24", "-pix_fmt", "yuv420p", "-tag:v", "hvc1", "-x265-params", "log-level=error",
                    "-movflags", "+faststart", saida], check=True)


def rascunho(arq):
    """Gravação quase sem perda e com pouca memória (várias ao mesmo tempo); a compressão final vem depois, uma lente por vez."""
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", FPS, "-i", "-",
           "-c:v", "libx264", "-preset", "ultrafast", "-crf", "8", "-x264-params", "threads=1", "-pix_fmt", "yuv420p", arq]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


LUT = (np.where(np.arange(256) / 255 <= 0.04045, np.arange(256) / 255 / 12.92,
                ((np.arange(256) / 255 + 0.055) / 1.055) ** 2.4)).astype(np.float32)


if __name__ == "__main__":
    trecho, inicio = sys.argv[1], float(sys.argv[2])
    n = int(round(float(sys.argv[3] if len(sys.argv) > 3 else 10) * 30000 / 1001))
    folha = sys.argv[4] if len(sys.argv) > 4 else os.path.join(tempfile.gettempdir(), "folha-video.jpg")
    if not os.path.exists(MODELO):
        os.makedirs(os.path.dirname(MODELO), exist_ok=True)
        urllib.request.urlretrieve(URL_MODELO, MODELO)
    nuc = nucleos()
    sessao = ort.InferenceSession(MODELO, providers=["CPUExecutionProvider"])
    t0 = time.time()
    preparo = livraria.Preparo(livraria.rastrear(quadros(trecho, inicio, n)))
    preparados = lambda: (preparo(i, q) for i, q in enumerate(quadros(trecho, inicio, n)))
    vs = np.stack([vergencia(sessao, q) for q in preparados()])   # 1ª passada: profundidade
    n = len(vs)
    vs = np.stack([preparo.perto(i, np.median(vs[max(0, i - 2):i + 3], 0), FAIXAS[-1]) for i in range(n)])  # mediana de 5 quadros no tempo
    print(f"profundidade de {n} quadros em {time.time() - t0:.0f} s", flush=True)
    del sessao
    pasta = tempfile.mkdtemp(prefix="lensvr-")
    np.save(os.path.join(pasta, "vs.npy"), vs)
    vs = np.load(os.path.join(pasta, "vs.npy"), mmap_mode="r")                    # a profundidade fica em disco
    nomes, meio = list(LENTES), {}
    for grupo in (nomes[i:i + 3] for i in range(0, len(nomes), 3)):               # 2ª passada: óptica, 3 lentes por vez
        enc = {nm: rascunho(os.path.join(pasta, f"{nm}.mkv")) for nm in grupo}    # (todas juntas não cabem na memória)
        for i, q in enumerate(preparados()):
            if i == n // 2 and not meio:
                meio["original"] = recortes(oito_bits(LUT[q]))                    # quadro do meio, para a folha de contato
            for nm, img in lentes_do_quadro(q, cv2.resize(vs[i], (W, H), interpolation=cv2.INTER_LINEAR), nuc, LUT, grupo):
                b = oito_bits(img)
                enc[nm].stdin.write(b.tobytes())
                if i == n // 2:
                    meio[nm] = recortes(b)
            if i % 20 == 0:
                print(f"{grupo[0]} e cia.: quadro {i} em {time.time() - t0:.0f} s", flush=True)
        for p in enc.values():
            p.stdin.close()
            assert p.wait() == 0, "ffmpeg falhou"
    for nm in nomes:                                                              # compressão final, uma lente por vez
        comprimir(["-i", os.path.join(pasta, f"{nm}.mkv")], os.path.join(bake.RAIZ, "media", f"livraria-{nm}.mp4"), n)
    shutil.rmtree(pasta)
    bake.folha_de_contato({"vídeo": meio}, folha)
    print(f"pronto em {time.time() - t0:.0f} s; folha de contato: {folha}")
