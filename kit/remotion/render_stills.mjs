import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition, renderMedia} from '@remotion/renderer';
import path from 'path';
const only = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public')});
const browserExecutable = process.env.CHROME ?? '/usr/bin/google-chrome';
for (const id of only) {
  const comp = await selectComposition({serveUrl, id, browserExecutable});
  if (comp.durationInFrames === 1) {
    await renderStill({composition: comp, serveUrl, output: `out/${id}.png`, browserExecutable, imageFormat: 'png'});
    console.log('still', id);
  } else {
    await renderMedia({composition: comp, serveUrl, codec: 'h264', crf: 14, outputLocation: `out/${id}.raw.mp4`,
      browserExecutable, concurrency: 1, offthreadVideoCacheSizeInBytes: 512*1024*1024, chromiumOptions: {gl: 'swangle'}, timeoutInMilliseconds: 120000, onProgress: ({progress}) => { if (Math.round(progress*100)%10===0) process.stdout.write(`\r${Math.round(progress*100)}%`); }});
    console.log('\nvideo', id);
  }
}
