'use strict';
// Un client minimo per il server di Unreal MCP dell'editor (http://localhost:8000/mcp), per gli script e per le
// sessioni che non hanno l'editor collegato come server MCP. Ogni chiamata apre una sessione, chiama, chiude.
//
//   node Tools/mcp_unreal.js tools                                  elenca gli strumenti
//   node Tools/mcp_unreal.js call <strumento> '<argomenti JSON>'    chiama uno strumento
//   node Tools/mcp_unreal.js call <strumento> @argomenti.json       ... con gli argomenti in un file (comodo da PowerShell)
//   node Tools/mcp_unreal.js python <script.py>                     esegue uno script Python nell'editor e ne stampa
//                                                                    il valore dell'ultima espressione
//   ... --immagini <cartella>                                     salva le immagini della risposta come PNG
//
// Gli strumenti dell'editor stanno dietro call_tool: per esempio
//   call call_tool '{"toolset_name":"SceneCaptureToolset.SceneCaptureToolset","tool_name":"Capture","arguments":{...}}'
//
// Porta e percorso: UNREAL_MCP_URL, se c'è (per esempio http://localhost:8000/mcp).
const URL_MCP = process.env.UNREAL_MCP_URL || 'http://localhost:8000/mcp';
let session = null;
let nextId = 1;

async function rpc(method, params, notification = false) {
  const body = { jsonrpc: '2.0', method, ...(params ? { params } : {}), ...(notification ? {} : { id: nextId++ }) };
  const headers = { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream' };
  if (session) headers['Mcp-Session-Id'] = session;
  const res = await fetch(URL_MCP, { method: 'POST', headers, body: JSON.stringify(body) });
  session = res.headers.get('mcp-session-id') || session;
  if (notification) return null;
  const type = res.headers.get('content-type') || '';
  const text = await res.text();
  if (!res.ok) throw new Error(`${method}: HTTP ${res.status} ${text.slice(0, 300)}`);
  let msg;
  if (type.includes('text/event-stream')) {
    const data = text.split('\n').filter((l) => l.startsWith('data:')).map((l) => l.slice(5).trim());
    msg = data.map((d) => JSON.parse(d)).find((m) => m.id !== undefined) || JSON.parse(data[data.length - 1]);
  } else msg = JSON.parse(text);
  if (msg.error) throw new Error(`${method}: ${JSON.stringify(msg.error)}`);
  return msg.result;
}

async function open() {
  const init = await rpc('initialize', {
    protocolVersion: '2025-06-18',
    capabilities: {},
    clientInfo: { name: 'voxshow-tools', version: '1' },
  });
  await rpc('notifications/initialized', null, true);
  return init;
}

async function close() {
  if (!session) return;
  try { await fetch(URL_MCP, { method: 'DELETE', headers: { 'Mcp-Session-Id': session } }); } catch { /* il server può essere già chiuso */ }
}

function show(result, imageDir) {
  let n = 0;
  for (const c of result.content || []) {
    if (c.type === 'image' && imageDir && c.data) {
      const fs = require('fs');
      const path = require('path');
      fs.mkdirSync(imageDir, { recursive: true });
      const file = path.join(imageDir, `immagine-${++n}.png`);
      fs.writeFileSync(file, Buffer.from(c.data, 'base64'));
      console.log(`[immagine salvata in ${file}]`);
    } else if (c.type === 'text') console.log(c.text);
    else console.log(`[${c.type}${c.mimeType ? ' ' + c.mimeType : ''}${c.data ? `, ${c.data.length} caratteri base64` : ''}]`);
  }
  if (result.structuredContent) console.log(JSON.stringify(result.structuredContent, null, 1));
  if (result.isError) process.exitCode = 1;
}

(async () => {
  const argv = process.argv.slice(2);
  const imgIdx = argv.indexOf('--immagini');
  const imageDir = imgIdx >= 0 ? argv.splice(imgIdx, 2)[1] : null;
  const [cmd, a, b] = argv;
  const init = await open();
  if (cmd === 'info') console.log(JSON.stringify(init, null, 1));
  else if (cmd === 'tools') {
    const r = await rpc('tools/list', {});
    for (const t of r.tools) console.log(`${t.name}: ${(t.description || '').split('\n')[0]}`);
  } else if (cmd === 'call') {
    const args = !b ? {} : JSON.parse(b.startsWith('@') ? require('fs').readFileSync(b.slice(1), 'utf8').replace(/^\uFEFF/, '') : b);
    show(await rpc('tools/call', { name: a, arguments: args }), imageDir);
  } else if (cmd === 'python') {
    const content = require('fs').readFileSync(a, 'utf8').replace(/^\uFEFF/, ''); // PowerShell 5.1 scrive il BOM
    show(await rpc('tools/call', {
      name: 'call_tool',
      arguments: {
        toolset_name: 'editor_toolset.toolsets.python_scripting.PythonScriptingTools',
        tool_name: 'execute_python',
        arguments: { script: { language: 'Python', content } },
      },
    }), imageDir);
  } else {
    console.error('uso: node Tools/mcp_unreal.js info | tools | call <strumento> [argomenti JSON | @file] | python <script.py>');
    process.exitCode = 2;
  }
  await close();
})().catch(async (e) => { console.error(e.message); await close(); process.exit(1); });
