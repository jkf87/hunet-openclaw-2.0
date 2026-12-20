'use strict';

const fs = require('node:fs/promises');
const path = require('node:path');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const { pipeline } = require('node:stream/promises');
const { width, height, fps, frameCount, cards, drawCard, caption, createCanvas } = process.env.BORI_INPUT ? require('./src/custom.cjs') : require('./src/card-draw.cjs');

const ffmpeg = process.env.FFMPEG || 'ffmpeg';
const outputFolders = ['instagram', 'gif', 'png', 'jpeg'];
const gifLimit = 8_000_000;

function exitStatus(child, name) {
  return once(child, 'exit').then(([code, signal]) => {
    if (code !== 0) throw new Error(name + ' exited with ' + (signal || code));
  });
}

async function rawFrames(index) {
  const canvas = createCanvas(width, height);
  for (let frame = 0; frame < frameCount; frame++) {
    drawCard(canvas, index, frame);
    if (!process.stdout.write(Buffer.from(canvas.data()))) await once(process.stdout, 'drain');
  }
}

async function renderVideo(index, root, name) {
  const gifPath = path.join(root, 'gif', name + '.gif');
  const gifSize = '720:900';
  const gifFilter = '[0:v]fps=15:start_time=0,scale=' + gifSize
    + ':flags=lanczos,split[gif-image][hist];[hist]palettegen[pal];'
    + '[gif-image][pal]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle[gif]';
  const filters = '[0:v]scale=out_color_matrix=bt709,format=yuv420p[reel];' + gifFilter;
  const encoder = spawn(ffmpeg, [
    '-hide_banner', '-loglevel', 'error', '-nostdin', '-y', '-filter_complex_threads', '2',
    '-f', 'rawvideo', '-pixel_format', 'rgba', '-video_size', width + 'x' + height,
    '-framerate', String(fps), '-i', 'pipe:0', '-filter_complex', filters,
    '-map', '[reel]', '-an', '-c:v', 'libx264', '-threads', '4', '-preset', 'fast',
    '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
    '-color_trc', 'bt709', '-movflags', '+faststart', path.join(root, 'instagram', name + '.mp4'),
    '-map', '[gif]', '-an', '-c:v', 'gif', '-threads', '1', '-loop', '0', '-final_delay', '7', gifPath,
  ], { windowsHide: true, shell: false, stdio: ['pipe', 'inherit', 'inherit'] });
  const worker = spawn(process.execPath, [__filename, '--raw', String(index)], {
    windowsHide: true, shell: false, stdio: ['ignore', 'pipe', 'inherit'],
  });
  try {
    await Promise.all([
      exitStatus(encoder, 'FFmpeg ' + name), exitStatus(worker, 'Card worker ' + name),
      pipeline(worker.stdout, encoder.stdin),
    ]);
  } catch (error) {
    worker.kill();
    encoder.kill();
    throw error;
  }
  const size = (await fs.stat(gifPath)).size;
  if (size >= gifLimit) throw new Error(name + '.gif exceeds the 8 MB limit: ' + size + ' bytes');
}

async function writeStills(root) {
  const tileWidth = 272;
  const tileHeight = 340;
  const board = createCanvas(3 * tileWidth, 2 * tileHeight);
  const context = board.getContext('2d');
  context.imageSmoothingQuality = 'high';

  for (let index = 0; index < cards.length; index++) {
    const name = String(index + 1).padStart(2, '0');
    const canvas = createCanvas(width, height);
    drawCard(canvas, index);
    context.drawImage(canvas, (index % 3) * tileWidth, Math.floor(index / 3) * tileHeight,
      tileWidth, tileHeight);
    await fs.writeFile(path.join(root, 'png', name + '.png'), await canvas.encode('png'));
    await fs.writeFile(path.join(root, 'jpeg', name + '.jpg'), await canvas.encode('jpeg', 94));
  }
  await fs.writeFile(path.join(root, 'board.png'), await board.encode('png'));
  await fs.writeFile(path.join(root, 'instagram.txt'), caption());
  const threads = caption(true);
  if ([...threads].length > 500) throw new Error('Threads caption exceeds 500 characters.');
  await fs.writeFile(path.join(root, 'threads.txt'), threads);
}

async function build(destination) {
  await fs.mkdir(destination, { recursive: true });
  const scratch = await fs.mkdtemp(path.join(destination, '.cards-build-'));
  try {
    await Promise.all(outputFolders.map(folder => fs.mkdir(path.join(scratch, folder))));
    await writeStills(scratch);
    // Two cards at a time: palettegen holds frames in memory until the palette is ready.
    for (let index = 0; index < cards.length; index += 2) {
      const batch = [index, index + 1].filter(card => card < cards.length);
      const results = await Promise.allSettled(batch.map(async card => {
        const name = String(card + 1).padStart(2, '0');
        await renderVideo(card, scratch, name);
        console.log('Rendered ' + name);
      }));
      const failure = results.find(result => result.status === 'rejected');
      if (failure) throw failure.reason;
    }

    for (const folder of outputFolders) {
      const target = path.join(destination, folder);
      await fs.mkdir(target, { recursive: true });
      for (const file of await fs.readdir(path.join(scratch, folder))) {
        await fs.rename(path.join(scratch, folder, file), path.join(target, file));
      }
    }
    for (const file of ['board.png', 'instagram.txt', 'threads.txt']) {
      await fs.rename(path.join(scratch, file), path.join(destination, file));
    }
  } finally {
    await fs.rm(scratch, { recursive: true, force: true });
  }
}

const [mode, index] = process.argv.slice(2);
const job = mode === '--raw' ? rawFrames(Number(index)) : build(path.resolve(mode || '.'));
job.catch(error => {
  console.error(error);
  process.exitCode = 1;
});
