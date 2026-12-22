const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas')
const {images,makeDraw,frames,fps,cues}=require('./frame.cjs')
const fs=require('node:fs'), {once}=require('node:events')
async function main(){
 const cn=createCanvas(1080,1920),input='build/public/',assets={}
 GlobalFonts.registerFromPath(input+'manrope.ttf','labels')
 for(const [key,fn] of Object.entries(images))assets[key]=await loadImage(input+fn)
 const draw=makeDraw(cn,assets,createCanvas)
 if(process.argv[2]==='test'){
   const grid=createCanvas(4*244,Math.ceil(cues.length/4)*434),ctx=grid.getContext('2d')
   cues.forEach(({first,limit},i)=>{draw(Math.round(first+(limit-first)*.56));ctx.drawImage(cn,i%4*244,Math.floor(i/4)*434,244,434)})
   fs.writeFileSync('build/contact.jpg',grid.toBuffer('image/jpeg',94))
   return
 }
 for(let f=0;f<frames;f++){
   draw(f)
   if(f===Math.round(1.1*fps))fs.writeFileSync('build/cover.jpg',cn.toBuffer('image/jpeg',97))
   if(!process.stdout.write(cn.data()))await once(process.stdout,'drain')
   if(f%(3*fps)===0)console.error(f/fps,frames/fps,Date.now())
 }
}
main().catch(e=>{console.error(e);process.exit(1)})
