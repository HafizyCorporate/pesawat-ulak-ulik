// Pembelian aksesoris. SAAT INI MODE TES: tidak ada uang yang ditagih.
// Untuk rilis, ganti `provider` dengan jembatan Google Play Billing / StoreKit yang punya bentuk sama:
//   buy(productId) -> Promise<{ ok, token }>   restore() -> Promise<string[]>
import { S, save } from './save.js';
const testProvider = { test: true, async buy(id) { await new Promise((r) => setTimeout(r, 700)); return { ok: true, token: 'TES-' + id }; }, async restore() { return Object.keys(S.own); } };
export const provider = testProvider;
export async function buy(id) { const r = await provider.buy(id); if (r.ok) { S.own[id] = provider.test ? 'tes' : r.token; save(); } return r.ok; }
/** pertanyaan untuk orang tua sebelum halaman bayar */
export function parentQuestion() { const a = 6 + Math.floor(Math.random() * 4), b = 6 + Math.floor(Math.random() * 7); return { q: `${a} × ${b}`, a: a * b }; }
