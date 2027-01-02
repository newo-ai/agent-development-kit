// The move to production on a model of the platform: no network, no account. Run: node --test tools/promote_agent.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';
import promote, { unzip, line } from './promote_agent.mjs';

const yaml = { load: (t) => JSON.parse(t), dump: (v) => JSON.stringify(v) };
function createZip(files) {
  const parts = [], list = []; let at = 0;
  for (const { name, data } of files) {
    const n = Buffer.from(name), z = zlib.deflateRawSync(data), crc = zlib.crc32 ? zlib.crc32(data) : 0;
    const a = Buffer.alloc(30); a.writeUInt32LE(0x04034b50, 0); a.writeUInt16LE(8, 8); a.writeUInt32LE(crc, 14); a.writeUInt32LE(z.length, 18); a.writeUInt32LE(data.length, 22); a.writeUInt16LE(n.length, 26);
    const b = Buffer.alloc(46); b.writeUInt32LE(0x02014b50, 0); b.writeUInt16LE(8, 10); b.writeUInt32LE(crc, 16); b.writeUInt32LE(z.length, 20); b.writeUInt32LE(data.length, 24); b.writeUInt16LE(n.length, 28); b.writeUInt32LE(at, 42);
    parts.push(a, n, z); list.push(b, n); at += 30 + n.length + z.length;
  }
  const dir = Buffer.concat(list), e = Buffer.alloc(22);
  e.writeUInt32LE(0x06054b50, 0); e.writeUInt16LE(files.length, 10); e.writeUInt32LE(dir.length, 12); e.writeUInt32LE(at, 16);
  return Buffer.concat([...parts, dir, e]);
}

