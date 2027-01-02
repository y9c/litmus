"""Shared navigation for local reports and the benchmark gallery."""

MAIN = {
    "summary": "Overview",
    "trim": "Read QC",
    "mapping": "Mapping",
    "rna": "Genome QC",
    "sites": "Sites & motifs",
}
SUB = {
    "mapping": "Assignment & dedup",
    "length": "By length",
    "unmapped": "Unmapped reads",
}

STYLE = """<style>
#steps a.section{border-color:var(--accent);color:var(--accent)}
#steps,#mapping-tabs{display:flex}
#mapping-tabs{background:#eff6f6;gap:18px;position:static;border:0}
#mapping-tabs[hidden]{display:none}
#summary .stats a{color:inherit;display:block;text-decoration:none}
#summary .stats a:hover strong{text-decoration:underline}
#summary .stats a:after{content:"↗";position:absolute;top:6px;right:8px;color:#417578}
#summary .stats>div{position:relative}
#mapping-tabs a{background:transparent;font-size:13px;padding:7px 0;border-bottom:2px solid transparent}
#mapping-tabs a[aria-current]{border-color:var(--accent)}
@media screen and (min-width:720px) and (max-width:1280px){
 header,main,#steps,#mapping-tabs{padding-inline:clamp(14px,1.8vw,24px)}
 header{padding-block:9px 6px}
 main{padding-block:8px}
 #steps a{padding-block:7px}
 .stats{grid-template-columns:repeat(5,minmax(0,1fr));padding:8px 0;gap:8px}
 .stats>div{padding:6px 8px}
 .stats strong{font-size:clamp(19px,2vw,24px)}
 .plots,.flags{gap:6px 12px}
 .panel>h2,.panel>section>h2,.panel>article>h2{font-size:15px;margin:8px 0 4px;padding:4px 0}
 .panel p.note{margin:5px 0;line-height:1.4}
 .panel .meter{line-height:1.55}
 #trim .plots:has(>:nth-child(3)),#unmapped .plots:has(>:nth-child(3)){grid-template-columns:repeat(3,minmax(0,1fr))}
 :is(#trim,#unmapped) .plots>figure svg{max-height:156px}
 #sites .site-numbers:has(>:nth-child(8):last-child){grid-template-columns:repeat(8,minmax(0,1fr))}
 #sites .site-numbers span{overflow-wrap:anywhere}
 #sites .site-numbers b{font-size:14px}
 #sites .profile:has(>section+section){grid-template-columns:5fr 7fr}
 .job-scroll td:first-child{max-width:38vw;white-space:normal;overflow-wrap:anywhere}
 .plots{margin:6px 0 10px}
 .plots>article,.plots>figure{padding-top:2px}
 .plots article h2,figure h3{font-size:13px;padding:4px 0}
 .plots:has(>:nth-child(2):last-child),.spread{grid-template-columns:repeat(2,minmax(0,1fr))}
 .plots:has(>:only-child){grid-template-columns:1fr}
 .plots>article:only-child{max-width:660px}
 .plots>figure:only-child svg{max-height:185px}
 .plots>figure:only-child figcaption{text-align:center}
}
@media screen and (min-width:880px) and (max-width:1030px){
 .plots,.flags{grid-template-columns:repeat(3,minmax(0,1fr))}
 figure text{font-size:12px}
}
@media screen and (min-width:720px) and (max-width:879px){
 #summary .stats a:after{display:none}
 :is(#sites,#rna) .plots>figure:last-child:nth-child(odd){grid-column:1/-1}
 :is(#sites,#rna) .plots>figure:last-child:nth-child(odd) svg{max-height:158px}
 #sites .plots:not(:has(>div:first-child+figure+article:last-child))>article:last-child:nth-child(odd){grid-column:1/-1}
 #sites .site-numbers:has(>:nth-child(8):last-child){grid-template-columns:repeat(4,minmax(0,1fr))}
 #trim .plots figure text,#unmapped .plots figure text{font-size:13px}
 #summary .plots,#length .plots{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
 #summary figure text{font-size:13px}
 #length figure text{font-size:14px}
 #summary figcaption,#length figcaption{font-size:11px}
}
@media(max-width:640px){
#steps,#mapping-tabs{justify-content:space-between;gap:4px;padding:0 2%}
#steps a,#summary .stats a{color:inherit;display:block;text-decoration:none}
#summary .stats a:hover strong{text-decoration:underline}
#summary .stats a:after{content:"↗";position:absolute;top:6px;right:8px;color:#417578}
#summary .stats>div{position:relative}
#mapping-tabs a{background:transparent;font-size:clamp(10px,3vw,13px)}
}
.mobile-control{display:none}
@media screen and (max-width:719px){
 header{display:grid;grid-template-columns:1fr auto;gap:2px 8px;padding:6px 10px 2px}
 header h1{font-size:15px;grid-column:1/-1}
 header b{margin-right:9px}
 header .meta{font-size:10px;text-align:left}
 header .series{padding:0;background:none;font-size:10px;gap:6px}
 header .series a{padding:6px 0}
 main{padding:5px 10px}
 #steps,#mapping-tabs{padding-block:0}
 #steps a,#mapping-tabs a{padding-block:9px}
 .context,.note,.panel p{font-size:11px;line-height:1.4}
 .stats{grid-template-columns:repeat(6,minmax(0,1fr));gap:4px;padding:6px 0}
 .stats>div{grid-column:span 2;padding:4px 6px}
 .stats>div:nth-child(n+4){grid-column:span 3}
 .stats span{font-size:10px}
 .stats strong{font-size:17px}
 #summary .stats a:after{display:none}
 .panel h2{font-size:14px;margin:6px 0;padding:3px 0}
 #sites section{margin:6px 0}
 #sites section:has(>details:nth-child(2):last-child)>h2{border:0;margin-bottom:0;padding-bottom:0}
 #sites details,#mapping details{margin:2px 0;font-size:12px}
 #sites details[open],#mapping details[open]{overflow:auto}
 #sites section[id^="sites-motiffig"]>div[style*="grid-template-columns"]{overflow:auto;grid-template-columns:repeat(2,minmax(270px,1fr))!important}
 .flags{font-size:11px}
 .flags div{padding:2px 0}

 .mobile-control{display:block;border:none;background:none;color:#006e66;font:600 11px system-ui;min-height:32px;padding:2px 0}
 .plots{margin:6px 0;gap:6px 10px}
 .plots>figure,.plots>article{padding:0}
 .plots figure h3,.plots article h2{font-size:12px;padding:4px 0;line-height:1.25}
 .plots figcaption{font-size:10px;line-height:1.25}
 .plots figure svg{max-height:165px}
 .plots figure h3 button{width:100%;display:flex;align-items:center;justify-content:space-between;font:inherit;text-align:left}
 .plots figure button:after{content:"＋";font-size:14px}
 .plots figure.wide button:after{content:"−"}
 .lens button{min-width:36px}
 #length .lens [data-readout]:not([hidden]){gap:6px;padding:6px;font-size:11px}
 .lens strong,.lens b{font-size:15px}
}
@media screen and (min-width:360px) and (max-width:719px){
 .plots{grid-template-columns:repeat(2,minmax(0,1fr))}
 .plots>*:not(.compact),.plots>.wide{grid-column:1/-1}
 .plots>.compact:not(.wide) svg text{font-size:17px}
 #summary .runplot figure:last-child:nth-child(odd) svg{max-height:120px}
 #summary .runplot figure:last-child:nth-child(odd) figcaption{text-align:center}
}
@media screen and (max-width:359px){header .meta{grid-column:1/-1}.plots figure button:after{display:none}}
#sites section{min-width:0;margin:0;overflow:auto}
#sites h2{font-size:15px;margin:4px 0;padding:4px 0;border-bottom:1px solid var(--line)}
#sites .svgwrap{display:block;width:100%;box-sizing:border-box;border:none;padding:0;text-align:center}
#sites-logo .svgwrap+div{display:flex;gap:10px;justify-content:center;flex-wrap:wrap}
#sites-logo legend{margin:0}
#sites .switches{display:flex;gap:5px;flex-wrap:wrap;margin:6px 0 10px}
#sites .switches button,summary.flat{border:1px solid #dae6ea;background:white;color:#006e66;padding:7px 10px;border-radius:4px;font:600 12px system-ui;cursor:pointer}
#sites .switches button:is(:hover,[aria-pressed=true]),details[open]>summary.flat{background:#006e66;color:white}
#sites .data-pane{overflow:auto;max-height:360px}
summary.flat{display:inline-block;list-style:none}
summary.flat::-webkit-details-marker{display:none}
summary.flat:before{content:"Show "}
details[open]>summary.flat:before{content:"Hide "}
@media print{.mobile-control{display:none}#sites .data-pane[hidden]{display:block;max-height:none}#sites .switches{display:none}}
#sites .profile{display:grid;gap:12px;margin:10px 0;align-items:start}
#sites .profile svg{width:100%;height:auto}
#sites .profile:has(>section:only-child) {grid-template-columns:1fr}
#sites .profile section:only-child svg{max-height:210px}
#sites .profile section:only-child text{font-size:10px}
#sites .site-numbers{display:grid;grid-template-columns:repeat(auto-fit,minmax(115px,1fr));gap:6px;margin:6px 0}
#sites .site-numbers span{padding:5px 8px;background:#f2f7f8;color:#486278;font-size:11px}
#sites .site-numbers b{display:block;font-size:16px;color:#123747}
@media(min-width:1040px){
 #sites .profile{grid-template-columns:5fr 7fr}
 #sites .profile text{font-size:12px}
 #sites .plots:has(>figure:nth-child(2):last-child){grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media print{#steps,#mapping-tabs{display:none}}
@media screen{
 :root{--chart-title:14px;--chart-label:11px;--table-font:12px}
 .panel figure h3,.panel .plots article h2,#sites h2,#sites h3{font-size:var(--chart-title)!important;line-height:1.3}
 .panel figcaption,.panel legend,#sites h3 .small,#sites .site-numbers span{font-size:var(--chart-label)}
 .panel table{font-size:var(--table-font);margin:3px 0;line-height:1.3}
 .panel table :is(th,td),#length table td{font-size:var(--table-font);line-height:1.3;padding:3px 6px}
 .table-window{overflow:auto;max-height:285px}
 .table-window th{top:0;z-index:1}
 #sites .data-pane{max-height:265px}
 #sites .profile{margin:4px 0;gap:16px}
 #sites .profile .svgwrap{padding:0}
 #sites-logo .svgwrap+div{padding:0!important}
 #sites-logo legend i{width:8px;height:8px;margin-right:3px}
 #sites .profile #sites-logo svg{max-height:128px}
 #sites .profile #sites-metagene svg{max-height:149px}
 #sites .profile #sites-metagene svg text{font-family:Arial,sans-serif}
 #sites section[id^="sites-motiffig"] div[style*="height:19px"]{height:16px!important}
 #sites .plots{margin:4px 0 8px}
 #sites .plots figure svg{max-height:156px}
 #sites .site-numbers span{padding:3px 6px}
 #sites .switches button,summary.flat{padding:5px 8px}
}
@media screen and (max-width:1039px){
 :root{--chart-title:13px;--chart-label:10px}
 #sites .profile{gap:5px}
}
@media screen and (min-width:720px) and (max-width:1039px){
 #sites .plots:has(>div:first-child+figure+article:last-child){grid-template-columns:1.15fr 1fr 1fr;gap:10px}
 #sites .plots .meter{grid-template-columns:minmax(92px,40%) 1fr 58px;gap:4px;font-size:11px}
 #sites .plots>div>small{display:block;line-height:1.35;font-size:11px;margin-top:4px}
 #sites .plots figure svg{max-height:134px}
 #sites .plots>div{border-top:1px solid var(--line);padding-top:2px}
}
@media screen and (max-width:719px){
 :root{--chart-title:12px;--table-font:11px}
 .panel table :is(th,td),#length table td{padding:3px 4px}
 #sites .switches button,summary.flat{padding:8px}
 #sites .profile #sites-logo svg{min-width:544px}
 #sites .profile #sites-metagene svg{min-width:460px}
}
#sites .motif-line{display:grid;grid-template-columns:55px repeat(3,minmax(0,1fr));gap:24px;align-items:center;min-height:19px;font-size:12px;font-variant-numeric:tabular-nums}
#sites .motif-line.labels{margin:5px 0;color:#496477}
#sites .motif-line span{align-items:center;gap:8px;text-align:right}
#sites .motif-line span:before{content:"";height:6px;border-radius:2px;background:linear-gradient(to right,var(--color) var(--fill),#e8f0f2 var(--fill))}
#sites .motif-line span{display:grid;grid-template-columns:1fr 64px;--color:#007b72}
#sites .motif-line span:before{margin:0}
#sites .motif-line span:nth-child(3){--color:#4f70a5}
#sites .motif-line span:last-child{--color:#85552d}
#sites .motif-line span:last-child:before{height:12px;margin-inline:-4px;background:radial-gradient(circle,var(--color) 0 3px,transparent 3.5px) var(--fill) 50%/8px 8px no-repeat,linear-gradient(#dde7ea,#dde7ea) center/calc(100% - 8px) 1px no-repeat}
#sites .motif-summary>p{font-size:12px;color:#486278;margin:5px 0}
#sites .motif-blocks>div+div .labels{display:none}
@media screen and (min-width:1180px){
 #sites .motif-blocks:has(>div+div){display:grid;grid-template-columns:1fr 1fr;gap:32px}
 #sites .motif-blocks>div+div .labels{display:grid}
 #sites .motif-blocks:has(>div+div) .motif-line{grid-template-columns:44px repeat(3,minmax(0,1fr));gap:14px;min-height:21px}
 #sites .motif-blocks .motif-line span{grid-template-columns:1fr 56px}
 #sites .motif-blocks>div+div{border-left:1px solid #dbe6eb;padding-left:16px;margin-left:-16px}
}
@media(max-width:719px){
 #sites .motif-line{gap:4px;grid-template-columns:38px repeat(3,minmax(0,1fr));font-size:11px;min-height:21px}
 #sites .motif-line.labels{font-size:10px;text-align:right}
 #sites .motif-line span{grid-template-columns:1fr 49px;gap:2px}
 #sites .motif-line span:before{height:4px}
}
.job-heading{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:10px 0;color:#446076;font-size:13px}
.job-heading h2{margin:0;border:0}
.job-heading input{margin-left:auto;padding:6px 10px;border:1px solid #b8cad4;border-radius:6px;color:inherit;background:transparent;max-width:100%}
.job-scroll{max-height:clamp(210px,32vh,315px);overflow:auto;border-block:1px solid #d6e3ea}
.job-scroll th{position:sticky;top:0;background:#eff6f7;z-index:1}
.job-scroll td:not(:first-child){background:linear-gradient(90deg,#d8efea var(--fill),transparent var(--fill));font-variant-numeric:tabular-nums}
.job-scroll td:nth-child(3){background-image:linear-gradient(90deg,#e2eaf6 var(--fill),transparent var(--fill))}
.job-scroll td:nth-child(4){background-image:linear-gradient(90deg,#f4e8dc var(--fill),transparent var(--fill))}
.job-scroll tr[hidden]{display:none}
@media print{.job-scroll{max-height:none;overflow:visible}.job-heading input{display:none}.job-scroll tr[hidden]{display:table-row}}
main>.panel{scroll-margin-top:52px}
main>.panel+.panel{margin-top:24px;border-top:2px solid var(--accent)}
main .panel h2.chapter{font-size:18px!important;color:var(--accent);margin:0;padding:10px 0 4px;border:0}
#steps{position:sticky;top:0;z-index:20;overflow-x:auto;justify-content:flex-start;gap:clamp(14px,2vw,26px)}
.mate-grid{grid-column:1/-1;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,490px),1fr));gap:10px 18px;min-width:0}
.mate-pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;min-width:0;border-top:1px solid var(--line)}
.mate-pair figure{margin:0;min-width:0;display:grid;grid-template-rows:2.8em auto 1fr;align-items:start}
.mate-pair figure h3{margin:0;padding:4px 0;line-height:1.2}
.mate-pair figcaption{display:flex;flex-wrap:wrap;gap:2px 8px;margin-bottom:4px}
.mate-pair figcaption span{white-space:normal;overflow-wrap:anywhere}
.mate-pair svg{width:100%;max-height:170px}
#trim .flags>div,#unmapped .flags>div{display:flex;align-items:center;gap:4px}
.flags>div span:first-of-type{margin-left:auto}
@media(max-width:719px){
 #steps{gap:15px}
 .mate-pair{gap:6px}
 .mate-pair figure h3{font-size:11px!important}
 .mate-pair figure svg text{font-size:17px}
 #trim .flags,#unmapped .flags{grid-template-columns:1fr}
}
@media(max-width:359px){.mate-pair{grid-template-columns:1fr}}
@media print{#steps{display:none}.mate-pair{break-inside:avoid}}
.mapping-plots,.candidate-plots,.site-lead,.resource-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px 16px;align-items:start}
.site-lead,.resource-grid{grid-template-columns:minmax(240px,1fr) minmax(0,2fr)}
.site-lead .candidate-plots{grid-column:1/-1}
.site-lead>.model-note,.site-lead>:only-child{grid-column:1/-1}
.site-lead>figure:has(+.candidate-plots){grid-column:1/-1;max-width:410px}
.site-lead>figure svg{max-height:138px}
.site-lead>article{align-self:center}
.resource-grid figure{align-self:center}
.resource-grid article,.mapping-plots>*{min-width:0}
#summary+.panel{margin-top:12px}
@media(min-width:600px) and (max-width:959px){
 .resource-grid{grid-template-columns:35% minmax(0,1fr);gap:10px}
 .job-heading input{margin:0}
 .job-scroll td:first-child{max-width:20vw}
 .mapping-plots,.candidate-plots{gap:8px}
 .site-lead{grid-template-columns:40% minmax(0,1fr);gap:10px}
 .site-lead .candidate-plots{grid-column:1/-1}
 .site-lead table :is(td,th){padding-inline:3px}
}
@media(min-width:600px) and (max-width:719px){
 #summary .stats{grid-template-columns:repeat(5,minmax(0,1fr));gap:6px}
 #summary .stats>div{grid-column:auto}
 #summary .stats strong{font-size:18px}
 #summary .stats span{font-size:11px}
 #steps{gap:12px;padding-inline:10px}
 #steps a{font-size:12px}
 :is(#trim,#unmapped,#rna,#sites) .plots:not(:has(>:only-child)){grid-template-columns:repeat(2,minmax(0,1fr))}
 :is(#trim,#unmapped,#rna,#sites) .plots>figure:not(.wide){grid-column:auto}
 .plots>figure:not(.wide) svg text{font-size:13px}
}
@media(max-width:599px){
 .site-lead,.resource-grid{grid-template-columns:1fr}
 .mapping-plots,.candidate-plots{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
 .mapping-plots article,.candidate-plots>:last-child:nth-child(odd){grid-column:1/-1}
 .resource-grid figure svg{max-height:140px}
}
@media(max-width:359px){.mapping-plots,.candidate-plots{grid-template-columns:1fr}}
</style>"""

