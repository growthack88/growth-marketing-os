// Tests for workflows/n8n/agency-report: workflow schema + the Code node run on the samples.
// The workflow was also executed inside n8n 1.86.1 (see the README); this test is the
// offline check that runs everywhere with plain Node.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const DIR = path.join(ROOT, 'workflows', 'n8n', 'agency-report');
const wf = JSON.parse(readFileSync(path.join(DIR, 'agency-report.workflow.json'), 'utf8'));
const byName = Object.fromEntries(wf.nodes.map((n) => [n.name, n]));

// Same result as n8n's Extract From File (CSV, header row, fromLine 2): one object per row.
function readCsv(file) {
  const lines = readFileSync(path.join(DIR, 'samples', file), 'utf8').split(/\r?\n/)
    .filter((l) => l.trim() && !l.trim().startsWith('#'));
  const head = lines[0].split(',');
  return lines.slice(1).map((l) => Object.fromEntries(l.split(',').map((v, i) => [head[i], v])));
}

function runCodeNode(settings = {}) {
  const code = byName['Build report'].parameters.jsCode;
  const S = { client: 'Demo store (fictional)', currency: 'EGP', period_a: '2026-11-02:2026-11-08',
    period_b: '2026-11-09:2026-11-15', output_file: 'agency-report-draft.md',
    demo_note: 'DEMO DATA — fictional, for learning. Replace samples/ with your client\'s files.', ...settings };
  const items = {
    Settings: [{ json: S }],
    'Extract performance': readCsv('performance.csv').map((json) => ({ json })),
    'Extract orders': readCsv('orders.csv').map((json) => ({ json })),
  };
  const $ = (name) => ({ all: () => items[name], first: () => items[name][0] });
  return new Function('$', code)($);
}

test('workflow: nodes, types and a single linear chain', () => {
  const expected = ['Run manually', 'Settings', 'Read performance', 'Extract performance', 'Read orders',
    'Extract orders', 'Build report', 'Markdown to file', 'Write draft to disk', 'Email draft (disabled)'];
  assert.deepEqual(wf.nodes.map((n) => n.name), expected);
  for (const n of wf.nodes) {
    assert.match(n.type, /^n8n-nodes-base\./);
    assert.equal(typeof n.typeVersion, 'number');
    assert.ok(Array.isArray(n.position) && n.position.length === 2);
  }
  for (const [src, c] of Object.entries(wf.connections)) {
    assert.ok(byName[src], `connection from unknown node ${src}`);
    for (const branch of c.main) for (const t of branch) assert.ok(byName[t.node], `connection to unknown node ${t.node}`);
  }
  for (let i = 0; i < expected.length - 1; i++) {
    assert.equal(wf.connections[expected[i]].main[0][0].node, expected[i + 1]);
  }
  assert.equal(byName['Run manually'].type, 'n8n-nodes-base.manualTrigger');
  assert.equal(byName['Build report'].type, 'n8n-nodes-base.code');
  assert.equal(byName['Read orders'].executeOnce, true, 'orders must be read once, not once per performance row');
});

test('workflow: nothing is sent externally', () => {
  const email = byName['Email draft (disabled)'];
  assert.equal(email.disabled, true);
  for (const n of wf.nodes) {
    if (n.disabled) continue;
    assert.doesNotMatch(n.type, /httpRequest|emailSend|webhook|slack|gmail|telegram|whatsApp/i, `${n.name} would send data out`);
  }
  assert.doesNotMatch(byName['Build report'].parameters.jsCode, /fetch\(|require\(|https?:\/\//);
});

test('Code node on the samples reproduces output-example.md exactly', () => {
  const [item] = runCodeNode();
  const example = readFileSync(path.join(DIR, 'output-example.md'), 'utf8');
  assert.equal(item.json.markdown, example);
});

test('Code node: decomposition sums to the change, causes, unknowns, decision', () => {
  const [{ json }] = runCodeNode();
  const s = json.summary;
  const sum = Object.values(s.contributions).reduce((a, b) => a + b, 0);
  assert.ok(Math.abs(sum - s.delta) < 1e-6, `parts ${sum} vs change ${s.delta}`);
  assert.equal(s.top_factor, 'delivery_rate');
  assert.equal(s.top_channel, 'snapchat');
  assert.equal(s.platform_gap_b, 171); // 491 platform purchases − 320 store orders (paid channels)
  assert.equal(s.pending_b, 36);
  for (const h of ['## 1. What changed', '## 2. Supported causes', '## 3. Unknowns', '## 4. Decision needed from the client']) {
    assert.ok(json.markdown.includes(h), h);
  }
  assert.doesNotMatch(json.markdown, /NaN|Infinity|undefined/);
});

test('Code node: empty periods auto-split and never print NaN', () => {
  const [{ json }] = runCodeNode({ period_a: '', period_b: '' });
  assert.deepEqual(json.summary.period_a, ['2026-11-02', '2026-11-08']);
  assert.deepEqual(json.summary.period_b, ['2026-11-09', '2026-11-15']);
  const [{ json: none }] = runCodeNode({ period_a: '2030-01-01:2030-01-02', period_b: '2030-01-03:2030-01-04' });
  assert.doesNotMatch(none.markdown, /NaN|Infinity|undefined/);
});
