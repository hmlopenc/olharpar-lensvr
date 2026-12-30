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
- `media/livraria-*.mp4`: 7 arquivos HEVC 3800 × 3600, de 2 a 18 MB.
- `node --test` 4/4, e o smoke passa.

## Em voo
- **Cenário 1, livraria:** no ar. **O Henrique testou no óculos em 29/12/2026:** "ficou bem legal, o controle funcionou bem".
- **Narração (pedido do Henrique, 29/12/2026):** uma por lente, com o clone da voz dele, dentro dos 10 s de cada vídeo, e o som da livraria ao fundo (o do próprio vídeo; se tiver ruído demais, outro da internet). Textos: Claude escreve, ele aprova. **Parada:** o cartão com os textos foi dispensado por ele, sem aprovar nem recusar, antes da divisão da multifocal. Nada foi gerado; não reapresentar o cartão, só retomar quando ele falar da narração. A voz sai pelo Nexus, na via expressa: quadro `vr-iol`, cards e textos em `/Users/hmlopenc/Desktop/Apps/VR IOL/narracao/`. Configuração lida no card VR-01: voz Lebzin, modelo `eleven_v4`.
- **Introdução em vídeo (pedido do Henrique, 30/12/2026):** na branch `introducao`, fora do site. Depois do preparo, ele surge numa sala branca suave, dá alguns passos e fala por ~17 s, de corpo inteiro do começo ao fim; qualquer botão pula, e ela não se repete no "Ajustar o óculos". Falta o vídeo aprovado em `media/introducao.mp4`: sem o arquivo, o app segue direto para o menu. Em avaliação por ele: `/mnt/project-files/introducao/introducao_app_rascunho2_corpo_inteiro.mp4` (Seedance 2.5, 480p, v003), montado com `sapato.py`, `introducao.py` e `voz_sala.py`, todos com as medidas dele. O rascunho pode ser finalizado no Higgsfield até 05/01/2027, 23h (4K por 532 créditos, 1080p por 304), id `d2b8b864-08ad-4ba9-b307-64d5bd49f559`; só com a palavra dele. No vídeo final: rodar os três de novo e conferir os sapatos. Originais, voz e prompts em `/Users/hmlopenc/Desktop/Apps/VR IOL/introducao/` no Mac Studio.
- O MVP tem dois cenários, um por vez. O segundo ainda não foi definido nem gravado.

## Fila
- **B.** Ajustar o que os próximos testes mostrarem: nitidez, tamanho do menu e do preparo, ganho, campo.
- **C. [Henrique]** Cenário 2: qual é, e gravar. Na gravação, objeto de perto a 50 cm ou mais da câmera: a ~25 cm ela não foca.
- **D. [Henrique]** Texto da tela do celular: o atual é um exemplo ("O livro que você pediu já chegou"). Trocar pede gerar os vídeos de novo.
- **Parados com os cenários antigos:** multifocal a ~1 m no vídeo da varanda, avaliação das folhas antigas e o ticket 05.

## Não repetir
Está no `CLAUDE.md`, que vale para todo thread.

## Decisões
- **Introdução (30/12/2026, Henrique):** branco suave com sombra no chão; surgimento suave de 1 a 2 s, sem piscar; aproximação leve, com o corpo inteiro visível do começo ao fim, porque o paciente mexe a cabeça para ver (o corte nos joelhos foi reprovado); terno azul-marinho; texto e voz aprovados; eco da sala sempre sutil (o primeiro, mais forte, ficou "grotesco").
- **Visual dos menus (30/12/2026, Henrique):** aprovou só três princípios, no menu do óculos e na tela inicial: hierarquia visual, grade de 8 pontos e escala tipográfica. Ficaram de fora vidro translúcido, luz ambiente e imagem de borda a borda; o painel segue escuro e opaco, pelo contraste. No menu: três grupos (sequência, lentes, ajuste e fim), letra 56 (antes 47 com todas as lentes) e apoio 40. Na tela inicial: letras 32, 20 e 16. Falta ver no óculos.
- **Nomes na tela (29/12/2026, Henrique):** "Multifocal Bifocal" e "Multifocal Trifocal", com maiúscula nas duas palavras.
- **Multifocal em duas (29/12/2026, Henrique):** "Bifocal boa no longe e perto. Trifocal boa no longe, intermediario e perto." A trifocal é a multifocal de antes (arquivo `multifocal`); a bifocal tem focos em 0 e 2,5 D, meia luz em cada, aprovada por ele no mesmo dia ("ficou ótimo"). Comparação em `/mnt/project-files/livraria/bifocal-e-trifocal.jpg`.
- **Monovisão (29/12/2026, Henrique):** antes de começar, escolhe-se o olho dominante. Ele fica sempre para longe; o não dominante lê o computador e o celular nítidos. Vale no lugar do olho esquerdo fixo e dos −2,50 D de 01/11/2026.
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
  - os 7 vídeos são HEVC (`hvc1`), 3800 × 3600, 300 quadros, 10 s, de 1,6 a 15 MB. Foram gerados em 4 partes e unidos: a diferença entre quadros nas emendas (até 1,2 em 255) é igual à dos quadros-chave comuns;
  - a asserção do `video.py` confirma o computador e o celular sem borrão na multifocal e no olho não dominante da monovisão;
  - a bifocal entrou no mesmo dia: a asserção do `video.py` confirma nitidez total no fundo e no celular, e borrão no computador;
  - `node --test` 4/4;
  - o teste de fumaça confere: vídeo tocando; vista da frente batendo com a projeção esperada, e não com o espelho; monovisão com o dominante direito e com o esquerdo, cada olho com a imagem certa; a tela inicial não começa sem o olho dominante; volta à tela inicial; falha de carregamento escrita na tela. Com um controle falso: preparo, menu (andar, escolher, trocar de lente sem o menu, dar a volta, reabrir na lente à mostra, voltar ao ajuste) e a sequência que termina no menu. As telas ficam em `smoke-preparo.png` e `smoke-menu.png`.
- **Verificado no aparelho pelo Henrique (29/12/2026):** o VR abre no S23, e o controle funciona dentro do óculos.
- **Não verificado no aparelho, ou sem relato específico:**
  - a monovisão com o olho dominante trocado (direito e esquerdo) o "Finalizar" do menu e a multifocal bifocal, que entraram depois do teste do Henrique;
  - tela acesa durante a sessão;
  - nitidez real no óculos;
  - reprodução do HEVC de 3800 × 3600 no Chrome do S23, com dois ao mesmo tempo na monovisão;
  - vídeo atualizando dentro da sessão VR;
  - cintilação da tela de arame ao mexer a cabeça, porque o vídeo tem mais pixels por grau que a tela.
