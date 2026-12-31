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
- `media/livraria-*.mp4`: 7 arquivos HEVC Main (`yuv420p`) 3800 × 3600, de 1 a 15 MB, 9 s.
- `media/introducao.mp4`: HEVC 2160 × 4200, 30 fps, 19 s, 7 MB, voz a -16 LUFS.
- `node --test` 4/4, e o smoke passa.

## Em voo
- **"O arquivo media/livraria-catarata.mp4 não carregou" (foto do Henrique, 30/12/2026 à noite, no S23):** corrigido no ar em 31/12/2026 (UTC). Os 7 vídeos em laço de 30/12 tinham saído em HEVC 4:4:4 (Rext), porque o `xfade` do `comprimir` muda o formato e o `-pix_fmt` não estava fixado. Era a única diferença de codificação para os que ele testou em 29/12 (Main, 4:2:0). Laço gerado de novo em 4:2:0, e o smoke agora recusa outro formato. **Falta ele confirmar que abre no S23.**
- **Cenas curtas e falas "travadas ou cortadas" (Henrique, 31/12/2026 UTC):** publicado com 30 s por lente. **Causa provável do tempo curto: página antiga guardada no S23.** O site já dava 20 s, mas o código anterior a 30/12 com os vídeos de 9 s de hoje dá 9,0 a 9,5 s e troca 0,5 s depois da fala, que é o que ele descreveu (medido no app; não confirmado no aparelho). Agora a tela inicial mostra "Versão de … · 30 s por lente", e a página se recarrega sozinha quando o site tem versão nova. **Fala:** os 8 arquivos estão inteiros, e o som gravado do app tem todas as palavras (`tests/fala.py`). O corte deve vir da reprodução no celular: a reserva de som era de ~10 ms e a fala começava junto com a troca dos vídeos. Agora a reserva é de 0,2 s e a fala entra 2 s depois. **Falta ele testar no S23** e dizer o que aparece em "falhas de som", no rodapé da tela inicial, depois do Finalizar. Com falhas em 0 e fala ainda travada, o problema é a gravação: refazer no ElevenLabs (paga créditos, pede ok dele).
- **Cenário 1, livraria:** no ar. **O Henrique testou no óculos em 29/12/2026:** "ficou bem legal, o controle funcionou bem".
- **Introdução em vídeo (pedido do Henrique, 30/12/2026):** no ar. Depois do preparo, ele surge numa sala branca suave, dá alguns passos e fala por ~17 s, de corpo inteiro; qualquer botão pula, e ela não se repete no "Ajustar o óculos". O vídeo é do Seedance 2.5 em 4K (532 créditos; rascunho aprovado por ele: "Agora sim ficou ótimo"), montado com `sapato.py`, `introducao.py` e `voz_sala.py` (~15 min em 4K). **Aprovado por ele em 30/12/2026** ("Video aprovado"), sem dizer se foi no óculos. Conferir com ele, quando testar no S23: fluidez do 4K (2160 × 4200, HEVC), tamanho e altura dele na sala, volume da voz. Se travar, reduza `media/introducao.mp4` para 1080 de largura. Original (`introducao_video_v003_final_4k.mp4`), voz e prompts em `/Users/hmlopenc/Desktop/Apps/VR IOL/introducao/` no Mac Studio.
- **Narração (pedido do Henrique, 29/12/2026):** no ar, com as 8 falas e o som da livraria. Os textos são dele; as vozes saíram pelo Nexus nos cards VR-02 e VR-03 (quadro `vr-iol`; 418 créditos do ElevenLabs), e o ambiente foi aprovado por ele. **Narração aprovada por ele em 30/12/2026.** Ele não disse se ouviu no óculos: o volume da voz e do ambiente ali segue sem relato. Originais em `/mnt/project-files/narracao/` e no Mac, em `/Users/hmlopenc/Desktop/Apps/VR IOL/narracao/`.
- **Botões que falhavam (relato do Henrique, 30/12/2026: "aperto os botões várias vezes, sensação de mau contato"):** correção no ar. Reproduzido no app: enquanto a lente ou a introdução carregava, nada mudava na tela, e o segundo toque cancelava a escolha ou pulava a introdução. Agora aparece "Carregando…", e o toque repetido não conta. Um toque rápido também se perdia com a imagem a ~10 quadros/s (16 de 25 lidos; agora 25 de 25). **Não se sabe se o SC-B03 também falha:** falta o Henrique apertar 20 vezes na tela inicial e ver se a contagem dá 20. Se der menos, ou se aparecer "a conexão caiu", trocar as pilhas AAA e repetir; se seguir, trocar o controle.
- O MVP tem dois cenários, um por vez. O segundo ainda não foi definido nem gravado.

## Fila
- **B.** Ajustar o que os próximos testes mostrarem: nitidez, tamanho do menu e do preparo, ganho, campo.
- **C. [Henrique]** Cenário 2: qual é, e gravar. Na gravação, objeto de perto a 50 cm ou mais da câmera: a ~25 cm ela não foca.
- **E. [Henrique]** Teste dos 20 toques com o SC-B03 e, conforme o resultado, comprar outro controle.
- **D. [Henrique]** Texto da tela do celular: o atual é um exemplo ("O livro que você pediu já chegou"). Trocar pede gerar os vídeos de novo.
- **Parados com os cenários antigos:** multifocal a ~1 m no vídeo da varanda, avaliação das folhas antigas e o ticket 05.

## Não repetir
Está no `CLAUDE.md`, que vale para todo thread.

## Decisões
- **Tempo por lente (30/12/2026, Henrique, depois do teste no óculos):** "os tempos para cada lente estão muito curtos". Na sequência, cada lente passou de 10 para 20 s em 30/12 e para 30 s em 31/12, quando ele pediu tempo para desfrutar da cena depois da fala (`SEG`, `ANTES` e `DEPOIS`, no `index.html`): 2 s de cena, a fala e cerca de 20 s livres. Os 30 s são proposta do Claude. Os vídeos foram fechados em laço de 9 s, sem salto na repetição.
- **Introdução (30/12/2026, Henrique):** branco suave com sombra no chão; surgimento suave de 1 a 2 s, sem piscar; aproximação leve, com o corpo inteiro visível do começo ao fim, porque o paciente mexe a cabeça para ver (o corte nos joelhos foi reprovado); terno azul-marinho; texto e voz aprovados; eco da sala sempre sutil (o primeiro, mais forte, ficou "grotesco").
- **Som (29/12/2026, Henrique):** a fala da lente toca uma vez ao abrir a lente, com o ambiente da própria gravação (28,3 a 61,3 s do vídeo original) em laço por baixo, 18 LU mais baixo. O menu cala a fala e mantém o ambiente; o preparo e o Finalizar calam tudo. Na sequência, a lente não troca no meio da fala. A fala da Trifocal promete pontos negativos "logo mais": ainda não existe essa parte no app.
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
  - os 7 vídeos são HEVC (`hvc1`), 3800 × 3600, Main 4:2:0, 270 quadros, 9 s em laço (gerados de novo em 31/12/2026 a partir dos de 300 quadros do commit `ea42e4f`). A volta do fim ao começo difere de 0,7 a 0,8 em 255, dentro da variação normal entre quadros vizinhos (até 0,9); sem o laço, eram 3 a 3,5;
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
