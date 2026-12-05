#!/usr/bin/env python3
"""Assemble the single standalone index.html: inline 3Dmol lib + embedded PDB data + UI."""
import json
import os

PREP = "D:/WorkBuddyWorkSpace/iGEM-DryLab/linxichen/task2/prep"
ROOT = "D:/WorkBuddyWorkSpace/iGEM-DryLab/linxichen/task2"

lib = open(os.path.join(PREP, "3Dmol-min.js"), encoding="utf-8").read()
data = open(os.path.join(PREP, "structures.json"), encoding="utf-8").read()

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Structura — Interactive Protein Explorer</title>
<style>
:root{
  --bg:#f5f6f4; --panel:#ffffff; --ink:#1c2b2a; --muted:#6b7b78;
  --line:#e2e7e4; --accent:#0f766e; --accent-soft:#e0f0ec;
  --accent2:#b45309; --accent2-soft:#fbf0dd; --shadow:0 1px 3px rgba(20,50,45,.06),0 8px 28px rgba(20,50,45,.05);
  --radius:14px; --mono:'SFMono-Regular',Consolas,'Liberation Mono',monospace;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%}
body{
  font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif;
  background:var(--bg); color:var(--ink); font-size:14px; line-height:1.5;
  -webkit-font-smoothing:antialiased; overflow:hidden;
}
.app{display:grid;grid-template-rows:auto 1fr;height:100vh}

