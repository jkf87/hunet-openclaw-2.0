'use strict';
// One command, one new output directory. The installed skill stays read-only.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {spawnSync}=require('node:child_process');
const {createRequire}=require('node:module');
const src=__dirname, cwd=process.cwd();
function run(cmd,args,options={}){
  const p=spawnSync(cmd,args,{windowsHide:true,stdio:'inherit',...options});
  if(p.error)throw p.error;
  if(p.status!==0)throw Error(path.basename(cmd)+' failed ('+p.status+')');
  return p.stdout;
}
function setup(){
  const lock=fs.readFileSync(path.join(src,'package-lock.json'));
  const key=crypto.createHash('sha256').update(lock).digest('hex').slice(0,12);
  const parent=path.join(cwd,'.bori-runtime-'+process.platform+'-'+process.arch+'-'+key);
  const modules=path.join(parent,'node_modules');
  if(!fs.existsSync(path.join(parent,'ready'))){
    fs.mkdirSync(parent,{recursive:true});
    if(fs.readdirSync(parent).length)throw Error('준비가 끝나지 않은 도구 폴더가 있습니다. 빈 작업 폴더에서 다시 시작하세요. '+parent);
    for(const f of ['package.json','package-lock.json'])fs.copyFileSync(path.join(src,f),path.join(parent,f),fs.constants.COPYFILE_EXCL);
    const args=['ci','--ignore-scripts','--include=optional','--no-audit','--no-fund','--fetch-retries=1'];
    console.log('첫 실행에만 렌더링 도구를 설치합니다.');
    if(process.platform==='win32')run(process.env.ComSpec||'cmd.exe',['/d','/c','npm',...args],{cwd:parent});
    else run('npm',args,{cwd:parent});
    fs.writeFileSync(path.join(parent,'ready'),key);
  }
  const local=createRequire(path.join(parent,'package.json'));
  local('@napi-rs/canvas');
  process.env.NODE_PATH=modules;
  for(const k of ['ffmpeg','ffprobe']){
    const tool=local('@'+k+'-installer/'+k).path;
    if(process.platform!=='win32')fs.chmodSync(tool,0o755);
    process.env[k.toUpperCase()]=tool;
    run(tool,['-version'],{stdio:'ignore'});
  }
}
function probe(file){
  return JSON.parse(run(process.env.FFPROBE,['-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames,duration,channels,sample_rate','-of','json',file],{stdio:['ignore','pipe','inherit']})).streams;
}
function verify(file,w,h,count,audio){
  const s=probe(file),v=s[0],a=s[1];
  if(v.codec_name!=='h264'||v.width!==w||v.height!==h||v.r_frame_rate!=='30/1'||+v.nb_frames!==count||
    (audio?(!a||a.codec_name!=='aac'||a.channels!==2||+a.sample_rate!==48000||Math.abs(+a.duration-count/30)>.08):s.length!==1))throw Error('영상 규격을 확인하세요. '+file);
  // Decode each frame at low resolution to check that it changes through the clip.
  const frames=run(process.env.FFMPEG,['-v','error','-xerror','-i',file,'-an','-vf','fps=5,scale=72:90','-pix_fmt','gray','-f','rawvideo','-'],{stdio:['ignore','pipe','inherit'],maxBuffer:4e6});
  const len=72*90,ids=new Set();
  for(let i=0;i<frames.length;i+=len)ids.add(crypto.createHash('sha256').update(frames.subarray(i,i+len)).digest('hex'));
  if(ids.size<8)throw Error('움직임이 부족합니다. '+file);
  return {streams:s,uniqueSamples:ids.size};
}
function main(){
  const args=process.argv.slice(2),mode=args.shift()||'all';
  if(!['all','cards','shorts','setup','check'].includes(mode)||!(args.length===0||args.length===2&&args[0]==='--input'&&args[1]))throw Error('node render.cjs all|cards|shorts|setup|check [--input briefing.json]');
  if(+process.versions.node.split('.')[0]<22)throw Error('Node.js 22 이상을 사용하세요.');
  delete process.env.BORI_INPUT;
  let input;
  if(args.length)input=require('./src/input.cjs').read(path.resolve(args[1]));
  if(mode==='check'){if(!input)throw Error('check --input briefing.json');console.log('입력 확인 완료');return}
  setup();
  if(mode==='setup'){console.log('렌더링 도구 준비 완료');return}
  const output=fs.mkdtempSync(path.join(cwd,'보리-'+new Date().toISOString().replace(/\D/g,'').slice(0,14)+'-'));
  console.log(output);
  if(input){
    process.env.BORI_INPUT=path.join(output,'briefing.json');
    fs.writeFileSync(process.env.BORI_INPUT,JSON.stringify(input,null,2));
  }else fs.copyFileSync(path.join(src,'data.csv'),path.join(output,'data.csv'));
  const report={mode,example:!input,media:{}};
  for(const name of ['cards','shorts']){
    if(mode!=='all'&&mode!==name)continue;
    const dir=path.join(output,name);
    run(process.execPath,[path.join(src,name+'.cjs'),dir]);
    if(name==='shorts'){
      if(input)require('./src/input.cjs').captions(input,dir);
      else for(const f of ['captions.srt','script.txt'])fs.copyFileSync(path.join(src,f),path.join(dir,f));
      report.media.shorts=verify(path.join(dir,'shorts.mp4'),1080,1920,input?1080:1139,true);
    }else{
      for(let i=1;i<=6;i++){
        const k='0'+i;
        const info=verify(path.join(dir,'instagram',k+'.mp4'),1080,1350,180,false);
        const gif=path.join(dir,'gif',k+'.gif'),buf=fs.readFileSync(gif),g=probe(gif)[0];
        if(g.width!==720||g.height!==900||g.codec_name!=='gif'||Math.abs(+g.duration-6)>.04||buf.length>=8000000||
          !buf.includes(Buffer.from('NETSCAPE2.0\x03\x01\x00\x00','binary')))throw Error('GIF 오류 '+k);
        for(const [d,e] of [['png','png'],['jpeg','jpg']]){
          const file=path.join(dir,d,k+'.'+e);const img=probe(file)[0];
          if(img.width!==1080||img.height!==1350)throw Error('정지 이미지 규격 오류 '+file);
        }
        report.media[k]={...info,gifBytes:buf.length,gifSeconds:+g.duration};
      }
      if([...fs.readFileSync(path.join(dir,'threads.txt'),'utf8')].length>500)throw Error('스레드 글을 줄이세요.');
    }
  }
  fs.writeFileSync(path.join(output,'verified.json'),JSON.stringify(report,null,2));
  console.log('검수 완료 '+output);
}
try{main()}catch(e){console.error(e.message);process.exitCode=1}
