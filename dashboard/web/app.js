'use strict';

const $ = id => document.getElementById(id);
const engines = {
  ramsql: { label: 'RamSQL', color: 'var(--ram)' },
  postgres: { label: 'PostgreSQL', color: 'var(--pg)' },
  irdb: { label: 'IRDB', color: 'var(--irdb)' },
};
const cacheproofEngines = [['ramsql', 'RamSQL'], ['postgres', 'PostgreSQL'], ['irdb', 'IRDB'], ['irdb-nocache', 'IRDB, no subquery cache']];
const display = { service: 'Customer service reads', analytics: 'Retail analytics', transactions: 'Durable transfers' };
const state = { result: null, original: null, metric: 'rate', settings: null, histories: null, watch: 0, localId: null, localWatch: 0 };
const number = (value, decimals = 0) => Number.isFinite(value)
  ? new Intl.NumberFormat('en', { maximumFractionDigits: decimals }).format(value) : '—';

function element(tag, content, className) {
  const item = document.createElement(tag);
  if (content !== undefined) item.textContent = content;
  if (className) item.className = className;
  return item;
}

function items(select, options, chosen) {
  select.replaceChildren(...options.map(([value, label]) => new Option(label, value)));
  if (options.some(([value]) => String(value) === String(chosen))) select.value = chosen;
}

async function request(path, options) {
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
  return data;
}

function message(content, link) {
  const notice = $('notice');
  notice.replaceChildren(document.createTextNode(content));
  if (link) {
    const anchor = element('a', ' View CI ↗');
    anchor.href = link;
    notice.append(anchor);
  }
  notice.hidden = !content;
}

function label(caseId) {
  const parts = caseId.split(':');
  if (parts.length === 1) return display[caseId] || caseId.replaceAll('_', ' ');
  const [suite, name] = parts;
  if (suite.startsWith('sales')) return suite.endsWith('full') ? 'Sales analytics · 5M rows' : 'Sales analytics · 1M rows';
  const [, rows, operation] = name.match(/^s(\d+)_(.+)$/) || ['', '0', name];
  return `${{ pk: 'Primary-key lookup', filter: 'Selective filter', topn: 'Top-N sort' }[operation] || operation} · ${number(+rows)} rows`;
}

function engineMarker(engine) {
  const mark = element('span', undefined, 'swatch');
  mark.style.setProperty('--series', engines[engine].color);
  return mark;
}

function selectResult(result) {
  state.result = result;
  const original = result.workload === 'original';
  const local = result.local;
  $('result-kind').textContent = original ? 'PUBLISHED QUALIFICATION' : `${result.profile.toUpperCase()} · ${local ? 'LOCAL' : 'GITHUB ACTIONS'}`;
  $('result-title').textContent = original ? 'RamSQL 0.4.3' : display[result.workload];
  $('result-detail').textContent = original ? result.note : [
    result.scope, result.dataset.sales ? `${number(result.dataset.sales)} sales rows` : '100 accounts',
    `${result.cpu_count} vCPUs`, `${number(result.memory_bytes / 2 ** 30, 1)} GiB RAM`,
    `${result.policy.trials} × ${result.policy.seconds}s windows`, ...(local ? [local.dependencies.postgres] : []),
  ].join(' · ');
  $('evidence').hidden = Boolean(local);
  if (!local) $('evidence').href = original ? result.url : result.ci.run_url;
  const cases = original ? [
    'size-scaling:s100000_pk', 'size-scaling:s1000000_pk',
    ...new Set(result.rows.map(row => row.case).filter(key => !key.endsWith('_pk'))),
  ] : [result.workload];
  items($('case-select'), cases.map(key => [key, label(key)]), cases[0]);
  $('case-select').disabled = cases.length < 2;
  selectClients(8);
  view('compare');
}

function selectClients(preferred) {
  const result = state.result;
  const source = result.workload === 'original'
    ? result.rows.filter(row => row.case === $('case-select').value) : result.rows;
  const counts = [...new Set(source.map(row => row.clients))].sort((a, b) => a - b);
  items($('client-select'), counts.map(value => [value, value === 1 ? '1 client' : `${value} clients`]), preferred);
  render();
}