function world() {
  const S = { idn: 'STG1', attrs: { greeting: 'Hi from STG1', number: '555-0100', mode: 'True', flag: ' ', project_attributes_private_dynamic_cv2_install_report: '{"installed": true}', project_attributes_private_dynamic_greeting: 'built for the new one' }, projects: { core: 'new code', booking: 'b' }, know: [{ topic_name: 'Hours', topic_summary: 'tested facts', topic_facts: [] }, { topic_name: 'Parking', topic_summary: 'yes', topic_facts: [] }], voice: { phone_number: '555-0100', model: 'new' }, hooks: [] };
  const P = { idn: 'PRD1', attrs: { greeting: 'Hello', number: '555-0199', mode: 'False', old_switch: '1', old_flag: ' ', project_attributes_private_dynamic_greeting: 'built for the old one' }, projects: { core: 'old code', legacy: 'l' }, know: [{ topic_id: 'k1', topic_name: 'Hours', topic_summary: 'old facts', topic_facts: [] }, { topic_id: 'k2', topic_name: 'Parking', topic_summary: 'yes', topic_facts: [] }], voice: { phone_number: '555-0199', model: 'old' }, hooks: [{ idn: 'report', url: 'https://example.com/a' }] };
  const acc = { STG1: S, PRD1: P }, writes = [], faults = {}, sessions = [], loaded = []; let clock = Date.parse('2027-01-01T10:00:00Z'), version = 1;
  const local = (id) => ({ type: 'local', data: { project_version_id: id } });
  const born = (a) => { a.lib ||= {}; a.runs = {}; for (const [p, code] of Object.entries(a.projects)) { version += 1; a.lib[`v${version}`] = { p, code }; a.runs[p] = local(`v${version}`); } };
  for (const a of Object.values(acc)) { a.drafts = {}; born(a); }
  const off = 'switched off by the move to production';
  const out = (a) => createZip([
    { name: 'customer.yaml', data: Buffer.from(yaml.dump({ projects: Object.keys({ ...a.projects, ...a.drafts }).map((idn) => ({ idn, is_auto_update_enabled: false, version: { source: 'local' } })) })) },
    { name: `${a.idn}/attributes.yaml`, data: Buffer.from(yaml.dump({ attributes: Object.entries(a.attrs).map(([idn, value]) => ({ idn, value })) })) },
    { name: `${a.idn}/akb/Agent.yaml`, data: Buffer.from(yaml.dump(a.know.map(({ topic_id, ...t }) => t))) },
    ...Object.entries({ ...a.projects, ...a.drafts }).map(([p, code]) => ({ name: `${a.idn}/${p}/${code === off ? 'project.yaml' : 'flow.nsl'}`, data: Buffer.from(code) })),
  ]);
  const api = {
    listIntegrations: async () => [{ id: 'i1', idn: 'voice' }, { id: 'i2', idn: 'timer' }],
    listConnectors: async (c, i) => (i === 'i1' ? [{ id: 'v', connector_idn: 'line', title: 'Line', status: 'running', settings: Object.entries(c.a.voice).map(([idn, value]) => ({ idn, value })) }] : (c.a.timer ? [{ id: 't', connector_idn: 'bell', status: 'running', settings: [] }] : [])),
    createConnector: async (c, i, d) => { writes.push(`create ${d.connector_idn}`); c.a.timer = true; },
    listOutgoingWebhooks: async (c) => c.a.hooks, listIncomingWebhooks: async () => [],
    getCustomerAttributes: async (c) => ({ attributes: Object.entries(c.a.attrs).map(([idn, value]) => ({ id: idn, idn, value })) }),
    createCustomerAttribute: async (c, a) => { writes.push(`new ${a.idn}`); c.a.attrs[a.idn] = a.value; },
    updateCustomerAttribute: async (c, a) => { writes.push(`set ${a.idn}`); c.a.attrs[a.idn] = a.value; },
  };
  const archive = {
    exportCustomerArchive: async (c) => out(c.a),
    importCustomerArchive: async (c, zip) => {
      writes.push('import');
      const f = unzip(zip), idn = c.a.idn;
      c.a.projects = Object.fromEntries(yaml.load(f.get('customer.yaml')).projects.map((p) => [p.idn, (f.get(`${idn}/${p.idn}/flow.nsl`) || off).toString()]));
      c.a.drafts = {}; c.a.lib = {};
      for (const a of yaml.load(f.get(`${idn}/attributes.yaml`)).attributes) c.a.attrs[a.idn] = a.value;
      c.a.know = yaml.load(f.get(`${idn}/akb/Agent.yaml`)).map((t, i) => ({ ...t, topic_id: `i${version}-${i}` }));
      born(c.a);
      if (faults.default) { c.a.attrs.greeting = 'a default of the first start'; faults.default = false; }
    },
  };
  const versions = {
    active: async (c) => new Map(Object.entries(c.a.runs).sort()),
    ready: async (c, l) => l.data.project_version_id in c.a.lib,
    known: async () => {},
    load: async (c, { idn, files }) => {
      version += 1; const code = (files.get('flow.nsl') || off).toString(); loaded.push(`${idn}: ${code}`);
      c.a.lib[`v${version}`] = { p: idn, code }; if (!(idn in c.a.projects)) c.a.drafts[idn] = code;
      return local(`v${version}`);
    },
    activate: async (c, idn, l) => {
      if (faults.activate > 0) { faults.activate -= 1; throw new Error('not now'); }
      writes.push(`activate ${idn}`); c.a.runs[idn] = l; c.a.projects[idn] = c.a.lib[l.data.project_version_id].code; delete c.a.drafts[idn];
      if (faults.default) { c.a.attrs.greeting = 'a default of the first start'; faults.default = false; }
    },
  };
  const know = {
    agents: async () => new Map([['Agent', 'p1']]),
    articles: async (c) => c.a.know,
    add: async (c, id, list) => { writes.push(`articles +${list.length}`); version += 1; c.a.know = [...c.a.know, ...list.map((t, i) => ({ ...t, topic_id: `n${version}-${i}` }))]; },
    remove: async (c, id) => { writes.push('article -'); c.a.know = c.a.know.filter((t) => t.topic_id !== id); },
  };
  const install = async (c) => { writes.push('install'); if (!faults.install) c.a.attrs.project_attributes_private_dynamic_cv2_install_report = JSON.stringify({ ran: new Date(clock).toISOString(), installed: true }); if (faults.leftover) c.a.attrs.project_attributes_private_dynamic_greeting = 'built for the old one'; };
  const client = async (idn) => ({
    a: acc[idn],
    get: async () => ({ data: { items: sessions } }),
    post: async (url, list) => { if (faults.connector > 0) { faults.connector -= 1; throw Object.assign(new Error('boom'), { response: { status: 500 } }); } writes.push('connector'); acc[idn].voice = Object.fromEntries(list.map((s) => [s.idn, s.value])); },
    delete: async (url) => { writes.push('remove'); delete acc[idn].attrs[url.split('/').pop()]; },
  });
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'move-')), said = [];
  const run = promote({ api, archive, createZip, yaml, client, home, versions, know, install, links: async (c) => new Map(Object.entries(c.a.runs).map(([p, l]) => [p, l.data.project_version_id])), now: () => new Date(clock), sleep: async (ms) => { clock += ms; if (faults.hangup) { sessions.length = 0; } }, log: (m) => said.push(m), who: { computer: 'desk', user: 'u' } });
  const M = { source: 'STG1', target: 'PRD1', replace: [['STG1', 'PRD1']], source_marks: ['STG1', '555-0100'], keep: ['number'], set: { mode: 'False' }, remove: ['old_.*'], knowledge: 'staging', drop_projects: ['legacy'], recomputed: ['.*_private_dynamic_.*'], connectors: { own_settings: ['.*phone_number.*'] } };
  const file = path.join(home, 'm.json'), put = (m) => fs.writeFileSync(file, JSON.stringify(m)); put(M);
  const yes = ['--confirm', 'PRD1', '--allow-live', 'the owner, today'], row = ['--row', 'https://docs.google.com/spreadsheets/d/x/edit#gid=2&range=A9:D9'];
  return { loaded, off, S, P, M, put, file, run, writes, said, faults, sessions, home, yes, row, tick: (min) => { clock += min * 60e3; }, go: (...a) => run([a[0], file, ...a.slice(1)]) };
}
const copyFile = (w) => { const d = path.join(w.home, '.newo/deploys/PRD1/promote'); return path.join(d, fs.readdirSync(d).find((n) => n.startsWith('PROD_'))); };
const ready = async () => { const w = world(); await w.go('plan'); await w.go('prepare', ...w.yes); await w.go('backup', '--by', 'Ann'); return w; };
const facts_ = (w) => w.P.know.map((t) => t.topic_summary).sort();
const whole = (w) => ['switch', ...w.yes, ...w.row, '--whole'];
const sort = (o) => Object.fromEntries(Object.entries(o).sort());

