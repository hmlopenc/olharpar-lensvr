# Simulador de Lentes (OlharPar)

App WebXR que mostra ao paciente como ele enxergaria com cada lente intraocular: catarata, monofocal, EDOF, multifocal bifocal, multifocal trifocal, tórica e monovisão. Roda no Chrome de um Galaxy S23 Ultra, dentro do óculos Shinecon SC-G04E V2, com o controle Bluetooth SC-B03 no modo GAME.

Antes de qualquer tarefa, leia `HANDOFF.md` (decisões, estado e fila). Para mexer no app ou na óptica, leia também `.scratch/esqueleto/spec.md`.

## Publicar
O GitHub Pages publica o `main` sozinho em https://hmlopenc.github.io/olharpar-lensvr/. Merge no `main` põe a mudança no ar para os pacientes. Trabalhe numa branch, verifique e só então faça o merge. Depois, confira que o site serve a versão nova; sem acesso ao github.io, confira que o run "pages build and deployment" do commit terminou com `success`: `gh api "repos/hmlopenc/olharpar-lensvr/actions/runs?head_sha=<commit>" --jq '.workflow_runs[] | {name, conclusion}'`. O caminho `pages/builds` é recusado pelo proxy.

## Estrutura
- `index.html`: o app inteiro (three.js 0.186.1 pelo CDN jsDelivr; WebXR nativo do Chrome, com o Cardboard).
- `sequencia.js`: monta os capítulos do cenário no ar (a livraria). `node --test` o testa.
- `tools/lentes.py`: tabela óptica das lentes, aprovada pelo Henrique. Mudar a tabela é decisão dele.
- `tools/bake.py [folha.jpg]`: fotos da noite e folha de contato, em ~1 min. Na primeira vez, baixa o HDR de dl.polyhaven.org.
- `tools/video.py <trecho.mp4> 2.0 10 [folha.jpg]`: vídeos da livraria e folha de contato, em ~1h.
- `tools/livraria.py`: o que é próprio desse cenário antes da óptica: troca a tela do celular (rastreio da mão) e desfoca o rosto da pessoa ao fundo. O `video.py` o chama. Na primeira vez, baixa o modelo de profundidade de huggingface.co. O vídeo de origem não está no repositório (veja `HANDOFF.md`, "Caminhos").
- `tools/introducao.py` e `tools/voz_sala.py`: preparam o vídeo da introdução (`media/introducao.mp4`): fundo do estúdio trocado por branco, voz encaixada na boca e eco sutil. Vídeo novo pede medir de novo os `TRECHOS` e o `ANDA` em `voz_sala.py`. Antes deles, `tools/sapato.py` completa o sapato que sai pela base do vídeo atual.
- `tools/audio.sh <pasta>`: nivela as narrações e o ambiente e grava em `media/` (`voz-*.mp3`, `ambiente-livraria.mp3`).
- `media/`: `livraria-*.mp4` (HEVC Main, cor 4:2:0, 3800 × 3600, tag `hvc1`), `introducao.mp4`, `voz-*.mp3` e `ambiente-livraria.mp3` são o que o app usa. `dia-*.mp4` e `noite-*.jpg` são dos cenários antigos, fora do app desde 29/12/2026.
- `tests/smoke.py`: teste de fumaça da página (Playwright e Chromium headless).

## Verificar antes de dizer "pronto"
- `node --test`.
- Numa pasta fora do repositório, `npm pack three@0.186.1 && tar xzf three-0.186.1.tgz`; depois, no repositório, `THREE_DIR=<essa pasta>/package/build python3 tests/smoke.py <pasta de saída>`. O CDN fica fora do alcance da nuvem, então o smoke serve o three.js local. O Python do sistema não traz o Playwright: use um venv com `playwright==1.63.0` (casa com o Chromium de `/opt/pw-browsers`), numpy e pillow.
- Se mudou voz, som ou o tempo das lentes: `THREE_DIR=... python3 tests/fala.py <pasta com os 7 vídeos e a introdução em tamanho reduzido>` grava o que o app toca e confere cada palavra das 8 falas (faster-whisper; `HF_HUB_DISABLE_XET=1` na nuvem). O Henrique pediu checar o áudio antes de cada publicação.
- Se mudou mídia: as verificações embutidas de `bake.py` e `video.py` passam, e a folha de contato foi olhada.
- Depois do merge: o site serve o arquivo novo (mesmo tamanho; um pedido com `Range` responde 206).

## Não repetir
- Relato do celular que não bate com o site: confira antes a linha "Versão de …" da tela inicial. O Chrome reabre a aba com a página que guardou (31/12/2026).
- Vídeo do app em cor 4:4:4: o Chromium do smoke toca, o S23 não. Filtros do ffmpeg como o `xfade` trocam o formato sem avisar: todo comando que grava em `media/` fixa `-pix_fmt yuv420p`, e o smoke confere os arquivos.
- `video.py` sem multiprocessing: um fork depois das threads do OpenCV trava. Cuidado também com a memória: perto de 6 GB o contêiner mata o processo, por isso o script faz passadas de 3 lentes e codifica em dois estágios.
- Render em paralelo: no contêiner de 16 GB cabem dois processos de óptica (~5 GB cada, com os codificadores); o terceiro é morto por falta de memória.
- Ao trocar de lente, a malha tem de começar com `visible = false`: é o que faz a cena girar para a frente do paciente na primeira entrada.
- O SwiftShader não toca vídeo em resolução cheia: o smoke usa cópias de 760 × 720, com o mesmo campo.
- `pkill` com padrão largo mata o próprio shell: pare só o PID que você iniciou.
- O proxy do git recusa apagar branch remota: não insista.
- Push com 403: a conta do GitHub ligada ao Claude está sem permissão de escrita no repositório. Confira com `gh api repos/hmlopenc/olharpar-lensvr --jq .permissions` e peça o acesso ao Henrique, em vez de tentar outro caminho.
- O three.js põe `display: block` direto no canvas: por isso o `!important` no CSS de `[hidden]`.
- Se o ambiente bloquear dl.polyhaven.org ou huggingface.co, diga ao Henrique qual domínio liberar (Project settings › Environment) em vez de trocar a fonte.
