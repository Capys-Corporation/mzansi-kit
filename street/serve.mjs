// A small file server for looking at the page on this computer: node street/serve.mjs <folder> <port>
import { createServer } from 'node:http';
import { readFile, writeFile } from 'node:fs/promises';
import { join, normalize, extname } from 'node:path';
// With --take a page may also put the pictures of the ready sets into sets/ (see sets.js).
const [folder, port, take] = [process.argv[2], Number(process.argv[3]), process.argv.includes('--take')];
const KIND = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2', '.glb': 'model/gltf-binary' };
createServer(async (q, a) => {
  const path = normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/^([/\\]|\.\.)+/, '') || 'index.html';
  if (q.method === 'PUT') {
    if (!take || !/^sets[\\/][a-z]+\.webp$/.test(path)) { a.writeHead(403); return a.end(); }
    const parts = [];
    for await (const p of q) parts.push(p);
    await writeFile(join(folder, path), Buffer.concat(parts));
    return a.end('kept');
  }
  try { const b = await readFile(join(folder, path)); a.writeHead(200, { 'content-type': KIND[extname(path)] || 'application/octet-stream', 'cache-control': 'no-store' }); a.end(b); } catch { a.writeHead(404); a.end('not found'); }
}).listen(port, '127.0.0.1', () => console.log('http://localhost:' + port));
