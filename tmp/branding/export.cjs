const fs = require('node:fs/promises');
const path = require('node:path');
const sharp = require('/Users/datiko/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=process.cwd();
const navy='#101b2d';
async function writeImage(file,buf,format){
 const full=path.join(root,file);let pipe=sharp(buf);
 const old=await sharp(full).metadata().catch(()=>({width:1024,height:1024}));
 pipe=pipe.resize(old.width,old.height,{fit:'contain',background:'transparent'});
 if(format==='webp')pipe=pipe.webp({lossless:true});
 else if(format==='gif')pipe=pipe.gif();else pipe=pipe.png();
 await fs.writeFile(full,await pipe.toBuffer());return [file,old.width,old.height];
}
(async()=>{
 const source='assets/branding/smart-sight-icon-source.png';
 const opaque=await sharp(source).resize(1024,1024).removeAlpha().png().toBuffer();
 const {data,info}=await sharp(opaque).ensureAlpha().raw().toBuffer({resolveWithObject:true});
 // Export the bright mark as an alpha mask for native adaptive/themed icons.
 for(let i=0;i<data.length;i+=4){
   const brightness=Math.max(data[i+1],data[i+2]);
   data[i+3]=Math.max(0,Math.min(255,Math.round((brightness-80)*255/40)));
 }
 const transparent=await sharp(data,{raw:{width:info.width,height:info.height,channels:4}}).trim({threshold:10}).png().toBuffer();
 async function centered(buf,canvasSize,markWidth){
  const mark=await sharp(buf).resize({width:markWidth}).png().toBuffer();
  return sharp({create:{width:canvasSize,height:canvasSize,channels:4,background:'transparent'}}).composite([{input:mark,gravity:'centre'}]).png().toBuffer();
 }
 const display=await centered(transparent,1024,900);
 const adaptive=await centered(transparent,1024,580);
 const {data:mono,info:mi}=await sharp(adaptive).raw().toBuffer({resolveWithObject:true});
 for(let i=0;i<mono.length;i+=4){mono[i]=mono[i+1]=mono[i+2]=255;}
 const monochrome=await sharp(mono,{raw:{width:mi.width,height:mi.height,channels:4}}).png().toBuffer();
 const background=await sharp({create:{width:1024,height:1024,channels:3,background:navy}}).png().toBuffer();
 const records=[];
 for(const [file,buf] of [
 ['assets/images/icon.png',opaque],['assets/images/logo.png',display],
 ['assets/images/favicon.png',opaque],['assets/images/splash-icon.png',display],
 ['assets/images/android-icon-foreground.png',adaptive],['assets/images/android-icon-monochrome.png',monochrome],
 ['assets/images/android-icon-background.png',background]])records.push(await writeImage(file,buf));
 records.push(await writeImage('assets/animations/LogoAnimation.gif',display,'gif'));
 const ios='ios/SmartSight/Images.xcassets';
 const iconset=JSON.parse(await fs.readFile(`${ios}/AppIcon.appiconset/Contents.json`));
 for(const entry of iconset.images)if(entry.filename)records.push(await writeImage(`${ios}/AppIcon.appiconset/${entry.filename}`,opaque));
 const splash=JSON.parse(await fs.readFile(`${ios}/SplashScreenLogo.imageset/Contents.json`));
 for(const entry of splash.images)if(entry.filename)records.push(await writeImage(`${ios}/SplashScreenLogo.imageset/${entry.filename}`,display));
 const colorsPath=`${ios}/SplashScreenBackground.colorset/Contents.json`;
 const colors=JSON.parse(await fs.readFile(colorsPath));
 for(const c of colors.colors)c.color.components={alpha:'1.000',red:String(16/255),green:String(27/255),blue:String(45/255)};
 await fs.writeFile(colorsPath,JSON.stringify(colors,null,2)+'\n');
 const res='android/app/src/main/res';
 for(const dir of await fs.readdir(res)){
  if(/^mipmap-(mdpi|hdpi|xhdpi|xxhdpi|xxxhdpi)$/.test(dir)){
   for(const file of await fs.readdir(`${res}/${dir}`)){
    const buf=file.includes('monochrome')?monochrome:file.includes('foreground')?adaptive:opaque;
    if(file.startsWith('ic_launcher')&&file.endsWith('.webp'))records.push(await writeImage(`${res}/${dir}/${file}`,buf,'webp'));
   }
  }
  if(/^drawable-(night-)?(mdpi|hdpi|xhdpi|xxhdpi|xxxhdpi)$/.test(dir)){
   const file=`${res}/${dir}/splashscreen_logo.png`;
   if(await fs.stat(file).catch(()=>false))records.push(await writeImage(file,display));
  }
 }
 for(const dir of ['values','values-night']){
  const file=`${res}/${dir}/colors.xml`;const text=await fs.readFile(file,'utf8');
  await fs.writeFile(file,text.replace(/(<color name="(?:splashscreen_background|iconBackground)">)#[0-9a-fA-F]+/g,'$1'+navy));
 }
 await fs.writeFile('tmp/branding/exported.json',JSON.stringify(records,null,2));
 console.log(`Updated ${records.length} app and native image assets.`);
})();
