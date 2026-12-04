'use strict';

const $ = (id) => document.getElementById(id);
const number = new Intl.NumberFormat('en-US');
const pct = new Intl.NumberFormat('en-US', {style: 'percent', maximumFractionDigits: 1});
const value = (part, total) => (total ? pct.format(part / total) : 'Not defined');
const elapsed = (i) => `${String(Math.floor(i / 12)).padStart(2, '0')}:${String((i % 12) * 5).padStart(2, '0')}`;

function el(tag, text) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  return node;
}

function svg(tag, attrs, text) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  Object.entries(attrs).forEach(([key, val]) => node.setAttribute(key, val));
  if (text !== undefined) node.textContent = text;
  return node;
}

function appendSelect(select, values) {
  select.replaceChildren(...values.map(([v, text]) => {
    const option = el('option', text);
    option.value = v;
    return option;
  }));
}

function verify(data) {
  if (!data || data.counts?.length !== 4 || !data.examples?.length || !data.presets) {
    throw new Error('Invalid benchmark');
  }
  return data;
}

function bindFinding(data) {
  const simple = data.presets['1/0'];
  const hour = data.presets['1/60'];
  const noLeak = data.counts[0];
  const leak = data.counts[1] + data.counts[2] + data.counts[3];
  const total = data.counts.reduce((sum, count) => sum + count, 0);
  $('fp-count').textContent = number.format(simple.fp);
  $('tp-count').textContent = number.format(simple.tp);
  $('fp-inline').textContent = number.format(simple.fp);
  $('tp-inline').textContent = number.format(simple.tp);
  $('fp-detail').textContent = `of ${number.format(noLeak)} days labeled no leak · ${value(simple.fp, noLeak)}`;
  $('tp-detail').textContent = `of ${number.format(leak)} days labeled leak · ${value(simple.tp, leak)} recall`;
  $('wait-fp').textContent = number.format(hour.fp);
  $('wait-detail').textContent = `True positives fall to ${number.format(hour.tp)}. Same 1-litre threshold.`;
  $('class-counts').textContent = `${number.format(total)} rows: ${number.format(data.counts[0])} no leak, ${number.format(data.counts[1])} small, ${number.format(data.counts[2])} medium, ${number.format(data.counts[3])} large.`;
  $('sha').textContent = data.source_sha256;
  const matches = simple.tp === 9663 && simple.fp === 28043 && simple.tn === 2701 && simple.fn === 21
    && hour.tp === 3348 && hour.fp === 2723 && total === 40428
    && data.source_sha256 === 'ed8e0e25a174459cf1b573c679af25ddd490573c49d8dcff5215fc6e343efdfd';
  $('mismatch').hidden = matches;
  if (!matches) {
    $('finding-title').textContent = `Loaded file: ${number.format(simple.fp)} false positives and ${number.format(simple.tp)} true positives on the 1-litre rule.`;
  }
}

let downloadUrl;

function draw(data) {
  const threshold = Number($('threshold').value);
  const wait = Number($('wait').value);
  const simple = `${threshold}/0`;
  const persistent = `${threshold}/${wait}`;
  const results = [['Threshold', data.presets[simple]], [`Persistence · ${wait} min`, data.presets[persistent]]];
  $('comparison').replaceChildren(...results.map(([name, score]) => {
    const row = el('tr');
    const head = el('th', name);
    head.scope = 'row';
    row.append(head);
    const {tp, fp, tn, fn} = score;
    for (const [part, total] of [[tp, tp + fn], [tp, tp + fp], [fp, fp + tn]]) {
      const cell = el('td', value(part, total));
      cell.append(el('small', `${number.format(part)} / ${number.format(total)}`));
      row.append(cell);
    }
    return row;
  }));
  const first = results[0][1];
  const second = results[1][1];
  $('summary').textContent = `The ${wait}-minute wait avoids flagging ${number.format(first.fp - second.fp)} non-leak days and flags ${number.format(first.tp - second.tp)} fewer source-labeled leak days than the immediate ${threshold} L rule.`;
  if (downloadUrl) URL.revokeObjectURL(downloadUrl);
  const header = 'rule,threshold_liters_per_interval,wait_minutes,true_positive_days,false_positive_days,true_negative_days,false_negative_days\n';
  const body = results.map(([, score], index) => [
    index ? 'persistence' : 'threshold', threshold, index ? wait : 0, score.tp, score.fp, score.tn, score.fn,
  ].join(',')).join('\n');
  downloadUrl = URL.createObjectURL(new Blob([header + body + '\n'], {type: 'text/csv'}));
  $('download').href = downloadUrl;

  const selected = data.examples.find((example) => example.row === Number($('day').value));
  const thresholdAlarms = selected.alarms[simple];
  const persistenceAlarms = selected.alarms[persistent];
  $('trace-summary').textContent = `Source row ${number.format(selected.row)} · Published class: ${data.labels[selected.label]}. ${thresholdAlarms.length} threshold alerts and ${persistenceAlarms.length} persistence alerts. The row has ${selected.volumes.length} five-minute intervals and no event-level times.`;
  plot(selected.volumes, thresholdAlarms, persistenceAlarms);
  const marked = (series, index) => series.some(([start, end]) => index >= start && index < end);
  $('readings').replaceChildren(...selected.volumes.map((liters, index) => {
    const row = el('tr');
    for (const cell of [elapsed(index), liters, marked(thresholdAlarms, index) ? 'Alert' : '—', marked(persistenceAlarms, index) ? 'Alert' : '—']) {
      row.append(el('td', cell));
    }
    return row;
  }));
}

