// Simulated brands where the true cause is known. Counts how often Kept is right.
import { risk, analyse, simulate, SAMPLE_ADS } from '../core.js';
const N = 300;
for (const per of [100, 220, 500]) {
  let found = 0, want = 0, wrong = 0, quiet = 0;
  for (let s = 0; s < N; s++) {
    const r = analyse(simulate(1000 + s, undefined, per), SAMPLE_ADS).promises.filter(p => p.verdict === 'broken').map(p => p.id);
    want += 2; found += ['fit', 'speed'].filter(x => r.includes(x)).length; wrong += r.some(x => !['fit', 'speed'].includes(x));
    quiet += analyse(simulate(9000 + s, {}, per), SAMPLE_ADS).promises.some(p => p.verdict === 'broken');
  }
  console.log(`${per} orders per ad: broken promises found ${(found / want * 100).toFixed(0)}%, innocent promise blamed beside a real one ${(wrong / N * 100).toFixed(1)}%, false alarm when nothing is wrong ${(quiet / N * 100).toFixed(1)}%`);
}
let a = 0, c = 0, n = 0;
for (let s = 0; s < 60; s++) { const r = risk(simulate(5000 + s), SAMPLE_ADS); a += r.auc; c += r.caught; n++; }
console.log(`return risk on unseen orders, ${n} brands: AUC ${(a / n).toFixed(2)}, riskiest 20% of orders hold ${(c / n * 100).toFixed(0)}% of returns`);
