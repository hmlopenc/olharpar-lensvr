import { test } from 'node:test';
import assert from 'node:assert/strict';
import { montar, LENTES } from '../sequencia.js';

const nomes = caps => caps.map(c => `${c.cena} · ${c.nome}`);

test('a catarata abre a cena, mesmo sem lente marcada', () => {
  assert.deepEqual(nomes(montar([])), ['Na livraria · Com catarata']);
});

test('na ordem da spec, só com as lentes marcadas', () => {
  const caps = nomes(montar(['trifocal', 'bifocal', 'monofocal']));  // a ordem da marcação não importa
  assert.deepEqual(caps, [
    'Na livraria · Com catarata', 'Na livraria · Lente monofocal', 'Na livraria · Multifocal Bifocal',
    'Na livraria · Multifocal Trifocal',
  ]);
});

test('tórica em dois tempos e monovisão com o olho dominante para longe', () => {
  const caps = montar(['torica', 'monovisao']);
  assert.deepEqual(caps.map(c => [c.nome, c.od, c.oe]), [
    ['Com catarata', 'media/livraria-catarata.mp4', 'media/livraria-catarata.mp4'],
    ['Astigmatismo sem correção', 'media/livraria-astig.mp4', 'media/livraria-astig.mp4'],
    ['Lente tórica', 'media/livraria-monofocal.mp4', 'media/livraria-monofocal.mp4'],
    ['Monovisão', 'media/livraria-monofocal.mp4', 'media/livraria-perto.mp4'],
  ]);
  const esquerdo = montar(['torica', 'monovisao'], 'esquerdo');
  assert.deepEqual([esquerdo.at(-1).od, esquerdo.at(-1).oe], ['media/livraria-perto.mp4', 'media/livraria-monofocal.mp4']);
  assert.deepEqual(esquerdo.slice(0, -1), caps.slice(0, -1));  // as outras lentes não mudam com o olho dominante
});

test('todas as lentes marcadas: 8 capítulos, todos com o vídeo em media/', async () => {
  const { readdirSync } = await import('node:fs');
  const geradas = new Set(readdirSync(new URL('../media/', import.meta.url)).map(f => `media/${f}`));
  const caps = montar(Object.keys(LENTES));
  assert.equal(caps.length, 8);
  for (const c of caps) assert.ok([c.od, c.oe, c.voz].every(a => geradas.has(a)), `${c.od} / ${c.oe} / ${c.voz}`);
  assert.equal(new Set(caps.map(c => c.voz)).size, 8);  // cada lente com a sua fala
});
