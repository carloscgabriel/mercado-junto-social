import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'path';
// Quadros soltos de qualquer composição: node render_frames_id.mjs <id> <quadro> [quadro...]
const [id, ...rest] = process.argv.slice(2);
const frames = rest.map(Number);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public')});
const browserExecutable = process.env.CHROME ?? '/usr/bin/google-chrome';
// V1-15, V2… recebem o id do vídeo; as peças do kit (remix-, dica-, post-) já trazem as props
const key = id.replace(/-/g, '_');
const inputProps = /^(remix|dica|post|capa|banner|esquete|conversa)-/.test(id) ? {} : {id: key};
const comp = await selectComposition({serveUrl, id, browserExecutable, inputProps});
console.log('frames', comp.durationInFrames);
for (const f of frames) {
  await renderStill({composition: comp, serveUrl, output: `out/${id}_${f}.jpg`, frame: f, browserExecutable, imageFormat: 'jpeg', jpegQuality: 85, inputProps});
}