function series() {
  const result = state.result;
  const clients = +$('client-select').value;
  if (result.workload === 'original') {
    return result.rows.find(row => row.case === $('case-select').value && row.clients === clients)?.engines || {};
  }
  return Object.fromEntries(result.rows.filter(row => row.clients === clients).map(row => [row.engine, row]));
}

function render() {
  const result = state.result;
  if (!result) return;
  const data = series();
  const metric = state.metric;
  const unit = metric === 'rate' ? 'ops/s' : 'ms';
  const maximum = Math.max(0, ...Object.values(data).map(row => row[metric] || 0));
  const step = maximum ? 10 ** Math.floor(Math.log10(maximum / 4)) : 1;
  const ceiling = maximum ? Math.ceil(maximum / (4 * step)) * 4 * step : 4;
  const digits = metric === 'rate' && maximum >= 10 ? 0 : 3;
  const chart = $('chart');
  const cards = $('numbers');
  chart.replaceChildren();
  cards.replaceChildren();
  for (const [key, meta] of Object.entries(engines)) {
    const row = data[key] || {};
    const status = { unsupported: 'Unsupported', excluded: 'Excluded' }[row.status] || 'Incomplete';
    const barRow = element('div', undefined, 'bar-row');
    const name = element('span', undefined, 'bar-label');
    name.append(engineMarker(key), document.createTextNode(meta.label));
    const track = element('div', undefined, 'track');
    const bar = element('div', undefined, 'bar');
    bar.style.setProperty('--series', meta.color);
    bar.style.width = `${100 * (row[metric] || 0) / ceiling}%`;
    track.append(bar);
    const value = Number.isFinite(row[metric]) ? number(row[metric], digits) : status;
    barRow.append(name, track, element('span', value, 'bar-value'));
    chart.append(barRow);
    const card = element('article', undefined, 'metric-card');
    const engine = element('span', undefined, 'engine');
    engine.append(engineMarker(key), document.createTextNode(meta.label));
    card.append(engine, element('strong', Number.isFinite(row.rate) ? number(row.rate, 2) : '—'),
      element('small', Number.isFinite(row.rate) ? `ops/s · p99 ${number(row.p99_ms, 3)} ms` : status));
    cards.append(card);
  }
  $('axis').replaceChildren(...[0, 1, 2, 3, 4].map(i => element('span', number(ceiling * i / 4, digits) + (i === 4 ? ` ${unit}` : ''))));
  const original = result.workload === 'original';
  $('table-title').textContent = original ? 'Original qualification cases' : 'Trial results';
  $('table-detail').textContent = original ? 'Median operations per second and lead over the fastest reference.'
    : 'Measured windows, result verification and engine coverage.';
  const headers = original ? ['Workload', 'Clients', 'RamSQL', 'PostgreSQL', 'IRDB', 'Lead']
    : ['Engine', 'Trial', 'Ops/s', 'p95 ms', 'p99 ms', 'Verified results', 'Status'];
  const head = element('tr');
  head.append(...headers.map(name => element('th', name)));
  $('result-head').replaceChildren(head);
  const table = $('result-rows');
  table.replaceChildren();
  if (original) {
    for (const row of result.rows) {
      const active = row.case === $('case-select').value && row.clients === +$('client-select').value;
      const record = element('tr', undefined, active ? 'selected' : '');
      record.append(element('td', label(row.case)), element('td', row.clients),
        ...Object.keys(engines).map(key => element('td', number(row.engines[key]?.rate, 2))),
        element('td', number(row.ratio, 2) + '×', 'valid'));
      table.append(record);
    }
    return;
  }
  for (const [key, meta] of Object.entries(engines)) {
    const row = data[key];
    if (!row?.windows.length) {
      const entry = element('tr');
      const note = result.engine_support[key] || 'No trial result';
      const gaps = (result.gaps || []).filter(line => line.startsWith(key + ' '));
      const cell = element('td', gaps.join(' · ') || note, 'warning');
      cell.colSpan = headers.length - 1;
      entry.append(element('td', meta.label), cell);
      table.append(entry);
      continue;
    }
    for (const window of row.windows) {
      const entry = element('tr');
      const verified = Object.values(window.scenarios || {}).reduce((total, value) => total + value.verified, 0);
      const issues = Boolean(window.issues.length);
      entry.append(element('td', meta.label), element('td', window.trial),
        element('td', number(window.rate, 2)), element('td', number(window.p95_ms, 3)), element('td', number(window.p99_ms, 3)),
        element('td', number(verified)), element('td', issues ? 'Review' : 'Verified', issues ? 'warning' : 'valid'));
      table.append(entry);
      if (issues) {
        const detail = element('tr');
        const cell = element('td', window.issues.join(' · '), 'warning');
        cell.colSpan = headers.length;
        detail.append(cell);
        table.append(detail);
      }
      const scenarios = Object.entries(window.scenarios || {});
      if (scenarios.length) {
        const detail = element('tr');
        const cell = element('td');
        cell.colSpan = headers.length;
        const disclosure = element('details');
        disclosure.append(element('summary', 'Per-query results'));
        const list = element('ul');
        for (const [name, query] of scenarios) {
          list.append(element('li', `${label(name)} · ${number(query.rate, 2)} ops/s · p99 ${number(query.p99_ms, 3)} ms · ${query.errors} errors · ${query.wrong} mismatches${query.messages.length ? ' · ' + query.messages.join(' · ') : ''}`));
        }
        disclosure.append(list);
        cell.append(disclosure);
        detail.append(cell);
        table.append(detail);
      }
    }
  }
}

