/* Original vector animation for the fictional Hanbit Parts price brief. */
const {createCanvas,GlobalFonts,Path2D}=require('@napi-rs/canvas'),fs=require('fs'),path=require('path'),os=require('os');
const tm=require('./timing.json'),{sin,cos,PI,abs,min,max,round,pow}=Math, D=2*PI;
const fonts=path.join(__dirname,'../fonts');
for(let [name,file] of [['PB','Pretendard-Black.ttf'],['PM','Pretendard-ExtraBold.ttf'],['GG','Gaegu-Bold.ttf'],['BH','BlackHanSans-Regular.ttf']]){
 if(!GlobalFonts.registerFromPath(path.resolve(fonts,file),name))throw Error('Missing '+file)
}
let C;
const ink='#3c2929',iv='#fff8e7',coral='#ff5e41',brick='#cc391d',sky='#53bde9',blue='#1268af',mustard='#ffca28',gold='#ffe44b',mint='#a5e4c3',dark='#192f35',black='#151418',tan='#e79a4f',cream='#fff0bf';
let seed=23;const rnd=()=>(seed=(1664525*seed+1013904223)>>>0)/4294967296;
const sat=x=>min(1,max(x,0)), ease=x=>1-(1-sat(x))**3, sm=x=>(x=sat(x),x*x*(3-2*x)), pop=x=>(x=sat(x)-1,1+2.65*x*x*x+1.65*x*x);
function place(x,y,s,a,fn,sy=s){C.save();C.translate(x,y);C.rotate(a);C.scale(s,sy);fn();C.restore()}
function alpha(a,fn){C.save();C.globalAlpha*=sat(a);fn();C.restore()}
function fill(c){C.fillStyle=c;C.fill()}
function paint(f=iv,w=7,l=ink){if(f)fill(f);if(w){C.lineWidth=w;C.strokeStyle=l;C.stroke()}}
function oval(x,y,a,b,f,w=0,l=ink,r=0){C.beginPath();C.ellipse(x,y,a,b,r,0,D);paint(f,w,l)}
function rect(x,y,w,h,c){C.fillStyle=c;C.fillRect(x,y,w,h)}
function rr(x,y,w,h,r,f,l=0,cl=ink){C.beginPath();C.roundRect(x,y,w,h,r);paint(f,l,cl)}
function curve(d,f,w=7,c=ink){let p=new Path2D(d);if(f){C.fillStyle=f;C.fill(p)}if(w){C.lineWidth=w;C.strokeStyle=c;C.stroke(p)}}
function line(x,y,X,Y,l=5,c=ink){C.beginPath();C.moveTo(x,y);C.lineTo(X,Y);paint(null,l,c)}
function poly(a,f,w=0,c=ink){C.beginPath();a.forEach(([x,y],i)=>i?C.lineTo(x,y):C.moveTo(x,y));C.closePath();paint(f,w,c)}
function txt(str,x,y,sz,f=ink,font='PB',lim=1100,stroke=0,sc=ink,align='center'){
 C.save();C.font=sz+'px '+font;let mm=C.measureText(str);if(mm.width>lim){sz*=lim/mm.width;C.font=sz+'px '+font;mm=C.measureText(str)}
 C.textAlign=align;C.textBaseline='alphabetic';y+=(mm.actualBoundingBoxAscent-mm.actualBoundingBoxDescent)/2;
 if(stroke){C.lineWidth=stroke;C.strokeStyle=sc;C.strokeText(str,x,y)}
 C.fillStyle=f;C.fillText(str,x,y);C.restore()
}
function ribbon(x,y,str,color=ink,sz=57){place(x,y,1,-.065,()=>{txt(str,0,0,sz,color,'GG',430,12,'#fffef4')})}
function flash(x,y,s,c=gold,a=0){place(x,y,s,a,()=>curve('M0 -48 Q7 -7 37 0 Q6 7 0 48 Q-6 8 -37 0 Q-8 -6 0 -48Z',c,4))}
function mark(x,y,s,a=0,c=ink){place(x,y,s,a,()=>{line(0,0,18,-51,10,c);line(24,12,66,-19,10,c);line(35,36,68,37,9,c)})}
function shade(x,y,w){oval(x,y,w,w*.146,'#79422c28')}
function blink(t){return (t%3.17<.117)||(t%7.7>7.52)}
function eye(x,y,b,m,d=0){
 place(x,y,1,0,()=>{
 if(b||m==='smile'){curve('M-21 5 Q-1 -19 21 4',null,9);return}
 if(m==='huh'){oval(0,0,30,34,'white',6);oval(5*d,1,13,16,ink);oval(5*d-3,-6,4,4,'white');return}
 if(m==='star'){oval(0,0,30,36,ink);flash(-2,-2,.58,'#ffea76');return}
 oval(4*d,0,20,28,ink);oval(4*d-6,-10,7.5,8,'white');oval(4*d+6,10,3.8,4,'#fff3da')
 })
}
function blush(x,y){oval(x,y,37,20,'#ff9383');for(let i=-1;i<2;i++)line(x+i*13+3,y-7,x+i*13-4,y+7,3.8,'#b64e47')}
function paws(x,y,x1,y1,f,thickness=52){line(x,y,x1,y1,thickness+14,ink);line(x,y,x1,y1,thickness,f)}
function squirrel(x,y,s,t,m='look',a=0,talk=0,hand=0,look=0,headset=false){
 const bob=sin(t*6.9)*5,rt=.043*sin(4*t)+a,joy=m==='smile'||m==='star';
 place(x,y,s,0,()=>{
 place(-112,114,1,-.18+.10*sin(t*4.2),()=>{
 curve('M83 117 C-79 173 -200 77 -191 -64 C-190 -149 -93 -203 -38 -146 C16 -89 -52 -27 -102 -76 Q-117 5 -19 39 Q32 40 83 117Z','#c17336',9);
 curve('M-146 43 C-218 -98 -110 -178 -62 -126 C-112 -137 -135 -57 -109 12 Q-91 49 -49 68 Q-108 77 -146 43Z','#ffe6a0',0);
 curve('M-153 19 Q-174 -60 -145 -91',null,8,'#8a4820')
 })
 oval(-87,228,57,30,tan,9);oval(87,228,57,30,tan,9);
 curve('M-109 46 C-155 123 -151 212 -102 222 Q-26 248 86 227 C155 206 135 101 98 53Z',tan,9);
 oval(3,165,85,69,cream);
 if(!headset)curve('M82 70 Q190 14 216 63 Q195 62 198 94 Q140 85 90 113Z',coral,8);
 paws(-103,100,-152,130-125*hand,tan);paws(104,100,161,121-126*(joy?1:hand),tan);
 curve('M-121 46 Q-118 127 -5 132 Q127 119 120 51Z',coral,8);
 oval(55,112,19,18,'#fc4c30',6);
 place(0,bob,1,rt,()=>{
 for(let j of [-1,1]){
 oval(j*145,-139,62,67,tan,9,ink,j*.36);oval(j*149,-141,37,40,'#955230')
 }
 curve('M-210 -26 Q-207 -171 -50 -184 Q0 -191 55 -181 Q189 -169 203 -49 C233 29 197 88 87 102 Q-64 122 -152 86 C-213 65 -231 17 -210 -26Z','#eda352',10);
 curve('M-194 15 Q-184 -58 -117 -45 Q-55 -28 -7 -10 Q46 -25 103 -40 C165 -66 226 10 178 55 Q144 96 12 102 Q-179 105 -194 15Z',cream,0);
 for(let k of [-1,0,1])curve('M'+(-72+k*41)+' -171 q-2 38 18 52 q7 -21 8 -54Z','#99512e',0)
 for(let j of [-1,1]){blush(j*142,27);eye(j*94,-34,blink(t),m,look);if(m==='huh'||m==='puzzled')place(j*102,-92,1,-.33*j,()=>line(-22,0,12,0,7))}
 oval(0,3,15,10,ink);oval(-4,0,4,3,'#fff9d8');
 let open=max(joy?17:0,talk*34);if(open>3){
 oval(0,35,23,9+open,'#842a2f',7);oval(0,39+open*.47,15,open*.4+3,'#ff8c8f');rr(-11,23-open*.37,22,13,3,'#fffff4',3)
 }else if(m==='huh')oval(0,40,14,16,'#8c3433',6);
 else{rr(-10,33,20,16,3,iv,4);curve('M-29 19 Q-19 43 0 22 Q19 43 29 19',null,6)}
 if(headset){curve('M-212 -30 C-215 -310 219 -310 213 -26',null,30,'#111829');curve('M-212 -30 C-215 -310 219 -310 213 -26',null,14,'#8a9fb7');
 for(let j of [-1,1]){rr(j*204-37,-98,74,132,33,'#24303e',9);rr(j*223-20,-83,40,104,16,'#91afbb',7)}
 curve('M211 0 Q183 78 66 66',null,9);oval(58,66,27,17,'#1f2b3a',5)}
 })
 })
}
function bird(x,y,s,t,m='look',a=0,talk=0,hand=0,look=0){
 let b=sin(t*6.7+1.5)*6,flap=hand*1.18+.16*sin(t*8);
 place(x,y,s,0,()=>{
 oval(-70,224,53,26,'#ffb53f',9);oval(70,224,53,26,'#ffb53f',9);
 curve('M90 85 Q220 115 210 61 Q265 106 179 158 Q121 187 30 155Z','#3777ae',9);
 oval(0,104,146,132,'#6ec3e7',9);oval(0,143,114,86,'#fff9df');
 for(let j of [-1,1])place(j*120,79,j,.05-j*flap,()=>curve('M0 0 Q83 -8 84 76 Q79 114 30 82 Q-17 48 0 0Z','#3295c7',8),1)
 curve('M-84 66 L-20 169 Q0 181 20 169 L90 60',null,11);
 rr(-57,134,114,71,14,'#ffbf3d',7);oval(0,169,25,25,'#40627a',7);oval(-6,161,8,8,'white');rr(27,146,15,9,3,iv)
 place(0,b,1,a+.047*sin(t*4+1),()=>{
 curve('M-189 -40 C-157 -180 -81 -175 -38 -180 Q-92 -235 -29 -228 Q-3 -224 9 -188 Q37 -242 69 -216 Q86 -203 52 -178 Q179 -165 196 -38 Q233 104 33 112 Q-227 130 -189 -40Z','#64bee6',10);
 curve('M-175 5 Q-147 -71 -67 -74 Q-23 -77 0 -47 Q65 -103 134 -46 Q218 21 147 72 Q84 118 -57 102 Q-194 84 -175 5Z','#fff9e8',0);
 for(let j of [-1,1]){eye(j*86,-19,blink(t+.69),m,look);blush(j*137,36);if(m==='huh'||m==='puzzled')place(j*89,-78,1,j*.48,()=>line(-17,0,18,0,8))}
 let open=max(m==='smile'?26:0,talk*48);
 curve('M-50 23 Q0 '+(95+open)+' 50 23Z',open>9?'#a64033':'#f4a41c',7);
 curve('M-55 22 Q0 -28 55 22 Q0 57 -55 22Z','#ffbe27',7);
 curve('M-18 12 Q-12 4 3 6',null,4,'#fff3b3')
 })
 })
}
function burst(x,y,t,color,rad=820){
 for(let i=0;i<26;i++){let a=i*D/26+.016*sin(t*2),l=rad*(.7+.23*cos(13*i+17));place(x,y,1,a,()=>poly([[l*.38,-3],[rad*1.65,-99],[rad*1.65,126]],color))}
}
function cloud(x,y,s,clr='#fffdf2'){place(x,y,s,0,()=>curve('M-144 31 C-209 0 -127 -63 -87 -37 C-76 -126 49 -142 64 -44 C135 -85 188 -18 146 32Z',clr,0))}
function sceneBG(t,variant=0){
 let a=C.createLinearGradient(0,-20,0,1010);
 a.addColorStop(0,['#ffe8b7','#c2e7f2','#f6eccd','#ffe3d8'][variant]);a.addColorStop(.95,['#fff2ce','#fffadd','#fdf3d4','#fff2da'][variant]);
 rect(-50,-80,1180,1210,a);
 for(let i=0;i<4;i++)cloud(i*390-76+25*sin(t*.55+i),125+110*cos(2.5*i),.8+.3*sin(i*4),'#fffef2d9')
 for(let i=0;i<13;i++){let x=i*103-65;oval(x,727,118,88+37*sin(i*5),i%2?'#acd9b1':'#c1dca1')}
 rect(-50,714,1200,480,'#efc286');rect(-30,714,1150,15,'#fbd99f');line(0,711,1080,711,6,'#ae784d');
 for(let i=-1;i<10;i++){line(i*145,727,i*190-189,1070,4,'#d39d62');line(i*206,748+(i%3)*34,i*206+52,748+(i%3)*34,3,'#c98d53')}
}
function sparkles(t){for(let i=0;i<7;i++)flash(92+((i*773)%920),120+((i*253)%526),.55+.24*sin(6*t+i),i%2?gold:iv,i*.36)}
function tag(s,x,y,w,f=ink,col=iv,size=54){rr(x-w/2,y-47,w,94,47,f);txt(s,x,y,size,col,'PM',w-42)}
function pointer(x,y,h,w,d,f,shade='#8c3824'){
 place(x,y,1,d>0?0:PI,()=>{let a=w*.21,k=min(115,h*.56);const pts=[[-a,0],[a,0],[a,-h+k],[w/2,-h+k],[0,-h],[-w/2,-h+k],[-a,-h+k]];
 poly(pts.map(([x,y])=>[x+12,y+9]),shade,8);poly(pts,f,8);line(-a+13,-12,-a+13,-h+k+6,5,'#fff5b8')})
}
function calendar(x,y,s,a,label,price,color){
 place(x,y,s,a,()=>{
 rr(-350,-205,717,424,27,'#ba985e',8);rr(-355,-218,710,420,25,iv,8);
 rr(-355,-218,710,112,24,color,8);rect(-350,-169,700,57,color);
 for(let i of [-1,1])rr(i*243-17,-253,34,79,14,'#fbca5e',7)
 txt('한빛부품',0,-156,61,iv,'PB',379);
 txt(label,0,-29,59,ink,'PM',538);txt(price,0,86,121,ink,'PB',649)
 })
}
function news(x,y,s,a,v){
 place(x,y,s,a,()=>{
 rr(-378,-262,784,555,4,'#c6b99e',8);rr(-393,-276,786,553,3,'#fff9e8',9);
 poly([[318,277],[393,196],[393,277]],'#ddd0ab',6);
 txt('어제 신문',0,-193,84,ink,'BH',620);line(-341,-130,341,-130,7);line(-341,-114,341,-114,3);
 txt('한빛부품  종가',0,-48,61,ink,'PM',671);
 txt('25,000원',0,75,123,brick,'PB',686);
 line(-274,152,-274+548*ease(v*2),142,10,coral);
 for(let j of [-1,1])for(let i=0;i<3;i++)line(j*35,188+23*i,j*(301-i*27),188+23*i,7,'#c1b599')
 })
}
function phone(x,y,s,a){
 place(x,y,s,a,()=>{
 rr(-291,-337,600,705,58,'#426781',10);rr(-298,-352,597,701,56,'#213a4a',10);
 rr(-267,-317,534,628,34,'#f6fcff');rr(-76,-300,152,21,11,ink);
 rect(-260,-249,520,232,'#c4ecff');oval(0,-159,61,61,'#ffc834',7);
 for(let i=0;i<12;i++)place(0,-159,1,i*D/12,()=>line(0,-75,0,-94,6,'#c88106'))
 cloud(128,-39,.73);cloud(-162,-57,.6);
 txt('한빛부품',0,31,56,ink,'PM');txt('오늘 시가',0,111,61,blue,'PB');
 txt('25,500원',0,213,106,ink,'PB',498);rr(-78,280,156,10,5,ink)
 })
}
function stage(p,u,t,a,frame){
 const k=p.key,amp=min(1,a*7.1),e=pop(u*3.5),z=sm(u),wave=sin(t*5),b=sin(t*3.7);
 const up=k==='red',hi=k==='high',pin=k==='pin',yes=k==='answer';
 if(['both','question','answer'].includes(k)){
  sceneBG(t,yes?0:k==='both'?1:3);
  if(yes)burst(540,487,t,'#ffed8044',861);
  let punch=1+z*.09+(yes?.08:0),turn=sin(t*4.1)*.06;
  let l=302-106*(1-e),r=782+104*(1-e);
  place(540,495,punch,0,()=>{C.translate(-540,-495);
   shade(l,760,209);shade(r,760,205);
   squirrel(l,511-(yes?98*abs(sin(u*PI)):12*wave),1.02,t,yes?'smile':'huh',turn+.105,yes?.8:0,yes?1:.25,1);
   bird(r,508-(yes?72*abs(sin(u*PI+.34)):9*b),1.02,t,yes?'smile':'puzzled',-.145+turn,yes?.73:0,yes?.65:.0,-1)
  });
  if(yes){sparkles(t);place(529,154,.35+.65*pop(u*3),-.06,()=>txt('정답!',0,0,130,coral,'BH',495,17,iv))}
  else{let A=k==='both';ribbon(253,152+8*b,A?'올랐어!':'어제부터?',brick,80);ribbon(799,152-10*b,A?'내렸어!':'아침부터?',blue,80);
  place(533,295+22*b,.65+.35*pop(u*3),-.10+.08*b,()=>txt('?',0,0,153,ink,'BH',220,18,'white'))}
 }else if(k==='close'||k==='close2'){
  const j=k==='close',time=j?u:1;sceneBG(t,0);
  if(!j)burst(526,430,t,'#ffec8d85',900)
  let sc=j?.48+.48*pop(time*2.6):1.13+.105*z;
  calendar(540,j?439+250*(1-pop(time*2.7)):437+b*4,sc,j?-.12+.09*e:.03-.055*z,'오늘 종가','25,250원','#346e68');
  if(j){squirrel(95,700+wave*7,.76,t,'look',.17,.25,.0,1);bird(976,682+b*8,.79,t,'look',-.11,.0,.1,-1);ribbon(539,107,'실습용 가상 시세',ink,53)}
  else{mark(89,262,.98,-1.49);flash(925,619,.8+.24*wave);flash(137,658,.61+.22*b);
   if(u>.20){let f=pop((u-.20)*4);place(533,553,1,.01,()=>{curve('M-315 67 Q-35 55 '+(-305+601*f)+' 63',null,11,coral)})}}
 }else if(k==='paper'){
  sceneBG(t,0);
  const hold=pop((u-.13)*2.7);
  shade(374,771,290);squirrel(318+55*z,455+13*b,1.32,t,'look',-.10+.08*b,amp*.4,.7,1);
  let x=724,y=621+367*(1-hold);
  news(x,y,.72, .15-.18*z,u);
  oval(x-269,y-14,36,39,tan,8);oval(x+251,y-10,34,38,tan,8);
  alpha(ease((u-.25)*5),()=>{ribbon(798,203,'어제 신문!',brick,76);mark(923,301,.76,.38)})
 }else if(k==='yesterday'){
  sceneBG(t,0);news(524,449,1.09+.105*z,-.08+.094*z,u);
  mark(922,403,.72,.1);flash(147,562,.86+.26*b)
 }else if(k==='red'||k==='blue'){
  let darktone=up?brick:blue,tone=up?coral:'#48b3ee',g=up?1:-1;
  sceneBG(t,up?3:1);
  const move=sm(u*2.15),start=up?650:266,end=up?266:650;
  line(136,start,948,start,5,'#59312987');line(136,end,948,end,5,'#59312987');
  oval(151,start,14,14,ink);oval(151,end,15,15,darktone);
  txt(up?'어제 종가':'오늘 시가',166,start-131,52,ink,'PM',354,0,ink,'left');
  txt(up?'25,000원':'25,500원',160,start-50,86,ink,'PB',424,0,ink,'left');
  txt('오늘 종가',166,end-136,54,darktone,'PM',354,0,ink,'left');txt('25,250원',160,end-55,96,darktone,'PB',456,0,ink,'left');
  pointer(782,start,141+237*move,213,g,tone,up?'#b73b23':'#1471a5');
  if(move>.6){flash(934,end-47*g,.81+.4*wave);flash(677,end+63*g,.45+.2*b)}
  place(439,413,.45+.55*pop((u-.24)*3.85),-.062,()=>{if(u>.245)txt(up?'+250원':'−250원',0,0,93,darktone,'PB',373,13,'white')});
  if(up)squirrel(69,749+13*b,.54,t,'smile',.2,.1,1,1);else bird(80,729+9*b,.57,t,'huh',.16,.14,.25,1)
 }else if(k==='phone'){
  sceneBG(t,1);
  bird(717-68*sm(u),474+11*b,1.36,t,'look',.155*sin(t*3),amp*.49,.65,-1);
  let h=pop((u-.25)*2.9),xx=346-565*(1-h);
  phone(xx,500,.825,-.14+.04*b);oval(xx+246,545,38,43,'#3886b9',9,ink,.35);
  if(u>.41){flash(90,211,1+.3*b);flash(578,159,.62+.2*b);ribbon(602,96,'찰칵!',blue,73)}
  alpha(1-abs(u-.456)*19,()=>rect(0,0,1080,1080,'#fff'))
 }else if(k==='morning'){
  sceneBG(t,1);cloud(360,204,1.4);phone(524,419,1.035+.133*z,.075-.098*z);
  let x=858;mark(x,448,.79,-.17);flash(142,303,.85+.24*wave);flash(921,627,.59+.17*b)
 }else if(['range','high','pin'].includes(k)){
  let low=k==='range';
  sceneBG(t,2);
  let x1=114,x2=942,y=501,x=x1+(x2-x1)*.375;
  if(low){squirrel(742,313-.02*frame, .77,t,'look',-.14+.08*b,0,.4,-1);ribbon(287,210,'오늘의 저가',blue,67)}
  if(hi){bird(326,302+8*wave,.76,t,'star',.13,.2,.4,1);ribbon(775,209,'오늘의 고가',brick,69)}
  rr(78,y-15,905,56,17,'#ba804d',7);rr(78,y-36,905,55,15,iv,7);
  let progress=pin?.375:hi?ease(u*1.6):.012;
  rr(110,y-30,12+818*progress,42,6,pin?'#59b3d3':'#f7c253');
  for(let n=0;n<=16;n++)line(x1+n*(x2-x1)/16,y-32,x1+n*(x2-x1)/16,y-(n%2===0?7:17),4)
  for(let i=0;i<2;i++){
   let j=i?851:210;let clr=i?brick:blue;let active=(low&&!i)||(hi&&i);
   alpha(!i||!low?1:0,()=>{txt(i?'고가':'저가',j,603,55,clr,'PM');txt(i?'26,000원':'24,800원',j,696,active?78:66,clr,'PB',335,7,iv)})
  }
  if(!pin){let h=low?x1:x2;place(h,444+8*b,.85+.15*e,0,()=>poly([[-36,-68],[36,-68],[0,0]],low?sky:coral,7));flash(h+36,351+11*b,.56+.24*b)}
  else{
   let pt=pop(u*2.9);txt('오늘 종가',409,116,55,ink,'PM');txt('25,250원',410,224,108,blue,'PB',615);
   let py=446-56*(1-pt);
   for(let j=0;j<3;j++){let k=(t*.99+j/3)%1;alpha((1-k)*sm((u-.265)*7),()=>oval(x,469,k*152,31*k,null,7,blue))}
   place(x,py,.62+.26*pt,0,()=>{curve('M0 20 C-21 -10 -72 -49 -72 -94 A72 72 0 1 1 72 -94 Q72 -54 0 20Z',coral,8);oval(0,-94,26,26,iv,6)});
   line(528,416,528,456,5,ink);txt('중간',588,386,41,ink,'PM',102);
   place(823,269,.85+.15*e,-.07,()=>{txt('저가에서',0,-35,52,ink,'GG',299);txt('37.5%',0,47,83,brick,'PB',299,9,'#fff')})
  }
 }else if(k==='volume'||k==='more'){
  const more=k==='more';sceneBG(t,0);
  let btm=669;ribbon(527,102,more?'거래량 차이':'하루 거래량',ink,72);
  line(129,btm,944,btm,7);
  let f=more?1:ease((u-.09)*1.72);
  for(let i=0;i<2;i++){
   let h=f*(i?360:240),x=i?742:309;
   rr(x-123,btm-h,246,h+1,min(14,h/3),i?coral:'#6ec6bf',8);
   if(h>28)line(x-103,btm-h+18,x-103,btm-10,6,iv);
   txt(i?'오늘':'어제',x,744,62,ink,'PM');txt(i?'15만 주':'10만 주',x,btm-h-65,77,i?brick:ink,'PB',310,7,iv)
  }
  if(more){C.setLineDash([14,13]);line(166,btm-240,918,btm-240,6);C.setLineDash([]);
   rect(623,btm-353,238,109,'#ffd555');txt('+5만 주',742,btm-300,60,ink,'PB',216);flash(937,318,.8+.28*wave)}
  else bird(90,413+9*b,.38,t,'smile',.19,0,.83)
 }else if(k==='result'){
  sceneBG(t,0);let fa=pop(u*3.4),fb=pop((u-.39)*3.4);
  const compare=(f,x,y,label,price,delta,cl,up)=>{
   if(f<.01)return;place(x,y,f,0,()=>{
   txt(label,0,-48,51,ink,'PM',300);txt(price,0,36,72,ink,'PB',326,6,iv);txt(delta,339,0,87,cl,'PB',292,9,iv);
   pointer(616,up?53:-53,140,136,up?1:-1,up?coral:sky,cl)
  })};
  compare(fa,254,666,'어제 종가','25,000원','+250원',brick,true);compare(fb,254,178,'오늘 시가','25,500원','−250원',blue,false);
  place(528,423,1,-.018,()=>{rr(-452,-91,918,196,16,'#bb8051',9);rr(-459,-100,918,192,16,iv,9);
  txt('종가',-300,0,72,ink,'PM');txt('25,250원',99,-6,117,ink,'PB',588)});
  if(u>.65){flash(100,329,.7+.24*b);flash(926,519,.72+.26*wave)}
 }
}
function intro(p,u,t,a,frame){
 const up=p.key==='up',c=up?coral:'#68d4ff';let stretch=sin(PI*min(1,u*2.35)),h=1111-(up?92:56)*stretch+9*sin(t*7);
 rect(0,0,1080,1920,up?'#ffc980':'#9bdaea');burst(540,916,t,up?'#fff0b7':'#d6f3ff',1339)
 oval(541,1660,426,61,'#672b2236');
 let q=1.76+.22*pop(.32+u*2.8)+.11*u;
 if(up)squirrel(567,h,q,t,'star',-.085+.146*u,min(1,a*7),.84);else bird(528,h,q+.04,t,'huh',.09-.2*u,min(1,a*7),.73,-1);
 for(let j=0;j<6;j++)flash(122+j%2*831,586+Math.floor(j/2)*491+22*sin(7*t+j),.56+.27*sin(t*8+j*2),j%2?'white':gold,.25*j)
 mark(up?921:866,791,.97,.15);
 let f=.88+.12*pop(u*6);place(517,345,f,-.052,()=>{
  const word=up?'250원 올랐다!':u<.295?'뭔 소리야?':'250원 내렸는데?'
  txt(word,4,12,143,ink,'BH',906,24);txt(word,0,0,143,up?'#ffffeb':'#fffbed','BH',906,22,ink);
  txt(up?'보리':'파랑이',0,-144,69,ink,'GG',400,15,iv)
 })
 if(up)ribbon(171,624,'와!',brick,114);else ribbon(850,602,'엥?',blue,95);
 tag('한빛부품  ·  가상 시세',528,1571,556,dark,iv,48)
}
function torn(Y,sign){
 const a=[];let dy=0;
 for(let x=-5;x<1090;x+=3){dy=.85*dy+6*(rnd()-.5);a.push([x,Y+dy+5*sin(x*.015)+5*sin(x*.036)+5*(rnd()-.5)])}
 a.push([1090,Y+sign*1620],[-5,Y+sign*1620]);return a
}
const topEdge=torn(444,-1),botEdge=torn(1460,1);
function paper(){
 const c=createCanvas(1080,1920);let orig=C;C=c.getContext('2d');
 rect(0,0,1080,1920,'#171719');let pixels=C.getImageData(0,0,1080,1920),out=pixels.data;
 for(let y=0,j=0;y<1920;y++)for(let x=0;x<1080;x++,j+=4){
  let amp=8*(rnd()+rnd()-1)+2.6*sin(x*.021+y*.008)+1.2*cos(.098*x+.07*y)+1.9*sin(x*.064-y*.033)+3.2*sin(.014*x-.02*y);
  for(let i=0;i<3;i++)out[j+i]+=amp
 }
 C.putImageData(pixels,0,0);
 for(let i=0;i<9000;i++){let x=rnd()*1080,y=rnd()*1920;line(x,y,x+rnd()*16-9,y+rnd()*20-11,.9,rnd()>.5?'#ffffff0a':'#00000030')}
 C.globalCompositeOperation='destination-out';poly([...topEdge.slice(0,-2),...botEdge.slice(0,-2).reverse()],'black');C.globalCompositeOperation='source-over';C=orig;return c
}
const sheet=paper();
function drawFrame(p,j,scale=1){
 let frame=p.start+j,t=frame/30,u=j/p.n,amp=p.amp[j],i=p.id;
 C.save();C.scale(scale,scale);C.lineCap=C.lineJoin='round';C.imageSmoothingEnabled=true;C.imageSmoothingQuality='high';
 if(i<3)intro(p,u,t,amp,j)
 else{
  rect(0,0,1080,1920,iv);
  place(0,444,1,0,()=>{stage(p,u,t,amp,j)});
  if([3,6,9,12,17].includes(i)&&j<=4){alpha(.34*(1-j/5),()=>rect(0,350,1080,1150,'white'))}
  let grad=C.createLinearGradient(0,1197,0,1470);grad.addColorStop(0,'#19112500');grad.addColorStop(1,'#18132268');rect(0,1197,1080,290,grad)
  C.drawImage(sheet,0,0);
  txt('250원 올랐는데',310,228,81,'#fffdf6','PM',455);
  txt('내렸다고?',748,219,111,'#ff5035','PB',375);
  let seg=i<=5?0:i<=8?1:i<=11?2:3;
  let track=['어제 종가','오늘 시가','하루 요약'];
  for(let j=0;j<3;j++){
   let x=242+278*j,active=seg===j+1;
   if(active){C.save();C.shadowColor='#ffbd3377';C.shadowBlur=19;txt(track[j],x,359,58,gold,'PB',234);C.restore();line(x-84,404,x+85,401,6,'#ffcf39')}
   else txt(track[j],x,359,49,seg?'#a09c98':'#fff8ec','PM',225)
   if(j<2)oval(x+138,357,5,5,'#b3aba5')
  }
  const idx=max(0,p.cf.findLastIndex(n=>n<=j));let word=p.caption[idx],age=j-p.cf[idx],highlight=/원|종가|시가|주|어제|아침|맞아|시세|파랑|아래/.test(word);
  let col=/내린|아침보단/.test(word)?'#7adbff':/올랐|맞아/.test(word)?'#ffe349':highlight?'#ffea4b':'#fffefa';
  place(513,1345+(1-ease(age/4))*9,.916+.084*pop(.12+age/4),0,()=>{
   txt(word,0,6,86,'#24191a','PB',860,20,'#271b21');txt(word,0,0,86,col,'PB',860,14,'#24191d')
  })
  txt('한빛부품',99,1560,62,'#fff5dc','PB',330,0,ink,'left');
  txt('가상 시세 브리핑',340,1564,46,'#fbc762','GG',318,0,ink,'left');
  txt('출처  6강 실습용 가상 시세표',102,1641,38,'#d3cfcb','PM',522,0,ink,'left');
  squirrel(821,1542+sin(4*t)*7,.51,t,i===18?'smile':'look',-.075+.064*sin(4*t),min(1,amp*7),.22+sin(5*t)*.2,-1,true)
 }
 C.restore()
}
function cardStage(quote,p,u,t,a,frame){
 const k=p.key,{phase,grow}=p,amp=min(1,a*7.1),e=pop(u*3.5),z=sm(u),wave=sin(t*5),b=sin(t*3.7);
 const up=k==='red',hi=k==='high',pin=k==='pin',yes=k==='answer';
 if(['both','question','answer'].includes(k)){
  sceneBG(0,yes?0:k==='both'?1:3);
  if(yes)burst(540,487,t,'#ffed8044',861);
  let punch=.98,turn=.13*sin(phase);
  let l=330,r=790;
  place(540,495,punch,0,()=>{C.translate(-540,-495);
   shade(l,697,209);shade(r,697,205);
   squirrel(l,445,.99,t,'huh',turn+.06,.07+.22*grow,.25,1);
   bird(r,447,.99,t,'puzzled',-.09-turn,.09+.29*(1-grow),.035,-1)
  });
  if(yes){sparkles(t);place(529,154,.35+.65*pop(u*3),-.06,()=>txt('정답!',0,0,130,coral,'BH',495,17,iv))}
  else{let A=k==='both';ribbon(267,111,A?'올랐어!':'어제부터?',brick,80);ribbon(804,111,A?'내렸어!':'아침부터?',blue,80);
  place(536,231+10*sin(phase),.86,-.10+.08*sin(phase),()=>txt('?',0,0,153,ink,'BH',220,18,'white'))}
 }else if(k==='close'||k==='close2'){
  const j=k==='close',time=j?u:1;sceneBG(0,0);
  if(!j)burst(526,430,t,'#ffec8d85',900)
  let sc=j?.48+.48*pop(time*2.6):1.13+.105*z;
  calendar(540,j?439+250*(1-pop(time*2.7)):437+b*4,sc,j?-.12+.09*e:.03-.055*z,'오늘 종가','25,250원','#346e68');
  if(j){squirrel(95,700+wave*7,.76,t,'look',.17,.25,.0,1);bird(976,682+b*8,.79,t,'look',-.11,.0,.1,-1);ribbon(539,107,'실습용 가상 시세',ink,53)}
  else{mark(89,262,.98,-1.49);flash(925,619,.8+.24*wave);flash(137,658,.61+.22*b);
   if(u>.20){let f=pop((u-.20)*4);place(533,553,1,.01,()=>{curve('M-315 67 Q-35 55 '+(-305+601*f)+' 63',null,11,coral)})}}
 }else if(k==='paper'){
  sceneBG(0,0);
  const hold=pop((u-.13)*2.7);
  shade(374,771,290);squirrel(318+55*z,455+13*b,1.32,t,'look',-.10+.08*b,amp*.4,.7,1);
  let x=724,y=621+367*(1-hold);
  news(x,y,.72, .15-.18*z,u);
  oval(x-269,y-14,36,39,tan,8);oval(x+251,y-10,34,38,tan,8);
  alpha(ease((u-.25)*5),()=>{ribbon(798,203,'어제 신문!',brick,76);mark(923,301,.76,.38)})
 }else if(k==='yesterday'){
  sceneBG(0,0);news(524,449,1.09+.105*z,-.08+.094*z,u);
  mark(922,403,.72,.1);flash(147,562,.86+.26*b)
 }else if(k==='red'||k==='blue'){
  let darktone=up?brick:blue,tone=up?coral:'#48b3ee',g=up?1:-1;
  sceneBG(0,up?3:1);
  const move=grow,start=up?650:266,end=up?266:650;
  line(136,start,948,start,5,'#59312987');line(136,end,948,end,5,'#59312987');
  oval(151,start,14,14,ink);oval(151,end,15,15,darktone);
  txt(up?'어제 종가':'오늘 시가',166,start-131,52,ink,'PM',354,0,ink,'left');
  txt(up?quote.previous:quote.open,160,start-50,86,ink,'PB',424,0,ink,'left');
  txt('오늘 종가',166,end-136,54,darktone,'PM',354,0,ink,'left');txt(quote.close,160,end-55,96,darktone,'PB',456,0,ink,'left');
  pointer(782,start,141+237*move,213,g,tone,up?'#b73b23':'#1471a5');
  flash(945,end-47*g,.42+.34*grow);
  place(397,384,1,-.044,()=>txt(up?quote.increase:quote.decrease,0,0,88,darktone,'PB',373,13,'white'));
  if(up)squirrel(924,738,.36,t,'smile',.13,.17*grow,.8,-1);else bird(920,738,.36,t,'huh',.11,.17*grow,.17,-1)
 }else if(k==='phone'){
  sceneBG(0,1);
  bird(717-68*sm(u),474+11*b,1.36,t,'look',.155*sin(t*3),amp*.49,.65,-1);
  let h=pop((u-.25)*2.9),xx=346-565*(1-h);
  phone(xx,500,.825,-.14+.04*b);oval(xx+246,545,38,43,'#3886b9',9,ink,.35);
  if(u>.41){flash(90,211,1+.3*b);flash(578,159,.62+.2*b);ribbon(602,96,'찰칵!',blue,73)}
  alpha(1-abs(u-.456)*19,()=>rect(0,0,1080,1080,'#fff'))
 }else if(k==='morning'){
  sceneBG(0,1);cloud(360,204,1.4);phone(524,419,1.035+.133*z,.075-.098*z);
  let x=858;mark(x,448,.79,-.17);flash(142,303,.85+.24*wave);flash(921,627,.59+.17*b)
 }else if(['range','high','pin'].includes(k)){
  let low=k==='range';
  sceneBG(0,2);
  let x1=114,x2=942,y=501,x=x1+(x2-x1)*quote.range;
  if(low){squirrel(742,313-.02*frame, .77,t,'look',-.14+.08*b,0,.4,-1);ribbon(287,210,'오늘의 저가',blue,67)}
  if(hi){bird(326,302+8*wave,.76,t,'star',.13,.2,.4,1);ribbon(775,209,'오늘의 고가',brick,69)}
  rr(78,y-15,905,56,17,'#ba804d',7);rr(78,y-36,905,55,15,iv,7);
  let progress=pin?quote.range:hi?ease(u*1.6):.012;
  rr(110,y-30,12+818*progress,42,6,pin?'#59b3d3':'#f7c253');
  for(let n=0;n<=16;n++)line(x1+n*(x2-x1)/16,y-32,x1+n*(x2-x1)/16,y-(n%2===0?7:17),4)
  for(let i=0;i<2;i++){
   let j=i?851:210;let clr=i?brick:blue;let active=(low&&!i)||(hi&&i);
   alpha(!i||!low?1:0,()=>{txt(i?'고가':'저가',j,603,55,clr,'PM');txt(i?quote.high:quote.low,j,696,active?78:75,clr,'PB',335,7,iv)})
  }
  if(!pin){let h=low?x1:x2;place(h,444+8*b,.85+.15*e,0,()=>poly([[-36,-68],[36,-68],[0,0]],low?sky:coral,7));flash(h+36,351+11*b,.56+.24*b)}
  else{
   let pt=1;txt('오늘 종가',409,116,55,ink,'PM');txt(quote.close,410,224,108,blue,'PB',615);
   let py=430+16*cos(phase);
   for(let j=0;j<3;j++){let k=(phase/D+j/3)%1;alpha(.86*sin(PI*k)**2,()=>oval(x,469,k*152,31*k,null,7,blue))}
   place(x,py,.62+.26*pt,0,()=>{curve('M0 20 C-21 -10 -72 -49 -72 -94 A72 72 0 1 1 72 -94 Q72 -54 0 20Z',coral,8);oval(0,-94,26,26,iv,6)});
   const mid=(x1+x2)/2;line(mid,416,mid,456,5,ink);txt('중간',mid+67,386,41,ink,'PM',106);
   place(823,269,.85+.15*e,-.07,()=>{txt('저가에서',0,-35,52,ink,'PM',299);txt(quote.position,0,47,83,brick,'PB',299,9,'#fff')})
  }
 }else if(k==='volume'||k==='more'){
  const more=k==='more';sceneBG(0,0);
  let btm=669;tag('+'+quote.volumePercent,540,105,287,ink,gold,61);
  line(129,btm,944,btm,7);
  let f=.64+.36*grow;
  for(let i=0;i<2;i++){
   let h=f*240*(i?quote.volumeRatio:1),x=i?742:309;
   rr(x-123,btm-h,246,h,min(14,h/3),i?coral:'#6ec6bf',8);
   if(h>28)line(x-103,btm-h+18,x-103,btm-10,6,iv);
   txt(i?'오늘':'어제',x,744,62,ink,'PM');txt(i?quote.todayVolume:quote.previousVolume,x,i?250:365,83,i?brick:ink,'PB',310,7,iv)
  }
  if(more){C.setLineDash([14,13]);line(166,btm-240,918,btm-240,6);C.setLineDash([]);
   rect(623,btm-353,238,109,'#ffd555');txt('+5만 주',742,btm-300,60,ink,'PB',216);flash(937,318,.8+.28*wave)}
  else bird(111,522,.32,t,'smile',.19,0,.64)
 }else if(k==='result'){
  sceneBG(0,0);let fa=pop(u*3.4),fb=pop((u-.39)*3.4);
  const compare=(f,x,y,label,price,delta,cl,up)=>{
   if(f<.01)return;place(x,y,f,0,()=>{
   txt(label,0,-48,51,ink,'PM',300);txt(price,0,36,72,ink,'PB',326,6,iv);txt(delta,339,0,87,cl,'PB',292,9,iv);
   pointer(616,up?53-36*grow:-53+36*grow,140,136,up?1:-1,up?coral:sky,cl)
  })};
  compare(fa,254,666,'어제 종가',quote.previous,quote.increase,brick,true);compare(fb,254,178,'오늘 시가',quote.open,quote.decrease,blue,false);
  place(528,423,1,-.018,()=>{rr(-452,-91,918,196,16,'#bb8051',9);rr(-459,-100,918,192,16,iv,9);
  txt('종가',-300,0,72,ink,'PM');txt(quote.close,99,-6,117,ink,'PB',588)});
  flash(100,307,.5+.34*grow);flash(926,533,.5+.34*grow);
 }
}

