'use strict';
// Genera i casi di prova del lettore dei pack (FVoxGodotConfig) dal codice di VoxShow 2D, che fa da riferimento:
// ogni caso è un testo e quello che ne ricava parseGodotConfig di src/main/godotcfg.js.
//
//   node Tools/vettori_godotcfg.js [cartella di VoxShow 2D]           -> Source/VoxShowTests/Data/godotcfg-casi.json
//   node Tools/vettori_godotcfg.js [cartella] --pack-reali [cartella pack]
//        -> in più Saved/TestData/godotcfg-pack-reali.json con i file veri dei pack (solo sul PC, mai nel repository)
//
// La cartella di VoxShow 2D è, nell'ordine: il primo argomento, la variabile VOXSHOW_2D, ..\voxshow.
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const root = path.resolve(__dirname, '..');
const args = process.argv.slice(2);
const realIdx = args.indexOf('--pack-reali');
const realDir = realIdx >= 0 ? args[realIdx + 1] : null;
const positional = args.filter((a, i) => !a.startsWith('--') && (realIdx < 0 || i !== realIdx + 1));
const twoD = path.resolve(positional[0] || process.env.VOXSHOW_2D || path.join(root, '..', 'voxshow'));
if (!fs.existsSync(path.join(twoD, 'src', 'main', 'godotcfg.js'))) {
  console.error(`Non trovo VoxShow 2D in ${twoD}: passa la cartella come primo argomento.`);
  process.exit(1);
}
const { parseGodotConfig } = require(path.join(twoD, 'src', 'main', 'godotcfg.js'));
const { ini } = require(path.join(twoD, 'src', 'main', 'editor', 'export.js'));
let commit = '?';
try { commit = execSync('git rev-parse --short HEAD', { cwd: twoD }).toString().trim(); } catch { /* non è un repository */ }

// I numeri che JSON non sa scrivere diventano {"$number": "NaN" | "Infinity" | "-Infinity"}.
const encode = (v) => {
  if (typeof v === 'number' && !Number.isFinite(v)) return { $number: String(v) };
  if (Array.isArray(v)) return v.map(encode);
  if (v && typeof v === 'object') return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, encode(x)]));
  return v;
};
const make = (name, text) => {
  const warnings = [];
  const expected = parseGodotConfig(text, (m) => warnings.push(m));
  return { name, text, expected: encode(expected), warnings: warnings.length };
};

const cases = [];
// 1. I casi di test/scan-check.js
cases.push(make('scan-check: casi base', '[data]\r\n\r\ncaption="[A] \\"ciao\\"\\n"\r\nimage="x.png"\r\ndub_timestamps=[0.320, 2]\r\ndub_characters=PackedStringArray("A", "B")\r\nflag=true\r\nbad=@@@\r\n'));
cases.push(make('scan-check: tipi generici e dizionari', '[data]\ntags=Array[String](["x", "y"])\nd={\n"a": 1,\n"b": [1, 2]\n}\n'));

// 2. Andata e ritorno con lo scrittore della Sala montaggio (test/editor-check.js, «i file del pack»)
const hard = ['Lei: "Ciao!"', 'C:\\percorso\\"strano"\\', 'riga uno\nriga due', '“Ha detto «no»” — poi basta…', 'faccine 😀👩‍🚀 e 日本語', '[data]', 'a=b', '; commento', '# no', '\\n non è un a capo', "l'altra", ']', ','];
for (const t of hard) {
  cases.push(make(`editor-check: ${JSON.stringify(t)}`, ini({ caption: t, dub_timestamps: [1.5, 0.001], dub_characters: [t, 'B'], vuoto: [], niente: undefined, n: 3 })));
}
cases.push(make('editor-check: a capo di Windows e tabulazioni', ini({ a: 'x\r\ny\tz' })));