SCRIPT = """<script>
document.querySelectorAll('.job-heading input').forEach(input=>{
 const rows=input.closest('article').querySelectorAll('tbody tr');
 input.addEventListener('input',()=>{
  const term=input.value.trim().toLowerCase();
  rows.forEach(row=>row.hidden=!row.cells[0].textContent.toLowerCase().includes(term));
 });
});
document.querySelectorAll('#summary .stats>div').forEach(card=>{
 const label=card.querySelector('span')?.textContent;
 const dest=label?.startsWith('Input ')?'trim':{'Trim retention':'trim','Mapping rate':'mapping','Target retention':'mapping','Candidate sites':'sites'}[label];
 if(!dest)return;
 const link=document.createElement('a');
 link.href='#'+dest;
 link.append(...card.childNodes);
 card.append(link);
});
document.querySelectorAll('.plots>figure:not(.diagnostic),.plots>figure:has(.slice)').forEach(fig=>{
 const heading=fig.querySelector('h3');
 if(!heading||!fig.querySelector('svg'))return;
 if(!fig.nextElementSibling && fig.matches(':nth-child(odd)'))return;
 fig.classList.add('compact');
 const button=document.createElement('button');
 button.className='mobile-control';
 button.textContent=heading.textContent;
 button.setAttribute('aria-expanded','false');
 button.onclick=()=>button.setAttribute('aria-expanded',String(fig.classList.toggle('wide')));
 const mobile=matchMedia('screen and (min-width:360px) and (max-width:719px)');
 function update(){heading.replaceChildren(mobile.matches?button:button.textContent)}
 mobile.addEventListener('change',update);update();
});
function foldReport(heading,body){
 const details=document.createElement('details'), title=document.createElement('summary');
 title.textContent=heading.textContent;
 heading.replaceWith(details);
 details.append(title,body);
 const small=matchMedia('screen');
 function reset(){details.open=!small.matches}
 small.addEventListener('change',reset);reset();
}
document.querySelectorAll('#mapping section>.pre,#sites section[id^="sites-motiffig"]>table').forEach(el=>{
 const heading=el.previousElementSibling;
 if(heading?.matches('h2,h3'))foldReport(heading,el);
});
const sites=document.getElementById('sites');
if(sites){
 const summary=sites.querySelector('#sites-site_summary_mqc');
 if(summary){
  const table=summary.querySelector(':scope>table');
  if(table && table.tBodies[0]?.rows.length===1){
   const cells=Array.from(table.tBodies[0].rows[0].cells);
   const cards=document.createElement('div');
   cards.className='site-numbers';
   cells.forEach((c,i)=>{
    const label=table.rows[0].cells[i].textContent;
    const item=document.createElement('span'),v=document.createElement('b');
    item.textContent=label;v.title=c.textContent;
    const n=Number(c.textContent);
    v.textContent=!i||!Number.isFinite(n)?c.textContent:
     label.endsWith('Ratio')?(n*100).toFixed(2)+'%':
     label==='Mean Depth'?n.toFixed(2)+'×':n.toLocaleString('en-US');
    item.append(v);cards.append(item);
   });
   table.before(cards);
   const details=document.createElement('details');
   details.innerHTML='<summary>Exact values</summary>';
   table.before(details);details.append(table);
  }
 }
 const sources=document.createElement('div'), controls=document.createElement('div');
 sources.className='sources';controls.className='switches';
 controls.setAttribute('role','group');controls.setAttribute('aria-label','Site tables');
 sources.append(controls);
 const names={
  'sites-site_summary_mqc':'Exact values',
  'sites-motif_conversion_mqc':'Pooled motifs',
  'sites-site_distribution_mqc':'Fraction bins',
  'sites-site_depth_mqc':'Depth bins',
  'sites-motif_ratio_genome_mqc':'Genomic motifs'
 };
 for(const section of sites.querySelectorAll(':scope>section[id$="_mqc"]')){
   const title=section.querySelector('h2'), details=section.querySelector('details'),table=details?.querySelector('table');
   if(!title||!table)continue;
   const button=document.createElement('button'),pane=document.createElement('div');
   button.textContent=(names[section.id]||title.textContent)+' · '+table.tBodies[0].rows.length;
   button.title=title.textContent;button.setAttribute('aria-pressed','false');
   pane.hidden=true;pane.id=section.id+'-data';button.setAttribute('aria-controls',pane.id);
   button.onclick=()=>{
     const show=pane.hidden;
     for(const b of controls.children)b.setAttribute('aria-pressed','false');
     for(const other of sources.querySelectorAll('.data-pane'))other.hidden=true;
     pane.hidden=!show;button.setAttribute('aria-pressed',String(show));
   };
   pane.className='data-pane';
   if(section!==summary){pane.append(title);section.remove()}
   pane.append(table);details.remove();controls.append(button);sources.append(pane);
 }
 if(controls.children.length)(summary||sites.querySelector('.plots'))?.after(sources);
 const meta=sites.querySelector('#sites-metagene'),logo=sites.querySelector('#sites-logo');
 if(meta){
   const dots=Array.from(meta.querySelectorAll('circle'));
   const ticks=Array.from(meta.querySelectorAll('g text'));
   const zero=ticks.find(t=>t.textContent==='0')?.previousElementSibling;
   if(dots.length && dots.every(d=>d.getAttribute('cy')===zero?.getAttribute('y1')) && ticks.some(t=>t.textContent==='-1')){
     const note=document.createElement('p');
     note.textContent='Metagene coverage · All reported bins are zero.';
     meta.replaceChildren(note);
   }
 }
 const profile=document.createElement('div');
 profile.className='profile';
 const graphs=[meta,logo].filter(g=>g?.querySelector('svg'));
 if(graphs.length){graphs[0].before(profile);profile.append(...graphs)}
}
const motifs=sites?.querySelector('#sites-motifconv');
const enrich=sites?.querySelectorAll('section[id^="sites-motiffig"]');
function motifComparison(left,right){
 const rows=section=>Array.from(section.querySelectorAll('tbody tr'),row=>Array.from(row.cells,c=>c.textContent.trim()));
 const means=rows(left),calls=rows(right);
 if(!means.length||!calls.length||means.some(r=>r.length!==4||r[0]!==means[0][0])||calls.some(r=>r.length!==6))return;
 const sample=Array.from(new TextEncoder().encode(means[0][0].replace(/_genome$/,'')),b=>b.toString(16).padStart(2,'0')).join('');
 if(right.id!=='sites-motiffig_'+sample)return;
 const key=m=>m.replaceAll('U','T');
 const value=v=>v && Number.isFinite(Number(v))?Number(v):null;
 const lookup=new Map(means.map(r=>[key(r[1]),value(r[2])]));
 const ranked=new Map(calls.map(r=>[key(r[0]),r]));
 if(lookup.size!==means.length||ranked.size!==calls.length)return;
 const keys=new Set([...ranked.keys(),...lookup.keys()]);
 const grid=document.createElement('section');
 grid.className='motif-summary';
 grid.innerHTML='<h2>Sequence context</h2><div class="motif-line labels"><b>Motif</b><b>Unconverted</b><b>Enrichment</b><b>Conversion</b></div>';
 const labels=grid.lastElementChild;
 const blocks=document.createElement('div');
 const leftBlock=document.createElement('div'),rightBlock=document.createElement('div');
 const split=keys.size>=12?Math.ceil(keys.size/2):keys.size;
 blocks.className='motif-blocks';
 grid.append(blocks);blocks.append(leftBlock);leftBlock.append(labels);
 if(split<keys.size){
   blocks.append(rightBlock);
   rightBlock.append(labels.cloneNode(true));
 }
 const maxMean=Math.max(...lookup.values())||1,maxEnrich=Math.max(...calls.map(r=>value(r[3])))||1;
 const useU=calls.some(r=>r[0].includes('U'));
 for(const k of keys){
  const row=document.createElement('div'),label=document.createElement('b');
  row.className='motif-line';row.append(label);
  label.textContent=useU?k.replaceAll('T','U'):k;
  const call=ranked.get(k),mean=lookup.get(k)??null;
  for(const [n,max,unit] of [[mean===null?null:100*mean,100*maxMean,'%'],[value(call?.[3]),maxEnrich,'‰'],[value(call?.[4]),100,'%']]){
   const cell=document.createElement('span');
   cell.textContent=n===null?'—':n.toFixed(2)+unit;
   if(n!==null)cell.style.setProperty('--fill',100*n/max+'%');
   row.append(cell);
  }
  const block=leftBlock.childElementCount>split?rightBlock:leftBlock;
  block.append(row);
 }
 const note=document.createElement('p');
 note.textContent='Unconverted: mean per site (group 1). Enrichment: filtered sites per 1,000 candidates. Conversion: depth-weighted, high-quality reads. Bars scale to column maxima. Dots show conversion on a 0–100% scale. — No reported value.';
 const details=document.createElement('details');
 details.innerHTML='<summary>Read classes and full motif tables</summary>';
 left.before(grid);grid.append(note,details);details.append(left,right);
}
if(motifs && enrich?.length===1)motifComparison(motifs,enrich[0]);
document.querySelectorAll('.panel details>summary').forEach(s=>s.classList.add('flat'));
document.querySelectorAll('.panel table').forEach(table=>{
 if(table.rows.length<=12||table.closest('.data-pane'))return;
 const wrap=document.createElement('div');
 wrap.className='table-window';table.before(wrap);wrap.append(table);
});
const seqLogo=document.querySelector('#sites-logo svg');
if(seqLogo){
 const box=seqLogo.viewBox.baseVal;
 // Compress only the vertical score axis, preserving stack height ratios.
 const scale=0.77;
 for(const el of seqLogo.children){
  if(el.tagName==='text')el.setAttribute('y',+el.getAttribute('y')*scale+(el.getAttribute('text-anchor')==='middle'?9:0));
  else el.setAttribute('transform','scale(1 '+scale+') '+(el.getAttribute('transform')||''));
 }
 seqLogo.setAttribute('viewBox','-45 -3 '+(box.width+54)+' '+(box.height*scale+15));
 const legend=seqLogo.closest('.svgwrap').nextElementSibling;
 const colors=new Set(Array.from(seqLogo.querySelectorAll('path,polygon'),el=>el.getAttribute('fill')));
 if(legend)for(const item of legend.querySelectorAll('legend')){
  const swatch=item.querySelector('i');
  if(swatch && !colors.has(swatch.getAttribute('style').split(':')[1]))item.remove();
 }
 const green=legend?.querySelectorAll('legend i[style*="#2b8a3e"]');
 if(green?.length===2){
  green[0].parentElement.lastChild.textContent='T / U';
  green[1].parentElement.remove();
 }
}
const profilePlot=document.querySelector('#sites-metagene svg');
if(profilePlot){
 const box=profilePlot.viewBox.baseVal;
 profilePlot.setAttribute('viewBox',[-34,-23,box.width+65,box.height+49].join(' '));
 for(const text of profilePlot.querySelectorAll('text')){
  if(text.hasAttribute('transform'))text.setAttribute('transform','translate(-27 0) '+text.getAttribute('transform'));
  else if(text.getAttribute('font-weight')==='bold')text.setAttribute('y',0);
  else if(text.textContent==='Normalized gene position')text.setAttribute('y',226);
  else if(text.getAttribute('y')==='197')text.setAttribute('y',202);
 }
}
const motifChart=document.querySelector('#sites-motifconv svg');
if(motifChart){
 const box=motifChart.getBBox();
 if(box.width)motifChart.setAttribute('viewBox',[box.x-12,box.y-8,box.width+24,box.height+16].join(' '));
}
if(window.ResizeObserver){
 const observer=new ResizeObserver(entries=>{
  for(const {target:svg,contentRect:rect} of entries){
   if(!rect.width||!rect.height||!svg.viewBox.baseVal.width)continue;
   const scale=Math.min(rect.width/svg.viewBox.baseVal.width,rect.height/svg.viewBox.baseVal.height);
   const px=parseFloat(getComputedStyle(svg).getPropertyValue('--chart-label'));
   const limit=svg===seqLogo?25:svg===motifChart?16:svg.closest('#sites-metagene')?18:svg.closest('.compact:not(.wide)')?17:14;
   const size=Math.min(limit,px/scale);
   if(size>0)for(const t of svg.querySelectorAll('text'))t.style.fontSize=size.toFixed(2)+'px';
  }
 });
 document.querySelectorAll('.panel figure svg,#sites .profile svg,#sites-motifconv svg').forEach(svg=>observer.observe(svg));
}
const sections=Array.from(document.querySelectorAll('main>.panel'));
const toc=document.getElementById('steps');
const links=Array.from(toc.querySelectorAll('a'));
let activeSection=null;
function markSection(){
 const top=toc.getBoundingClientRect().bottom+16;
 const current=sections.filter(p=>p.getBoundingClientRect().top<=top).pop()||sections[0];
 if(!current||current===activeSection)return;
 activeSection=current;
 links.forEach(a=>{
  if(a.hash==='#'+current.id){
   a.setAttribute('aria-current','location');
   if(a.offsetLeft<toc.scrollLeft||a.offsetLeft+a.offsetWidth>toc.scrollLeft+toc.clientWidth)
    toc.scrollLeft=a.offsetLeft-12;
  }else a.removeAttribute('aria-current');
 });
}
window.addEventListener('scroll',markSection,{passive:true});
window.addEventListener('resize',markSection);
window.addEventListener('load',markSection);
markSection();
</script>"""


