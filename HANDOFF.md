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
- Vídeo de origem: `/Users/hmlopenc/Desktop/VR simulator/VR IOL Simulator/video teste/trecho_37-49s.mp4` (199 MB, sha256 `af81093b5eb2`), recorte sem recodificar do `.insv` de 56 s da mesma pasta. Para re-renderizar o dia na nuvem, ele precisa estar na aba Context do projeto, que os threads leem em `/mnt/project-files`.

## Terreno (conferir ao abrir)
- `gh api repos/hmlopenc/olharpar-lensvr --jq .permissions.push` responde `true`.
- `main` no commit deste checkpoint ou depois dele, com o `CLAUDE.md` na raiz. O último commit de código do app é `feaeca7`, de 04/11/2026.
- O site responde 200, e a tela inicial tem o quadro "Teste do controle".
- `media/dia-*.mp4`: 6 arquivos HEVC 3800 × 3600, de 2 a 18 MB.
- `node --test` 4/4, e o smoke passa.

## Em voo
- **Mudança de rumo (29/12/2026, pedido do Henrique):** o MVP passa a ter dois cenários novos, feitos um por vez, e os anteriores (varanda de dia, foto da noite) ficam desconsiderados por enquanto. Os arquivos deles seguem no site só até a livraria entrar no lugar.
- **Cenário 1, livraria:** vídeo em primeira pessoa gravado pelo Henrique, sentado a uma mesa. Longe = o fundo da livraria; intermediário = o computador à frente; perto = o celular que ele tira ao longo do vídeo. **Espera o vídeo**, que o Henrique vai enviar.
- **Em paralelo:** configurações do aparelho e manipulação da interface (as opções) pelo controle do óculos.

## Fila
Os itens C, D e F tratam dos cenários anteriores: parados desde 29/12/2026.
- **A. [Henrique]** Testar no aparelho (vale já, com o que está no ar: responde às dúvidas de aparelho e controle):
  1. tela do S23 em WQHD+ (Configurações › Tela › Resolução da tela);
  2. parear o SC-B03 no modo GAME e conferir o teste do controle na tela inicial;
  3. tocar em Iniciar, ajustar o óculos na tela de preparo e começar com o botão.

  Contar o que viu: nitidez, se o HEVC tocou, se as letras do preparo ficaram legíveis e se algum botão fechou o VR.
- **B.** Ajustar o que o teste mostrar: escala do framebuffer, legenda, tamanho da tela de preparo, ganho, campo. Se o HEVC não tocar (a tela inicial mostra "não carregou"), converter os 6 vídeos para H.264 de 3040 × 2880 com ffmpeg, em minutos e sem renderizar de novo.
- **C. [Henrique]** Multifocal a ~1 m: hoje fica macia, porque o foco intermediário da tabela é 67 cm. Recomendação: deixar nítida, como costuma ser numa trifocal real. Pede re-renderizar o dia (~1h30, com o vídeo de origem na aba Context).
- **D. [Henrique]** Avaliação clínica das folhas de contato (noite e vídeo) e, depois, no óculos. O ganho 2,0 também dobra o tamanho do halo.
- **E. [Henrique]** Narração por capítulo, opcional no MVP: cada capítulo toca o seu áudio e dura o tempo dele (nota no ticket 04).
- **F.** Ticket 05, quando existirem as gravações do roteiro (café de dia, carro à noite).

## Não repetir
Está no `CLAUDE.md`, que vale para todo thread.

## Decisões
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
- Tickets 01 (código), 03 e 04 prontos e publicados. De dia, vídeo da X6 desde 01/11/2026, em resolução cheia (HEVC 3800 × 3600) e com o perto nítido desde a tarde do mesmo dia. Fluxo com controle publicado em 04/11/2026. Evidência:
  - as verificações embutidas do `bake.py` (noite) passam, e a asserção do `video.py` confirma o livro sem borrão na multifocal e no olho esquerdo (OE) da monovisão;
  - a folha de contato do vídeo (quadro do meio) foi revisada: monofocal nítida longe; EDOF nítida longe e no intermediário; multifocal nítida longe e no livro, macia na criança e na mulher; OE da monovisão nítido no livro;
  - os 6 vídeos são HEVC (`hvc1`), 3800 × 3600, 300 quadros, 10 s, de 2 a 18 MB. No quadro do meio, o HEVC guarda 95% do detalhe fino da imagem antes da compressão; o H.264 de 16 px/grau anterior guardava 72%;
  - `node --test` 4/4;
  - o teste de fumaça headless confere: vídeo do dia tocando; vista da frente batendo com a projeção esperada, e não com o espelho; OE da monovisão com a imagem de perto; volta à tela inicial; falha de carregamento escrita na tela. Com um controle falso, confere ainda o teste da tela inicial respondendo ao botão e ao joystick, e o preparo, que só sai com o botão e volta no fim. A tela de preparo fica salva em `smoke-preparo.png`, na pasta de saída do teste.
- **Não verificado no aparelho:**
  - o Chrome do S23 repassar os botões do SC-B03 à página durante a sessão VR;
  - WebXR no S23 Ultra e o QR code do Cardboard no óculos;
  - tela acesa durante a sessão;
  - nitidez real no óculos;
  - reprodução do HEVC de 3800 × 3600 no Chrome do S23, com dois ao mesmo tempo na monovisão;
  - vídeo atualizando dentro da sessão VR;
  - cintilação da tela de arame ao mexer a cabeça, porque o vídeo tem mais pixels por grau que a tela.
