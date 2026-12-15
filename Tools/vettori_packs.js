'use strict';
// Genera i valori di riferimento della scansione dei pack (FVoxPacks) dal codice di VoxShow 2D, che fa da riferimento:
// scanDubPacks di src/main/packs.js.
//
//   node Tools/vettori_packs.js [cartella di VoxShow 2D]
//        -> Source/VoxShowTests/Data/packs-casi.json, dai pack finti di Source/VoxShowTests/Data/packs-finti.json
//   node Tools/vettori_packs.js [cartella] --pack-reali
//        -> in più Saved/TestData/packs-reali.json, dai pack veri del PC (solo sul PC, mai nel repository)
//
// La cartella di VoxShow 2D è, nell'ordine: il primo argomento, la variabile VOXSHOW_2D, ..\voxshow.
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execSync } = require('child_process');

const root = path.resolve(__dirname, '..');
const args = process.argv.slice(2);
const real = args.includes('--pack-reali');
const positional = args.filter((a) => !a.startsWith('--'));
const twoD = path.resolve(positional[0] || process.env.VOXSHOW_2D || path.join(root, '..', 'voxshow'));
if (!fs.existsSync(path.join(twoD, 'src', 'main', 'packs.js'))) {
  console.error(`Non trovo VoxShow 2D in ${twoD}: passa la cartella come primo argomento.`);
  process.exit(1);
}
const { scanDubPacks } = require(path.join(twoD, 'src', 'main', 'packs.js'));
let commit = '?';
try { commit = execSync('git rev-parse --short HEAD', { cwd: twoD }).toString().trim(); } catch { /* non è un repository */ }

// Un pack come lo scrive FVoxDubPack::ToJson: i percorsi relativi alla cartella del pack, con le barre in avanti.
function summary(p) {
  const rel = (f) => (f ? path.relative(p.dir, f).split(path.sep).join('/') : null);
  return {
    key: p.key,
    source: p.source,
    title: p.title,
    authors: p.authors,
    subtitle: p.subtitle,
    readme: p.readme,
    icon: rel(p.iconPath),
    video: rel(p.videoPath),
    videoSize: p.videoSize,
    backing: rel(p.backingPath),
    clips: p.clips.map((c) => ({
      id: c.id,
      audio: rel(c.audioPath),
      image: rel(c.imagePath),
      caption: c.caption,
      timestamps: c.timestamps,
      characters: c.characters,
    })),
    characters: p.characters.map((c) => ({ name: c.name, lines: c.lines, preselected: c.preselected })),
  };
}

async function scan(roots) {
  const log = [];
  const packs = await scanDubPacks(roots, (m) => log.push(m));
  return { packs: packs.map(summary), log: log.length };
}

(async () => {
  // 1. I pack finti: si scrivono in una cartella temporanea e si leggono.
  const recipe = JSON.parse(fs.readFileSync(path.join(root, 'Source', 'VoxShowTests', 'Data', 'packs-finti.json'), 'utf8'));
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'voxshow-packs-'));
  for (const [rel, text] of Object.entries(recipe.files)) {
    const file = path.join(tmp, ...rel.split('/'));
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, text, 'utf8');
  }
  const finti = await scan([{ dir: tmp, source: 'prova' }]);
  fs.rmSync(tmp, { recursive: true, force: true });
  const out = path.join(root, 'Source', 'VoxShowTests', 'Data', 'packs-casi.json');
  fs.writeFileSync(out, JSON.stringify({ generato: `Tools/vettori_packs.js da VoxShow 2D ${commit}`, ...finti }, null, 1) + '\n');
  console.log(`${finti.packs.length} pack finti, ${finti.log} avvisi -> ${path.relative(root, out)}`);

  // 2. I pack veri del PC, dalle stesse cartelle di FVoxPacks::DefaultRoots.
  if (real) {
    const appData = process.env.APPDATA || '';
    const roots = [
      { dir: path.join(appData, 'VoxShow', 'game', 'packs_voice'), source: 'voxshow' },
      { dir: path.join(appData, 'YeahMaybe', 'ChoicerVoicer', 'game', 'packs_voice'), source: 'originale' },
    ];
    const veri = await scan(roots);
    const dir = path.join(root, 'Saved', 'TestData');
    fs.mkdirSync(dir, { recursive: true });
    const file = path.join(dir, 'packs-reali.json');
    fs.writeFileSync(file, JSON.stringify({ generato: `Tools/vettori_packs.js da VoxShow 2D ${commit}`, ...veri }, null, 1) + '\n');
    console.log(`${veri.packs.length} pack veri, ${veri.log} avvisi -> ${path.relative(root, file)}`);
  }
})();