function plot(volumes, thresholdAlarms, persistenceAlarms) {
  const trace = $('trace');
  trace.replaceChildren(
    svg('title', {id: 'chart-title'}, 'Metered water volume and alert spans'),
    svg('desc', {id: 'chart-desc'}, 'Elapsed time runs left to right. Litres per five-minute interval run bottom to top. The table under the chart lists every reading.'),
  );
  const left = 64;
  const right = 776;
  const top = 18;
  const bottom = 198;
  const peak = Math.max(1, ...volumes);
  const ceiling = Math.ceil(peak / 4) * 4;
  const x = (index) => left + (right - left) * (index / 288);
  const y = (liters) => bottom - (bottom - top) * (liters / ceiling);
  for (let step = 0; step <= 4; step += 1) {
    const liters = ceiling * step / 4;
    trace.append(
      svg('line', {x1: left, y1: y(liters), x2: right, y2: y(liters), stroke: '#d5ddd6'}),
      svg('text', {x: left - 8, y: y(liters) + 4, 'text-anchor': 'end'}, `${liters} L`),
    );
  }
  const path = volumes.map((liters, index) => `${index ? 'L' : 'M'}${x(index).toFixed(1)} ${y(liters).toFixed(1)}`).join(' ');
  trace.append(svg('path', {d: path, fill: 'none', stroke: '#1a4a62', 'stroke-width': 1.8, 'vector-effect': 'non-scaling-stroke'}));
  for (const [series, lane, tone] of [[thresholdAlarms, 222, '#97511e'], [persistenceAlarms, 244, '#08795f']]) {
    trace.append(svg('rect', {x: left, y: lane, width: right - left, height: 10, fill: '#eef3ef'}));
    for (const [start, end] of series) {
      trace.append(svg('rect', {x: x(start), y: lane, width: Math.max(x(end) - x(start), 1.2), height: 10, fill: tone}));
    }
  }
  for (let index = 0; index <= 288; index += 48) {
    const anchor = index === 288 ? 'end' : index === 0 ? 'start' : 'middle';
    trace.append(svg('text', {x: x(index), y: 286, 'text-anchor': anchor}, elapsed(index)));
  }
}

fetch('benchmark.json').then((response) => {
  if (!response.ok) throw new Error('Data unavailable');
  return response.json();
}).then(verify).then((data) => {
  bindFinding(data);
  appendSelect($('class'), data.labels.map((label, index) => [index, label]));
  function chooseExamples() {
    appendSelect(
      $('day'),
      data.examples.filter((example) => example.label === Number($('class').value)).map((example) => [example.row, `Source row ${number.format(example.row)}`]),
    );
    draw(data);
  }
  $('class').addEventListener('change', chooseExamples);
  for (const id of ['threshold', 'wait', 'day']) $(id).addEventListener('change', () => draw(data));
  chooseExamples();
  $('benchmark').hidden = false;
  $('status').hidden = true;
}).catch(() => {
  $('status').textContent = 'The comparison did not load. The counts above are the published result. For a local copy, run make demo instead of opening the HTML file directly.';
});
