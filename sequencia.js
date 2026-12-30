// Monta a sequência de capítulos a partir das lentes marcadas. Lógica pura, testada com node --test.
// Cada capítulo: { cena, nome, voz, od, oe } (narração e imagens do olho direito e do esquerdo).

// Ordem da spec. Cada lente vira um ou mais capítulos: [nome, voz, imagem de longe, imagem de perto (padrão: a mesma)].
export const LENTES = {
  monofocal: [['Lente monofocal', 'monofocal', 'monofocal']],
  edof: [['Lente EDOF', 'edof', 'edof']],
  bifocal: [['Multifocal Bifocal', 'bifocal', 'bifocal']],
  trifocal: [['Multifocal Trifocal', 'trifocal', 'multifocal']],
  torica: [['Astigmatismo sem correção', 'astig', 'astig'], ['Lente tórica', 'torica', 'monofocal']],
  monovisao: [['Monovisão', 'monovisao', 'monofocal', 'perto']],  // [olho dominante: longe, não dominante: computador e celular]
};

// Um cenário por vez (29/12/2026): a livraria. Os antigos (dia, em mp4, e noite, em jpg) seguem em media/, fora do app.
const CENAS = { livraria: 'Na livraria' };
const FORMATO = { livraria: 'mp4' };

// dominante: 'direito' ou 'esquerdo'. Só muda a monovisão, a única lente com uma imagem diferente em cada olho.
export function montar(marcadas, dominante = 'direito') {
  const caps = [];
  for (const [cena, quando] of Object.entries(CENAS)) {
    const lista = [['Com catarata', 'catarata', 'catarata']];  // a catarata abre cada cena
    for (const [id, capitulos] of Object.entries(LENTES)) if (marcadas.includes(id)) lista.push(...capitulos);
    for (const [nome, voz, longe, perto = longe] of lista) {
      const [od, oe] = dominante === 'esquerdo' ? [perto, longe] : [longe, perto];
      caps.push({ cena: quando, nome, voz: `media/voz-${voz}.mp3`, od: `media/${cena}-${od}.${FORMATO[cena]}`, oe: `media/${cena}-${oe}.${FORMATO[cena]}` });
    }
  }
  return caps;
}
