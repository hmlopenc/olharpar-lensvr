# Handoff — Simulador VR de lentes (OlharPar) · checkpoint de 29/12/2026

## Sessão
- A partir de 29/12/2026, a frente VR IOL segue no projeto do Claude **"VR IOL"** (Projects, beta), por decisão do Henrique: "Vamos passar a tocar a construção do aplicativo através do Projects". Até aqui, ela foi tocada em sessões do Cowork.
- O repositório é a fonte da verdade. `CLAUDE.md` traz o que todo thread lê ao começar: estrutura, verificação e o que não repetir. Este arquivo traz decisões, estado e fila. A spec está em `.scratch/esqueleto/spec.md`.
- Atualize este arquivo (Em voo, Fila e Estado) ao fim de cada tarefa, e a cópia no Mac quando houver acesso a ele.

## Regras da frente
- Decisão clínica é do Henrique: o que cada lente mostra nítido e a tabela óptica. Proponha e espere o ok.
- Com os testes passando, faça o merge no `main` e confira o site. É assim que a frente sempre publicou: o `main` é o site.
- Antes de pedir que o Henrique teste no celular, rode você mesmo o smoke no Playwright.
- Não mexa no protótipo antigo das pastas do Mac.

## Caminhos
- Repositório: github.com/hmlopenc/olharpar-lensvr, branch `main`, na conta `hmlopenc`. A conta do GitHub ligada ao Claude é `Heleber`, colaboradora com escrita desde 29/12/2026.
- Site: https://hmlopenc.github.io/olharpar-lensvr/
- Mac: `/Users/hmlopenc/Desktop/Apps/VR IOL/`, com a cópia deste arquivo (`HANDOFF.md`), `folha-video.jpg`, `folha-de-contato.jpg`, `kit-gravacao.pdf` e a pasta `fotos/teste`.
- Livraria: `/Volumes/Fast/VR IOL Simulator/Video Livraria/` no Mac: o original `.insv` (1,5 GB) e `trecho_livraria_78-91s.mp4` (120 MB, sha256 `128e11115748`), recorte sem recodificar que o `video.py` usa a partir de 2,0 s. A comparação aprovada está em `/mnt/project-files/livraria/lentes-na-livraria.jpg`.
- Vídeo antigo (varanda): `/Users/hmlopenc/Desktop/VR simulator/VR IOL Simulator/video teste/trecho_37-49s.mp4` (199 MB, sha256 `af81093b5eb2`), recorte sem recodificar do `.insv` de 56 s da mesma pasta. Para re-renderizar o dia na nuvem, ele precisa estar na aba Context do projeto, que os threads leem em `/mnt/project-files`.

## Terreno (conferir ao abrir)
- `gh api repos/hmlopenc/olharpar-lensvr --jq .permissions.push` responde `true`.
- `main` no commit deste checkpoint ou depois dele, com o `CLAUDE.md` na raiz. O último commit de código do app é `feaeca7`, de 04/11/2026.
- O site responde 200, e a tela inicial tem o quadro "Teste do controle".
- `media/livraria-*.mp4`: 6 arquivos HEVC 3800 × 3600, de 2 a 18 MB.
- `node --test` 4/4, e o smoke passa.

## Em voo
- **Cenário 1, livraria:** no ar desde 29/12/2026, com o menu de lentes pelo controle. **Espera o teste do Henrique no aparelho** (item A).
- O MVP tem dois cenários, um por vez (pedido do Henrique em 29/12/2026). O segundo ainda não foi definido nem gravado.

## Fila
- **A. [Henrique]** Testar no aparelho:
  1. tela do S23 em WQHD+ (Configurações › Tela › Resolução da tela);
  2. parear o SC-B03 no modo GAME e conferir o teste do controle na tela inicial;
  3. tocar em Iniciar, ajustar o óculos e, no menu, escolher uma lente com o joystick e o botão.

  Contar o que viu: se o controle responde dentro do óculos, se o joystick anda para o lado certo, se o vídeo tocou e se as letras do celular dão para ler na multifocal.
- **B.** Ajustar o que o teste mostrar: escala do framebuffer, tamanho do menu e do preparo, ganho, campo. Se o HEVC não tocar (a tela inicial mostra "não carregou"), converter os 6 vídeos para H.264 de 3040 × 2880 com ffmpeg, em minutos e sem renderizar de novo.
- **C. [Henrique]** Cenário 2: qual é, e gravar. Na gravação, objeto de perto a 50 cm ou mais da câmera: a ~25 cm ela não foca.
- **D. [Henrique]** Texto da tela do celular: o atual é um exemplo ("O livro que você pediu já chegou"). Trocar pede gerar os vídeos de novo.
- **E. [Henrique]** Narração por capítulo, opcional no MVP (nota no ticket 04).
- **Parados com os cenários antigos:** multifocal a ~1 m no vídeo da varanda, avaliação das folhas antigas e o ticket 05.

## Não repetir
Está no `CLAUDE.md`, que vale para todo thread.

