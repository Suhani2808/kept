import test from 'node:test';
import assert from 'node:assert/strict';
import { parseCSV, readOrders, findPromises, analyse, preflight, simulate, SAMPLE_ADS, adjustedGap } from '../core.js';

test('CSV handles quotes, commas and line breaks', () => {
  assert.deepEqual(parseCSV('a,b\n"x, ""y""","line\nbreak"\n'), [{ a: 'x, "y"', b: 'line\nbreak' }]);
  assert.deepEqual(parseCSV(''), []);
});
test('reads courier wording and reports rows it cannot use', () => {
  const { orders, skipped } = readOrders('Ad Name,Payment Mode,Current Status,RTO Reason\nA,COD,RTO Delivered,Refused\nA,Prepaid,Delivered,\nA,COD,In Transit,\n,COD,Delivered,\n');
  assert.deepEqual(orders.map(o => o.state), ['back', 'kept', 'open']);
  assert.deepEqual(orders.map(o => o.cod), [true, false, true]);
  assert.deepEqual(skipped, [5]);
});
test('finds the exact words of a promise', () => {
  assert.deepEqual(findPromises('Free size kurta, delivered in 2 days').map(p => [p.id, p.words.toLowerCase()]), [['speed', 'in 2 days'], ['fit', 'free size']]);
  assert.deepEqual(findPromises('We started with one hoodie'), []);
});
test('finds the planted causes in the sample', () => {
  const r = analyse(simulate(7), SAMPLE_ADS);
  assert.deepEqual(r.promises.filter(p => p.verdict === 'broken').map(p => p.id).sort(), ['fit', 'speed']);
});
test('cash on delivery alone is not blamed on the promise', () => {
  const mk = (cod, n, back) => Array.from({ length: n }, (_, i) => ({ cod, state: i < back ? 'back' : 'kept' }));
  const g = adjustedGap([...mk(true, 400, 120), ...mk(false, 100, 5)], [...mk(true, 100, 30), ...mk(false, 400, 20)]);
  assert.ok(Math.abs(g.gap) < 1e-9);
});
test('stays quiet when there are too few orders', () => {
  assert.ok(analyse(simulate(3, undefined, 12), SAMPLE_ADS).promises.every(p => p.verdict === 'wait'));
});
test('pre-launch check uses the brand’s own history', () => {
  const r = analyse(simulate(7), SAMPLE_ADS), c = preflight('Fits everyone! Guaranteed.', r);
  assert.equal(c.find(x => x.id === 'fit').verdict, 'broken');
  assert.equal(c.find(x => x.id === 'result').verdict, 'new');
});
test('no orders gives a clean empty result', () => assert.equal(analyse([], SAMPLE_ADS).done, 0));