def navigation(online=False, resources=False):
    items = {**MAIN, **SUB, "mapping": MAIN["mapping"]}
    order = ("summary", "trim", "mapping", "length", "unmapped", "rna", "sites")
    if resources:
        items["resources"] = "Resources"
        order += ("resources",)
    links = "".join(
        f'<a href="#{key}">{items[key]}</a>'
        for key in order
        if online or key != "length"
    )
    return f'<nav id="steps" aria-label="Analysis">{links}</nav>'


def gallery(html, length):
    # Released SIFs may contain the previous flat navigation.
    before, rest = html.split("<main>", 1)
    body, after = rest.split("</main>", 1)
    resources = 'id="resources"' in body
    before = before[: before.index("<nav")] + navigation(True, resources)
    panels = {
        item.split('"', 1)[0]: '<div class="panel" id="' + item
        for item in body.split('<div class="panel" id="')[1:]
    }
    if panels.keys() - {"resources"} != (MAIN.keys() | {"unmapped"}):
        raise ValueError("Unexpected report sections")
    if "function showPage()" in html:
        # Archived reports use the original tab controller.
        before = html.split("<main>", 1)[0]
        before = before.replace(
            '<a href="#unmapped">',
            '<a href="#length">By length</a><a href="#unmapped">',
            1,
        )
    else:
        length = length.replace(
            'class="panel" hidden>',
            'class="panel"><h2 class="chapter">By length</h2>',
            1,
        )
    panels["length"] = length
    order = ("summary", "trim", "mapping", "length", "unmapped", "rna", "sites")
    body = "".join(panels[k] for k in order) + panels.get("resources", "")
    if 'id="steps"' not in html:
        before = before.replace("</head>", STYLE + "</head>", 1)
        after = after.replace("</body>", SCRIPT + "</body>", 1)
    return before + "<main>" + body + "</main>" + after