## Decisões
- **Livraria (29/12/2026, Henrique):** fundo = longe, computador = intermediário, celular = perto. Trocar só a tela do celular por texto nítido. O que cada lente mostra foi aprovado pela comparação (spec, "Livraria"). Cenários antigos fora do app por enquanto; os arquivos seguem em `media/`.
- **Controle dentro do óculos (29/12/2026, pedido do Henrique):** menu com joystick e botão (spec, "Menu pelo controle").
- **MVP (01/11/2026):** de dia, 10 s de vídeo da X6 gravado pelo Henrique na varanda (livro a ~30 cm, criança e mulher a ~1 m, árvores ao longe), com publicação autorizada por ele. À noite, a foto HDR `vignaioli_night` do Poly Haven (CC0), com mesa, cardápio e notebook sintéticos. As gravações do roteiro ficam para depois do MVP (ticket 05).
- **Vídeo:** só a lente da frente, sem costura, 190° × 180° em 3800 × 3600 (20 px/grau, a resolução da lente), em HEVC. A profundidade vem do Depth Anything V2 small, calibrada pelas distâncias que o Henrique informou; o livro conta como perto (40 cm). Detalhes na spec, seção "Vídeo".
- **Perto (01/11/2026):** a multifocal e o olho de perto da monovisão (agora −2,50 D) leem o livro 100% nítido. De dia a multifocal é seletiva: onde uma imagem está em foco, só ela conta. À noite vale a óptica física, com halos.
- **WebXR nativo do Chrome** (Cardboard), no lugar do giroscópio e do estéreo próprios. O antigo ticket 02 (calibração) saiu; a calibração passa a ser o QR code do óculos.
- **Campo:** 220° × 180° nas fotos e 190° × 180° no vídeo. O app tira o campo da proporção da mídia, e a borda some num degradê.
- **Óptica:** a tabela da spec foi aprovada como ponto de partida e fica em `tools/lentes.py`. A ordem dos capítulos da spec foi mantida.
- **Astigmatismo** com o equivalente esférico no foco (+0,75 −1,50 × 90°). **Curva de tom** ACES nas fotos HDR; o vídeo, que já é SDR, sai sem curva.
- **Óculos:** o do Henrique é o Shinecon SC-G04E V2, com o controle Bluetooth SC-B03. Opção premium futura: Meta Quest 3, que abre o mesmo link.
- **Fluxo com controle (04/11/2026, pedido do Henrique):**
  1. Na tela inicial, vista sem o óculos, a funcionária marca as lentes indicadas e testa o controle; o teste mostra ao vivo o botão e a direção do joystick.
  2. Um toque em Iniciar (o Chrome exige toque para entrar no VR) abre a tela de preparo: o paciente encaixa o óculos e ajusta a distância entre os olhos e o foco olhando as letras.
  3. O paciente começa a simulação com qualquer botão.
  4. No fim, o preparo volta. Sem controle, vale o fluxo antigo: contagem, simulação e volta à tela inicial.
- **Controle:** o SC-B03 no modo GAME (ele não tem modo mouse).

## Estado
- Livraria e menu pelo controle publicados em 29/12/2026. Evidência:
  - rastreio do celular nos 300 quadros: pelo menos 597 de 600 pontos firmes, erro mediano de até 0,12 px; a tela nova foi olhada em 4 momentos do vídeo final;
  - os 6 vídeos são HEVC (`hvc1`), 3800 × 3600, 300 quadros, 10 s, de 1,6 a 15 MB. Foram gerados em 4 partes e unidos: a diferença entre quadros nas emendas (até 1,2 em 255) é igual à dos quadros-chave comuns;
  - a asserção do `video.py` confirma o celular sem borrão na multifocal e no olho de perto da monovisão;
  - `node --test` 4/4;
  - o teste de fumaça confere: vídeo tocando; vista da frente batendo com a projeção esperada, e não com o espelho; olho esquerdo da monovisão com a imagem de perto; volta à tela inicial; falha de carregamento escrita na tela. Com um controle falso: preparo, menu (andar, escolher, trocar de lente sem o menu, dar a volta, reabrir na lente à mostra, voltar ao ajuste) e a sequência que termina no menu. As telas ficam em `smoke-preparo.png` e `smoke-menu.png`.
- **Não verificado no aparelho:**
  - o Chrome do S23 repassar os botões do SC-B03 à página durante a sessão VR;
  - o sentido do joystick do SC-B03 com ele na mão (se vier trocado, é inverter `PASSO` no `index.html`);
  - WebXR no S23 Ultra e o QR code do Cardboard no óculos;
  - tela acesa durante a sessão;
  - nitidez real no óculos;
  - reprodução do HEVC de 3800 × 3600 no Chrome do S23, com dois ao mesmo tempo na monovisão;
  - vídeo atualizando dentro da sessão VR;
  - cintilação da tela de arame ao mexer a cabeça, porque o vídeo tem mais pixels por grau que a tela.
