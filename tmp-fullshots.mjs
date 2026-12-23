import fs from "fs";
const routes = ["/","/services","/about","/facilities","/quote","/contact","/faqs","/sustainability","/tracking","/privacy","/terms","/services/container-handling","/services/motor-vehicle-transfer","/services/reefer-handling","/services/project-cargo","/services/out-of-gauge-cargo","/services/warehousing","/services/loose-cargo","/services/export-cargo"];
async function main(){
  const ver = await (await fetch("http://127.0.0.1:9222/json/version")).json();
  const ws = new WebSocket(ver.webSocketDebuggerUrl);
  let id=0; const pending=new Map();
  const send=(method,params={},sessionId)=>new Promise((res,rej)=>{const msg={id:++id,method,params}; if(sessionId) msg.sessionId=sessionId; pending.set(id,{res,rej}); ws.send(JSON.stringify(msg));});
  ws.addEventListener("message", (e)=>{const msg=JSON.parse(e.data); if(msg.id && pending.has(msg.id)){const p=pending.get(msg.id); pending.delete(msg.id); msg.error? p.rej(msg.error):p.res(msg.result);}});
  await new Promise(r=>ws.addEventListener("open",r));
  const {targetId} = await send("Target.createTarget",{url:"about:blank"});
  const {sessionId} = await send("Target.attachToTarget",{targetId,flatten:true});
  await send("Runtime.enable",{},sessionId);
  await send("Page.enable",{},sessionId);
  await send("Emulation.setDeviceMetricsOverride",{width:390,height:844,deviceScaleFactor:2,mobile:true},sessionId);
  for(const route of routes){
    await send("Page.navigate",{url:"http://127.0.0.1:8424"+route},sessionId);
    await new Promise(r=>setTimeout(r,1600));
    const h = await send("Runtime.evaluate",{expression:"Math.max(document.body.scrollHeight, document.documentElement.scrollHeight, 844)",returnByValue:true},sessionId);
    const height = Math.min(Math.ceil(h.result.value), 16000);
    await send("Emulation.setDeviceMetricsOverride",{width:390,height,deviceScaleFactor:2,mobile:true,screenWidth:390,screenHeight:height},sessionId);
    await new Promise(r=>setTimeout(r,250));
    const shot = await send("Page.captureScreenshot",{format:"png",captureBeyondViewport:true},sessionId);
    const name = (route==='/'?'home':route.replace(/^\//,'').replaceAll('/','_')) + '-full.png';
    fs.writeFileSync('tmp-mobile-shots/'+name, Buffer.from(shot.data,'base64'));
    console.log('saved', name, 'height', height);
    await send("Emulation.setDeviceMetricsOverride",{width:390,height:844,deviceScaleFactor:2,mobile:true},sessionId);
  }
  ws.close();
}
main().catch(e=>{console.error(e); process.exit(1);});
