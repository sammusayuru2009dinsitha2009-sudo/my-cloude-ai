<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>ELEMENT // AI</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="claude:search" content="A neon-themed AI chat page with three selectable model personas named Neon, Boron and Carbon. The user types a question and gets an AI-generated answer styled like a glowing terminal. Resembles a sci-fi command console or cyberpunk chatbot UI.">
<style>
:root{
  --bg:#06060a; --panel:#0c0d16; --text:#e8f6ff; --muted:#7d8aa3;
  --neon:#39ff9e; --boron:#ff3df0; --carbon:#38c6ff; --hydrean:#ffd23f; --border:#1c2236;
  color-scheme: dark;
}
@media (prefers-color-scheme: light){
  :root:not([data-theme="dark"]){
    --bg:#06060a; --panel:#0c0d16; --text:#e8f6ff; --muted:#7d8aa3; --border:#1c2236;
  }
}
*{box-sizing:border-box;}
html,body{height:100%;}
body{
  margin:0; background:var(--bg); color:var(--text);
  font-family:'Courier New',ui-monospace,monospace;
  padding-top:env(safe-area-inset-top,0px);
  padding-bottom:env(safe-area-inset-bottom,0px);
  display:flex; flex-direction:column;
}
body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:10;background:var(--bg);}
header{
  padding:18px 20px 14px; border-bottom:1px solid var(--border);
  display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap;
}
h1{font-size:15px; letter-spacing:3px; margin:0; font-weight:700;}
h1 span{color:var(--neon); text-shadow:0 0 8px var(--neon);}
.model-badge{
  font-size:10px; letter-spacing:1.5px; text-transform:uppercase; padding:6px 12px;
  border-radius:20px; border:1px solid var(--accent, var(--neon)); color:var(--accent, var(--neon));
}
main{flex:1; overflow-y:auto; padding:18px 16px 10px; display:flex; flex-direction:column; gap:14px;}
.msg{max-width:88%; padding:12px 14px; border-radius:10px; line-height:1.5; font-size:14px; white-space:pre-wrap;}
.msg.user{align-self:flex-end; background:var(--panel); border:1px solid var(--border);}
.msg.ai{align-self:flex-start; background:var(--panel); border:1px solid var(--accent, var(--neon)); box-shadow:0 0 10px -4px var(--accent, var(--neon));}
.tag{font-size:10px; letter-spacing:2px; opacity:.6; margin-bottom:5px; display:block;}
.empty{margin:auto; text-align:center; color:var(--muted); font-size:12px; letter-spacing:1px;}
form{
  display:flex; gap:10px; padding:14px 16px; border-top:1px solid var(--border); background:var(--bg);
}
input[type=text]{
  flex:1; background:var(--panel); border:1px solid var(--border); color:var(--text);
  padding:12px 14px; border-radius:8px; font-family:inherit; font-size:14px; outline:none;
}
input[type=text]:focus{border-color:var(--accent, var(--neon));}
button{
  background:var(--accent, var(--neon)); color:#06060a; border:none; padding:0 20px;
  border-radius:8px; font-weight:700; letter-spacing:1px; cursor:pointer; font-family:inherit;
}
button:disabled{opacity:.5; cursor:default;}
.dot{display:inline-block; width:6px; height:6px; border-radius:50%; background:currentColor; margin-right:3px; animation:pulse 1s infinite;}
@keyframes pulse{0%,100%{opacity:.3}50%{opacity:1}}
.attach-wrap{position:relative;}
.plus-btn{background:var(--panel); border:1px solid var(--border); color:var(--text); width:42px; height:42px; border-radius:8px; font-size:20px; line-height:1; cursor:pointer; flex:0 0 auto;}
.plus-btn:hover{border-color:var(--accent, var(--neon));}
.attach-menu{position:absolute; bottom:50px; left:0; background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:6px; display:flex; flex-direction:column; gap:4px; min-width:150px; box-shadow:0 4px 20px rgba(0,0,0,.5); z-index:20;}
.attach-menu.hidden{display:none;}
.attach-menu button{background:transparent; border:none; color:var(--text); text-align:left; padding:9px 10px; border-radius:6px; cursor:pointer; font-family:inherit; font-size:13px;}
.attach-menu button:hover{background:#15182a;}
.attach-row{display:flex; gap:8px; padding:0 16px 8px; flex-wrap:wrap;}
.chip{display:flex; align-items:center; gap:6px; background:var(--panel); border:1px solid var(--border); border-radius:20px; padding:5px 10px; font-size:11px; color:var(--muted);}
.chip button{background:none; border:none; color:var(--muted); cursor:pointer; font-size:14px; padding:0; line-height:1;}
.chip img{width:20px; height:20px; object-fit:cover; border-radius:4px;}
.model-panel{
  position:absolute; bottom:50px; left:0; background:var(--panel); border:1px solid var(--border);
  border-radius:10px; padding:6px; min-width:210px; max-height:260px; overflow-y:auto;
  box-shadow:0 4px 20px rgba(0,0,0,.5); z-index:20; display:flex; flex-direction:column; gap:2px;
}
.model-panel.hidden{display:none;}
.model-panel .mopt{
  background:transparent; border:none; text-align:left; padding:8px 10px; border-radius:6px;
  cursor:pointer; font-family:inherit; font-size:12.5px; display:flex; align-items:center; gap:8px; color:var(--text);
}
.model-panel .mopt:hover{background:#15182a;}
.model-panel .mopt .sw{width:9px; height:9px; border-radius:50%; flex:0 0 auto;}
.model-panel .mopt.active{background:#15182a; font-weight:700;}
</style>
</head>
<body>
<header>
  <h1>ELEMENT<span>:: AI</span></h1>
  <div class="model-badge" id="modelBadge">Gemini Helium</div>
</header>
<main id="main"><div class="empty">tap + to pick a model or attach a photo/video, then ask anything</div></main>
<div id="attachRow" class="attach-row"></div>
<form id="f">
  <div class="attach-wrap">
    <button type="button" id="plusBtn" class="plus-btn">+</button>
    <div id="attachMenu" class="attach-menu hidden">
      <button type="button" data-type="image">📷 Photo</button>
      <button type="button" data-type="video">🎞️ Video</button>
      <button type="button" id="modelMenuBtn">🤖 AI model</button>
    </div>
    <div id="modelPanel" class="model-panel hidden"></div>
  </div>
  <input id="inp" type="text" placeholder="type your question..." autocomplete="off">
  <button id="send" type="submit">ASK</button>
</form>
<input type="file" id="fileImage" accept="image/*" hidden>
<input type="file" id="fileVideo" accept="video/*" hidden>
<script>
const MODELS = [
  { k:"neon",      label:"Gemini Neon (deep + search)", color:"#4285f4", tier:"complex" },
  { k:"carbon",    label:"Gemini Carbon",     color:"#4285f4", tier:"complex" },
  { k:"helium",    label:"Gemini Helium",     color:"#34a853", tier:"default" },
  { k:"hydrogen",  label:"Gemini Hydrogen",   color:"#34a853", tier:"default" },
  { k:"argon",     label:"Gemini Argon",      color:"#4285f4", tier:"complex" },
  { k:"flash38",   label:"Gemini 3.8 Flash",  color:"#fbbc05", tier:"quick" },
  { k:"flash37",   label:"Gemini 3.7 Flash",  color:"#fbbc05", tier:"quick" },
  { k:"flash36",   label:"Gemini 3.6 Flash",  color:"#fbbc05", tier:"quick" },
  { k:"pro31",     label:"Gemini 3.1 Pro",    color:"#4285f4", tier:"complex" },
  { k:"turbo",     label:"Gemini Turbo",      color:"#fbbc05", tier:"quick" },
  { k:"claude55",  label:"Claude 5.5",        color:"#d97757", tier:"default" },
  { k:"sonnet55",  label:"Claude Sonnet 5.5", color:"#d97757", tier:"default" },
  { k:"opus55",    label:"Claude Opus 5.5",   color:"#d97757", tier:"complex" },
  { k:"orch",      label:"Orchestrator",      color:"#9b59b6", tier:"complex" },
  { k:"comfort",   label:"Comfort",           color:"#ff8fb3", tier:"default" }
];
const ACCENTS = {}; const TIERS = {}; const LABELS = {};
MODELS.forEach(m=>{ ACCENTS[m.k]=m.color; TIERS[m.k]=m.tier; LABELS[m.k]=m.label; });
let current = "helium";
let attachedImage = null;
let attachedVideo = null;
const main = document.getElementById("main");
const form = document.getElementById("f");
const inp = document.getElementById("inp");
const sendBtn = document.getElementById("send");

const modelBadge = document.getElementById("modelBadge");
function selectModel(k){
  current = k;
  document.documentElement.style.setProperty("--accent", ACCENTS[current]);
  modelBadge.textContent = LABELS[current];
  modelBadge.style.borderColor = ACCENTS[current];
  modelBadge.style.color = ACCENTS[current];
  document.querySelectorAll(".model-panel .mopt").forEach(b=>{
    b.classList.toggle("active", b.dataset.k === current);
  });
}
document.documentElement.style.setProperty("--accent", ACCENTS.helium);

function clearEmpty(){
  const e = main.querySelector(".empty");
  if(e) e.remove();
}
function addMsg(role, text, tagName){
  clearEmpty();
  const div = document.createElement("div");
  div.className = "msg " + role;
  if(role === "ai"){
    div.style.setProperty("--accent", ACCENTS[current]);
    const tag = document.createElement("span");
    tag.className = "tag";
    tag.style.color = ACCENTS[current];
    tag.textContent = tagName;
    div.appendChild(tag);
  }
  const body = document.createElement("span");
  body.textContent = text;
  div.appendChild(body);
  main.appendChild(div);
  main.scrollTop = main.scrollHeight;
  return div;
}

let sampleFn = null;
(async () => {
  try { sampleFn = await claude.use("sample"); } catch(e) { sampleFn = null; }
})();

const plusBtn = document.getElementById("plusBtn");
const attachMenu = document.getElementById("attachMenu");
const fileImage = document.getElementById("fileImage");
const fileVideo = document.getElementById("fileVideo");
const attachRow = document.getElementById("attachRow");
const modelMenuBtn = document.getElementById("modelMenuBtn");
const modelPanel = document.getElementById("modelPanel");

MODELS.forEach(m=>{
  const b = document.createElement("button");
  b.type = "button"; b.className = "mopt"; b.dataset.k = m.k;
  const sw = document.createElement("span");
  sw.className = "sw"; sw.style.background = m.color;
  const label = document.createElement("span");
  label.textContent = m.label;
  b.append(sw, label);
  b.addEventListener("click", ()=>{
    selectModel(m.k);
    modelPanel.classList.add("hidden");
  });
  modelPanel.appendChild(b);
});
selectModel("helium");

function closeMenus(){
  attachMenu.classList.add("hidden");
  modelPanel.classList.add("hidden");
}
plusBtn.addEventListener("click", (e)=>{
  e.stopPropagation();
  const wasHidden = attachMenu.classList.contains("hidden");
  closeMenus();
  if(wasHidden) attachMenu.classList.remove("hidden");
});
document.addEventListener("click", closeMenus);
attachMenu.addEventListener("click", (e)=> e.stopPropagation());
modelPanel.addEventListener("click", (e)=> e.stopPropagation());

attachMenu.querySelectorAll("button[data-type]").forEach(b=>{
  b.addEventListener("click", ()=>{
    attachMenu.classList.add("hidden");
    if(b.dataset.type === "image") fileImage.click();
    else fileVideo.click();
  });
});
modelMenuBtn.addEventListener("click", ()=>{
  attachMenu.classList.add("hidden");
  modelPanel.classList.toggle("hidden");
});

fileImage.addEventListener("change", ()=>{
  if(fileImage.files[0]){ attachedImage = fileImage.files[0]; renderChips(); }
  fileImage.value = "";
});
fileVideo.addEventListener("change", ()=>{
  if(fileVideo.files[0]){ attachedVideo = fileVideo.files[0]; renderChips(); }
  fileVideo.value = "";
});

function renderChips(){
  attachRow.innerHTML = "";
  if(attachedImage){
    const chip = document.createElement("div");
    chip.className = "chip";
    const img = document.createElement("img");
    img.src = URL.createObjectURL(attachedImage);
    const label = document.createElement("span");
    label.textContent = attachedImage.name;
    const rm = document.createElement("button");
    rm.type = "button"; rm.textContent = "✕";
    rm.addEventListener("click", ()=>{ attachedImage = null; renderChips(); });
    chip.append(img, label, rm);
    attachRow.appendChild(chip);
  }
  if(attachedVideo){
    const chip = document.createElement("div");
    chip.className = "chip";
    const label = document.createElement("span");
    label.textContent = "🎞️ " + attachedVideo.name;
    const rm = document.createElement("button");
    rm.type = "button"; rm.textContent = "✕";
    rm.addEventListener("click", ()=>{ attachedVideo = null; renderChips(); });
    chip.append(label, rm);
    attachRow.appendChild(chip);
  }
}

form.addEventListener("submit", async (e)=>{
  e.preventDefault();
  const q = inp.value.trim();
  const hasImage = !!attachedImage;
  const hasVideo = !!attachedVideo;
  if(!q && !hasImage && !hasVideo) return;

  let userLine = q;
  if(hasImage) userLine += (userLine ? "\n" : "") + "📷 " + attachedImage.name;
  if(hasVideo) userLine += (userLine ? "\n" : "") + "🎞️ " + attachedVideo.name;
  addMsg("user", userLine || "(attachment)");
  inp.value = "";
  const sentImage = attachedImage, sentVideo = attachedVideo;
  attachedImage = null; attachedVideo = null; renderChips();
  sendBtn.disabled = true;

  const thinkingDiv = addMsg("ai", "", LABELS[current]);
  const bodySpan = thinkingDiv.querySelector("span:last-child");
  bodySpan.innerHTML = '<span class="dot"></span><span class="dot"></span><span class="dot"></span>';

  try{
    if(!sampleFn){
      bodySpan.textContent = "[ offline — this feature isn't available in your current view ]";
    } else {
      let prompt = q || "Describe this.";
      if(sentVideo) prompt += "\n\n(a video file named \"" + sentVideo.name + "\" was attached, but video can't be viewed here — answer based on the text and filename only)";
      if(current === "comfort") prompt = "Respond warmly and kindly, like a supportive friend — validate how the person might be feeling and keep an encouraging tone. Still be honest: if something they said is actually wrong or risky, say so gently rather than pretending it's right.\n\nMessage: " + prompt;
      const opts = {
        modelTier: TIERS[current],
        onText: ({text}) => { bodySpan.textContent = text; main.scrollTop = main.scrollHeight; }
      };
      if(sentImage) opts.images = [sentImage];
      if(current === "neon") opts.webSearch = true;
      const res = await sampleFn(prompt, opts);
      bodySpan.textContent = res.text || "[ no response ]";
      if(res.sources && res.sources.length){
        const srcWrap = document.createElement("div");
        srcWrap.style.marginTop = "8px";
        srcWrap.style.fontSize = "11px";
        srcWrap.style.opacity = "0.75";
        res.sources.forEach(s=>{
          const a = document.createElement("a");
          a.href = s.url; a.target = "_blank"; a.rel = "noopener";
          a.textContent = s.title || s.url;
          a.style.color = "var(--accent)";
          a.style.display = "block";
          srcWrap.appendChild(a);
        });
        thinkingDiv.appendChild(srcWrap);
      }
    }
  } catch(err){
    if(err && err.code === "not_granted"){
      bodySpan.textContent = "[ access denied — permission not granted ]";
    } else if(err && err.code === "rate_limited"){
      bodySpan.textContent = "[ rate limited — try again in a moment ]";
    } else {
      bodySpan.textContent = "[ error — couldn't get a response ]";
    }
  } finally {
    sendBtn.disabled = false;
    main.scrollTop = main.scrollHeight;
  }
});
</script>
</body>
</html>
