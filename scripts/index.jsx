import React, {useLayoutEffect,useRef,useState} from 'react'
import {AbsoluteFill, Audio, Composition, cancelRender, continueRender, delayRender, registerRoot, staticFile, useCurrentFrame} from 'remotion'
import engine from './frame.cjs'
const {makeDraw,frames,images,fps}=engine
function canvas(w,h){
  const c=document.createElement('canvas')
  c.width=w;c.height=h
  return c
}
async function fetchArt(){
  const font=new FontFace('labels','url("'+staticFile('manrope.ttf')+'")')
  document.fonts.add(await font.load())
  const pairs=await Promise.all(Object.entries(images).map(async ([key,name])=>{
    const im=new Image()
    im.src=staticFile(name)
    await im.decode()
    return [key,im]
  }))
  return Object.fromEntries(pairs)
}
function Properti(){
  const f=useCurrentFrame()
  const cn=useRef(null),draw=useRef(null)
  const [lock]=useState(()=>delayRender('Menyiapkan gambar dan fon'))
  const [loaded,setLoaded]=useState(false)
  const resumed=useRef(false)
  useLayoutEffect(()=>{
    let live=true
    fetchArt().then(assets=>{
      if(!live)return
      draw.current=makeDraw(cn.current,assets,canvas)
      setLoaded(true)
    }).catch(cancelRender)
    return ()=>{live=false}
  },[])
  useLayoutEffect(()=>{
    if(!loaded)return
    draw.current(f)
    if(!resumed.current){continueRender(lock);resumed.current=true}
  },[f,loaded,lock])
  return <AbsoluteFill>
    <canvas ref={cn} width={1080} height={1920}/>
    <Audio src={staticFile('mix.wav')}/>
  </AbsoluteFill>
}
const Root=()=> <Composition id="Properti" component={Properti} durationInFrames={frames} fps={fps} width={1080} height={1920}/>
registerRoot(Root)