test('the whole way: plan, copy, switch, and back', async () => {
  const w = await ready();
  const before = JSON.stringify([w.P.attrs, w.P.projects, w.P.voice]), facts = facts_(w);
  w.faults.default = true;
  assert.equal(await w.go('switch', ...w.yes, ...w.row), true);
  assert.ok(!w.writes.includes('import'));
  assert.deepEqual(w.P.projects, { core: 'new code', booking: 'b', legacy: w.off });
  assert.ok(w.writes.indexOf('set greeting') < w.writes.findIndex((x) => x.startsWith('activate')), 'the settings come first');
  assert.equal(w.P.attrs.greeting, 'Hi from PRD1');
  assert.equal(w.P.attrs.number, '555-0199');
  assert.equal(w.P.attrs.mode, 'False');
  assert.ok(!('old_switch' in w.P.attrs));
  assert.equal(w.P.attrs.flag, ' ', 'a setting of one space is created too');
  assert.deepEqual(w.P.voice, { phone_number: '555-0199', model: 'new' });
  assert.deepEqual(facts_(w), ['tested facts', 'yes']);
  const at = (x) => w.writes.findIndex((y) => y.startsWith(x));
  assert.ok(at('articles +1') < at('activate') && at('activate') < at('article -'), 'new articles before, old ones go after');
  assert.equal(await w.go('verify'), true);
  assert.equal(await w.run(['rollback', 'PRD1', ...w.yes]), true);
  assert.ok(!w.writes.includes('import'));
  const [a, projects, ...rest] = JSON.parse(before);
  assert.deepEqual([sort(w.P.attrs), sort(w.P.projects), w.P.voice], [sort(a), sort({ ...projects, booking: w.off }), ...rest]);
  assert.deepEqual(facts_(w), facts);
  assert.ok(w.said.some((l) => /Production copy: PROD_PRD1_.*"desk" of Ann/.test(l)));
  assert.ok(w.said.some((l) => /Production updated: .*Way back: PROD_PRD1_/.test(l)));
});

