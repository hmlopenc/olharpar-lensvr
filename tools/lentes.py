"""Parâmetros clínicos das lentes: o único arquivo a editar para calibrar o que o paciente vê.

Valores aprovados pelo Dr. Henrique em 23/10/2026 como ponto de partida (tabela da spec).
Depois de editar: python3 tools/bake.py  (regera media/ e a folha de contato).

Componente = (foco em D, faixa nítida em D, fração da luz). Frações de uma lente somam 1.
Desfoque efetivo de um objeto = |vergência do objeto − foco| − faixa (nunca negativo).
Diâmetro do borrão = pupila × desfoque × GANHO.
Lente "seletiva": de dia, onde uma das imagens está em foco, o cérebro fica só com ela (no vídeo, tools/video.py).
À noite vale a óptica física, e a luz desviada vira halo.
"""

GANHO = 2.0                             # 1,0 = óptica física; 2,0 compensa a tela do óculos (~20/75)
PUPILA_MM = {"dia": 3.0, "noite": 5.0}

LENTES = {
    "catarata": {
        "componentes": [(0.0, 0.25, 1.0)],
        "desfoque_basal": 0.75,         # D somadas ao desfoque de tudo
        "veu": 0.30,                    # fração da luz espalhada num véu largo (ofuscamento)
        "contraste": 0.70,
        "amarelamento": (1.0, 0.92, 0.70),  # transmissão R, G, B
    },
    "monofocal": {"componentes": [(0.0, 0.25, 1.0)]},
    "edof": {"componentes": [(0.75, 0.75, 0.9), (2.0, 0.25, 0.1)]},
    # 29/12/2026 (Dr. Henrique): a multifocal se divide em bifocal (longe e perto) e trifocal (longe, intermediário e
    # perto). A trifocal é a "multifocal" de antes, com o mesmo nome de arquivo. De dia, o que está em foco fica
    # 100% nítido (01/11/2026).
    "bifocal": {"componentes": [(0.0, 0.25, 0.5), (2.5, 0.25, 0.5)], "seletiva": True},
    "multifocal": {"componentes": [(0.0, 0.25, 0.5), (1.5, 0.25, 0.2), (2.5, 0.25, 0.3)], "seletiva": True},
    # Monofocal comum num olho com astigmatismo: equivalente esférico no foco, meridianos a ±cilindro/2.
    # Eixo em graus na imagem (0 = horizontal, 90 = vertical); o meridiano do eixo fica em foco − cilindro/2.
    "astig": {"componentes": [(0.0, 0.25, 1.0)], "cilindro": 1.50, "eixo": 90},
    # Olho não dominante da monovisão: computador (1,5 D) e celular (2,5 D) nítidos, longe borrado (pedido do
    # Dr. Henrique, 29/12/2026; antes, −2,50 D, só o celular). O dominante usa a monofocal.
    "perto": {"componentes": [(2.0, 0.5, 1.0)]},
}
