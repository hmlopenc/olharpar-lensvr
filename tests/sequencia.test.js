import { test } from 'node:test';
import assert from 'node:assert/strict';
import { montar, LENTES } from '../sequencia.js';

const nomes = caps => caps.map(c => `${c.cena} · ${c.nome}`);

test('a catarata abre a cena, mesmo sem lente marcada', () => {
  assert.deepEqual(nomes(montar([])), ['Na livraria · Com catarata']);
});

test('na ordem da spec, só com as lentes marcadas', () => {
  const caps = nomes(montar(['multifocal', 'monofocal']));  // a ordem da marcação não importa
  assert.deepEqual(caps, [
    'Na livraria · Com catarata', 'Na livraria · Lente monofocal', 'Na livraria · Lente multifocal',
  ]);
});

test('tórica em dois tempos e monovisão com OD longe e OE perto', () => {
  const caps = montar(['torica', 'monovisao']);
  assert.deepEqual(caps.map(c => [c.nome, c.od, c.oe]), [
    ['Com catarata', 'media/livraria-catarata.mp4', 'media/livraria-catarata.mp4'],
    ['Astigmatismo sem correção', 'media/livraria-astig.mp4', 'media/livraria-astig.mp4'],
    ['Lente tórica', 'media/livraria-monofocal.mp4', 'media/livraria-monofocal.mp4'],
    ['Monovisão', 'media/livraria-monofocal.mp4', 'media/livraria-perto.mp4'],
  ]);
});

test('todas as lentes marcadas: 7 capítulos, todos com o vídeo em media/', async () => {
  const { readdirSync } = await import('node:fs');
  const geradas = new Set(readdirSync(new URL('../media/', import.meta.url)).map(f => `media/${f}`));
  const caps = montar(Object.keys(LENTES));
  assert.equal(caps.length, 7);
  for (const c of caps) assert.ok(geradas.has(c.od) && geradas.has(c.oe), `${c.od} / ${c.oe}`);
});