function view(name) {
  $('comparison').hidden = name !== 'compare';
  $('history').hidden = name !== 'history';
  $('cacheproof').hidden = name !== 'cacheproof';
  if (name === 'cacheproof' && !state.cacheproof) refreshCacheproof();
  for (const button of document.querySelectorAll('[data-view]')) button.classList.toggle('active', button.dataset.view === name);
  if (name === 'history') {
    refreshRuns();
    refreshLocal();
    if (!state.histories) request('/api/history').then(rows => {
      state.histories = rows;
      items($('historical-engine'), [['', 'All engines'], ...[...new Set(rows.map(row => row.engine))].map(name => [name, name])]);
      historyTable();
    }).catch(error => { $('historical-rows').textContent = error.message; });
  }
}

function table(head, rows) {
  const wrap = element('div', undefined, 'scroll');
  const grid = element('table');
  const top = element('tr');
  top.append(...head.map(text => element('th', text)));
  const thead = element('thead');
  thead.append(top);
  const tbody = element('tbody');
  tbody.append(...rows.map(cells => {
    const row = element('tr');
    row.append(...cells.map(cell => {
      if (!(cell instanceof Node)) return element('td', cell);
      const td = element('td');
      td.append(cell);
      return td;
    }));
    return row;
  }));
  grid.append(thead, tbody);
  wrap.append(grid);
  return wrap;
}

function ratioCell(ratio) {
  return element('strong', ratio === undefined ? '—' : `${number(ratio, 2)}×`, ratio >= 2 ? 'cp-win' : 'cp-loss');
}

