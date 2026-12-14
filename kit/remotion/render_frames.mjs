import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'path';
const frames = process.argv.slice(2).map(Number);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public')});
const browserExecutable = process.env.CHROME ?? '/usr/bin/google-chrome';
const comp = await selectComposition({serveUrl, id: 'AppPreview', browserExecutable});
console.log('frames', comp.durationInFrames);
for (const f of frames) {
  await renderStill({composition: comp, serveUrl, output: `out/pv_${f}.png`, frame: f, browserExecutable, imageFormat: 'jpeg', jpegQuality: 90});
}
