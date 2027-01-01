#!/usr/bin/env node
/* Carry a tested agent from its staging account to its production account in one step.

     node promote_agent.mjs plan     <manifest.json>                       reads both accounts, builds the image, writes nothing
     node promote_agent.mjs apply    <manifest.json> --confirm <TARGET> [--allow-live "<who said yes, when>"]
     node promote_agent.mjs resume   <manifest.json> --confirm <TARGET> [--allow-live "..."] [--only <integration/connector>]
                                                                           the import is done: writes the connectors again and compares
     node promote_agent.mjs same     <manifest.json> --confirm <TARGET> [--allow-live "..."] --only <integration/connector>
                                                                           writes the present values of one connector back: proves the write without a change
     node promote_agent.mjs verify   <manifest.json>                       reads the target and compares it with the image
     node promote_agent.mjs rollback <manifest.json> --confirm <TARGET> [--allow-live "..."]

   Every setting falls into exactly one class; a setting without a class stops the plan:
     keep    the target's own value stays (its number, contacts, keys, reports, subscription data);
     set     a fixed go-live value, or "@<idn>" = the target's own value of another setting;
     skip    belongs to the staging account only and is not carried over;
     remove  the target's leftover of the old agent that the new one would read (saved in the backup);
     leave   the target's leftover that nothing reads; not touched;
     copy    everything else of the source: the agent itself. Texts in it that name the source are replaced (manifest.replace).
   Projects: one that only the target has stops the plan until drop_projects names it.
   Connectors: the source's behaviour settings, the target's own numbers, keys and addresses. Nothing is deleted there.
   Nothing touches the phone line: no number is bought, moved or re-pointed.
   Values are never printed. All files go to ~/.newo/deploys/<TARGET>/promote, mode 600. Sign-in: `newo login`. */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';

const CLI = fs.realpathSync(execFileSync('which', ['newo'], { encoding: 'utf8' }).trim());
const DIST = path.dirname(CLI);
const yaml = createRequire(CLI)('js-yaml');
const env = await import(path.join(DIST, 'env.js'));
if (env.initializeEnvironment) env.initializeEnvironment();
const api = await import(path.join(DIST, 'api.js'));
const { getValidAccessToken } = await import(path.join(DIST, 'auth.js'));
const { exportCustomerArchive, importCustomerArchive } = await import(path.join(DIST, 'designer-v2/customer-archive.js'));
const { createZip } = await import(path.join(DIST, 'zip.js'));

process.umask(0o077);
const fail = (e) => { console.error(`FAILED: ${e?.response ? `${e.response.status} ${str(e.config?.method).toUpperCase()} ${e.config?.url}` : e?.message || e}`); process.exit(3); };
process.on('uncaughtException', fail).on('unhandledRejection', fail);
const [, , mode, manifestPath, ...rest] = process.argv;
const flag = (n) => { const i = rest.indexOf(n); return i < 0 ? '' : rest[i + 1] || ''; };
const M = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const OUT = path.join(os.homedir(), '.newo/deploys', M.target, 'promote');
fs.mkdirSync(OUT, { recursive: true });
const file = (n) => path.join(OUT, n);
const save = (n, d) => { fs.writeFileSync(file(n), d, { mode: 0o600 }); return file(n); };
var str = (v) => (v === null || v === undefined ? '' : String(v));
const blank = (v) => str(v).trim() === '';
const sha = (s) => crypto.createHash('sha256').update(s).digest('hex').slice(0, 16);
const stop = (m) => { console.error(`STOPPED: ${m}`); process.exit(2); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const rx = (list) => (list || []).map((p) => new RegExp(`^(?:${p})$`));
const hit = (list, k) => list.some((r) => r.test(k));
const client = async (idn) => api.makeClient(false, await getValidAccessToken({ idn }), { idn });

function unzip(buf) {
  const dir = fs.mkdtempSync(path.join(OUT, '.x-'));
  const z = path.join(dir, 'a.zip');
  fs.writeFileSync(z, buf);
  execFileSync('unzip', ['-q', z, '-d', path.join(dir, 'f')]);
  const files = new Map();
  const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).forEach((e) => {
    const p = path.join(d, e.name);
    if (e.isDirectory()) walk(p); else files.set(path.relative(path.join(dir, 'f'), p), fs.readFileSync(p));
  });
  walk(path.join(dir, 'f'));
  fs.rmSync(dir, { recursive: true });
  return files;
}
const attrsOf = (files, idn) => yaml.load(files.get(`${idn}/attributes.yaml`).toString()).attributes;
const byIdn = (l) => new Map(l.map((a) => [a.idn, a]));