function cacheproofSuite(summary) {
  const shown = cacheproofEngines.filter(([key]) => !(summary.not_applicable || {})[key]);
  const panel = element('section', undefined, 'panel detail-panel cp-suite');
  const head = element('div', undefined, 'panel-head');
  const title = element('div');
  const badge = element('span', summary.valid ? 'Valid evidence' : 'Invalid or incomplete', summary.valid ? 'cp-badge cp-ok' : 'cp-badge cp-bad');
  const rows = summary.sales_rows ? `${number(summary.sales_rows)} sales rows${summary.skew ? ' (skewed)' : ''}` : '';
  const detail = element('p', [rows, `${summary.policy.trials} trial(s) of ${summary.policy.duration} s`,
    `${number(summary.pool)} fresh parameter rows per template`].filter(Boolean).join(' · '));
  title.append(badge, element('h2', summary.suite_title || summary.suite), detail);
  head.append(title);
  if (summary.run_url) {
    const link = element('a', 'CI evidence ↗', 'quiet-button');
    link.href = summary.run_url;
    head.append(link);
  }
  panel.append(head);
  panel.append(table(['Clients', ...shown.map(([, name]) => `${name} q/s`), 'RamSQL / fastest', 'p99 ms (' + shown.map(([, name]) => name.split(',')[0]).join(' · ') + ')'],
    summary.rows.map(row => [String(row.clients),
      ...shown.map(([key]) => row.engines[key] ? number(row.engines[key].median_qps, 1) : 'not scored'),
      ratioCell(row.ratio_to_fastest),
      shown.map(([key]) => row.engines[key] ? number(row.engines[key].median_p99_ms, 1) : '-').join(' · ')])));
  const writes = summary.rows.flatMap(row => shown.filter(([key]) => row.engines[key] && row.engines[key].writes_tps !== undefined)
    .map(([key, name]) => [String(row.clients), name, number(row.engines[key].writes_tps, 1), number(row.engines[key].writes_p99_ms, 1)]));
  if (writes.length) {
    panel.append(element('h3', `Writes during the reads (${summary.writers} writer clients)`, 'cp-sub'));
    panel.append(table(['Readers', 'Engine', 'Updates/s', 'Update p99 ms'], writes));
  }
  const last = summary.rows[summary.rows.length - 1];
  if (last && Object.keys(last.engines).length) {
    const details = element('details', undefined, 'cp-templates');
    details.append(element('summary', `Per template, ${last.clients} clients (median q/s)`));
    details.append(table(['Template', ...shown.map(([, name]) => name)], summary.templates.map(name =>
      [name, ...shown.map(([key]) => last.engines[key] ? number(last.engines[key].templates[name], 1) : '-')])));
    panel.append(details);
  }
  for (const [list, heading] of [[summary.notes, 'Wrong answers from a reference engine (disclosed)'], [summary.issues, 'Issues']]) {
    if (list && list.length) {
      panel.append(element('h3', heading, 'cp-sub'));
      const ul = element('ul', undefined, 'cp-list');
      ul.append(...list.map(text => element('li', text)));
      panel.append(ul);
    }
  }
  return panel;
}

async function refreshCacheproof() {
  $('cacheproof-suites').replaceChildren(element('p', 'Loading the latest cache-proof results…', 'cp-loading'));
  try {
    state.cacheproof = await request('/api/cacheproof');
  } catch (error) {
    $('cacheproof-suites').replaceChildren(element('p', error.message, 'cp-loading'));
    return;
  }
  $('cacheproof-summary').replaceChildren(...state.cacheproof.flatMap(summary => summary.rows
    .filter(row => row.ratio_to_fastest !== undefined).map(row => {
      const tile = element('div', undefined, 'cp-tile');
      tile.append(element('span', `${summary.suite} · ${row.clients} client${row.clients === 1 ? '' : 's'}`), ratioCell(row.ratio_to_fastest));
      return tile;
    })));
  $('cacheproof-suites').replaceChildren(...state.cacheproof.map(cacheproofSuite));
}

$('cacheproof-refresh').onclick = refreshCacheproof;

function historyTable() {
  const selection = $('historical-engine').value;
  $('historical-rows').replaceChildren(...state.histories.filter(row => !selection || row.engine === selection).slice(0, 60).map(row => {
    const entry = element('tr');
    entry.title = `${row.started_utc} · ${row.variant}`;
    entry.append(...[row.scenario, row.engine, row.users, row.qps, row.p99_ms, row.errors].map(value => element('td', value)));
    return entry;
  }));
}

async function refreshRuns() {
  const list = $('run-list');
  try {
    const runs = await request('/api/runs');
    list.replaceChildren();
    const archive = element('div', undefined, 'run-row');
    const button = element('button', 'View', 'quiet-button');
    button.onclick = () => { message(''); selectResult(state.original); };
    archive.append(element('span', 'RamSQL 0.4.3 · original qualification'), button);
    list.append(archive);
    for (const run of runs) {
      const row = element('div', undefined, 'run-row');
      const link = element('a', `#${run.databaseId}`);
      link.href = run.url;
      const button = element('button', 'View', 'quiet-button');
      button.onclick = () => watchRun(String(run.databaseId), ++state.watch);
      row.append(link, element('span', run.conclusion || run.status, 'muted'),
        element('span', new Date(run.createdAt).toLocaleString(), 'muted'), button);
      list.append(row);
    }
  } catch (error) {
    list.replaceChildren(element('p', error.message));
  }
}