// 3. Casi limite delle regole del lettore
const extra = {
  'file vuoto': '',
  'solo commenti': '; uno\n# due\n   ; tre',
  'BOM in testa': '\ufeff[data]\na=1\n',
  'chiave prima di ogni sezione': 'a=1\n[data]\nb=2\n',
  'sezione con spazi': '[  data  ]\na=1\n',
  'sezione senza chiusura sulla riga': '[data\na=1\n',
  'riga senza uguale': '[data]\nsolo testo\na=1\n',
  'chiave vuota': '[data]\n=5\na=1\n',
  'chiave ripetuta: vince l’ultima': '[data]\na=1\na=2\n',
  'chiave con spazi intorno': '[data]\n   chiave   =   "v"\n',
  'valore mancante': '[data]\na=\nb=2\n',
  'stringa non chiusa': '[data]\na="senza fine\nb=2\n',
  'escape': '[data]\na="\\t\\r\\b\\f\\/\\\'\\q\\\\"\n',
  'escape \\u': '[data]\na="\\u00e8 \\u20AC \\uzz12 \\u12"\n',
  'escape \\U': '[data]\na="\\U01F600 \\U110000 \\U00004"\n',
  'numeri': '[data]\na=-.5\nb=+3\nc=5.\nd=1e5\ne=1.5E-3\nf=-0\ng=007\nh=1e\ni=2.5e+2x\n',
  'numero lunghissimo': '[data]\na=' + '1'.repeat(80) + '\n',
  'parole speciali': '[data]\na=true\nb=false\nc=null\nd=nil\ne=inf\nf=inf_neg\ng=nan\nh=parola\n',
  'StringName e NodePath': '[data]\na=&"nome"\nb=^"a/b"\nc=&nome\n',
  'costruttori': '[data]\nv=Vector2(1, 2)\nc=Color(1,0.5,0,1)\np=PackedStringArray()\nq=PackedFloat32Array(0.5)\nr=Array[Dictionary]([{"a": 1}])\ns=Rect2 ( 1 , 2 )\n',
  'costruttore malformato': '[data]\na=Vector2(1 2)\nb=3\n',
  'array su più righe con commenti': '[data]\na=[\n  1, ; uno\n  2 # due\n  ,3\n]\n',
  'array malformato': '[data]\na=[1 2]\nb=[1,\n',
  'dizionari annidati e chiavi non stringa': '[data]\nd={1: "uno", 1.5: [2], true: {}, null: 0, "x": {"y": {"z": []}}}\n',
  'dizionario malformato': '[data]\nd={"a" 1}\ne={"a": 1 "b": 2}\n',
  'carattere inatteso': '[data]\na=@x\nb=)\n',
  'annidamento eccessivo': '[data]\na=' + '['.repeat(70) + ']'.repeat(70) + '\nb=1\n',
  'annidamento al limite': '[data]\na=' + '['.repeat(64) + ']'.repeat(64) + '\n',
  'roba dopo il valore': '[data]\na=1 coda\nb="x" "y"\nc=2\n',
  'spazi unicode': '[data]\u00a0\na=\u3000"x"\n\u2028b=1\n',
  'a capo di Windows ovunque': '[data]\r\na = [1,\r\n2]\r\nb="c"\r\n',
  'più sezioni': '[uno]\na=1\n[due]\na=2\n[uno]\nb=3\n',
  'tipo generico annidato': '[data]\na=Array[Array[int]]([[1], [2]])\nb=Array[int] ([3])\n',
  'tipo generico senza costruttore': '[data]\na=Foo[bar]\nb=1\n',
};
for (const [name, text] of Object.entries(extra)) cases.push(make(name, text));

const out = path.join(root, 'Source', 'VoxShowTests', 'Data', 'godotcfg-casi.json');
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, JSON.stringify({ source: `voxshow ${commit}, src/main/godotcfg.js`, generator: 'Tools/vettori_godotcfg.js', cases }, null, 1) + '\n');
console.log(`${cases.length} casi in ${path.relative(root, out)} (VoxShow 2D ${commit})`);

if (realDir) {
  const real = [];
  const walk = (dir) => {
    for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
      const p = path.join(dir, e.name);
      if (e.isDirectory()) walk(p);
      else if (/\.(ini|cfg|txt)$/i.test(e.name) && fs.statSync(p).size < 1 << 20) real.push(make(path.relative(realDir, p), fs.readFileSync(p, 'utf8')));
    }
  };
  walk(realDir);
  const outReal = path.join(root, 'Saved', 'TestData', 'godotcfg-pack-reali.json');
  fs.mkdirSync(path.dirname(outReal), { recursive: true });
  fs.writeFileSync(outReal, JSON.stringify({ source: `voxshow ${commit}`, cases: real }) + '\n');
  console.log(`${real.length} file veri dei pack in ${path.relative(root, outReal)}`);
}
