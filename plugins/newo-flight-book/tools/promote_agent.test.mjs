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
  const S = { idn: 'STG1', attrs: { greeting: 'Hi from STG1', number: '555-0100', mode: 'True', project_attributes_private_dynamic_cv2_install_report: '{"installed": true}' }, projects: { core: 'new code', booking: 'b' }, know: 'tested facts', voice: { phone_number: '555-0100', model: 'new' }, hooks: [] };
  const P = { idn: 'PRD1', attrs: { greeting: 'Hello', number: '555-0199', mode: 'False', old_switch: '1' }, projects: { core: 'old code', legacy: 'l' }, know: 'old facts', voice: { phone_number: '555-0199', model: 'old' }, hooks: [{ idn: 'report', url: 'https://example.com/a' }] };
  const acc = { STG1: S, PRD1: P }, writes = [], faults = {}, sessions = []; let clock = Date.parse('2027-01-01T10:00:00Z'), version = 1;
  for (const a of Object.values(acc)) a.link = Object.fromEntries(Object.keys(a.projects).map((p) => [p, 0]));
  const out = (a) => createZip([
    { name: 'customer.yaml', data: Buffer.from(yaml.dump({ projects: Object.keys(a.projects).map((idn) => ({ idn, is_auto_update_enabled: false, version: { source: 'local' } })) })) },
    { name: `${a.idn}/attributes.yaml`, data: Buffer.from(yaml.dump({ attributes: Object.entries(a.attrs).map(([idn, value]) => ({ idn, value })) })) },
    { name: `${a.idn}/akb/Agent.yaml`, data: Buffer.from(a.know) },
    ...Object.entries(a.projects).map(([p, code]) => ({ name: `${a.idn}/${p}/flow.nsl`, data: Buffer.from(code) })),
  ]);
  const api = {
    listIntegrations: async () => [{ id: 'i1', idn: 'voice' }, { id: 'i2', idn: 'timer' }],
    listConnectors: async (c, i) => (i === 'i1' ? [{ id: 'v', connector_idn: 'line', title: 'Line', status: 'running', settings: Object.entries(c.a.voice).map(([idn, value]) => ({ idn, value })) }] : (c.a.timer ? [{ id: 't', connector_idn: 'bell', status: 'running', settings: [] }] : [])),
    createConnector: async (c, i, d) => { writes.push(`create ${d.connector_idn}`); c.a.timer = true; },
    listOutgoingWebhooks: async (c) => c.a.hooks, listIncomingWebhooks: async () => [],
    getCustomerAttributes: async (c) => ({ attributes: Object.entries(c.a.attrs).map(([idn, value]) => ({ id: idn, idn, value })) }),
    updateCustomerAttribute: async (c, a) => { writes.push(`set ${a.idn}`); c.a.attrs[a.idn] = a.value; },
  };
  const archive = {
    exportCustomerArchive: async (c) => out(c.a),
    importCustomerArchive: async (c, zip) => {
      writes.push('import');
      const f = unzip(zip), idn = c.a.idn;
      c.a.projects = Object.fromEntries(yaml.load(f.get('customer.yaml')).projects.map((p) => [p.idn, f.get(`${idn}/${p.idn}/flow.nsl`).toString()]));
      for (const a of yaml.load(f.get(`${idn}/attributes.yaml`)).attributes) c.a.attrs[a.idn] = a.value;
      c.a.know = f.get(`${idn}/akb/Agent.yaml`).toString();
      version += 1; c.a.link = Object.fromEntries(Object.keys(c.a.projects).map((p) => [p, version]));
      if (faults.default) { c.a.attrs.greeting = 'a default of the first start'; faults.default = false; }
    },
  };
  const client = async (idn) => ({
    a: acc[idn],
    get: async () => ({ data: { items: sessions } }),
    post: async (url, list) => { if (faults.connector > 0) { faults.connector -= 1; throw Object.assign(new Error('boom'), { response: { status: 500 } }); } writes.push('connector'); acc[idn].voice = Object.fromEntries(list.map((s) => [s.idn, s.value])); },
    delete: async (url) => { writes.push('remove'); delete acc[idn].attrs[url.split('/').pop()]; },
  });
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'move-')), said = [];
  const run = promote({ api, archive, createZip, yaml, client, home, links: async (c) => new Map(Object.entries(c.a.link)), now: () => new Date(clock), sleep: async (ms) => { clock += ms; if (faults.hangup) { sessions.length = 0; } }, log: (m) => said.push(m), who: { computer: 'desk', user: 'u' } });
  const M = { source: 'STG1', target: 'PRD1', replace: [['STG1', 'PRD1']], source_marks: ['STG1', '555-0100'], keep: ['number'], set: { mode: 'False' }, remove: ['old_.*'], knowledge: 'staging', drop_projects: ['legacy'], recomputed: [], connectors: { own_settings: ['.*phone_number.*'] } };
  const file = path.join(home, 'm.json'), put = (m) => fs.writeFileSync(file, JSON.stringify(m)); put(M);
  const yes = ['--confirm', 'PRD1', '--allow-live', 'the owner, today'], row = ['--row', 'https://docs.google.com/spreadsheets/d/x/edit#gid=2&range=A9:D9'];
  return { S, P, M, put, file, run, writes, said, faults, sessions, home, yes, row, tick: (min) => { clock += min * 60e3; }, go: (...a) => run([a[0], file, ...a.slice(1)]) };
}
const copyFile = (w) => { const d = path.join(w.home, '.newo/deploys/PRD1/promote'); return path.join(d, fs.readdirSync(d).find((n) => n.startsWith('PROD_'))); };
const ready = async () => { const w = world(); await w.go('plan'); await w.go('backup', '--by', 'Ann'); return w; };