async function watchRun(id, watch) {
  if (watch !== state.watch) return;
  try {
    const data = await request('/api/runs/' + id);
    if (watch !== state.watch) return;
    if (data.result) {
      selectResult(data.result);
      message(data.result.completed ? 'All scheduled engine comparisons were verified.'
        : 'This run has incomplete engine comparisons. Review its trial details.', data.url);
      return;
    }
    if (data.status === 'completed') {
      message(`CI ${data.conclusion}. ${data.artifact_error || 'The report has not been published.'}`, data.url);
      return;
    }
    const jobs = data.jobs || [];
    const active = jobs.flatMap(job => job.steps || []).find(step => step.status === 'in_progress');
    message(active?.name || `CI run #${id} is ${data.status.replaceAll('_', ' ')}.`, data.url);
    setTimeout(() => watchRun(id, watch), 8000);
  } catch (error) {
    message(error.message);
  }
}

async function findRun(token, watch, remaining = 18) {
  if (watch !== state.watch) return;
  try {
    const runs = await request('/api/runs');
    const run = runs.find(item => item.displayTitle === 'Production benchmark ' + token);
    if (run) await watchRun(String(run.databaseId), watch);
    else if (remaining > 0) setTimeout(() => findRun(token, watch, remaining - 1), 5000);
    else message('GitHub accepted the run. Refresh Run history to open it once it appears.');
  } catch (error) {
    message(error.message);
  }
}

const localRunning = run => ['queued', 'running', 'stopping'].includes(run.status);
const localHeaders = { 'Content-Type': 'application/json', 'X-DbMeter-Request': 'benchmark' };

function openLocal(id) {
  state.localId = id;
  state.watch++;
  $('local-monitor').hidden = false;
  $('local-stage').textContent = 'Loading local run…';
  $('local-output').textContent = '';
  $('stop-local').hidden = true;
  $('stop-local').disabled = false;
  watchLocal(id, ++state.localWatch);
}

async function refreshLocal(resume = false) {
  try {
    const runs = await request('/api/local');
    const list = $('local-list');
    list.replaceChildren();
    if (!runs.length) list.append(element('p', 'No local benchmark runs yet.', 'muted'));
    for (const run of runs) {
      const row = element('div', undefined, 'run-row');
      const button = element('button', localRunning(run) ? 'Monitor' : 'View', 'quiet-button');
      button.onclick = () => openLocal(run.id);
      row.append(element('span', display[run.workload]), element('span', run.status, 'muted'),
        element('span', new Date(run.started * 1000).toLocaleString(), 'muted'), button);
      list.append(row);
    }
    const active = runs.find(localRunning);
    if (resume && active && !state.localId) openLocal(active.id);
  } catch (error) { $('local-list').textContent = error.message; }
}

async function watchLocal(id, watch) {
  try {
    const run = await request('/api/local/' + id);
    if (watch !== state.localWatch) return;
    $('local-title').textContent = `${display[run.workload]} · ${run.profile}`;
    $('local-stage').textContent = run.stage;
    $('local-output').textContent = run.tail || 'Waiting for runner output…';
    $('local-progress').max = run.total_windows || 1;
    $('local-progress').value = run.finished_windows || 0;
    $('local-count').textContent = run.total_windows ? `${run.finished_windows} / ${run.total_windows} windows` : '';
    const active = localRunning(run);
    $('stop-local').hidden = !active;
    $('stop-local').disabled = run.status === 'stopping';
    if (active) {
      setTimeout(() => watchLocal(id, watch), 1500);
      return;
    }
    $('stop-local').disabled = false;
    refreshLocal();
    if (run.result) selectResult(run.result);
    message(run.status === 'success' ? 'All scheduled local comparisons were verified.' : `Local run ${run.status}. Review the runner log and available trial results.`);
  } catch (error) {
    if (watch !== state.localWatch) return;
    $('local-stage').textContent = error.message;
    setTimeout(() => watchLocal(id, watch), 5000);
  }
}

