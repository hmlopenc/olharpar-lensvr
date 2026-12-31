"""Escuta as 8 falas como o app as toca e confere se nenhuma palavra se perde: grava o som do app e o transcreve.

Uso: THREE_DIR=<three/build> python3 tests/fala.py <pasta com livraria-*.mp4 e introducao.mp4 reduzidos, em H.264> [modelo do Whisper]
Precisa de faster-whisper; na primeira vez, baixa o modelo (HF_HUB_DISABLE_XET=1 na nuvem). ~3 min. O computador não
reproduz a carga do celular: a falha de reprodução aparece na tela inicial do aparelho ("falhas de som").
"""
import base64, difflib, os, re, subprocess, sys, time, unicodedata
import numpy as np
from faster_whisper import WhisperModel
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEOS, MODELO = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "large-v3-turbo"
TEXTOS = {  # do Henrique, 29/12/2026
    "Com catarata": "Com a catarata, a visão fica embaçada e amarelada. Olhe o fundo, o computador e o celular na sua mão: nada fica nítido.",
    "Lente monofocal": "A lente monofocal dá boa visão de longe, como nas estantes ao fundo. Para o computador e o celular, você ainda vai precisar de óculos.",
    "Lente EDOF": "A lente EDOF, de foco estendido, vai de longe até o computador. No celular, as letras pequenas podem pedir óculos.",
    "Multifocal Bifocal": "A Multifocal Bifocal é boa para longe e para perto: o fundo e o celular. O computador fica menos nítido.",
    "Multifocal Trifocal": "A Multifocal Trifocal é boa para longe, para o computador e para o celular. Mas existem pontos negativos que falaremos logo mais.",
    "Astigmatismo sem correção": "Este é o astigmatismo sem correção: tudo fica borrado, até o que está longe. Uma lente comum não corrige isso.",
    "Lente tórica": "A lente tórica corrige o astigmatismo, reduzindo o efeito borrado e melhorando a nitidez da imagem.",
    "Monovisão": "Na monovisão, o olho dominante vê longe, e o outro vê o computador e o celular. O cérebro junta as duas imagens, entregando uma visão única.",
}
# Controle falso para andar pelo menu, e uma derivação na saída de som: tudo o que o app manda ao alto-falante é gravado.
ESPIA = """const b = Array.from({ length: 17 }, () => ({ pressed: false })), e = [0, 0];
navigator.getGamepads = () => [{ id: 'teste', mapping: 'standard', connected: true, buttons: b, axes: e }];
window.aperta = () => { b[0].pressed = true; setTimeout(() => { b[0].pressed = false; }, 300); };
window.desce = () => { e[1] = 1; setTimeout(() => { e[1] = 0; }, 300); };
const liga = AudioNode.prototype.connect;
AudioNode.prototype.connect = function (d, ...r) {
  if (d instanceof AudioDestinationNode) { d.context.fita ??= d.context.createMediaStreamDestination(); window.fita = d.context.fita; liga.call(this, d.context.fita); }
  return liga.call(this, d, ...r);
};
window.gravar = () => { const p = []; window.rec = new MediaRecorder(fita.stream, { audioBitsPerSecond: 192000 }); rec.ondataavailable = x => p.push(x.data);
  window.pronto = new Promise(ok => { rec.onstop = async () => { const f = new FileReader(); f.onload = () => ok(f.result.split(',')[1]); f.readAsDataURL(new Blob(p)); }; }); rec.start(); };"""
limpo = lambda t: re.findall(r"[a-z0-9]+", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode())

srv = subprocess.Popen([sys.executable, "-m", "http.server", "8766"], cwd=RAIZ, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
fitas = {}
try:
    with sync_playwright() as p:
        nav = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pag = nav.new_page(viewport={"width": 320, "height": 240})
        pag.add_init_script(ESPIA)
        if os.environ.get("THREE_DIR"):
            pag.route("https://cdn.jsdelivr.net/npm/three@*/build/*", lambda r: r.fulfill(
                path=os.path.join(os.environ["THREE_DIR"], r.request.url.rsplit("/", 1)[1]), content_type="text/javascript"))
        pag.route("**/media/*.mp4", lambda r: r.fulfill(path=os.path.join(VIDEOS, r.request.url.rsplit("/", 1)[1])))
        pag.goto("http://localhost:8766/")
        pag.check("#dominante input[value=direito]")
        pag.click("#iniciar")
        for espera in ("body[data-preparo]", "body[data-intro]", "body[data-menu]"):  # preparo, introdução (pulada), menu
            pag.wait_for_selector(espera, timeout=30000)
            pag.wait_for_timeout(800)
            if espera != "body[data-menu]":
                pag.evaluate("aperta()")
        for i, nome in enumerate(TEXTOS):
            pag.evaluate("desce()")  # no menu, anda até a primeira lente; depois, troca de lente direto
            pag.wait_for_timeout(700)
            if i == 0:
                pag.evaluate("aperta()")
            pag.wait_for_selector(f'body[data-voz][data-capitulo$="{nome}"]', timeout=30000)
            pag.evaluate("gravar()")
            pag.wait_for_selector("body:not([data-voz])", timeout=20000)
            pag.wait_for_timeout(500)
            fitas[nome] = base64.b64decode(pag.evaluate("(rec.stop(), pronto)"))
        nav.close()
finally:
    srv.terminate()

ouvir, falhas = WhisperModel(MODELO, compute_type="int8", cpu_threads=os.cpu_count()), []
for nome, texto in TEXTOS.items():
    som = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                       input=fitas[nome], capture_output=True, check=True).stdout, np.float32)
    dito = " ".join(s.text for s in ouvir.transcribe(som, language="pt", beam_size=5)[0])
    igual = difflib.SequenceMatcher(None, limpo(texto), limpo(dito), autojunk=False)
    trocas = [(" ".join(limpo(texto)[a:b]), " ".join(limpo(dito)[c:d])) for op, a, b, c, d in igual.get_opcodes() if op != "equal"]
    print(f"{nome}: {len(som) / 16000:.1f} s, {igual.ratio():.0%} {trocas or ''}")
    if trocas:
        falhas.append(nome)
print("fala ok" if not falhas else f"ouça de novo: {', '.join(falhas)}")
sys.exit(bool(falhas))
