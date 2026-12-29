# Simulador de Lentes (OlharPar)

App WebXR que mostra ao paciente como ele enxergaria com cada lente intraocular: catarata, monofocal, EDOF, multifocal, tórica e monovisão. Roda no Chrome de um Galaxy S23 Ultra, dentro do óculos Shinecon SC-G04E V2, com o controle Bluetooth SC-B03 no modo GAME.

Antes de qualquer tarefa, leia `HANDOFF.md` (decisões, estado e fila). Para mexer no app ou na óptica, leia também `.scratch/esqueleto/spec.md`.

## Publicar
O GitHub Pages publica o `main` sozinho em https://hmlopenc.github.io/olharpar-lensvr/. Merge no `main` põe a mudança no ar para os pacientes. Trabalhe numa branch, verifique e só então faça o merge. Depois, confira que o site serve a versão nova; sem acesso ao github.io, confira que o run "pages build and deployment" do commit terminou com `success`: `gh api "repos/hmlopenc/olharpar-lensvr/actions/runs?head_sha=<commit>" --jq '.workflow_runs[] | {name, conclusion}'`. O caminho `pages/builds` é recusado pelo proxy.

## Estrutura
- `index.html`: o app inteiro (three.js 0.186.1 pelo CDN jsDelivr; WebXR nativo do Chrome, com o Cardboard).
- `sequencia.js`: monta os capítulos (de dia em vídeo, à noite em foto). `node --test` o testa.
- `tools/lentes.py`: tabela óptica das lentes, aprovada pelo Henrique. Mudar a tabela é decisão dele.
- `tools/bake.py [folha.jpg]`: fotos da noite e folha de contato, em ~1 min. Na primeira vez, baixa o HDR de dl.polyhaven.org.
- `tools/video.py <trecho.mp4> 1.0 10 [folha.jpg]`: vídeos do dia e folha de contato, em ~1h30. Na primeira vez, baixa o modelo de profundidade de huggingface.co. O vídeo de origem não está no repositório (veja `HANDOFF.md`, "Caminhos").
- `media/`: o que o site serve: `dia-*.mp4` (HEVC 3800 × 3600, tag `hvc1`) e `noite-*.jpg`.
- `tests/smoke.py`: teste de fumaça da página (Playwright e Chromium headless).

## Verificar antes de dizer "pronto"
- `node --test`.
- Numa pasta fora do repositório, `npm pack three@0.186.1 && tar xzf three-0.186.1.tgz`; depois, no repositório, `THREE_DIR=<essa pasta>/package/build python3 tests/smoke.py <pasta de saída>`. O CDN fica fora do alcance da nuvem, então o smoke serve o three.js local.
- Se mudou mídia: as verificações embutidas de `bake.py` e `video.py` passam, e a folha de contato foi olhada.
- Depois do merge: o site serve o arquivo novo (mesmo tamanho; um pedido com `Range` responde 206).

## Não repetir
- `video.py` sem multiprocessing: um fork depois das threads do OpenCV trava. Cuidado também com a memória: perto de 6 GB o contêiner mata o processo, por isso o script faz duas passadas de 3 lentes e codifica em dois estágios.
- O SwiftShader não toca vídeo em resolução cheia: o smoke usa cópias de 760 × 720, com o mesmo campo.
- `pkill` com padrão largo mata o próprio shell: pare só o PID que você iniciou.
- O proxy do git recusa apagar branch remota: não insista.
- Push com 403: a conta do GitHub ligada ao Claude está sem permissão de escrita no repositório. Confira com `gh api repos/hmlopenc/olharpar-lensvr --jq .permissions` e peça o acesso ao Henrique, em vez de tentar outro caminho.
- O three.js põe `display: block` direto no canvas: por isso o `!important` no CSS de `[hidden]`.
- Se o ambiente bloquear dl.polyhaven.org ou huggingface.co, diga ao Henrique qual domínio liberar (Project settings › Environment) em vez de trocar a fonte.