module.exports={setContext(context){C=context},cardStage,sheet,txt,rect,line,rr,place,squirrel,bird,sceneBG,flash,tag,mark,shade,oval,ribbon,ink,iv,gold,coral,sky,blue,mint,brick};
const sel=process.argv[2],dest=process.argv[3]||'.',total=tm.at(-1).start+tm.at(-1).n;
function frame(n,scale){let p=tm.findLast(p=>p.start<=n);drawFrame(p,n-p.start,scale)}
async function run(){
 if(sel==='cover'){
  let v=createCanvas(1080,1920);C=v.getContext('2d');C.lineCap=C.lineJoin='round';
  C.save();C.translate(0,402);sceneBG(.2,1);C.restore();C.drawImage(sheet,0,0);
  rect(0,0,1080,1920,'#0f1926a8');
  place(525,1047,1,0,()=>{C.shadowBlur=32;C.shadowColor='#0009';C.shadowOffsetY=17;oval(0,220,475,100,'#0004')});
  shade(293,1333,220);shade(783,1323,218);
  squirrel(299,1030,1.19,1.15,'huh',.12,.46,.58,1);bird(792,1048,1.17,.64,'huh',-.15,.42,.52,-1);
  place(530,416,1,-.045,()=>{
   txt('250원 올랐는데',0,-64,145,'#fffbee','BH',917,26,'#100e11');
   txt('250원 내렸다고?',0,109,155,'#ffe236','BH',960,25,'#100e11')
  });
  place(970,706,1,.34,()=>curve('M-152 -82 Q-21 -67 -15 44 L-69 39 L0 110 L69 28 L18 38 Q19 -95 -152 -82Z',coral,12,'#22191d'));
  place(116,730,.9,-.4,()=>{mark(0,0,1,0,gold)});
  txt('?',544,832,154,'white','BH',210,15,'#201d21');
  txt('한빛부품  ·  가상 시세',540,1558,60,'#fffbed','PM',832,8,'#171719');
  fs.writeFileSync(dest,v.toBuffer('image/png'));
 }else if(sel==='board'){
  const v=createCanvas(5*270,4*480);C=v.getContext('2d');
  for(let j=0;j<20;j++){let p=tm[min(j,18)];C.save();C.translate(j%5*270,Math.floor(j/5)*480);C.beginPath();C.rect(0,0,270,480);C.clip();drawFrame(p,round(p.n*(j===18?.22:j===19?.91:.63)),.25);C.restore()}
  fs.writeFileSync(dest,v.toBuffer('image/png'))
 }else if(sel==='still'){
  let v=createCanvas(1080,1920);C=v.getContext('2d');frame(+process.argv[4],1);fs.writeFileSync(dest,v.toBuffer('image/png'))
 }else if(sel==='raw'){
  const scale=+dest||1;const v=createCanvas(round(1080*scale),round(1920*scale));C=v.getContext('2d');
  for(let n=+(process.argv[4]||0);n<+(process.argv[5]||total);n++){frame(n,scale);let b=Buffer.from(v.data());if(!process.stdout.write(b))await new Promise(resolve=>process.stdout.once('drain',resolve)); if(n%120===0)console.error(n,total)}
 }
}
if(require.main===module)run().catch(e=>{console.error(e);process.exit(1)})
