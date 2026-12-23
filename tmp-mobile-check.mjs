import fs from 'fs';

const routes = ['/','/services','/about','/facilities','/quote','/contact','/faqs','/sustainability','/tracking','/privacy','/terms','/services/container-handling','/services/motor-vehicle-transfer','/services/reefer-handling','/services/project-cargo','/services/out-of-gauge-cargo','/services/warehousing','/services/loose-cargo','/services/export-cargo'];

async function main(){
  const ver = await (await fetch('http://127.0.0.1:9222/json/version')).json();
  const ws = new WebSocket(ver.webSocketDebuggerUrl);
  let id=0; const pending=new Map();
  const send=(method,params={},sessionId)=>new Promise((res,rej)=>{const msg={id:++id,method,params}; if(sessionId) msg.sessionId=sessionId; pending.set(id,{res,rej}); ws.send(JSON.stringify(msg));});
  ws.addEventListener('message', (e)=>{const msg=JSON.parse(e.data); if(msg.id && pending.has(msg.id)){const p=pending.get(msg.id); pending.delete(msg.id); msg.error? p.rej(msg.error):p.res(msg.result);}});
  await new Promise(r=>ws.addEventListener('open',r));
  const {targetId} = await send('Target.createTarget',{url:'about:blank'});
  const {sessionId} = await send('Target.attachToTarget',{targetId,flatten:true});
  await send('Runtime.enable',{},sessionId);
  await send('Page.enable',{},sessionId);
  await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:2,mobile:true},sessionId);
  const out=[];
  for(const route of routes){
    await send('Page.navigate',{url:'http://127.0.0.1:8424'+route},sessionId);
    await new Promise(r=>setTimeout(r,1600));
    const metrics = await send('Runtime.evaluate',{expression:`(() => {
      const el=document.documentElement; const body=document.body;
      const sw=Math.max(el.scrollWidth, body?body.scrollWidth:0);
      const cw=el.clientWidth;
      const bad=[...document.querySelectorAll('body *')].filter(n=>{
        const r=n.getBoundingClientRect();
        if(r.width<=0||r.height<=0) return false;
        const style=getComputedStyle(n);
        if(style.display==='none'||style.visibility==='hidden') return false;
        return (r.right>cw+2 || r.left<-2);
      }).slice(0,10).map(n=>{
        const r=n.getBoundingClientRect();
        return {tag:n.tagName.toLowerCase(), id:n.id||'', cls:(n.className&&n.className.toString?n.className.toString().slice(0,90):''), left:+r.left.toFixed(1), right:+r.right.toFixed(1), width:+r.width.toFixed(1), text:(n.innerText||'').trim().slice(0,60)};
      });
      const h1=[...document.querySelectorAll('h1')].map(n=>{const r=n.getBoundingClientRect(); return {text:(n.innerText||'').trim().slice(0,90), left:+r.left.toFixed(1), right:+r.right.toFixed(1), width:+r.width.toFixed(1), fontSize:getComputedStyle(n).fontSize, ws:getComputedStyle(n).whiteSpace};});
      const nav = !!document.querySelector('.focus-mobile-burger');
      const overflowingImgs=[...document.images].filter(img=>{const r=img.getBoundingClientRect(); return r.width>cw+2 || r.right>cw+2 || r.left<-2;}).map(img=>({src:(img.getAttribute('src')||'').slice(0,80), w:+img.getBoundingClientRect().width.toFixed(1), left:+img.getBoundingClientRect().left.toFixed(1), right:+img.getBoundingClientRect().right.toFixed(1)})).slice(0,8);
      return {route:location.pathname, title:document.title.slice(0,70), clientWidth:cw, scrollWidth:sw, overflow:sw-cw, h1, mobileBurger:nav, overflowingImgs, badCount:bad.length, bad};
    })()` , returnByValue:true, awaitPromise:false},sessionId);
    out.push(metrics.result.value);
  }
  fs.writeFileSync('tmp-mobile-report.json', JSON.stringify(out,null,2));
  console.log(JSON.stringify(out.map(o=>({route:o.route,overflow:o.overflow,burger:o.mobileBurger,h1:o.h1[0]?.text||'',h1ws:o.h1[0]?.ws||'',bad:o.badCount,imgs:o.overflowingImgs.length})),null,2));
  ws.close();
}
main().catch(e=>{console.error(e); process.exit(1);});
