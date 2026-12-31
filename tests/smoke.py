"""Teste de fumaça da página num Chromium headless (sem WebXR: roda na tela, olhando para a frente).

Uso: python3 tests/smoke.py [pasta_de_saida]
Sem internet para o CDN, aponte THREE_DIR para uma cópia local de three/build.
"""
import os, subprocess, sys, time
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = sys.argv[1] if len(sys.argv) > 1 else "."
THREE_DIR = os.environ.get("THREE_DIR")
FOTO = {c: os.path.join(SAIDA, f"smoke-{c}.png") for c in ("video1", "video2", "monovisao", "dominante_esq", "intro")}
# O decodificador do celular só aceita cor 4:2:0. O Chromium do teste aceita qualquer uma, e as cópias abaixo escondem
# o formato original: por isso ele é conferido no arquivo (em 30/12/2026, os 7 vídeos em 4:4:4 não abriram no S23).
for nome in sorted(os.listdir(os.path.join(RAIZ, "media"))):
    if nome.endswith(".mp4"):
        fmt = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=profile,pix_fmt", "-of",
                              "csv=p=0", os.path.join(RAIZ, "media", nome)], capture_output=True, text=True, check=True).stdout.strip()
        assert fmt == "Main,yuv420p", f"{nome}: {fmt}; o celular só decodifica Main,yuv420p"
# No SwiftShader cada quadro do vídeo em resolução cheia leva segundos: o teste usa cópias de 760 × 720 (mesmo campo).
for lente in ("catarata", "monofocal", "perto"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "3", "-i", os.path.join(RAIZ, "media", f"livraria-{lente}.mp4"),
                    "-vf", "scale=760:720", "-c:v", "libx264", "-preset", "veryfast", os.path.join(SAIDA, f"livraria-{lente}.mp4")],
                   check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "4", "-i", os.path.join(RAIZ, "media", "introducao.mp4"), "-vf", "scale=270:-2",
                "-c:v", "libx264", "-preset", "veryfast", os.path.join(SAIDA, "introducao.mp4")], check=True)

