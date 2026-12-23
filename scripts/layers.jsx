import React from 'react'
import {createRoot} from 'react-dom/client'
import {flushSync} from 'react-dom'
import story from '../episode/story.json'
const ink='#003b33',rust='#9b3c23',sun='#ffd154',cream='#fff8e2'
const root=createRoot(document.querySelector('#root'))
const center=(top)=>({position:'absolute',top,left:0,textAlign:'center',width:720})
const heavy={fontFamily:'caption',fontWeight:800}
function Head({r}){
 const [a,b]=r.title
 const subColor=r.light?rust:sun
 return <div style={{...center(78),color:r.light?ink:cream,textShadow:r.light?'0 1px 10px #fff7ec88':'0 2px 13px #001c1970'}}>
  <div style={{...heavy,fontSize:24,letterSpacing:3.2,lineHeight:'35px',marginBottom:9,color:subColor}}>{r.tag}</div>
  {[a,b].map((s,i)=>s&&<div key={i} className="fit" style={{fontFamily:'title',fontSize:r.image==='seller'?76:s.length>=16?65:71,lineHeight:1.065,letterSpacing:-2.3,whiteSpace:'nowrap',color:i?subColor:undefined}}>{s}</div>)}
 </div>
}
function Note({r}){
 return <div style={{...center(8),fontFamily:'pen',fontSize:42,fontWeight:700,transform:'rotate(-3deg)',color:r.light?ink:cream,textShadow:r.light?'0 1px 8px #fff6e899':'0 2px 6px #00100f'}} className="fit">{r.note}</div>
}
function Caption({r,j}){
 return <div style={{...center(74),...heavy,transform:'translateY(-50%)',textShadow:'0 2px 5px #00120f,0 0 14px #001613c4',WebkitTextStroke:'.45px',letterSpacing:-.8}}>
  {r.sub.map((s,k)=><div className="fit" key={k} style={{fontSize:36,lineHeight:'47px',color:k===j?sun:'#fff'}}>{s}</div>)}
 </div>
}
function End({r,j}){
 return <div style={{backgroundColor:'white',height:1280,...heavy}}>
  {window.brand ? <img style={{position:'absolute',left:0,top:220,width:720,height:460,objectFit:'contain'}} src={window.brand}/> : <div style={{...center(385),fontSize:50,color:ink}}>{story.title}</div>}
  <div style={{position:'absolute',top:717,left:-330,width:1380,height:800,background:ink,borderRadius:'50% 50% 0 0 / 155px 155px 0 0'}}/>
  <div style={{...center(785),letterSpacing:-1.4}}>{r.sub.map((q,k)=><div key={k} className="fit" style={{fontSize:45,lineHeight:'56px',color:j===k?sun:cream}}>{q}</div>)}</div>
  <div style={{position:'absolute',bottom:-126,left:-70,borderRadius:'50%',width:860,height:144,background:sun}}/>
 </div>
}
function Button(){
 return <div style={{...center(10),...heavy,display:'flex',justifyContent:'center'}}><div style={{background:sun,color:ink,borderRadius:60,width:405,height:82,display:'flex',alignItems:'center',justifyContent:'center',gap:14,fontSize:34,letterSpacing:-1}}>
 <svg width="38" height="38" viewBox="0 0 40 40" fill="none" stroke={ink} strokeWidth="3" strokeLinejoin="round"><path d="M4 16L36 4 25 36 18 23 4 16ZM18 23L36 4"/></svg>Simpan &amp; bagikan</div></div>
}
window.paint=async mode=>{
 const list=[]
 const add=(name,h,child)=>list.push({name,h,child})
 story.shots.forEach((r,i)=>{
  const last=r.image==='end'
  if(mode==='head'&&!last)add('h'+i,292,<Head r={r}/>)
  if(mode==='note'&&!last)add('n'+i,94,<Note r={r}/>)
  if(mode==='text'&&!last)r.sub.forEach((_,j)=>add('s'+i+'_'+j,148,<Caption r={r} j={j}/>))
  if(mode==='end'&&last)r.sub.forEach((_,j)=>add('e'+j,1280,<End r={r} j={j}/>))
 })
 if(mode==='button')add('btn',104,<Button/>)
 const h=list[0].h
 flushSync(()=>root.render(<div style={{display:'flex',width:1440,flexWrap:'wrap'}}>
  {list.map(z=><div key={z.name} style={{width:720,height:z.h,position:'relative',overflow:'hidden'}}>{z.child}</div>)}
 </div>))
 await Promise.all([...document.images].map(x=>x.decode()))
 await document.fonts.ready
 for(const el of document.querySelectorAll('.fit')){
   const text=document.createRange();text.selectNodeContents(el)
   el.style.whiteSpace='nowrap'
   let size=parseFloat(el.style.fontSize)
   while(text.getBoundingClientRect().width>613 && size>20){el.style.fontSize=(--size)+'px'}
   if(size<29)throw new Error('Ringkas teks: '+el.textContent)
 }
 return list.map(({name},i)=>({name,h,x:(i%2)*720,y:Math.floor(i/2)*h}))
}