test('the texts that the agent builds come ahead, and a leftover of the earlier agent is a problem', async () => {
  const w = await ready();
  assert.equal(await w.go('switch', ...w.yes, ...w.row), true);
  const at = (x) => w.writes.findIndex((y) => y.startsWith(x));
  assert.ok(at('set project_attributes_private_dynamic_greeting') >= 0 && at('set project_attributes_private_dynamic_greeting') < at('activate') && at('activate') < at('install'));
  assert.equal(w.P.attrs.project_attributes_private_dynamic_greeting, 'built for the new one');
  assert.ok(w.said.some((l) => /written anew by the agent since its start: project_attributes_private_dynamic_cv2_install_report$/.test(l)));
  const x = await ready(); x.faults.leftover = true;
  assert.equal(await x.go('switch', ...x.yes, ...x.row), false);
  assert.ok(x.said.some((l) => /dynamic_greeting still has the value of the earlier agent/.test(l)));
  const z = await ready(); z.faults.install = true;
  assert.equal(await z.go('switch', ...z.yes, ...z.row), false);
  assert.ok(z.said.some((l) => /NOT built anew/.test(l)));
});
test('the text about the business keeps the facts of production', async () => {
  const ABOUT = 'project_attributes_private_dynamic_business_context', text = (phone, menu) => `# **Base information**\n- **Business phone number:** ${phone}\n- **Menu:** ${menu}`;
  const make = (phone, extra = {}) => {
    const w = world();
    w.S.attrs[ABOUT] = text(phone || 'null', 'tested'); w.S.attrs[`${ABOUT}_sources`] = `{"project_business_country": "US", "project_business_public_phone": ${JSON.stringify(phone)}}`;
    w.P.attrs[ABOUT] = text('555-0199', 'old'); w.S.attrs.project_business_public_phone = phone; w.P.attrs.project_business_public_phone = '555-0199';
    w.put({ ...w.M, keep: [...w.M.keep, 'project_business_public_phone'], ...extra });
    return w;
  };
  for (const phone of ['', '555-0142']) {
    const w = make(phone);
    assert.equal(await w.go('plan'), true);
    assert.ok(w.said.some((l) => /own facts in the text about the business: project_business_public_phone$/.test(l)));
    await w.go('prepare', ...w.yes); await w.go('backup', '--by', 'Ann');
    assert.equal(await w.go('switch', ...w.yes, ...w.row), true);
    assert.equal(w.P.attrs[ABOUT], text('555-0199', 'tested'));
    assert.deepEqual(JSON.parse(w.P.attrs[`${ABOUT}_sources`]), { project_business_country: 'US', project_business_public_phone: '555-0199' });
  }
  const own = make(''); own.S.attrs[ABOUT] = '# Our own words, without a number';
  assert.equal(await own.go('plan'), false);
  assert.ok(own.said.some((l) => /project_business_public_phone: production has its own value/.test(l)));
});
test('the plan names a switch that production keeps the other way', async () => {
  const w = world(); w.S.attrs.mail = 'True'; w.P.attrs.mail = 'False'; w.put({ ...w.M, keep: [...w.M.keep, 'mail'] });
  assert.equal(await w.go('plan'), true);
  assert.ok(w.said.some((l) => /LOOK: switches that production keeps.*: mail\. /.test(l)));
});
test('every step prints the next command with all its flags', async () => {
  const w = await ready(), line = (mode) => w.said.find((l) => l.startsWith('Next: ') && l.includes(` ${mode} `)) || '';
  assert.match(line('prepare'), /m\.json --allow-live "/); assert.match(line('backup'), /--by "/);
  assert.match(line('switch'), /--confirm PRD1 --allow-live ".*" --row ".*" --wait 30$/);
});
test('prepare changes nothing that runs', async () => {
  const w = world(), before = JSON.stringify([w.P.attrs, w.P.projects, w.P.runs, w.P.voice]);
  await w.go('plan');
  await assert.rejects(w.go('prepare'), /allow-live/);
  await w.go('prepare', ...w.yes);
  assert.equal(JSON.stringify([w.P.attrs, w.P.projects, w.P.runs, w.P.voice]), before);
  assert.deepEqual(w.writes, []);
  assert.deepEqual(w.loaded, ['booking: b', 'core: new code', `legacy: ${w.off}`, `booking: ${w.off}`]);
});
test('no switch before the code is loaded, or when somebody took it away', async () => {
  const w = world(); await w.go('plan'); await w.go('backup', '--by', 'Ann');
  await assert.rejects(w.go('switch', ...w.yes, ...w.row), /not loaded yet; run prepare/);
  await w.go('prepare', ...w.yes);
  const id = Object.keys(w.P.lib).find((k) => w.P.lib[k].code === 'new code'); const kept = w.P.lib[id]; delete w.P.lib[id];
  await assert.rejects(w.go('switch', ...w.yes, ...w.row), /run prepare again/);
  assert.deepEqual(w.writes, []);
  w.P.lib[id] = kept;
  assert.equal(await w.go('switch', ...w.yes, ...w.row), true, 'a copy made before prepare is good: prepare changed nothing that runs');
});
test('the knowledge of production stays when the manifest says so', async () => {
  const w = world(); w.put({ ...w.M, knowledge: 'production' });
  await w.go('plan'); await w.go('prepare', ...w.yes); await w.go('backup', '--by', 'Ann');
  assert.equal(await w.go('switch', ...w.yes, ...w.row), true);
  assert.deepEqual(facts_(w), ['old facts', 'yes']);
});
test('very much changed knowledge needs the whole import, and comes back with the copy', async () => {
  const w = world(); w.P.know = Array.from({ length: 61 }, (x, i) => ({ topic_id: `m${i}`, topic_name: `T${i}`, topic_summary: 'old', topic_facts: [] }));
  await w.go('plan'); await w.go('backup', '--by', 'Ann');
  await assert.rejects(w.go('prepare', ...w.yes), /61 articles .*--whole/);
  await assert.rejects(w.go('switch', ...w.yes, ...w.row), /--whole/);
  assert.deepEqual(w.writes, []);
  assert.equal(await w.go(...whole(w)), true);
  assert.deepEqual([facts_(w), w.P.projects], [['tested facts', 'yes'], { core: 'new code', booking: 'b' }]);
  assert.equal(await w.run(['rollback', 'PRD1', ...w.yes]), true);
  assert.deepEqual([w.P.know.length, w.P.projects.core, w.P.projects.legacy], [61, 'old code', 'l']);
});
test('a deleted version or project comes back from the zip, without what was only loaded', async () => {
  const w = await ready();
  await w.go('switch', ...w.yes, ...w.row);
  for (const [k, v] of Object.entries(w.P.lib)) if (v.code === 'old code') delete w.P.lib[k];
  assert.equal(await w.run(['rollback', 'PRD1', ...w.yes]), true);
  assert.ok(w.writes.includes('import'));
  assert.deepEqual(sort(w.P.projects), { core: 'old code', legacy: 'l' });
});
test('a version that cannot be activated brings the earlier agent back', async () => {
  const w = await ready(); w.faults.activate = 9;
  await assert.rejects(w.go('switch', ...w.yes, ...w.row), /production is back as it was before/);
  assert.equal(w.P.projects.core, 'old code');
  assert.equal(w.P.attrs.greeting, 'Hello');
});

