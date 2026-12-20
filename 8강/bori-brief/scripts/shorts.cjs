/* Run after npm install. Output goes into its own folder every time. */
const {spawn,spawnSync}=require('node:child_process'),fs=require('node:fs'),p=require('node:path');
process.chdir(__dirname);
require.resolve('@napi-rs/canvas');
const tool=process.env.FFMPEG||'ffmpeg';
if(spawnSync(tool,['-version']).status!==0)throw Error('Install FFmpeg or set FFMPEG to the binary.');
const folder=p.resolve(process.argv[2]);fs.mkdirSync(folder);
const custom=!!process.env.BORI_INPUT;
const src=custom?'src/custom.cjs':'src/draw.cjs';
for(const op of ['cover','board']){
 let r=spawnSync(process.execPath,[src,op,p.join(folder,op+'.png')],{stdio:'inherit'}); if(r.status!==0)throw Error(op);
}
const dst=p.join(folder,'shorts.mp4');
const render=spawn(process.execPath,[src,'raw','1'],{stdio:['ignore','pipe','inherit']});
const encode=spawn(tool,['-loglevel','error','-n','-f','rawvideo','-video_size','1080x1920','-pix_fmt','rgba','-framerate','30','-i','-','-i',custom?'audio/music.m4a':'audio/premix.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-threads','6','-crf','16','-preset','veryfast','-af','volume=-0.720dB','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-metadata',custom?'title=업무 브리핑':'title=한빛부품 | 250원 올랐는데 내렸다고?',dst],{stdio:['pipe','ignore','inherit']});
render.stdout.pipe(encode.stdin);encode.stdin.on('error',()=>render.kill());
render.on('exit',code=>{if(code!==0){encode.kill();process.exitCode=1}});
encode.on('exit',code=>{if(code!==0){render.kill();process.exitCode=1}else if(!process.exitCode)console.log(dst)});
