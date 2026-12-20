'use strict';
const fs=require('node:fs'),path=require('node:path');
function read(file){
  const b=JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''));
  function text(o,k,limit,context=''){
    const t=o?.[k];
    if(typeof t!=='string'||!t.trim()||[...t.trim()].length>limit||/[\u0000-\u001f]/u.test(t))throw Error(context+k+' 항목은 줄바꿈 없이 1~'+limit+'자로 적으세요.');
    return t.trim().normalize('NFC');
  }
  if(!Array.isArray(b?.cards)||b.cards.length!==6)throw Error('cards에 카드 여섯 장을 넣으세요.');
  return {topic:text(b,'topic',14),source:text(b,'source',26),cards:b.cards.map((c,i)=>{
    const row={};for(const [k,len] of Object.entries({title:14,accent:14,point:12,note:25}))row[k]=text(c,k,len,(i+1)+'장 ');
    return row;
  })};
}
function captions(b,folder){
  const ts=s=>'00:00:'+String(s).padStart(2,'0')+',000';
  const cue=b.cards.flatMap(c=>[c.title+' '+c.accent,c.point,c.note]);
  fs.writeFileSync(path.join(folder,'captions.srt'),cue.map((t,i)=>[i+1,ts(i*2)+' --> '+ts(i*2+2),t,''].join('\n')).join('\n'));
  fs.writeFileSync(path.join(folder,'script.txt'),cue.join('\n')+'\n');
}
module.exports={read,captions};
