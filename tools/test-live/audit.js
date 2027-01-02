"use strict";
const $ = id => document.getElementById(id);
if (location.hash) {
  sessionStorage.setItem("olca-audit",location.hash.slice(1));
  history.replaceState(null,"","/audit.html");
}
const key = sessionStorage.getItem("olca-audit");
let seq=0, rendered=0, total=0, ended=false, errors=0;
const paints=new Set();
function apply(event) {
  if (event.type==="ready") {
    $("title").textContent=event.title;
    $("scope").textContent=event.scope;
    total=event.total;
    $("progress").max=total;
    $("count").textContent="0 / "+total;
  } else if (event.type==="phase") {
    $("phase").textContent=event.text;
  } else if (event.type==="hf") {
    $("hf").hidden=false;
    $("hfLabel").textContent=event.label;
    $("hfStats").textContent=event.stats;
    $("hfOutput").textContent=event.text;
    $("hfOutput").scrollTop=$("hfOutput").scrollHeight;
    $("hfOutput").dataset.mark=event.mark;
  } else if (event.type==="checked") {
    const row=$("rows").insertRow(0);
    row.id="audit-"+event.n;
    if (!event.ok) { errors++; row.className="warn"; }
    for (const item of [event.n,event.name,event.detail,event.ok?"일치":"확인 필요"]) {
      row.insertCell().textContent=item;
    }
    $("progress").value=event.n;
    $("current").textContent=event.name;
    $("count").textContent=event.n+" / "+total;
    $("issues").textContent="확인 필요 "+errors+"건";
    $("phase").textContent=event.detail;
  } else if (event.type==="end") {
    ended=true;
    $("current").textContent=event.ok?"검증 완료":"검증 중단 또는 불일치";
    $("connection").textContent="세션 종료";
    $("phase").textContent=event.text;
  }
}
async function poll() {
  try {
    const ack=[seq,rendered,document.visibilityState==="visible"?1:0,[...paints].join(",")].join(":");
    const response=await fetch("/events/"+seq,{headers:{Authorization:"Bearer "+key,"X-Live":ack},cache:"no-store"});
    if(!response.ok) throw Error();
    const events=await response.json();
    $("connection").textContent="● LIVE 연결됨";
    $("connection").className="";
    for(const e of events){apply(e);seq=e.seq;}
    if(events.length || !rendered) requestAnimationFrame(()=>requestAnimationFrame(()=>{
      if(document.visibilityState!=="visible" || !$("title").offsetWidth) return;
      rendered=1;
      const mark=$("hfOutput").dataset.mark;
      if(mark && $("hfOutput").offsetWidth && $("hfOutput").textContent) paints.add(mark);
      for(const e of events) if(e.type==="checked" && $("audit-"+e.n)?.offsetWidth) paints.add("audit-"+e.n);
    }));
  } catch {
    $("connection").textContent="연결 끊김 · 재연결 중";
    $("connection").className="warn";
  }
  if(!ended) setTimeout(poll,80);
}
poll();
