'use strict';
// Custom briefings use only the character art and instrumental track.
const fs=require('node:fs'),{once}=require('node:events');
const {createCanvas}=require('@napi-rs/canvas');
const {setContext,sheet,txt,rect,line,rr,place,squirrel,bird,sceneBG,flash,tag,shade,ink,iv,gold,brick,blue}=require('./draw.cjs');
const {topic,source,cards}=require('./input.cjs').read(process.env.BORI_INPUT);
const width=1080,height=1350,fps=30,cycleFrames=90,frameCount=180;
function caption(short){
  return [topic,'',...cards.map(c=>short ? c.title+' '+c.accent : c.title+' '+c.accent+'\n'+c.note),'','출처  '+source].join('\n')+'\n';
}
function render(c,i,f,vertical){
  const b=cards[i],theta=(f%90)*Math.PI/45,tilt=Math.sin(theta),pulse=.5-.5*Math.cos(theta);
  const t=1.25+.44*tilt,up=vertical?459:300,down=up+835,H=vertical?1920:1350;
  setContext(c);c.save();c.lineCap=c.lineJoin='round';
  rect(0,0,width,H,'#161519');
  c.save();c.beginPath();c.rect(0,up-24,width,883);c.clip();c.translate(0,up);
  sceneBG(.4*tilt,[1,0,3,2,1,0][i]);
  const duo=i===0||i===5;
  const highlight=i===1||i===3?blue:brick;
  if(duo){
    shade(284,724,205);shade(793,724,188);
    squirrel(290,475-12*pulse,.97,t,i?'star':'huh',.05+.09*tilt,.12+.27*pulse,pulse,1);
    bird(790,473+12*pulse,.98,t,i?'smile':'puzzled',-.07-.09*tilt,.39-.27*pulse,1-pulse,-1);
    place(536,133,1,-.025,()=>{tag(b.point,0,0,730,ink,gold,75)});
  }else{
    const left=i===1||i===3;
    const x=left?333:750,hero=left?818:270;
    shade(hero,720,196);
    if(left)bird(hero,468-12*pulse,.95,t,i===1?'look':'puzzled',-.1+.11*tilt,.14,.15+.59*pulse,-1);
    else squirrel(hero,478+12*pulse,.91,t,'smile',.085+.095*tilt,.21,.2+.65*pulse,1);
    place(x,377+9*tilt,1,-.037*(left?1:-1),()=>{
      rr(-266,-169,544,374,25,'#bd8952',8);
      rr(-276,-183,544,369,25,iv,8);
      rr(-276,-183,544,93,22,highlight,7);
      txt(topic,-4,-136,47,iv,'PM',485);
      txt(b.point,-4,34,122,highlight,'PB',484);
      line(-177,127,-177+354*(.56+.44*pulse),127,12,'#f5bd31');
    });
  }
  flash(82,141,.55+.24*pulse,gold);flash(979,181,.53+.21*tilt);
  c.restore();
  const topH=up+26;
  if(vertical)c.drawImage(sheet,0,0,width,470,0,0,width,topH);
  else c.drawImage(sheet,0,144,width,326,0,0,width,326);
  c.drawImage(sheet,0,1434,width,486,0,down-26,width,H-down+26);
  const mid=vertical?491:540,maxW=vertical?855:960;
  txt(b.title,mid,vertical?200:99,102,'#fffdf7','BH',maxW);
  txt(b.accent,mid,vertical?333:220,117,gold,'BH',maxW);
  if(vertical){
    const cue=[b.title+' '+b.accent,b.point,b.note][Math.floor(f/60)];
    txt(cue,500,1390,78,f<60?iv:gold,'PB',862);
    txt(topic,93,1528,51,iv,'PM',573,0,ink,'left');
    txt('출처  '+source,93,1601,39,'#e1dad0','PM',611,0,ink,'left');
    line(92,1664,873,1664,8,'#5e554b');
    line(92,1664,92+781*(i+f/180)/6,1664,8,gold);
    squirrel(823,1548,.4,t,'smile',.08*tilt,.08,pulse,-1,true);
  }else{
    txt(b.note,57,1198,51,iv,'PB',811,0,ink,'left');
    line(57,1246,854,1246,2,'#ffffff33');
    txt(source+'   ·   '+(i+1)+'/6',57,1288,36,'#e5ddd2','PM',804,0,ink,'left');
    squirrel(960,1231,.39,t,'look',-.04+.1*tilt,.12,.25*pulse,-1,true);
  }
  c.restore();
}
function drawCard(canvas,index,frame=0){render(canvas.getContext('2d'),index,frame,false)}
async function main(){
  const [, ,cmd,dest]=process.argv;
  if(cmd==='raw'){
    const canvas=createCanvas(1080,1920),c=canvas.getContext('2d');
    for(let i=0;i<6;i++)for(let j=0;j<180;j++){
      render(c,i,j,true);
      if(!process.stdout.write(Buffer.from(canvas.data())))await once(process.stdout,'drain');
    }
  }else if(cmd==='cover'||cmd==='board'){
    const board=cmd==='board',v=createCanvas(board?810:1080,board?960:1920),c=v.getContext('2d');
    for(let i=0;i<(board?6:1);i++){
      c.save();
      if(board){c.translate(i%3*270,Math.floor(i/3)*480);c.scale(.25,.25);c.beginPath();c.rect(0,0,1080,1920);c.clip()}
      render(c,i,board?135:35,true);c.restore();
    }
    fs.writeFileSync(dest,v.toBuffer('image/png'));
  }else throw Error('Expected raw, board or cover');
}
module.exports={width,height,fps,cycleFrames,frameCount,cards,drawCard,caption,createCanvas};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1});
