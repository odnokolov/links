
const $=q=>document.querySelector(q),g=$('canvas').getContext('2d'),gold='#FFD000',white='#fff',ink='#101010',phase=()=>1;
function group(x,y,a,f){g.save();g.translate(x,y);f();g.restore()}
function arc(x,y,r,a,b,c,w){g.beginPath();g.arc(x,y,r,a,b);g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function rect(x,y,w,h,c,r){g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}
function line(x,y,u,v,c,w){g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function disc(x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
function mark(x,y,size){
 group(x,y,phase(0,.27),()=>{
 g.scale(size/320,size/320);g.lineCap='butt';
 for(let j=0;j<3;j++)arc(-8,-8,140-25*j,Math.PI*.5,Math.PI*.5+Math.PI*phase(j*.07,.7),white,14);
 group(0,0,phase(.23),()=>{
 g.beginPath();g.arc(-8,-8,70,Math.PI/2,1.5*Math.PI);g.fillStyle=gold;g.fill();
 for(let j=-1;j<2;j++)rect(-86,-14+22*j,57,12,ink,5);
 rect(5,-119,113,196,white,52);rect(-1,-119,42,196,white);
 rect(1,-58,101,77,ink,35);rect(0,-58,50,77,ink);rect(7,-26,56,14,gold,7);
 arc(4,-17,136,-.37,.78,white,12);arc(0,-16,126,-1.55,-.67,white,13);
 line(121,-62,121,-123,white,8);line(7,60,7,143,white,14);
 line(7,143,105,87,white,14);line(-57,151,35,151,white,13)
 });disc(121,-131,15*phase(.54,.24),gold);
 });g.lineCap='round'}
mark(80,80,155)

const menu=$('#menu'),links=$('.links')
menu.onclick=()=>menu.setAttribute('aria-expanded',links.classList.toggle('open'))
links.onclick=()=>{links.classList.remove('open');menu.setAttribute('aria-expanded','false')}
if($('#archive')){
 const entries=[...document.querySelectorAll('#results .entry')]
 const norm=s=>s.toLowerCase().replaceAll('ё','е').trim()
 const year=$('#year'),query=$('#query')
 let selected=''
 function filter(){
  let count=0
  for(const a of entries){
   a.hidden=!!((selected&&a.dataset.category!==selected)||(year.value&&year.value!==a.dataset.year)||!norm(a.textContent).includes(norm(query.value)))
   if(!a.hidden) count++
  }
  $('#count').textContent=count?'Найдено материалов: '+count:'Ничего не найдено. Измените запрос или выберите «Все».'
  for(const b of $('#cats').children)b.setAttribute('aria-pressed',selected===b.value)
 }
 for(const b of $('#cats').children)b.onclick=()=>{selected=b.value;if(!selected){query.value='';year.value=''}filter()}
 year.onchange=query.oninput=filter
 filter()
}
