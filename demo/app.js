'use strict';
const $ = (id) => document.getElementById(id);
const number = new Intl.NumberFormat('en-US');
const pct = new Intl.NumberFormat('en-US', {style:'percent', maximumFractionDigits:1});
const value = (a,b) => b ? pct.format(a/b) : 'Not defined';
const elapsed = (i) => `${String(Math.floor(i/12)).padStart(2,'0')}:${String((i%12)*5).padStart(2,'0')}`;
function el(tag,text) {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  return e;
}
function svg(tag, attrs, text) {
  const e = document.createElementNS('http://www.w3.org/2000/svg',tag);
  Object.entries(attrs).forEach(([key,val]) => e.setAttribute(key,val));
  if (text !== undefined) e.textContent = text;
  return e;
}
function appendSelect(select,values) {
  select.replaceChildren(...values.map(([v,t]) => {
    const option = el('option',t);
    option.value=v;
    return option;
  }));
}
function verify(d) {
  if (!d || d.counts?.length !== 4 || !d.examples?.length || !d.presets) throw new Error('Invalid benchmark');
  return d;
}
let downloadUrl;
function draw(d) {
  const threshold=Number($('threshold').value);
  const wait=Number($('wait').value);
  const simple=`${threshold}/0`;
  const persistent=`${threshold}/${wait}`;
  const results=[['Threshold', d.presets[simple]], [`Persistence · ${wait} min`, d.presets[persistent]]];
  $('comparison').replaceChildren(...results.map(([name,{tp,fp,tn,fn}]) => {
    const tr=el('tr'); const head=el('th',name); head.scope='row'; tr.append(head);
    for (const [n,total] of [[tp,tp+fn],[tp,tp+fp],[fp,fp+tn]]) {
      const entry=el('td',value(n,total));
      entry.append(el('small',`${number.format(n)} / ${number.format(total)}`));
      tr.append(entry);
    }
    return tr;
  }));
  const first=results[0][1], second=results[1][1];
  const avoided=first.fp-second.fp, lost=first.tp-second.tp;
  $('summary').textContent=`The ${wait}-minute wait avoids flagging ${number.format(avoided)} non-leak days and flags ${number.format(lost)} fewer source-labeled leak days than the immediate threshold rule.`;
  if(downloadUrl) URL.revokeObjectURL(downloadUrl);
  downloadUrl = URL.createObjectURL(new Blob([
    'rule,threshold_liters_per_interval,wait_minutes,true_positive_days,false_positive_days,true_negative_days,false_negative_days\n',
    results.map(([n,r],i)=>[i?'persistence':'threshold',threshold,i?wait:0,r.tp,r.fp,r.tn,r.fn].join(',')).join('\n')+'\n',
  ],{type:'text/csv'}));
  $('download').href=downloadUrl;
  const selected=d.examples.find(e=>e.row===Number($('day').value));
  const a=selected.alarms[simple], b=selected.alarms[persistent];
  $('trace-summary').textContent=`Source row ${number.format(selected.row)} · Published class: ${d.labels[selected.label]}. ${a.length} threshold alerts and ${b.length} persistence alerts. Recorded readings cover ${selected.volumes.length} five-minute intervals; no event-level labels are supplied.`;
  plot(selected.volumes,a,b);
  const marked=(series,i)=>series.some(([start,end])=>i>=start&&i<end);
  $('readings').replaceChildren(...selected.volumes.map((liters,i)=>{
    const row=el('tr');
    for (const v of [elapsed(i),liters,marked(a,i)?'Alert':'—',marked(b,i)?'Alert':'—']) row.append(el('td',v));
    return row;
  }));
}
function plot(volumes,a,b) {
  const trace=$('trace'); trace.replaceChildren(
    svg('title',{id:'chart-title'},'Metered water volume and alert spans'),
    svg('desc',{id:'chart-desc'},'Elapsed time horizontally; liters per five-minute interval vertically. The next table provides all readings and alerts.'));
  const left=52,right=780,top=14,bottom=145;
  const peak=Math.max(1,...volumes);
  const ceiling=Math.ceil(peak/4)*4;
  const x=(i)=>left+(right-left)*(i/288);
  const y=(liters)=>bottom-(bottom-top)*(liters/ceiling);
  for (let i=0;i<=4;i++) {
    const liters=ceiling*i/4;
    trace.append(svg('line',{x1:left,y1:y(liters),x2:right,y2:y(liters),stroke:'#c9d9e3'}),svg('text',{x:left-7,y:y(liters)+4,'text-anchor':'end'},liters+' L'));
  }
  const d=volumes.map((v,i)=>`${i?'L':'M'}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join(' ');
  trace.append(svg('path',{d,fill:'none',stroke:'#144b73','stroke-width':1.8,'vector-effect':'non-scaling-stroke'}));
  for(const [series,lane,tone] of [[a,164,'#97511e'],[b,181,'#08795f']]) {
    trace.append(svg('rect',{x:left,y:lane,width:right-left,height:9,fill:'#eef3f6'}));
    for(const [start,end] of series) trace.append(svg('rect',{x:x(start),y:lane,width:x(end)-x(start),height:9,fill:tone}));
  }
  for(let i=0;i<=288;i+=48) trace.append(svg('text',{x:x(i),y:218,'text-anchor':i===288?'end':i===0?'start':'middle'},elapsed(i)));
}
fetch('benchmark.json').then(r=>{
  if(!r.ok) throw new Error('Data unavailable');
  return r.json();
}).then(verify).then(d=>{
  $('record-count').textContent=number.format(d.counts.reduce((a,b)=>a+b,0))+' recorded meter-days';
  appendSelect($('class'),d.labels.map((label,i)=>[i,label]));
  function chooseExamples() {
    appendSelect($('day'),d.examples.filter(e=>e.label===Number($('class').value)).map(e=>[e.row,`Source row ${number.format(e.row)}`]));
    draw(d);
  }
  $('class').addEventListener('change',chooseExamples);
  for(const id of ['threshold','wait','day']) $(id).addEventListener('change',()=>draw(d));
  chooseExamples();
  $('benchmark').hidden=false;
  $('status').hidden=true;
}).catch(()=>{
  $('status').textContent='Benchmark data did not load. If running locally, start the HTTP preview (make demo) rather than opening the HTML file directly.';
});