async function connectorsOf(c) {
  const out = new Map();
  for (const i of await api.listIntegrations(c)) {
    for (const x of await api.listConnectors(c, i.id)) out.set(`${i.idn}/${x.connector_idn}`, { ...x, integration_id: i.id, integration_idn: i.idn });
  }
  return out;
}
const settings = (c) => new Map((c.settings || []).map((s) => [s.idn, s.value]));

const KEEP = rx(M.keep), SKIP = rx(M.skip), REMOVE = rx(M.remove), LEAVE = rx(M.leave), RECOMPUTED = rx(M.recomputed);
const swap = (v) => (M.replace || []).reduce((t, [a, b]) => t.split(a).join(b), v);

function build(src, dst) {
  const S = byIdn(attrsOf(src, M.source)), T = byIdn(attrsOf(dst, M.target));
  const own = (v) => (typeof v === 'string' && v.startsWith('@') ? str(T.get(v.slice(1))?.value) : v);
  const cls = {}, rows = [], open = [];
  const put = (c, k) => (cls[c] ||= []).push(k);
  for (const k of new Set([...S.keys(), ...T.keys()])) {
    const s = S.get(k), t = T.get(k);
    if (M.set && k in M.set) {
      const v = own(M.set[k]);
      if (typeof M.set[k] === 'string' && M.set[k].startsWith('@') && blank(v)) open.push(`${k}: the target has no value in ${M.set[k].slice(1)}`);
      rows.push({ ...(s || t), value: String(v) }); put('set', k);
    } else if (hit(KEEP, k)) { if (t) rows.push(t); else open.push(`${k}: marked keep, but the target has no such setting`); put('keep', k); }
    else if (hit(SKIP, k)) put('skip', k);
    else if (s) {
      const v = s.value === null || s.value === undefined ? s.value : swap(str(s.value));
      for (const f of M.source_marks || []) if (str(v).includes(f)) open.push(`${k}: still names the source account`);
      rows.push({ ...s, value: v }); put(str(v) === str(t?.value) ? 'same' : 'copy', k);
    } else if (hit(REMOVE, k)) put('remove', k);
    else if (hit(LEAVE, k)) put('leave', k);
    else open.push(`${k}: exists only on the target and has no class`);
  }
  const files = [];
  const head = yaml.load(src.get('customer.yaml').toString());
  for (const p of head.projects) Object.assign(p, (M.projects || {})[p.idn] || {});
  files.push({ name: 'customer.yaml', data: Buffer.from(yaml.dump(head, { lineWidth: -1 })) });
  const projectFile = (n) => n.match(/^[^/]+\/([^/]+)\/project\.yaml$/);
  for (const [n, d] of src) {
    if (n === 'customer.yaml' || n === `${M.source}/attributes.yaml`) continue;
    let data = d;
    const m = projectFile(n);
    if (m && (M.projects || {})[m[1]]) data = Buffer.from(yaml.dump({ ...yaml.load(d.toString()), ...M.projects[m[1]] }, { lineWidth: -1 }));
    if (/\/akb\//.test(n) && dst.has(n.replace(M.source, M.target))) data = dst.get(n.replace(M.source, M.target));
    files.push({ name: n.replace(M.source, M.target), data });
  }
  rows.sort((a, b) => (a.idn < b.idn ? -1 : 1));
  files.push({ name: `${M.target}/attributes.yaml`, data: Buffer.from(yaml.dump({ attributes: rows }, { lineWidth: -1 })) });
  files.sort((a, b) => (a.name < b.name ? -1 : 1));
  return { files, cls, open, rows };
}

function connectorPlan(S, T) {
  const C = M.connectors, plan = [], open = [];
  const own = rx(C.own_settings), same = rx(C.target_only), skip = rx(C.skip);
  for (const [k, s] of S) {
    const t = T.get(k), forced = (C.set || {})[k] || {};
    if (hit(skip, k)) { plan.push({ k, act: 'skip' }); continue; }
    if (t && hit(same, k)) { plan.push({ k, act: 'own' }); continue; }
    const a = settings(s), b = t ? settings(t) : new Map();
    const next = new Map(b), changed = [];
    for (const [n, v] of a) if (!t || !hit(own, n)) next.set(n, typeof v === 'string' ? swap(v) : v);
    for (const [n, v] of Object.entries(forced)) next.set(n, v);
    for (const [n, v] of next) {
      if (str(v) !== str(b.get(n))) changed.push(n);
      if (!t && hit(own, n) && !blank(v) && !(n in forced)) open.push(`${k}: a new connector would carry the source's own ${n}`);
      for (const f of M.source_marks || []) if (str(v).includes(f)) open.push(`${k}.${n}: still names the source account`);
    }
    plan.push({ k, act: !t ? 'create' : changed.length ? 'update' : 'same', changed, title: (C.titles || {})[k] || (t || s).title, settings: [...next].map(([idn, value]) => ({ idn, value })), status: t?.status || 'running' });
  }
  for (const k of T.keys()) if (!S.has(k)) plan.push({ k, act: hit(rx(C.leave), k) ? 'leave' : 'open' });
  plan.filter((p) => p.act === 'open').forEach((p) => open.push(`connector ${p.k}: exists only on the target and has no class`));
  return { plan, open };
}

// what must not change between plan and apply: every setting of the target that the accounts do not write by themselves
const fingerprint = (files) => sha(JSON.stringify(attrsOf(files, M.target).filter((a) => !/_private_/.test(a.idn)).map((a) => [a.idn, str(a.value)])));
const read = async () => {
  const [cs, ct] = await Promise.all([client(M.source), client(M.target)]);
  const [zs, zt, ks, kt] = await Promise.all([exportCustomerArchive(cs), exportCustomerArchive(ct), connectorsOf(cs), connectorsOf(ct)]);
  return { cs, ct, zs: Buffer.from(zs), zt: Buffer.from(zt), ks, kt };
};

async function plan(quiet = false) {
  const r = await read();
  const dst = unzip(r.zt);
  const b = build(unzip(r.zs), dst), c = connectorPlan(r.ks, r.kt);
  const zip = createZip(b.files);
  const coming = yaml.load(b.files.find((f) => f.name === 'customer.yaml').data.toString()).projects.map((p) => p.idn);
  const lost = yaml.load(dst.get('customer.yaml').toString()).projects.map((p) => p.idn)
    .filter((p) => !coming.includes(p) && !(M.drop_projects || []).includes(p))
    .map((p) => `project ${p}: exists only on the target, the move would take it away with its knowledge; name it in drop_projects when that is right`);
  const open = [...b.open, ...c.open, ...lost];
  const info = { at: new Date().toISOString(), image: sha(Buffer.concat(b.files.map((f) => f.data))), target: fingerprint(dst), classes: b.cls, connectors: c.plan.map(({ k, act, changed }) => ({ k, act, changed })), open };
  save('image.zip', zip);
  save('plan.json', JSON.stringify(info, null, 1));
  if (!quiet || open.length) {
    console.log(`${M.source} -> ${M.target}   image ${info.image}`);
    for (const n of ['copy', 'same', 'keep', 'set', 'skip', 'remove', 'leave']) console.log(`  settings ${n.padEnd(7)}${(b.cls[n] || []).length}`);
    console.log(`  projects        ${yaml.load(b.files.find((f) => f.name === 'customer.yaml').data.toString()).projects.map((p) => p.idn).join(', ')}`);
    for (const p of c.plan) if (p.act !== 'same') console.log(`  connector ${p.act.padEnd(7)}${p.k}${p.changed?.length ? ` (${p.changed.length} settings)` : ''}`);
    console.log(open.length ? `OPEN, ${open.length}:\n  ${open.join('\n  ')}` : 'Nothing open: the plan is complete.');
    console.log(`Names of every setting by class: ${file('plan.json')}`);
  }
  return { ...r, b, c, zip, info };
}

function guard() {
  if (flag('--confirm') !== M.target) stop(`pass --confirm ${M.target}`);
  if (M.live && blank(flag('--allow-live'))) stop(`${M.target} takes real calls: pass --allow-live "<who said yes, when>"`);
}
async function quiet(c) {
  const from = new Date(Date.now() - 2 * 3600e3).toISOString();
  const r = await c.get('/api/v1/bff/sessions', { params: { page: 1, per: 200, from_datetime: from } });
  const list = r.data.items || r.data.sessions;
  if (!Array.isArray(list) || list.some((x) => !x.created_at || !x.connector_channel)) stop('the list of sessions has an unknown form: nobody knows if the line is free; nothing was changed');
  const open = list.filter((x) => !x.ended_at && !/text|technical/.test(x.connector_channel));
  if (open.length) stop('somebody is on the line; nothing was changed. Try again in a few minutes.');
}
// The platform replaces the whole list: a setting left out falls back to its default, the phone number too. So: always the full list, then read back.
async function putSettings(c, t, next) {
  const want = new Map(t.settings.map((s) => [s.idn, s.value]));
  for (const s of next) want.set(s.idn, s.value);
  const key = `${t.integration_idn}/${t.connector_idn}`;
  if ([...want.values()].some((v) => v === '***')) stop(`${key}: a value came masked; its settings were not written`);
  const send = (skip) => c.post(`/api/v1/integrations/connectors/${t.id}/settings`, [...want].filter(([k]) => !skip.includes(k)).map(([idn, value]) => ({ idn, value })));
  const reason = (e) => { const d = e.response?.data; return str(d?.reason ?? d?.detail?.reason ?? d?.detail?.[0]?.msg); };
  const refused = (e) => stop(`${key}: the settings were refused (${e.response?.status || e.code}) ${reason(e).slice(0, 300)}`);
  try { await send([]); } catch (e) {
    // settings the platform no longer describes cannot be sent; leave out exactly the named ones, none that is to change
    const old = e.response?.status === 400 ? (reason(e).match(/idns - (.+) not found/)?.[1] || '').split(',').map((x) => x.trim()).filter(Boolean) : [];
    if (!old.length) refused(e);
    const lost = old.filter((k) => str(want.get(k)) !== str(t.settings.find((x) => x.idn === k)?.value));
    if (lost.length) stop(`${key}: the platform does not take ${lost.join(', ')}`);
    console.log(`  not sent, unknown to the platform: ${old.join(', ')}`);
    try { await send(old); } catch (e2) { refused(e2); }
  }
  const now = settings((await connectorsOf(c)).get(key));
  const off = [...want].filter(([k, v]) => str(now.get(k)) !== str(v)).map(([k]) => k);
  if (off.length) console.log(`  NOT AS SENT ${key}: ${off.join(', ')}`);
  return off;
}
async function writeConnectors(c, list, T) {
  for (const p of list) {
    if (p.act === 'create') {
      const integ = (await api.listIntegrations(c)).find((i) => i.idn === p.k.split('/')[0]);
      await api.createConnector(c, integ.id, { title: p.title, connector_idn: p.k.split('/')[1], integration_idn: integ.idn, settings: p.settings });
      const made = (await connectorsOf(c)).get(p.k);
      if (made.status !== 'running') await c.post(`/api/v1/integrations/connectors/${made.id}/run`, {});
      console.log(`  connector created  ${p.k}`);
    } else if (p.act === 'update') {
      const t = T.get(p.k);
      await putSettings(c, t, p.settings);
      console.log(`  connector updated  ${p.k}`);
    }
  }
}
async function upload(c, zip) {
  try { await importCustomerArchive(c, zip); } catch (e) {
    console.log(`  the import answered ${e.response?.status || e.code || e.message}; it may still finish on the server, checking`);
  }
}
async function settle(c, want, idn) {
  for (let i = 0; i < 40; i += 1) {
    await sleep(15000);
    const now = (await api.listProjects(c)).map((p) => p.idn).sort().join(',');
    if (now === want) { await sleep(60000); return; }
  }
  stop(`the projects of ${idn} are not the expected ones after 10 minutes; run verify, then rollback`);
}
async function removeSettings(c, names) {
  const list = (await api.getCustomerAttributes(c, true)).attributes.filter((a) => names.includes(a.idn));
  for (const a of list) await c.delete(`/api/v1/customer/attributes/${a.id}`);
  console.log(`  leftovers removed  ${list.length}`);
}

async function verify(p) {
  const r = p || await plan(true);
  const ct = r.ct, now = unzip(Buffer.from(await exportCustomerArchive(ct)));
  const image = unzip(fs.readFileSync(file('applied.zip')));
  const A = byIdn(attrsOf(now, M.target)), I = byIdn(attrsOf(image, M.target)), bad = [];
  let equal = 0;
  for (const [k, a] of I) {
    if (str(A.get(k)?.value) === str(a.value)) { equal += 1; continue; }
    if (!hit(RECOMPUTED, k)) bad.push(`setting ${k} differs from the image`);
  }
  for (const k of A.keys()) if (hit(REMOVE, k) && !I.has(k)) bad.push(`leftover ${k} is back`);
  for (const [k, a] of A) for (const f of M.source_marks || []) if (str(a.value).includes(f)) bad.push(`setting ${k} names the source account`);
  const projects = (f) => yaml.load(f.get('customer.yaml').toString()).projects.map((x) => `${x.idn}:${x.version.source === 'local' ? x.version.project_version_key : `${x.version.registry_idn}/${x.version.module_idn}`}:${x.is_auto_update_enabled}`).sort();
  const want = projects(image), have = projects(now);
  want.filter((x) => !have.includes(x)).forEach((x) => bad.push(`project ${x.split(':')[0]} is not as in the image`));
  have.filter((x) => !want.includes(x) && !want.some((w) => w.split(':')[0] === x.split(':')[0])).forEach((x) => bad.push(`project ${x.split(':')[0]} is left over`));
  const K = await connectorsOf(ct);
  for (const c of JSON.parse(fs.readFileSync(file('applied_connectors.json')))) {
    const t = K.get(c.k);
    if (!['create', 'update', 'same'].includes(c.act)) continue;
    if (!t) { bad.push(`connector ${c.k} is missing`); continue; }
    if (t.status !== 'running') bad.push(`connector ${c.k} is ${t.status}`);
    const s = settings(t);
    for (const x of c.settings) if (str(s.get(x.idn)) !== str(x.value) && !hit(rx(M.connectors.recomputed), `${c.k}.${x.idn}`)) bad.push(`connector ${c.k}: ${x.idn} differs`);
  }
  const rep = str(A.get('project_attributes_private_dynamic_cv2_install_report')?.value);
  if (!/["']?installed["']?\s*:\s*(true|True)/.test(rep)) bad.push('the contract report does not say "installed"');
  console.log(`${equal} of ${I.size} settings equal to the image; projects ${have.length}; ${bad.length} problem(s)`);
  bad.forEach((x) => console.log(`  ${x}`));
  return bad.length === 0;
}

// the import is done, the connectors are not: write them and compare
async function resume() {
  guard();
  if (!fs.existsSync(file('applied.zip'))) stop('nothing was applied yet');
  const [cs, ct] = await Promise.all([client(M.source), client(M.target)]);
  await quiet(ct);
  const only = flag('--only'), [ks, kt] = await Promise.all([connectorsOf(cs), connectorsOf(ct)]);
  const c = connectorPlan(ks, kt);
  if (c.open.length) stop('the connector plan has open points');
  await writeConnectors(ct, c.plan.filter((p) => !only || p.k === only), kt);
  const ok = await verify({ ct });
  console.log(ok ? 'DONE: the target carries the image.' : 'NOT CLEAN: read the list above.');
  process.exit(ok ? 0 : 1);
}

async function apply() {
  guard();
  const before = fs.existsSync(file('plan.json')) ? JSON.parse(fs.readFileSync(file('plan.json'))) : stop('run plan first');
  const p = await plan(true);
  if (p.info.open.length) stop('the plan has open points');
  if (p.info.image !== before.image) stop('staging or production changed since the last plan; read the new plan, then apply again');
  if (p.info.target !== before.target) stop('the target changed since the last plan; read the new plan, then apply again');
  await quiet(p.ct);
  const stamp = new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-');
  save(`backup_${stamp}.zip`, p.zt);
  save(`backup_${stamp}_connectors.json`, JSON.stringify([...p.kt.values()]));
  save('last_backup.txt', stamp);
  save('applied.zip', p.zip);
  save('applied_connectors.json', JSON.stringify(p.c.plan));
  save('approval.txt', `${new Date().toISOString()} ${flag('--allow-live')}\n`);
  console.log(`Backup ${stamp} saved. Installing image ${p.info.image}.`);
  await writeConnectors(p.ct, p.c.plan.filter((x) => x.act === 'create'), p.kt);
  await upload(p.ct, p.zip);
  await settle(p.ct, yaml.load(unzip(p.zip).get('customer.yaml').toString()).projects.map((x) => x.idn).sort().join(','), M.target);
  await removeSettings(p.ct, p.b.cls.remove || []);
  await restore(p.ct, p.b.rows);
  await writeConnectors(p.ct, connectorPlan(p.ks, await connectorsOf(p.ct)).plan, await connectorsOf(p.ct));
  const ok = await verify(p);
  console.log(ok ? 'DONE: the target carries the image.' : 'NOT CLEAN: read the list above; way back: rollback.');
  process.exit(ok ? 0 : 1);
}
// the first start of the projects may write its own defaults over the image: put the image's values back
async function restore(c, rows) {
  const now = byIdn((await api.getCustomerAttributes(c, true)).attributes);
  let n = 0;
  for (const a of rows) {
    const t = now.get(a.idn);
    if (t && str(t.value) !== str(a.value) && !hit(RECOMPUTED, a.idn)) { await api.updateCustomerAttribute(c, { ...t, value: a.value }); n += 1; }
  }
  console.log(`  settings put back after the start of the projects  ${n}`);
}
async function rollback() {
  guard();
  const c = await client(M.target);
  await quiet(c);
  const stamp = fs.readFileSync(file('last_backup.txt'), 'utf8').trim(), zip = fs.readFileSync(file(`backup_${stamp}.zip`));
  const old = unzip(zip), rows = attrsOf(old, M.target), keep = new Set(rows.map((a) => a.idn));
  await upload(c, zip);
  await settle(c, yaml.load(old.get('customer.yaml').toString()).projects.map((x) => x.idn).sort().join(','), M.target);
  await removeSettings(c, (await api.getCustomerAttributes(c, true)).attributes.map((a) => a.idn).filter((k) => !keep.has(k)));
  await restore(c, rows);
  const was = new Map(JSON.parse(fs.readFileSync(file(`backup_${stamp}_connectors.json`))).map((x) => [`${x.integration_idn}/${x.connector_idn}`, x]));
  const now = await connectorsOf(c);
  for (const [k, x] of was) {
    const t = now.get(k);
    if (t && JSON.stringify([...settings(t)].sort()) !== JSON.stringify([...settings(x)].sort())) { await putSettings(c, t, x.settings); console.log(`  connector restored ${k}`); }
    if (!t) console.log(`  MISSING connector ${k}: create it by hand from the backup`);
  }
  for (const k of now.keys()) if (!was.has(k)) console.log(`  new connector left in place, the old agent does not use it: ${k}`);
  console.log(`Rolled back to ${stamp}.`);
}

if (mode === 'plan') process.exit((await plan()).info.open.length ? 1 : 0);
else if (mode === 'apply') await apply();
else if (mode === 'resume') await resume();
else if (mode === 'same') { guard(); const c = await client(M.target); await quiet(c); const t = (await connectorsOf(c)).get(flag('--only')); console.log('same values written back, differ after it:', (await putSettings(c, t, [])).length, 'of', t.settings.length); }
else if (mode === 'verify') process.exit((await verify()) ? 0 : 1);
else if (mode === 'rollback') await rollback();
else stop('plan | apply | resume | same | verify | rollback');
