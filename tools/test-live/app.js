"use strict";
const $ = id => document.getElementById(id);
const phases = {
  RUN_STARTED:"실행 시작", SEARCHING_EVIDENCE:"근거 검색", ASKING_MODEL:"모델 요청",
  ANSWER_RECEIVED:"응답 수신", JUDGE_IMAGE:"이미지 확인", JUDGE_PREPARE:"답안 검사",
  JUDGE_RUN:"테스트 실행", JUDGE_COMPARE:"기대값 대조", ATTEMPT_RESULT:"시도 결과",
  FEEDBACK_SENT:"피드백 전달", RUN_FINISHED:"판정 종료"
};
const names = {
  PASSED:"통과", PASS_FIRST_TRY:"첫 시도 통과", PASS_AFTER_FIX:"수정 후 통과",
  PASS_SELECTED:"후보 선택 후 통과", RULE_VIOLATION:"규칙 위반", FAIL_AFTER_RETRY:"재시도 후 실패",
  FORMAT_ERROR:"형식 오류", COMPILE_ERROR:"컴파일 오류", TESTS_FAILED:"테스트 실패",
  ANSWER_ABORTED:"생성 중단", TIMEOUT:"시간 초과", ENV_UNVERIFIABLE:"판정 불가", RUN_ERROR:"실행 오류"
};
const label = s => names[s] || phases[s] || s;
let runs = [], current, selected, attempt = 1, follow = true, hidden = false;
let total = 0, done = 0, passed = 0, latest = 0, ended = false, dirty = false;
const demo = location.protocol === "file:";
function text(id, value) { $(id).textContent = value; }
function connection(value, warn=false) {
  text("connection", value);
  $("connection").className = warn ? "warn" : "";
}
function receive(e) {
  dirty = true;
  if (e.type === "end") {
    ended = true;
    connection(demo ? "예시 종료" : e.code ? "중단 · 종료 코드 "+e.code : "세션 종료", !!e.code);
    text("note", e.code ? "실행기 터미널의 오류를 확인하세요." : "세션 종료 · 이전 시도를 선택해 확인할 수 있습니다.");
    if (!current) text("task", e.code ? "실행 시작 실패" : "새로 실행된 조건 없음");
    return;
  }
  if (e.type === "start") {
    total = e.total;
    current = {...e, attempts:{}, log:[], phase:"준비 중", last:1};
    runs.unshift(current);
    if (runs.length > 50) runs.pop();
    if (follow) { selected=current; attempt=1; }
    if (demo) connection("시연 · 가상 데이터", true);
    return;
  }
  if (!current) return;
  const r = current;
  if (e.runId) r.runId=e.runId;
  if (e.attempt) {
    const a = r.attempts[e.attempt] ||= {code:""};
    r.last = Math.max(r.last, e.attempt);
    if (follow) attempt=r.last;
    if (e.type === "chunk") { a.code+=e.text; r.phase="생성 중"; return; }
    if (e.type === "verdict") { a.result=e; return; }
  }
  if (e.type === "finish") {
    r.status=e.status; r.seconds=e.seconds; r.error=e.error;
    done++; if (r.status.startsWith("PASS")) passed++;
    r.phase=label(e.status);
  } else if (e.type === "phase") r.phase=label(e.phase);
  else return;
  r.log.push(e);
}
function render() {
  if (!dirty) return;
  dirty=false;
  const r=selected;
  if (!r) return;
  const a=r.attempts[attempt] || {code:""};
  const result=a.result;
  text("meta", [r.model,r.flow,"시드 "+r.seed,"온도 "+r.temperature,r.evidence?"근거 사용":"근거 없음"].join("   ·   "));
  text("task",r.task);
  text("count",done+" / "+total+" 완료");
  $("progress").max=total;
  $("progress").value=done;
  text("totals","통과 "+passed+"   ·   미통과 및 오류 "+(done-passed)+"   ·   남음 "+(total-done));
  text("filename","응답 원문 · "+(r.task.startsWith("java-")?"Java":"Python"));
  text("phase",result?label(result.outcome):r.phase);
  text("runid",r.runId || "실행 ID 대기");
  text("elapsed",r.seconds==null?"진행 중":r.seconds.toFixed(1)+"초");
  $("follow").className=follow?"active":"";
  const list = runs.includes(r)?runs:[...runs,r];
  const opts=list.map(x=>x.number+" · "+x.task+" / "+x.flow+" · "+(x.status?label(x.status):"진행 중"));
  if ($("history").dataset.key!==opts.join("|")) {
    $("history").dataset.key=opts.join("|");
    $("history").replaceChildren(...opts.map((s,i)=>new Option(s,list[i].number)));
  }
  $("history").value=r.number;
  const tabs=Object.keys(r.attempts);
  const tabkey=[r.number,attempt,...tabs.map(n=>n+r.attempts[n].result?.outcome)].join("|");
  if ($("tabs").dataset.key!==tabkey) {
    $("tabs").dataset.key=tabkey;
    $("tabs").replaceChildren(...tabs.map(n=>{
      const b=document.createElement("button"), v=r.attempts[n].result;
      b.className=+n===attempt?"active":"";
      b.textContent=(r.flow.startsWith("select")?"후보 ":"시도 ")+n+(v?" · "+label(v.outcome):"");
      b.onclick=()=>{follow=false;attempt=+n;dirty=true;render();};
      return b;
    }));
  }
  const code=hidden?"코드를 가렸습니다.":a.code || (r.status?"수신된 응답 조각 없음":"첫 응답 대기 중…");
  if ($("code").textContent!==code) {
    text("code",code);
    text("numbers",code.split("\n").map((_,i)=>i+1).join("\n"));
    if (follow) $("scroll").scrollTop=$("scroll").scrollHeight;
  }
  $("code").className=!hidden && !ended && attempt===r.last && r.phase==="생성 중"?"writing":"";
  text("size",a.code.length? a.code.split("\n").length+"줄 · "+[...a.code].length+"자":"응답 없음");
  text("source", demo?"가상 데이터 · 실제 실행 아님":r.number+"번째 실행 · Ollama 응답");
  const events=r.log.filter(e=>!e.attempt || e.attempt===attempt);
  const key=[r.number,attempt,events.length,hidden].join("/");
  if ($("timeline").dataset.key!==key) {
    $("timeline").dataset.key=key;
    $("timeline").replaceChildren(...events.map(x=>{
      const row=document.createElement("div"), time=document.createElement("time"), msg=document.createElement("div");
      row.className="event";
      time.textContent=new Date(x.time).toTimeString().slice(0,8);
      msg.textContent=hidden?"":x.message || "";
      row.append(time,label(x.phase||x.status),msg);
      return row;
    }));
    $("timeline").scrollTop=$("timeline").scrollHeight;
  }
  const lines=[];
  if (result) {
    lines.push(label(result.outcome)+" · "+result.outcome);
    if (!demo) lines.push("답안 파일 · "+(result.files?.join(", ") || (result.files?"없음":"확인 불가")));
    if (["PASSED","TESTS_FAILED"].includes(result.outcome))
      lines.push("실패 건수   공개 "+result.publicFailed+"   /   비공개 "+result.holdoutFailed);
    if (result.repeatedPreviousAnswer) lines.push("직전 답안과 동일");
    if (!hidden && result.detail) lines.push(result.detail);
  } else if (r.status) lines.push(label(r.status),hidden?"":r.error || "시도별 판정 기록 없음");
  else lines.push(ended?"판정 기록 없이 중단됨":"판정 대기 중");
  text("verdict",lines.join("\n"));
  $("verdict").className=result?(result.outcome==="PASSED"?"good":"warn"):"";
}
$("hide").onclick=()=>{hidden=!hidden;text("hide",hidden?"코드 보기":"코드 가리기");dirty=true;render();};
$("follow").onclick=()=>{if(current){follow=true;selected=current;attempt=current.last;dirty=true;render();}};
$("history").onchange=()=>{const r=runs.find(x=>x.number===+$("history").value);if(r){selected=r;attempt=r.last;follow=false;dirty=true;render();}};
async function poll(){
  try {
    const resp=await fetch("/events/"+latest,{headers:{Authorization:"Bearer "+location.hash.slice(1)},cache:"no-store"});
    if (!resp.ok) {connection("접근 거부",true);return;}
    const data=await resp.json();
    connection("연결됨");
    if (data.length && data[0].seq!==latest+1) text("note","이전 이벤트 일부가 보관 한도를 넘었습니다. 실행 원본을 확인하세요.");
    for (const e of data) {receive(e);latest=e.seq;}
    render();
  } catch {connection("연결 끊김 · 재연결 중",true);}
  if (!ended) setTimeout(poll,100);
}
async function preview(){
  const send=e=>{receive({...e,time:Date.now()});render();};
  const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
  text("note","화면 시연 전용입니다. Ollama와 Docker는 사용하지 않습니다. 새로고침하면 다시 재생합니다.");
  send({type:"start",number:1,total:1,task:"python-preview",model:"OLCA Preview",flow:"retry2",seed:201,temperature:0.8});
  for (let n=1;n<=2;n++){
    const phase=(phase,message)=>send({type:"phase",attempt:n,phase,message,runId:"preview-session"});
    phase("ASKING_MODEL","화면 시연용 응답 "+n);
    for (const text of ('def preview():\n    title = "OLCA"\n    return title'+(n===1?'':' + " Live"')+'\n')) {
      send({type:"chunk",attempt:n,text});await wait(52);
    }
    phase("ANSWER_RECEIVED","응답 수신 완료");await wait(450);
    phase("JUDGE_RUN","시연용 테스트 진행");await wait(700);
    phase("ATTEMPT_RESULT",n===1?"공개 사례 1건 실패":"모든 사례 통과");
    send({type:"verdict",attempt:n,outcome:n===1?"TESTS_FAILED":"PASSED",publicFailed:2-n,holdoutFailed:0});
    if (n===1) {phase("FEEDBACK_SENT","피드백 전달");await wait(1300);}
  }
  send({type:"finish",status:"PASS_AFTER_FIX",seconds:9});
  send({type:"end",code:0});
}
if(demo) preview(); else poll();
