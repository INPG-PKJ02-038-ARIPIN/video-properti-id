// One deterministic drawing function shared by the MP4 encoder and Remotion Studio.
const {spring,interpolate}=require('remotion')
const {shots}=require('../episode/story.json'),{fps,frames,cues}=require('../build/timeline.json')
const layout=require('../build/layout.json')
const images=Object.fromEntries(shots.filter(r=>r.image!=='end').map(r=>[r.image,r.image+'.jpg']))
for(const name of ['head','text','end','button','note'])images[name]=name+'.png'
const sun='#ffd154',cream='#fff8e2',green='#003b33',clamp=x=>Math.max(0,Math.min(1,x)),rise=(x,d)=>1-(1-clamp(x/d))**3
function makeDraw(canvas,assets,makeCanvas){
 const g=canvas.getContext('2d')
 function guard(draw){g.save();draw();g.restore()}
 function gradient(c,stops,h){
  const cn=makeCanvas(1080,h),ctx=cn.getContext('2d'),gr=ctx.createLinearGradient(0,0,0,h)
  for(const [a,b] of stops)gr.addColorStop(a,'rgba('+c+','+b+')')
  ctx.fillStyle=gr;ctx.fillRect(0,0,1080,h);return cn
 }
 const light=gradient('249,244,222',[[0,1],[.27,.98],[.4,.9],[.63,.6],[1,0]],720)
 const dark=gradient('0,31,27',[[0,1],[.31,1],[.47,.79],[.67,.47],[1,0]],736)
 const bottom=gradient('0,29,25',[[0,0],[.24,.47],[.44,.80],[.63,.93],[.8,1],[1,1]],810)
 function layer(k,y=0){
   const [name,x,t,h]=layout[k];g.drawImage(assets[name],x*1.5,t*1.5,1080,h*1.5,0,y,720,h)
 }
 function circle(x,y,r,color,line=0){
   g.beginPath();g.arc(x,y,r,0,2*Math.PI)
   if(line){g.strokeStyle=color;g.lineWidth=line;g.stroke()}else{g.fillStyle=color;g.fill()}
 }
 function underline(y,p,c){
   if(!p)return
   g.strokeStyle=c;g.lineWidth=3.4;g.beginPath()
   for(let i=0;i<=Math.round(88*p);i++){
     const u=i/88,x=242+236*u
     g.lineTo(x,y+7*(u-.6)**2-3*Math.sin(u*Math.PI))
   }g.stroke()
   if(p>.72){g.lineWidth=2.5;g.beginPath();g.moveTo(473,y+.7);g.quadraticCurveTo(385,y-1,467-183*(p-.72)/.28,y+6);g.stroke()}
 }
 return function draw(f){
   const i=cues.findLastIndex(c=>f>=c.first),c=cues[i],r=shots[i],u=(f-c.first)/fps,t=f/fps
   const p=clamp((f-c.first)/Math.max(1,c.limit-c.first-1))
   const j=c.mid!=null&&t>=c.mid?1:0
   g.save();g.scale(1.5,1.5);g.lineCap='round';g.lineJoin='round'
   // Keep exactly 288 physical pixels clear at either edge of a 1920px frame.
   g.fillStyle='#001f1b';g.fillRect(0,0,720,1280)
   g.beginPath();g.rect(0,192,720,896);g.clip()
   if(r.image==='end'){
     g.fillStyle='white';g.fillRect(0,192,720,896)
     layer('e'+j)
     if(u>.55)guard(()=>{const z=spring({frame:(u-.55)*fps,fps,config:{damping:18,stiffness:170}})
       g.translate(360,989);g.scale(z,z);g.translate(-360,-989);layer('btn',938)})
     g.restore();return
   }
   g.fillStyle=r.light?'#f9f4de':'#001f1b';g.fillRect(0,0,720,1280)
   const z=interpolate(p,[0,1],r.zoom),y=640+r.offset+(i%2?10:-10)*(p-.5)
   guard(()=>{
    g.translate(360,y);g.scale(z,z);g.translate(-360,-640)
    g.drawImage(assets[r.image],0,0,720,1280)
    if(r.pin&&u>.2){
      const x=r.pin[0]*720,a=r.pin[1]*1280
      guard(()=>{g.globalAlpha=1-(u%1.1)/1.1;circle(x,a,14+39*(u%1.1)/1.1,cream,3)})
      const size= spring({fps,frame:(u-.2)*fps,config:{damping:16,stiffness:141}})
      g.translate(x,a);g.scale(size,size)
      g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(-27,-24,-27,-43)
      g.arc(0,-43,27,Math.PI,2*Math.PI);g.quadraticCurveTo(27,-24,0,0)
      g.fillStyle=sun;g.fill();g.strokeStyle=cream;g.lineWidth=2;g.stroke();circle(0,-43,11,green)
    }
   })
   g.drawImage(r.light?light:dark,0,192,720,(r.light?720:736)/1.5)
   g.drawImage(bottom,0,620,720,468)
   const k=rise(i?u+.046:.55,.31)
   guard(()=>{g.translate(54,154);g.scale(.85,.85);g.globalAlpha=k;layer('h'+i,(1-k)*21)})
   const low=154+.85*(r.title[1]?287:212)
   underline(low,rise(u-.24,.56),r.light?rustColor():sun)
   if(r.note){
     const v=rise(u-.68,.34)
     guard(()=>{g.globalAlpha=v;layer('n'+i,low+3+(1-v)*13)})
   }
   if(t>=c.start&&t<c.end)guard(()=>{
      g.globalAlpha=Math.min(rise(t-c.start+.046,.13),rise(c.end-t,.094))
      layer('s'+i+'_'+j,803)
   })
   if(r.step){
     for(let m=0;m<5;m++){
      g.beginPath();g.moveTo(268+m*40,975);g.lineTo(292+m*40,975);g.lineWidth=5
      g.strokeStyle=m<r.step?sun:'rgba(255,248,226,0.32)';g.stroke()
     }
   }
   if(r.label){g.fillStyle='#fff8e2';g.font='22px labels';g.textAlign='center';g.fillText(r.label,360,1027)}
   const dist=Math.min(r.flash?f-c.first:40,shots[i+1]?.flash?c.limit-f:40)
   if(dist<4){g.globalAlpha=.45*(1-dist/4)**2;g.fillStyle='#fff5da';g.fillRect(0,0,720,1280)}
   g.restore()
 }
}
function rustColor(){return '#9b3c23'}
module.exports={images,makeDraw,frames,fps,cues}
