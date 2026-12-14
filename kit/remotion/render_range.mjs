import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import path from 'path';
const [id, a, b, out] = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public')});
const browserExecutable = process.env.CHROME ?? '/usr/bin/google-chrome';
const comp = await selectComposition({serveUrl, id, browserExecutable});
await renderMedia({composition: comp, serveUrl, codec: 'h264', crf: 14, outputLocation: out + '.tmp.mp4',
  frameRange: [Number(a), Number(b)], browserExecutable, concurrency: 2});
const fs = await import('fs'); fs.renameSync(out + '.tmp.mp4', out);
console.log('ok', id, a, b, out);