$('stop-local').onclick = async () => {
  if (!state.localId) return;
  $('stop-local').disabled = true;
  try {
    await request(`/api/local/${state.localId}/stop`, { method: 'POST', headers: localHeaders });
    $('local-stage').textContent = 'Stopping the local benchmark…';
  } catch (error) {
    $('local-stage').textContent = error.message;
    $('stop-local').disabled = false;
  }
};

function describePlan() {
  if (!state.settings) return;
  const profile = state.settings.profiles[$('profile').value];
  const workload = state.settings.workloads[$('workload').value];
  const local = $('target').value === 'local';
  $('local-options').hidden = !local || workload.engines.length !== 3;
  $('start').textContent = local ? 'Start local run' : 'Start CI run';
  const clients = $('client-options').querySelectorAll('input:checked').length;
  $('workload-info').textContent = workload.description + (workload.engines.length === 2 ? '. IRDB has no SQL transactions.' : '.');
  const engineCount = local && !$('include-irdb').checked ? 2 : workload.engines.length;
  const minutes = Math.ceil((profile.ramp + profile.warmup + profile.seconds) * profile.trials * engineCount * clients / 60);
  $('plan-info').textContent = `${profile.trials} trial${profile.trials === 1 ? '' : 's'} · ${profile.seconds}s measured per window · about ${minutes} min of trials plus setup.`;
}

$('configure').onclick = async () => {
  $('form-error').hidden = true;
  $('setup').showModal();
  if (state.settings) return;
  try {
    state.settings = await request('/api/settings');
    $('target').querySelector('[value="local"]').disabled = !state.settings.local;
    items($('workload'), Object.entries(state.settings.workloads).map(([key, value]) => [key, value.title]));
    items($('profile'), Object.keys(state.settings.profiles).map(key => [key, key[0].toUpperCase() + key.slice(1)]), 'standard');
    for (const clients of state.settings.clients) {
      const label = element('label');
      const checkbox = element('input');
      checkbox.type = 'checkbox';
      checkbox.value = clients;
      checkbox.checked = [1, 8, 32].includes(clients);
      label.append(checkbox, document.createTextNode(clients));
      $('client-options').append(label);
    }
    describePlan();
  } catch (error) {
    $('form-error').textContent = error.message;
    $('form-error').hidden = false;
  }
};
$('close').onclick = $('cancel').onclick = () => $('setup').close();
$('run-form').addEventListener('change', describePlan);
$('run-form').onsubmit = async event => {
  event.preventDefault();
  const clients = [...$('client-options').querySelectorAll('input:checked')].map(input => input.value);
  $('start').disabled = true;
  try {
    if (!clients.length) throw new Error('Select a client count.');
    const local = $('target').value === 'local';
    const data = await request(local ? '/api/local' : '/api/runs', { method: 'POST', headers: localHeaders,
      body: JSON.stringify({ workload: $('workload').value, profile: $('profile').value,
        clients: clients.join(','), irdb: $('include-irdb').checked }) });
    $('setup').close();
    if (local) {
      message('');
      openLocal(data.id);
      return;
    }
    message('GitHub accepted the benchmark dispatch.', data.actions_url);
    findRun(data.request_id, ++state.watch);
  } catch (error) {
    $('form-error').textContent = error.message;
    $('form-error').hidden = false;
  } finally { $('start').disabled = false; }
};
for (const button of document.querySelectorAll('[data-view]')) button.onclick = () => view(button.dataset.view);
for (const button of document.querySelectorAll('[data-metric]')) button.onclick = () => {
  state.metric = button.dataset.metric;
  for (const item of document.querySelectorAll('[data-metric]')) item.setAttribute('aria-pressed', item === button);
  render();
};
$('client-select').onchange = render;
$('case-select').onchange = () => selectClients($('client-select').value);
$('refresh').onclick = () => { refreshRuns(); refreshLocal(); };
$('historical-engine').onchange = historyTable;
$('export').onclick = () => {
  if (!state.result) return;
  const object = URL.createObjectURL(new Blob([JSON.stringify(state.result, null, 2) + '\n'], { type: 'application/json' }));
  const link = element('a');
  link.href = object;
  link.download = `dbmeter-${state.result.workload}.json`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(object), 1000);
};
request('/published.json').then(result => {
  state.original = result;
  selectResult(result);
}).catch(error => message(error.message));
refreshLocal(true);