test('the whole way: plan, copy, switch, and back', async () => {
  const w = await ready();
  const before = JSON.stringify([w.P.attrs, w.P.projects, w.P.know, w.P.voice]);
  w.faults.default = true;
  assert.equal(await w.go('switch', ...w.yes, ...w.row), true);
  assert.deepEqual(w.P.projects, { core: 'new code', booking: 'b' });
  assert.equal(w.P.attrs.greeting, 'Hi from PRD1');
  assert.equal(w.P.attrs.number, '555-0199');
  assert.equal(w.P.attrs.mode, 'False');
  assert.ok(!('old_switch' in w.P.attrs));
  assert.deepEqual(w.P.voice, { phone_number: '555-0199', model: 'new' });
  assert.equal(w.P.know, 'tested facts');
  assert.equal(await w.go('verify'), true);
  assert.equal(await w.run(['rollback', 'PRD1', ...w.yes]), true);
  const sort = (o) => Object.fromEntries(Object.entries(o).sort());
  const [a, ...rest] = JSON.parse(before);
  assert.deepEqual([sort(w.P.attrs), w.P.projects, w.P.know, w.P.voice], [sort(a), ...rest]);
  assert.ok(w.said.some((l) => /Production copy: PROD_PRD1_.*"desk" of Ann/.test(l)));
  assert.ok(w.said.some((l) => /Production updated: .*Way back: PROD_PRD1_/.test(l)));
});

for (const [name, change, why] of [
  ['there is none', (w) => fs.rmSync(path.join(path.dirname(copyFile(w)), 'copy.json')), /run `backup` first/],
  ['the file is gone', (w) => fs.rmSync(copyFile(w)), /is gone/],
  ['the file was touched', (w) => fs.appendFileSync(copyFile(w), 'x'), /was changed/],
  ['it is old', (w) => w.tick(61), /older than 60 minutes/],
  ['production changed after it', (w) => { w.P.attrs.greeting = 'edited'; }, /changed after the copy/],
  ['a connector changed after it', (w) => { w.P.voice.model = 'other'; }, /changed after the copy/],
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
