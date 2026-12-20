// lumina-sfx のレシピ・重ね合わせを、まとめて WAV に書き出す（1 回の node で全部）。
// 使い方: node render.mjs <lumina-sfx の置き場> <jobs.json>
// jobs.json: [{ "out": "絶対パス.wav", "seed": 数, "spec": { id, layers:[...], macros:{...} } }, ...]
// spec の書き方は lumina-sfx の references/scene-design.md（layers の id・gain・offsetSec・durationSec・params・macros）。
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [lumina, jobsPath] = process.argv.slice(2);
if (!lumina || !jobsPath) { console.error('usage: node render.mjs <lumina-sfx dir> <jobs.json>'); process.exit(2); }
const root = resolve(lumina);
const imp = (p) => import(pathToFileURL(resolve(root, p)).href);
const { loadDesign } = await imp('scripts/remix-design.mjs');
const { renderSound, DEFAULT_SEED } = await imp('engine/render.ts');
const { encodeWav } = await imp('engine/wav.ts');

const jobsAbs = resolve(jobsPath);
process.chdir(root);
const jobs = JSON.parse(await readFile(jobsAbs, "utf8"));
let ok = 0, bad = 0;
for (const job of jobs) {
  try {
    const { recipe } = await loadDesign(job.spec, root);
    const pcm = renderSound(recipe, { seed: (DEFAULT_SEED + (job.seed ?? 0) * 8191) >>> 0 });
    await mkdir(dirname(job.out), { recursive: true });
    await writeFile(job.out, Buffer.from(encodeWav(pcm)));
    ok++;
  } catch (e) {
    bad++;
    console.log(JSON.stringify({ out: job.out, error: String(e.message || e).slice(0, 300) }));
  }
}
console.log(JSON.stringify({ ok, bad }));