servidor = subprocess.Popen([sys.executable, "-m", "http.server", "8765"], cwd=RAIZ,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
erros = []


def pagina(nav, w, h, vigiar=True):
    p = nav.new_page(viewport={"width": w, "height": h})
    if vigiar:
        p.on("console", lambda m: m.type == "error" and erros.append(m.text))
        p.on("pageerror", lambda e: erros.append(str(e)))
    if THREE_DIR:
        p.route("https://cdn.jsdelivr.net/npm/three@*/build/*", lambda r: r.fulfill(
            path=os.path.join(THREE_DIR, r.request.url.rsplit("/", 1)[1]), content_type="text/javascript"))
    p.route("**/media/*.mp4", lambda r: r.fulfill(path=os.path.join(SAIDA, r.request.url.rsplit("/", 1)[1])))
    return p


try:
    with sync_playwright() as p:
        nav = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pag = pagina(nav, 1544, 720)
        pag.goto("http://localhost:8765/?s=20")  # no SwiftShader as fotos de tela com vídeo levam segundos
        for lente in ("edof", "bifocal", "trifocal", "torica"):  # sobram catarata, monofocal e monovisão
            pag.uncheck(f"#lentes input[value={lente}]")
        pag.click("#iniciar")
        assert "olho dominante" in pag.inner_text("#erro") and pag.is_visible("#inicio"), "sem o olho dominante não devia começar"
        pag.check("#dominante input[value=direito]")
        pag.click("#iniciar")
        pag.wait_for_selector("body[data-intro]", timeout=60000)  # a introdução vem antes das lentes e termina sozinha
        pag.wait_for_timeout(2200)
        pag.screenshot(path=FOTO["intro"])
        assert pag.get_attribute("body", "data-intro") is not None, "a foto da introdução saiu atrasada"
        for cap, fotos in (("Lente monofocal", ("video1", "video2")), ("Monovisão", ("monovisao",))):
            pag.wait_for_selector(f'body[data-capitulo="Na livraria · {cap}"]', timeout=90000)
            pag.wait_for_timeout(3300)  # a legenda some depois de 3 s
            for foto in fotos:  # duas fotos da mesma lente têm de diferir: o vídeo está tocando
                pag.screenshot(path=FOTO[foto])
                pag.wait_for_timeout(1500)
            assert pag.get_attribute("body", "data-capitulo") == f"Na livraria · {cap}", f"a foto de {cap} saiu atrasada"
        pag.wait_for_selector("#inicio:not([hidden])", timeout=60000)  # sem controle, no fim volta à tela inicial
        # Controle no modo GAME (falso, no lugar do Bluetooth): a tela inicial mostra o teste ao vivo; depois de Iniciar
        # vem o preparo, que só sai com o botão, e o menu: o joystick anda, o botão escolhe a lente.
        ctrl = pagina(nav, 800, 600)
        ctrl.add_init_script("""const b = Array.from({ length: 17 }, () => ({ pressed: false, value: 0 })), e = [0, 0];
            navigator.getGamepads = () => [{ id: 'teste', mapping: 'standard', connected: true, buttons: b, axes: e }];
            window.aperta = i => { b[i].pressed = true; setTimeout(() => { b[i].pressed = false; }, 500); };
            window.empurra = v => { e[1] = v; setTimeout(() => { e[1] = 0; }, 500); };""")
        ctrl.goto("http://localhost:8765/?s=2")
        for lente in ("edof", "bifocal", "trifocal", "torica"):
            ctrl.uncheck(f"#lentes input[value={lente}]")
        for acao, texto in (("", "toques: 0 · botão solto · joystick no centro"), ("aperta(0)", "toques: 1 · botão apertado"), ("empurra(-1)", "toques: 2 · botão solto · joystick ↑")):
            if acao:
                ctrl.wait_for_timeout(700)  # o comando anterior já soltou: sem isso, o texto esperado mal aparece
                ctrl.evaluate(acao)
            ctrl.wait_for_function(f"document.querySelector('#teste').textContent.includes('{texto}')", timeout=10000)
        ctrl.wait_for_timeout(1000)  # o joystick volta ao centro
        ctrl.check("#dominante input[value=esquerdo]")
        ctrl.click("#iniciar")
        ctrl.wait_for_selector("body[data-preparo]", timeout=30000)
        ctrl.wait_for_timeout(3000)
        ctrl.screenshot(path=os.path.join(SAIDA, "smoke-preparo.png"))  # para revisão visual da tela de preparo
        assert ctrl.get_attribute("body", "data-capitulo") is None, "a simulação começou sem o botão"
        vista = lambda: ctrl.evaluate("[document.body.dataset.menu ?? '', document.body.dataset.capitulo ?? '']")

        def aciona(acao, menu, capitulo):  # um comando do controle e o que tem de aparecer: linha do menu e lente à mostra
            ctrl.wait_for_timeout(700)  # o comando anterior já soltou
            ctrl.evaluate(acao)
            capitulo = capitulo and f"Na livraria · {capitulo}"
            try:
                ctrl.wait_for_function("([m, c]) => (document.body.dataset.menu ?? '') === m && (document.body.dataset.capitulo ?? '') === c",
                                       arg=[menu, capitulo], timeout=30000)
            except Exception:
                raise AssertionError(f"{acao}: esperado {[menu, capitulo]}, veio {vista()}")
        aciona("aperta(1)", "", "")                        # o botão do preparo leva à introdução, e outro botão a pula
        ctrl.wait_for_selector("body[data-intro]:not([data-preparo])", timeout=30000)
        aciona("aperta(0)", "Ver todas em sequência", "")
        assert ctrl.get_attribute("body", "data-intro") is None, "a introdução devia parar ao ser pulada"
        aciona("empurra(1)", "Com catarata", "")
        aciona("empurra(1)", "Lente monofocal", "")
        ctrl.wait_for_timeout(1000)
        ctrl.screenshot(path=os.path.join(SAIDA, "smoke-menu.png"))  # para revisão visual do menu
        som = lambda: ctrl.evaluate("[document.body.dataset.voz ?? '', document.body.dataset.ambiente ?? '']")
        AMBIENTE = "media/ambiente-livraria.mp3"
        assert som() == ["", ""], f"som antes da primeira lente: {som()}"
        # Toque repetido com a lente ainda carregando: não pode cancelar a escolha.
        presos = []
        segura = lambda r: presos.append(r)
        ctrl.route("**/media/livraria-monofocal.mp4", segura)
        for _ in range(2):
            ctrl.evaluate("aperta(0)")
            ctrl.wait_for_timeout(1000)
        assert presos and vista() == ["Lente monofocal", ""], f"carregando: {len(presos)} pedidos, {vista()}"
        ctrl.screenshot(path=os.path.join(SAIDA, "smoke-carregando.png"))  # para revisão visual do aviso
        ctrl.unroute("**/media/livraria-monofocal.mp4", segura)
        for r in presos:
            r.fulfill(path=os.path.join(SAIDA, "livraria-monofocal.mp4"))
        ctrl.wait_for_selector('body[data-capitulo="Na livraria · Lente monofocal"]:not([data-menu])', timeout=30000)
        ctrl.wait_for_selector(f'body[data-voz="media/voz-monofocal.mp3"][data-ambiente="{AMBIENTE}"]', timeout=5000)
        ctrl.wait_for_selector("body:not([data-voz])", timeout=15000)  # a fala tocou até o fim, uma vez só
        ctrl.wait_for_timeout(1000)
        assert som() == ["", AMBIENTE], f"depois da fala, só o ambiente: {som()}"
        assert vista() == ["", "Na livraria · Lente monofocal"], "a lente escolhida devia ficar até o próximo comando"
        aciona("empurra(1)", "", "Monovisão")              # troca de lente sem abrir o menu
        ctrl.wait_for_timeout(4000)
        assert som() == ["media/voz-monovisao.mp3", AMBIENTE], som()
        ctrl.screenshot(path=FOTO["dominante_esq"])        # dominante esquerdo: o olho à mostra (o esquerdo) vê longe
        aciona("empurra(1)", "", "Com catarata")           # depois da última, volta à primeira
        aciona("empurra(-1)", "", "Monovisão")
        aciona("aperta(0)", "Monovisão", "Monovisão")      # o menu abre na lente à mostra, com a cena atrás
        assert som() == ["", AMBIENTE], f"o menu devia calar a fala e manter o ambiente: {som()}"
        aciona("empurra(1)", "Ajustar o óculos", "Monovisão")
        aciona("aperta(0)", "", "")
        assert ctrl.get_attribute("body", "data-preparo") is not None, "'Ajustar o óculos' devia voltar ao preparo"
        assert som() == ["", ""], f"o preparo devia ficar em silêncio: {som()}"
        aciona("aperta(0)", "Ver todas em sequência", "")  # a introdução não se repete
        ctrl.evaluate("setTimeout(() => aperta(0), 700)")  # a sequência passa por todas e volta ao menu
        for cap in ("Com catarata", "Lente monofocal", "Monovisão"):
            ctrl.wait_for_selector(f'body[data-capitulo="Na livraria · {cap}"]:not([data-menu])', timeout=60000)
        ctrl.wait_for_selector('body[data-menu="Ver todas em sequência"]', timeout=60000)
        assert ctrl.is_hidden("#inicio"), "com controle, o fim devia voltar ao menu, não à tela inicial"
        aciona("empurra(-1)", "Finalizar", "Monovisão")    # a última linha fica a um passo para cima da primeira
        aciona("aperta(0)", "", "")
        assert ctrl.is_visible("#inicio"), "'Finalizar' devia voltar à tela inicial"
        assert som() == ["", ""], f"'Finalizar' devia calar tudo: {som()}"
        # Tempo de cada lente, sem o atalho ?s: 30 s na tela, a fala inteira e pelo menos 10 s de cena depois dela.
        ritmo = pagina(nav, 320, 240)
        ritmo.add_init_script("""window.marcas = {}; addEventListener('DOMContentLoaded', () => new MutationObserver(() => {
            for (const k of ['capitulo', 'voz']) if (k in document.body.dataset) marcas[k] ??= performance.now();
              else if (marcas[k]) marcas[k + 'Fim'] ??= performance.now(); }).observe(document.body, { attributes: true }));""")
        ritmo.goto("http://localhost:8765/")
        assert "30 s por lente" in ritmo.inner_text("#versao"), ritmo.inner_text("#versao")
        for lente in ("monofocal", "edof", "bifocal", "trifocal", "torica", "monovisao"):
            ritmo.uncheck(f"#lentes input[value={lente}]")
        ritmo.click("#iniciar")
        ritmo.wait_for_function("marcas.capituloFim", timeout=90000)
        m = {k: v / 1000 for k, v in ritmo.evaluate("marcas").items()}
        lente, fala, sobra = m["capituloFim"] - m["capitulo"], m["vozFim"] - m["voz"], m["capituloFim"] - m["vozFim"]
        assert 29.5 < lente < 32 and fala > 10 and sobra > 10, f"lente {lente:.1f} s, fala {fala:.1f} s, depois {sobra:.1f} s"
        assert "falhas de som: 0" in ritmo.inner_text("#versao"), ritmo.inner_text("#versao")
        ritmo.close()
        # Página antiga guardada no celular: recarrega uma vez ao saber da nova, e não fica em círculo se ela não vier.
        velha, cargas = pagina(nav, 320, 240), []
        def servir(r):
            novo = r.request.method == "HEAD"
            novo or cargas.append(1)
            r.fulfill(path=os.path.join(RAIZ, "index.html"), content_type="text/html",
                      headers={"last-modified": f"Thu, 31 Dec 2026 0{2 if novo else 1}:00:00 GMT"})
        velha.route("http://localhost:8765/", servir)
        velha.goto("http://localhost:8765/")
        velha.wait_for_timeout(3000)
        assert len(cargas) == 2, f"a página antiga devia recarregar uma vez só: {len(cargas)} cargas"
        velha.close()
        # Falha visível: sem as imagens, volta à tela inicial com o motivo escrito (no celular não há console).
        ruim = pagina(nav, 800, 600, vigiar=False)
        ruim.route("**/media/*", lambda r: r.fulfill(status=404, body="sem imagem"))
        ruim.goto("http://localhost:8765/?s=1")
        ruim.uncheck("#lentes input[value=monovisao]")
        assert ruim.is_hidden("#dominante"), "sem monovisão, o olho dominante não devia aparecer"
        ruim.click("#iniciar")
        ruim.wait_for_selector("#erro:not([hidden])", timeout=30000)
        assert "não carregou" in ruim.inner_text("#erro") and ruim.is_visible("#inicio"), ruim.inner_text("#erro")
        nav.close()
finally:
    servidor.terminate()

assert not erros, erros
img = {k: np.asarray(Image.open(v).convert("RGB"), np.int16) for k, v in FOTO.items()}


def vista_esperada(mp4, h, w, fov_v=75):
    """Projeta um quadro do vídeo (equirretangular parcial) numa câmera olhando para +x, como o app mostra fora do VR."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-frames:v", "1", mp4 + ".png"], check=True)
    src = np.asarray(Image.open(mp4 + ".png").convert("L"), np.float32)
    campo = np.pi * src.shape[1] / src.shape[0]
    t = np.tan(np.radians(fov_v / 2))
    v, u = np.mgrid[0:h, 0:w] + 0.5
    y, z = (1 - 2 * v / h) * t, (2 * u / w - 1) * t * w / h
    lon, lat = np.arctan2(z, 1), np.arctan2(y, np.hypot(1, z))
    col = ((lon / campo + 0.5) * src.shape[1]).astype(int).clip(0, src.shape[1] - 1)
    lin = ((0.5 - lat / np.pi) * src.shape[0]).astype(int).clip(0, src.shape[0] - 1)
    return src[lin, col]


# Frente no centro e sem espelhamento: a tela bate com a projeção esperada da imagem, e não com o espelho dela.
reduz = lambda a: np.asarray(Image.fromarray(a.astype(np.uint8)).resize((193, 90), Image.BOX), np.float32).ravel()
tela = reduz(img["video1"].mean(-1))
esperada = vista_esperada(os.path.join(SAIDA, "livraria-monofocal.mp4"), *img["video1"].shape[:2])
corr, corr_espelho = (np.corrcoef(tela, reduz(e))[0, 1] for e in (esperada, esperada[:, ::-1]))
assert corr > 0.9 and corr > corr_espelho + 0.2, f"vista da frente: correlação {corr:.2f}, espelhada {corr_espelho:.2f}"
# Fora do VR aparece o olho esquerdo; na monovisão ele é o de perto, então as estantes ao longe ficam borradas.
nitidez = lambda a: np.square(np.diff(a[200:330, 500:1050].mean(-1), axis=1)).mean()  # energia do gradiente cai com o borrão
assert nitidez(img["monovisao"]) < 0.8 * nitidez(img["video1"]), "monovisão: OE devia mostrar a imagem de perto"
# Com o esquerdo dominante, o mesmo olho passa a ver longe. A janela é outra (800 × 600): compara com a vista esperada dela.
esq = reduz(img["dominante_esq"].mean(-1))
longe, perto = (np.abs(esq - reduz(vista_esperada(os.path.join(SAIDA, f"livraria-{k}.mp4"), 600, 800))).mean() for k in ("monofocal", "perto"))
assert longe < perto, f"dominante esquerdo devia ver longe: diferença {longe:.2f} para longe, {perto:.2f} para perto"
# Introdução: sala clara e lisa nos cantos, sem ofuscar (abaixo do branco), e o terno escuro no meio.
sala = img["intro"].mean(-1)
cantos = [sala[y, x] for y in (40, 360, 680) for x in (40, 1500)]
assert 180 < min(cantos) and max(cantos) < 240 and sala[330:460, 740:805].min() < 90, f"introdução: cantos {cantos}, meio {sala[330:460, 740:805].min():.0f}"
faixa = img["intro"][240:340].mean(0)  # acima da cabeça: do lado de fora ao lado de dentro do vídeo, por canal
assert np.abs(faixa[560:600].mean(0) - faixa[640:700].mean(0)).max() < 1.5, "introdução: o retângulo do vídeo aparece na sala"
assert np.abs(img["video1"] - img["video2"]).mean() > 0.1, "o vídeo não está tocando"
print("smoke ok")