/* ---------- top bar ---------- */
.topbar{
  display:flex;align-items:center;gap:20px;padding:14px 24px;
  background:var(--panel);border-bottom:1px solid var(--line);z-index:10;
}
.brand{display:flex;align-items:center;gap:11px;min-width:210px}
.brand-mark{
  width:34px;height:34px;border-radius:9px;background:var(--accent);
  display:grid;place-items:center;color:#fff;flex:none;
}
.brand-mark svg{width:20px;height:20px}
.brand-name{font-size:16px;font-weight:600;letter-spacing:-.2px}
.brand-sub{font-size:11px;color:var(--muted);letter-spacing:.02em;margin-top:1px}
.struct-tabs{display:flex;gap:6px;flex:1;justify-content:center}
.tab{
  border:1px solid transparent;background:transparent;color:var(--muted);
  padding:8px 15px;border-radius:9px;cursor:pointer;font-size:13px;font-weight:500;
  display:flex;align-items:center;gap:8px;transition:.18s ease;white-space:nowrap;
}
.tab:hover{background:#f3f6f5;color:var(--ink)}
.tab.active{background:var(--accent-soft);color:var(--accent);border-color:#c8e3dc}
.tab .pdb{font-family:var(--mono);font-size:11px;opacity:.7}
.topbar-right{display:flex;align-items:center;gap:8px;min-width:210px;justify-content:flex-end}
.icon-btn{
  width:34px;height:34px;border:1px solid var(--line);background:var(--panel);
  border-radius:8px;cursor:pointer;display:grid;place-items:center;color:var(--muted);transition:.15s;
}
.icon-btn:hover{border-color:var(--accent);color:var(--accent);background:var(--accent-soft)}
.icon-btn svg{width:16px;height:16px}

/* ---------- main ---------- */
.main{display:grid;grid-template-columns:264px 1fr 300px;min-height:0}

/* left panel */
.left{background:var(--panel);border-right:1px solid var(--line);display:flex;flex-direction:column;min-height:0}
.panel-sec{padding:18px 18px 16px;border-bottom:1px solid var(--line)}
.sec-title{
  font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.09em;
  color:var(--muted);margin-bottom:13px;display:flex;align-items:center;gap:7px;
}
.sec-title .dot{width:5px;height:5px;border-radius:50%;background:var(--accent)}
.struct-name{font-size:18px;font-weight:600;letter-spacing:-.3px;line-height:1.25}
.struct-desc{font-size:12px;color:var(--muted);margin-top:7px;line-height:1.6}
.meta-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:15px}
.meta-item{background:#f7f9f8;border:1px solid var(--line);border-radius:8px;padding:8px 10px}
.meta-k{font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.meta-v{font-family:var(--mono);font-size:14px;font-weight:600;margin-top:2px;color:var(--accent)}
.group-label{font-size:12px;font-weight:600;margin-bottom:9px;display:flex;justify-content:space-between;align-items:center}
.group-label .hint{font-weight:400;font-size:10px;color:var(--muted)}
.style-row{display:flex;gap:6px;flex-wrap:wrap}
.chip{
  border:1px solid var(--line);background:#fff;border-radius:7px;padding:6px 11px;
  font-size:12px;cursor:pointer;color:var(--ink);transition:.15s;user-select:none;
}
.chip:hover{border-color:#a9cfc6;background:#f7fbfa}
.chip.on{background:var(--accent);border-color:var(--accent);color:#fff}
.toggle-row{display:flex;align-items:center;justify-content:space-between;padding:7px 0;font-size:12.5px}
.switch{position:relative;width:34px;height:19px;flex:none}
.switch input{opacity:0;width:0;height:0}
.slider{position:absolute;inset:0;background:#d7dedb;border-radius:20px;cursor:pointer;transition:.2s}
.slider:before{content:'';position:absolute;width:13px;height:13px;left:3px;top:3px;background:#fff;border-radius:50%;transition:.2s}
.switch input:checked + .slider{background:var(--accent)}
.switch input:checked + .slider:before{transform:translateX(15px)}
.color-row{display:flex;gap:7px;flex-wrap:wrap}
.swatch{
  width:26px;height:26px;border-radius:7px;border:2px solid transparent;cursor:pointer;
  box-shadow:inset 0 0 0 1px rgba(0,0,0,.08);transition:.15s;
}
.swatch.on{border-color:var(--ink);transform:scale(1.08)}
.left-foot{margin-top:auto;padding:14px 18px;font-size:10.5px;color:var(--muted);line-height:1.6;border-top:1px solid var(--line)}
.left-foot kbd{font-family:var(--mono);background:#eef2f0;border:1px solid var(--line);border-radius:4px;padding:1px 4px;font-size:10px}

/* viewer */
.viewer{position:relative;background:linear-gradient(180deg,#fbfcfa 0%,#eef1ee 100%);min-width:0;overflow:hidden}
#gl{position:absolute;inset:0}
.viewer-top{
  position:absolute;top:18px;left:50%;transform:translateX(-50%);
  display:flex;gap:8px;z-index:5;pointer-events:none;
}
.view-badge{
  background:rgba(255,255,255,.9);border:1px solid var(--line);border-radius:20px;
  padding:6px 14px;font-size:11px;color:var(--muted);backdrop-filter:blur(6px);
  display:flex;align-items:center;gap:6px;box-shadow:var(--shadow);pointer-events:auto;
}
.view-badge b{color:var(--ink);font-weight:600}
.legend{
  position:absolute;left:20px;bottom:18px;z-index:5;background:rgba(255,255,255,.92);
  border:1px solid var(--line);border-radius:10px;padding:10px 13px;backdrop-filter:blur(6px);
  box-shadow:var(--shadow);font-size:11px;pointer-events:none;
}
.legend-title{font-weight:600;font-size:10px;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);margin-bottom:7px}
.legend-item{display:flex;align-items:center;gap:7px;padding:2px 0;color:var(--ink)}
.legend-swatch{width:10px;height:10px;border-radius:3px;flex:none}
.viewer-hint{
  position:absolute;right:20px;bottom:18px;z-index:5;font-size:10.5px;color:#8a9a96;
  background:rgba(255,255,255,.7);padding:5px 10px;border-radius:6px;pointer-events:none;
}

/* right panel */
.right{background:var(--panel);border-left:1px solid var(--line);display:flex;flex-direction:column;min-height:0}
.res-head{padding:18px 18px 13px;border-bottom:1px solid var(--line)}
.res-head .sec-title{margin-bottom:10px}
.res-count{font-size:12px;color:var(--muted)}
.res-count b{font-family:var(--mono);font-size:16px;color:var(--accent);font-weight:600}
.res-list{overflow-y:auto;padding:8px 12px;flex:1;scrollbar-width:thin;scrollbar-color:#cdd8d4 transparent}
.res-item{
  display:flex;align-items:center;gap:10px;padding:8px 9px;border-radius:8px;cursor:pointer;transition:.12s;
}
.res-item:hover{background:var(--accent-soft)}
.res-item.hl{background:var(--accent-soft)}
.res-code{
  font-family:var(--mono);font-size:11px;background:#eef2f0;border:1px solid var(--line);
  border-radius:5px;padding:2px 5px;color:var(--muted);min-width:24px;text-align:center;
}
.res-item.hl .res-code{background:var(--accent);color:#fff;border-color:var(--accent)}
.res-info{flex:1;min-width:0}
.res-name{font-size:12.5px;font-weight:500}
.res-chain{font-size:10px;color:var(--muted);margin-top:1px}
.res-dist{font-family:var(--mono);font-size:10.5px;color:var(--accent2)}
.res-foot{padding:11px 18px;border-top:1px solid var(--line);font-size:10.5px;color:var(--muted);line-height:1.6}
.res-foot b{color:var(--ink)}

/* tooltip */
.tip{
  position:absolute;z-index:20;background:#1c2b2a;color:#f3f8f6;border-radius:8px;
  padding:9px 12px;font-size:11.5px;pointer-events:none;box-shadow:0 6px 20px rgba(0,0,0,.18);
  white-space:nowrap;opacity:0;transition:opacity .12s;line-height:1.6;
}
.tip.show{opacity:1}
.tip b{color:#7fd1c0}
.tip .mono{font-family:var(--mono);color:#fbbf77}

@media(max-width:1100px){
  .main{grid-template-columns:220px 1fr 250px}
  .brand{min-width:auto}.brand-sub{display:none}
  .topbar-right{min-width:auto}
}
</style>
</head>
<body>
<div class="app">
  <header class="topbar">
    <div class="brand">
      <div class="brand-mark"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="6" cy="6" r="2.2"/><circle cx="18" cy="7" r="2.2"/><circle cx="12" cy="18" r="2.2"/><path d="M7.8 7.2L10.7 16M16.6 8.8L13.3 16M8.1 6.3L15.9 6.8"/></svg></div>
      <div><div class="brand-name">Structura</div><div class="brand-sub">Interactive Protein Explorer</div></div>
    </div>
    <nav class="struct-tabs" id="tabs"></nav>
    <div class="topbar-right">
      <button class="icon-btn" id="btnReset" title="Reset view"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg></button>
      <button class="icon-btn" id="btnSpin" title="Toggle auto-rotate"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 3a9 9 0 0 1 9 9"/><path d="M21 3v6h-6"/><path d="M12 21a9 9 0 0 1-9-9"/><path d="M3 21v-6h6"/></svg></button>
      <button class="icon-btn" id="btnSnap" title="Export PNG"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="6" width="18" height="14" rx="2"/><circle cx="12" cy="13" r="3.5"/><path d="M8 6l1.5-2h5L16 6"/></svg></button>
    </div>
  </header>

  <div class="main">
    <aside class="left">
      <div class="panel-sec">
        <div class="sec-title"><span class="dot"></span>Current structure</div>
        <div class="struct-name" id="sName">—</div>
        <div class="struct-desc" id="sDesc">—</div>
        <div class="meta-grid">
          <div class="meta-item"><div class="meta-k">PDB ID</div><div class="meta-v" id="mPdb">—</div></div>
          <div class="meta-item"><div class="meta-k">Atoms</div><div class="meta-v" id="mAtoms">—</div></div>
        </div>
      </div>

      <div class="panel-sec">
        <div class="sec-title"><span class="dot"></span>Representation</div>
        <div class="group-label">Protein style <span class="hint">combinable</span></div>
        <div class="style-row" id="protStyles">
          <div class="chip on" data-s="cartoon">Cartoon</div>
          <div class="chip" data-s="stick">Stick</div>
          <div class="chip" data-s="sphere">Sphere</div>
          <div class="chip" data-s="surface">Surface</div>
          <div class="chip" data-s="line">Wire</div>
        </div>
        <div class="group-label" style="margin-top:16px">Target style <span class="hint">highlight</span></div>
        <div class="style-row" id="ligStyles">
          <div class="chip on" data-s="stick">Stick</div>
          <div class="chip" data-s="sphere">Ball-stick</div>
          <div class="chip" data-s="cartoon">Cartoon</div>
          <div class="chip" data-s="surface">Surface</div>
        </div>
        <div class="toggle-row" style="margin-top:12px"><span>Semi-transparent surface</span><label class="switch"><input type="checkbox" id="ghost"><span class="slider"></span></label></div>
      </div>

      <div class="panel-sec">
        <div class="sec-title"><span class="dot"></span>Palette</div>
        <div class="color-row" id="palettes">
          <div class="swatch on" data-p="teal" style="background:linear-gradient(135deg,#0f766e,#5eead4)" title="Teal"></div>
          <div class="swatch" data-p="ocean" style="background:linear-gradient(135deg,#1e3a8a,#60a5fa)" title="Ocean"></div>
          <div class="swatch" data-p="plum" style="background:linear-gradient(135deg,#6b21a8,#f0abfc)" title="Plum"></div>
          <div class="swatch" data-p="amber" style="background:linear-gradient(135deg,#92400e,#fbbf24)" title="Amber"></div>
          <div class="swatch" data-p="slate" style="background:linear-gradient(135deg,#334155,#cbd5e1)" title="Slate"></div>
        </div>
      </div>

      <div class="left-foot">
        <kbd>Drag</kbd> rotate &nbsp; <kbd>Scroll</kbd> zoom &nbsp; <kbd>Shift+drag</kbd> pan<br>
        Click a contact residue to inspect it.
      </div>
    </aside>

    <main class="viewer" id="viewer">
      <div id="gl"></div>
      <div class="viewer-top"><div class="view-badge" id="viewBadge">Loading…</div></div>
      <div class="legend">
        <div class="legend-title">Legend</div>
        <div class="legend-item"><span class="legend-swatch" style="background:#b8c6c2" id="legProt"></span>Protein</div>
        <div class="legend-item"><span class="legend-swatch" style="background:#f59e0b"></span>Highlight target</div>
        <div class="legend-item"><span class="legend-swatch" style="background:#0f766e"></span>Contact residues (≤5 Å)</div>
      </div>
      <div class="viewer-hint">Offline · self-contained</div>
      <div class="tip" id="tip"></div>
    </main>

    <aside class="right">
      <div class="res-head">
        <div class="sec-title"><span class="dot"></span>Contact residues</div>
        <div class="res-count"><b id="resCount">0</b> residues within 5 Å of target</div>
      </div>
      <div class="res-list" id="resList"></div>
      <div class="res-foot" id="resFoot">A residue is counted when any of its heavy atoms lies within <b>5 Å</b> of a heavy atom of the highlight target.</div>
    </aside>
  </div>
</div>

<script>__3DMOL_LIB__</script>
<script>
const DATA = __STRUCT_DATA__;
const IDS = ['1EMA','1M17','1BRS'];
const NAMES = {
  '1EMA':'Green Fluorescent Protein',
  '1M17':'EGFR kinase · erlotinib',
  '1BRS':'Barnase · barstar complex'
};
const DESCS = {
  '1EMA':'The classic synthetic-biology reporter. Its chromophore is covalently embedded in the β-barrel.',
  '1M17':'EGFR tyrosine kinase bound to erlotinib, a targeted lung-cancer therapeutic.',
  '1BRS':'A tightly bound protein–protein pair; contacts are shown across the A–D interface.'
};
const PALETTES = {
  teal:{prot:'#b8c6c2',prot2:'#96a9a4',target:'#f59e0b',contact:'#0f766e',surf:'#9dc9c0'},
  ocean:{prot:'#b9c9e0',prot2:'#8fa8cc',target:'#f472b6',contact:'#1d4ed8',surf:'#a8bfe0'},
  plum:{prot:'#d9c9e6',prot2:'#b9a1d0',target:'#fbbf24',contact:'#7e22ce',surf:'#cbb4dd'},
  amber:{prot:'#e6d6bd',prot2:'#cbb493',target:'#0891b2',contact:'#b45309',surf:'#e0c9a6'},
  slate:{prot:'#cbd5e1',prot2:'#9aa7b6',target:'#fb7185',contact:'#334155',surf:'#b6c2d0'}
};

let viewer, current=0, protStyles=new Set(['cartoon']), ligStyle='stick';
let ghost=false, palette='teal', spinning=false, hovering=null;

const $ = s=>document.querySelector(s);
const $$ = s=>Array.from(document.querySelectorAll(s));

function initTabs(){
  const box=$('#tabs');
  box.innerHTML=IDS.map((id,i)=>'<button class="tab'+(i===0?' active':'')+'" data-i="'+i+'">'+NAMES[id]+' <span class="pdb">'+id+'</span></button>').join('');
  box.querySelectorAll('.tab').forEach(t=>t.onclick=()=>select(+t.dataset.i));
}

function initViewer(){
  viewer=$3Dmol.createViewer($('#gl'),{backgroundColor:'#f6f8f6',antialias:true});
  viewer.setBackgroundColor('#f6f8f6');
  select(0);
}

function select(i){
  current=i; const id=IDS[i], d=DATA[id];
  $$('.tab').forEach((t,k)=>t.classList.toggle('active',k===i));
  $('#sName').textContent=NAMES[id];
  $('#sDesc').textContent=DESCS[id];
  $('#mPdb').textContent=id;
  $('#mAtoms').textContent=d.atomCount.toLocaleString();
  $('#resCount').textContent=d.contactCount;
  $('#viewBadge').innerHTML='<span style="font-family:var(--mono)">'+id+'</span> · '+d.atomCount.toLocaleString()+' atoms';
  $('#resFoot').innerHTML='A residue is counted when any of its heavy atoms lies within <b>5 Å</b> of a heavy atom of <b>'+(id==='1EMA'?'CRO':id==='1M17'?'AQ4':'the opposite chain')+'</b>.';
  render();
  buildResList();
}

function render(){
  const id=IDS[current], d=DATA[id], P=PALETTES[palette];
  viewer.clear();
  viewer.addModel(d.pdb,'pdb',{keepHets:true});

  const targetResn = id==='1EMA'?'CRO':id==='1M17'?'AQ4':null;
  const chains = id==='1BRS'?['A','D']:['A'];

  // Build one setStyle call with multiple selector/style pairs.
  // Style objects are keyed by selector; each atom gets exactly one style.
  const specs=[];

  // Protein chains: every non-HETATM atom, coloured per chain.
  chains.forEach((ch,ci)=>{
    const color=ci===0?P.prot:P.prot2;
    const sel={chain:ch,hetflag:false};
    protStyles.forEach(st=>{
      if(st==='cartoon') specs.push({sel,style:{cartoon:{color:color,style:'oval'}}});
      else if(st==='stick') specs.push({sel,style:{stick:{color:color,radius:0.10}}});
      else if(st==='sphere') specs.push({sel,style:{sphere:{color:color,scale:0.30}}});
      else if(st==='line') specs.push({sel,style:{line:{color:color,radius:0.6}}});
      else if(st==='surface') specs.push({sel,style:{surface:{type:'VDW',opacity:ghost?0.16:0.68,color:color}}});
    });
  });

  // Highlight target
  if(targetResn){
    const tsel={resn:targetResn};
    if(ligStyle==='stick') specs.push({sel:tsel,style:{stick:{color:P.target,radius:0.30}}});
    else if(ligStyle==='sphere') specs.push({sel:tsel,style:{sphere:{color:P.target,scale:0.40}}});
    else if(ligStyle==='cartoon') specs.push({sel:tsel,style:{cartoon:{color:P.target}}});
    else if(ligStyle==='surface') specs.push({sel:tsel,style:{surface:{type:'VDW',opacity:0.75,color:P.target}}});
  } else {
    const dsel={chain:'D',hetflag:false};
    if(ligStyle==='stick') specs.push({sel:dsel,style:{stick:{color:P.target,radius:0.10}}});
    else if(ligStyle==='sphere') specs.push({sel:dsel,style:{sphere:{color:P.target,scale:0.28}}});
    else if(ligStyle==='cartoon') specs.push({sel:dsel,style:{cartoon:{color:P.target}}});
    else if(ligStyle==='surface') specs.push({sel:dsel,style:{surface:{type:'VDW',opacity:0.5,color:P.target}}});
  }

  // Contact residues override with teal sticks (added last via addStyle).
  // Apply the base styles first with setStyle.
  // faint neutral baseline so unmatched HETATM (e.g. MSE) don't show bright default lines
  viewer.setStyle({}, {line:{color:'#eef1ee',radius:0.3}});
  viewer.setStyle(specs.map(x=>x.sel), specs.map(x=>x.style));

  // Then highlight contacts additively.
  d.contacts.forEach(c=>{
    viewer.addStyle({chain:c.chain,resi:c.resi,hetflag:false},{stick:{color:P.contact,radius:0.16}});
  });
  if(targetResn){
    const tsel={resn:targetResn};
    viewer.addStyle(tsel,{stick:{color:P.target,radius:0.30}});
  }

  viewer.zoomTo();
  viewer.render();
  $('#legProt').style.background=P.prot;
  if(spinning) viewer.spin(true);
}

function buildResList(){
  const d=DATA[IDS[current]];
  const box=$('#resList');
  const grouped=d.contactsByChain;
  let html='';
  Object.keys(grouped).forEach(ch=>{
    html+='<div style="padding:8px 9px 3px;font-size:10px;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:.06em">Chain '+ch+' · '+grouped[ch].length+' residues</div>';
    grouped[ch].forEach(c=>{
      html+='<div class="res-item" data-chain="'+c.chain+'" data-resi="'+c.resi+'">'+
        '<span class="res-code">'+c.resn+'</span>'+
        '<div class="res-info"><div class="res-name">'+c.resn+' '+c.resi+'</div><div class="res-chain">Chain '+c.chain+'</div></div>'+
        '<span class="res-dist">'+c.dist+' Å</span></div>';
    });
  });
  box.innerHTML=html;
  box.querySelectorAll('.res-item').forEach(el=>{
    el.onmouseenter=e=>{
      viewer.addStyle({chain:el.dataset.chain,resi:+el.dataset.resi},{stick:{color:'#dc2626',radius:0.35}});
      viewer.render();
    };
    el.onmouseleave=()=>render();
    el.onclick=()=>{
      $$('.res-item').forEach(x=>x.classList.remove('hl'));
      el.classList.add('hl');
      viewer.zoomTo({chain:el.dataset.chain,resi:+el.dataset.resi},600);
    };
  });
}

function bindControls(){
  $('#protStyles').querySelectorAll('.chip').forEach(c=>c.onclick=()=>{
    const s=c.dataset.s;
    if(protStyles.has(s)){ if(protStyles.size>1) protStyles.delete(s); }
    else protStyles.add(s);
    $$('#protStyles .chip').forEach(x=>x.classList.toggle('on',protStyles.has(x.dataset.s)));
    render();
  });
  $('#ligStyles').querySelectorAll('.chip').forEach(c=>c.onclick=()=>{
    ligStyle=c.dataset.s;
    $$('#ligStyles .chip').forEach(x=>x.classList.toggle('on',x===c));
    render();
  });
  $('#ghost').onchange=e=>{ghost=e.target.checked;render()};
  $('#palettes').querySelectorAll('.swatch').forEach(c=>c.onclick=()=>{
    palette=c.dataset.p;
    $$('#palettes .swatch').forEach(x=>x.classList.toggle('on',x===c));
    render();
  });
  $('#btnReset').onclick=()=>{viewer.reset();viewer.zoomTo();viewer.render()};
  $('#btnSpin').onclick=()=>{spinning=!spinning;viewer.spin(spinning)};
  $('#btnSnap').onclick=()=>{
    const c=document.createElement('canvas');
    // 3Dmol png export
    const uri=viewer.pngURI();
    const a=document.createElement('a');a.href=uri;a.download=IDS[current]+'_structura.png';a.click();
  };
}

window.addEventListener('DOMContentLoaded',()=>{
  initTabs();initViewer();bindControls();
});
</script>
</body>
</html>
"""

html = HTML.replace("__3DMOL_LIB__", lib).replace("__STRUCT_DATA__", data)
out = os.path.join(ROOT, "index.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("index.html written:", os.path.getsize(out), "bytes")