for (const [name, change, why] of [
  ['there is none', (w) => fs.rmSync(path.join(path.dirname(copyFile(w)), 'copy.json')), /run `backup` first/],
  ['the file is gone', (w) => fs.rmSync(copyFile(w)), /is gone/],
  ['the file was touched', (w) => fs.appendFileSync(copyFile(w), 'x'), /was changed/],
  ['it is old', (w) => w.tick(61), /older than 60 minutes/],
  ['production changed after it', (w) => { w.P.attrs.greeting = 'edited'; }, /changed after the copy/],
  ['a connector changed after it', (w) => { w.P.voice.model = 'other'; }, /changed after the copy/],
  ['an article changed after it', (w) => { w.P.know[0].topic_summary = 'edited'; }, /changed after the copy/],
  ['a webhook changed after it', (w) => { w.P.hooks = []; }, /changed after the copy/],
  ['it is not in the Flight Book', (w) => { w.row = []; }, /pass --row/],
]) {
  test(`no copy, no update: ${name}`, async () => {
    const w = await ready(); change(w);
    await assert.rejects(w.go('switch', ...w.yes, ...w.row), (e) => /NO COPY, NO UPDATE/.test(e.message) && why.test(e.message));
    assert.deepEqual(w.writes, []);
  });
}

test('a write that fails twice brings the copy back by itself', async () => {
  const w = await ready(); w.faults.connector = 2;
  await assert.rejects(w.go('switch', ...w.yes, ...w.row), /production is back as it was before/);
  assert.equal(w.P.projects.core, 'old code');
  assert.equal(w.P.attrs.old_switch, '1');
  assert.equal(w.P.voice.model, 'old');
});
test('a write that fails once is repeated', async () => {
  const w = await ready(); w.faults.connector = 1;
  assert.equal(await w.go('switch', ...w.yes, ...w.row), true);
});
test('nothing is written while somebody is on the line; --wait waits', async () => {
  const w = await ready(); w.sessions.push({ created_at: 'x', connector_channel: 'voice' });
  await assert.rejects(w.go('switch', ...w.yes, ...w.row), /somebody is on the line/);
  assert.deepEqual(w.writes, []);
  w.faults.hangup = true;
  assert.equal(await w.go('switch', ...w.yes, ...w.row, '--wait', '5'), true);
});
test('an unknown form of the session list stops it', async () => {
  const w = await ready(); w.sessions.push({ id: 1 });
  await assert.rejects(w.go('switch', ...w.yes, ...w.row), /unknown form/);
  assert.deepEqual(w.writes, []);
});
test('staging goes on after the plan: the frozen agent is installed', async () => {
  const w = await ready(); w.S.projects.core = 'untested'; w.S.attrs.greeting = 'untested';
  await w.go('switch', ...w.yes, ...w.row);
  assert.equal(w.P.projects.core, 'new code');
});
test('the switch needs the yes, the right account and the same manifest', async () => {
  const w = await ready();
  await assert.rejects(w.go('switch', '--confirm', 'PRD1', ...w.row), /allow-live/);
  await assert.rejects(w.go('switch', '--confirm', 'STG1', '--allow-live', 'x', ...w.row), /--confirm PRD1/);
  w.put({ ...w.M, set: { mode: 'True' } });
  await assert.rejects(w.go('switch', ...w.yes, ...w.row), /manifest was changed/);
  assert.deepEqual(w.writes, []);
});
test('the plan stops at what nobody decided', async () => {
  const w = world();
  w.S.hooks = [{ idn: 'orders', url: 'https://example.com/b' }]; w.P.attrs.stray = '1';
  w.put({ ...w.M, knowledge: undefined, drop_projects: [] });
  assert.equal(await w.go('plan'), false);
  const text = w.said.join('\n');
  for (const x of ['stray: exists only', 'project legacy: exists only', 'knowledge of Agent differs', 'webhook outgoing/orders']) assert.ok(text.includes(x), x);
});
test('a hidden value means no copy', async () => {
  const w = world(); w.P.voice.api_key = '***';
  await assert.rejects(w.go('backup', '--by', 'Ann'), /no full copy/);
  await assert.rejects(w.go('backup'), /--by/);
});
test('a copy of another account or a damaged one is not brought back', async () => {
  const w = await ready(), f = copyFile(w);
  await assert.rejects(w.run(['rollback', 'STG1', '--confirm', 'STG1', '--allow-live', 'x', '--file', f]), /another account/);
  const b = fs.readFileSync(f); b[60] ^= 0xff; fs.writeFileSync(f, b);
  await assert.rejects(w.run(['rollback', 'PRD1', ...w.yes, '--file', f]));
  assert.deepEqual(w.writes, []);
});
test('an error of the platform is told without its request', () => {
  assert.equal(line({ response: { status: 405 }, config: { method: 'put', url: '/x', headers: { Authorization: 'Bearer secret' } } }), 'FAILED: 405 PUT /x');
});
