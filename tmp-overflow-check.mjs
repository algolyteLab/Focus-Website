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
  const viewports = [{w:390,h:844,name:'390'},{w:320,h:700,name:'320'}];
  const all=[];
  for(const vp of viewports){
    await send("Emulation.setDeviceMetricsOverride",{width:vp.w,height:vp.h,deviceScaleFactor:2,mobile:true},sessionId);
    for(const route of routes){
      await send("Page.navigate",{url:"http://127.0.0.1:8424"+route},sessionId);
      await new Promise(r=>setTimeout(r,1400));
      const expr = `(() => {
        const vw = document.documentElement.clientWidth;
        const sw = Math.max(document.documentElement.scrollWidth, document.body?document.body.scrollWidth:0);
        const allowed = (n) => n.closest('.focus-services-viewport,[data-services-viewport],.focus-mobile-drawer,.focus-mobile-overlay,nav[aria-label="On this page"]');
        const bad=[...document.querySelectorAll('body *')].filter(n=>{
          if(allowed(n)) return false;
          const r=n.getBoundingClientRect();
          if(r.width<=0||r.height<=0) return false;
          const s=getComputedStyle(n);
          if(s.display==='none'||s.visibility==='hidden') return false;
          return (r.right>vw+2 || r.left<-2);
        }).slice(0,12).map(n=>{const r=n.getBoundingClientRect(); return {tag:n.tagName.toLowerCase(), cls:(n.className&&n.className.toString?n.className.toString().slice(0,90):''), left:+r.left.toFixed(1), right:+r.right.toFixed(1), width:+r.width.toFixed(1), text:(n.innerText||'').trim().replace(/\\s+/g,' ').slice(0,70)};});
        const h1=[...document.querySelectorAll('h1')].map(n=>{const r=n.getBoundingClientRect(); return {t:(n.innerText||'').trim().replace(/\\s+/g,' ').slice(0,90), w:+r.width.toFixed(1), r:+r.right.toFixed(1), fs:getComputedStyle(n).fontSize, ws:getComputedStyle(n).whiteSpace};});
        const burger=!!document.querySelector('.focus-mobile-burger');
        return {route:location.pathname,vw,sw,overflow:sw-vw,burger,h1,bad};
      })()`;
      const metrics = await send("Runtime.evaluate",{expression:expr,returnByValue:true},sessionId);
      all.push({vp:vp.name,...metrics.result.value});
    }
  }
  fs.writeFileSync('tmp-mobile-overflow.json', JSON.stringify(all,null,2));
  for(const r of all){ console.log(r.vp, r.route, 'overflow='+r.overflow, 'bad='+r.bad.length, 'h1='+ (r.h1[0]?.t||'')); for(const b of r.bad){ console.log('  BAD', b.tag, b.left, b.right, b.width, '|', b.cls, '|', b.text); } }
  ws.close();
}
main().catch(e=>{console.error(e); process.exit(1);});
