#!/usr/bin/env node
/* Carry a tested agent from its staging account to the production account, with a full copy of production first.

     node promote_agent.mjs plan     <manifest.json>             reads both accounts, freezes the tested agent, writes nothing
     node promote_agent.mjs prepare  <manifest.json> --allow-live "<who said yes, when>"
                                                                 loads the new versions of the projects into production; none of them runs yet
     node promote_agent.mjs backup   <manifest.json | IDN> --by "<person>"
                                                                 the full copy of production: one zip on this computer, opened again and compared
     node promote_agent.mjs switch   <manifest.json> --confirm <TARGET> --allow-live "<who said yes, when>" --row "<link to the copy's row in the Flight Book>"
                                     [--wait <minutes>]          waits for a free line, writes what differs, activates the loaded versions, checks;
                                                                 a failed write brings the earlier agent back by itself
     node promote_agent.mjs verify   <manifest.json>             compares production with what was installed
     node promote_agent.mjs rollback <manifest.json | IDN> --confirm <TARGET> --allow-live "..." [--file <zip>]
     node promote_agent.mjs copies   <manifest.json | IDN>       the copies on this computer

   NO COPY, NO UPDATE: `switch` refuses without a copy that is younger than an hour, has its checksum, shows production as it
   is now, and has a row in the Flight Book. The same copy is made before every other change of a production account.

   Two ways. The quick one: the code was loaded by `prepare`, so the switch writes only the settings and connectors that differ
   and the knowledge articles that differ, and activates the versions; the way back does the same with the earlier ones. The whole
   import of the account (`--whole`) is for what the quick one cannot do: very many changed articles, a project or a version that
   somebody deleted. The platform keeps the code of every version, but no setting, connector, webhook or article: for those, and
   for a deleted project, there is the copy.

   Every setting falls into exactly one class; a setting without a class stops the plan:
     keep    the target's own value stays (its number, contacts, keys, reports, subscription data);
     set     a fixed go-live value, or "@<idn>" = the target's own value of another setting;
     skip    belongs to the staging account only and is not carried over;
     remove  the target's leftover of the old agent that the new one would read (it is in the copy);
     leave   the target's leftover that nothing reads; not touched;
     copy    everything else of the source: the agent itself. Texts in it that name the source are replaced (manifest.replace).
   Projects: one that only the target has stops the plan until drop_projects names it. It is switched off by a version without
   flows, not deleted: a deleted project loses its history of versions.
   Knowledge that differs stops the plan until manifest.knowledge says "staging" or "production".
   Connectors: the source's behaviour settings, the target's own numbers, keys and addresses. Nothing is deleted there.
   Nothing touches the phone line: no number is bought, moved or re-pointed.
   Values are never printed. All files go to ~/.newo/deploys/<TARGET>/promote, mode 600. Needs Node.js and `newo login`. */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import zlib from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const COPY_MINUTES = 60;
export const ARTICLES = 60; // the platform takes articles away one by one, each in about two seconds
const OFF = 'switched off by the move to production';
const LINE = /text|technical/; // channels on which nobody hears the switch
class Stop extends Error {}
const stop = (m) => { throw new Stop(m); };
const str = (v) => (v === null || v === undefined ? '' : String(v));
const blank = (v) => str(v).trim() === '';
const hash = (s) => crypto.createHash('sha256').update(s).digest('hex');
const sha = (s) => hash(s).slice(0, 16);
const rx = (list) => (list || []).map((p) => new RegExp(`^(?:${p})$`));
const hit = (list, k) => list.some((r) => r.test(k));
const byIdn = (l) => new Map(l.map((a) => [a.idn, a]));
const settings = (c) => new Map((c.settings || []).map((s) => [s.idn, s.value]));
const own = (p) => !/^registry/.test(str(p.version?.source)) && !p.version?.registry_idn;
const sorted = (m) => JSON.stringify([...m].map(([k, v]) => [k, str(v)]).sort());

// ---- a zip, read without any program of the computer
export function unzip(buf) {
  const files = new Map();
  let end = buf.length - 22;
  while (end >= 0 && buf.readUInt32LE(end) !== 0x06054b50) end -= 1;
  if (end < 0) stop('the zip is broken: it has no end');
  let at = buf.readUInt32LE(end + 16);
  for (let n = buf.readUInt16LE(end + 10); n > 0; n -= 1) {
    if (buf.readUInt32LE(at) !== 0x02014b50) stop('the zip is broken: its list of files does not read');
    const how = buf.readUInt16LE(at + 10), crc = buf.readUInt32LE(at + 16), size = buf.readUInt32LE(at + 20);
    const a = buf.readUInt16LE(at + 28), b = buf.readUInt16LE(at + 30), c = buf.readUInt16LE(at + 32), from = buf.readUInt32LE(at + 42);
    const name = buf.subarray(at + 46, at + 46 + a).toString('utf8');
    const data = from + 30 + buf.readUInt16LE(from + 26) + buf.readUInt16LE(from + 28), raw = buf.subarray(data, data + size);
    if (!name.endsWith('/')) {
      const out = how === 0 ? Buffer.from(raw) : zlib.inflateRawSync(raw);
      if (zlib.crc32 && zlib.crc32(out) !== crc) stop(`the zip is broken: ${name}`);
      files.set(name, out);
    }
    at += 46 + a + b + c;
  }
  return files;
}

// at most `n` requests at a time, each repeated once
export async function pool(list, work, n = 10) {
  const todo = [...list];
  await Promise.all(Array.from({ length: Math.min(n, todo.length) }, async () => { while (todo.length) { const x = todo.shift(); try { await work(x); } catch { await work(x); } } }));
}

export default function promote({ api, archive, createZip, yaml, links, versions, know, install, client, home = os.homedir(), now = () => new Date(), sleep = (ms) => new Promise((r) => setTimeout(r, ms)), log = console.log, who = { computer: os.hostname(), user: os.userInfo().username } }) {
  // ---- files
  const dir = (idn) => { const d = path.join(home, '.newo/deploys', idn, 'promote'); fs.mkdirSync(d, { recursive: true, mode: 0o700 }); return d; };
  const save = (idn, n, d) => { const f = path.join(dir(idn), n); fs.writeFileSync(f, d, { mode: 0o600 }); return f; };
  const load = (idn, n) => { const f = path.join(dir(idn), n); return fs.existsSync(f) ? fs.readFileSync(f) : null; };
  const json = (idn, n) => { const d = load(idn, n); return d ? JSON.parse(d) : null; };

  // ---- an account
  const attrsOf = (files, idn) => yaml.load(files.get(`${idn}/attributes.yaml`).toString()).attributes;
  const projectsOf = (files) => yaml.load(files.get('customer.yaml').toString()).projects;
  const article = (t) => JSON.stringify([str(t.topic_name), str(t.topic_summary), (t.topic_facts || []).map(str), str(t.source), [...(t.labels || [])].map(str).sort(), Number(t.confidence ?? 100)]);
  const articlesOf = (files, idn) => new Map([...files].filter(([n]) => n.startsWith(`${idn}/akb/`)).map(([n, d]) => [path.basename(n, '.yaml'), yaml.load(d.toString()) || []]));
  const unlike = (want, have) => { const a = want.map(article), b = have.map(article); return { add: want.filter((t, i) => !b.includes(a[i])), del: have.filter((t, i) => !a.includes(b[i])) }; };
  const items = (r) => (Array.isArray(r) ? r : r.items || []);
  async function connectorsOf(c) {
    const out = new Map();
    const list = await api.listIntegrations(c);
    const all = await Promise.all(list.map(async (i) => (await api.listConnectors(c, i.id)).map((x) => [`${i.idn}/${x.connector_idn}`, { ...x, integration_id: i.id, integration_idn: i.idn }])));
    for (const [k, x] of all.flat()) out.set(k, x);
    return out;
  }
  const webhooksOf = async (c) => { const [o, i] = await Promise.all([api.listOutgoingWebhooks(c), api.listIncomingWebhooks(c)]); return { outgoing: items(o), incoming: items(i) }; };
  const readAll = async (c) => {
    const [zip, connectors, webhooks, runs] = await Promise.all([archive.exportCustomerArchive(c), connectorsOf(c), webhooksOf(c), versions.active(c)]);
    return { zip: Buffer.from(zip), connectors, webhooks, runs };
  };
  // a project that is loaded but not activated, or switched off, is no part of the running agent
  const running = (files, idn, runs) => projectsOf(files).filter((p) => (!runs || runs.has(p.idn)) && !str(files.get(`${idn}/${p.idn}/project.yaml`)).includes(OFF));
  // what must be the same in the copy and now: every setting that the account does not write by itself, the projects, the connectors, the webhooks
  const fingerprint = (idn, a) => {
    const files = unzip(a.zip);
    return sha(JSON.stringify([
      attrsOf(files, idn).filter((x) => !/_private_/.test(x.idn)).map((x) => [x.idn, str(x.value)]).sort(),
      codes(files, idn, a.runs),
      [...articlesOf(files, idn)].filter(([, l]) => l.length).map(([n, l]) => [n, l.map(article).sort()]).sort(),
      [...a.connectors].map(([k, x]) => [k, sorted(settings(x))]).sort(),
      hooks(a.webhooks),
    ]));
  };
  const hooks = (w) => ['outgoing', 'incoming'].flatMap((d) => w[d].map((x) => `${d}/${x.idn}:${str(x.url)}`)).sort();
  // the code of a project, without the name of its version: an import gives it a new one
  const codes = (files, idn, runs) => running(files, idn, runs).map((p) => {
    const code = own(p) ? sha(JSON.stringify([...files].filter(([n]) => n.startsWith(`${idn}/${p.idn}/`) && !/\/project(\.generated)?\.yaml$/.test(n)).map(([n, d]) => [n, sha(d)]).sort())) : `${p.version.registry_idn}/${p.version.module_idn}/${str(p.version.module_version)}`;
    return `${p.idn}:${code}:${p.is_auto_update_enabled}`;
  }).sort();

  // ---- the line
  async function busy(c) {
    const from = new Date(now() - 2 * 3600e3).toISOString();
    const r = await c.get('/api/v1/bff/sessions', { params: { page: 1, per: 200, from_datetime: from } });
    const list = r.data.items || r.data.sessions;
    if (!Array.isArray(list) || list.some((x) => !x.created_at || !x.connector_channel)) stop('the list of sessions has an unknown form: nobody knows if the line is free; nothing was changed');
    return list.filter((x) => !x.ended_at && !LINE.test(x.connector_channel)).length;
  }
  async function quiet(c, minutes) {
    const till = now().getTime() + minutes * 60e3;
    for (let said = false; ; said = true) {
      if (!await busy(c)) return;
      if (now().getTime() >= till) stop('somebody is on the line; nothing was replaced. Try again in a few minutes, or pass --wait <minutes>.');
      if (!said) log(`  somebody is on the line: waiting for a free line, up to ${minutes} min`);
      await sleep(5000);
    }
  }

  // The texts that the agent builds from its settings come from the tested account, and production keeps facts of its own (its public phone number).
  // Each fact that differs is put right in the text and in the list of its sources, so the tested words stay and the agent has nothing to build anew.
  const ABOUT = 'project_attributes_private_dynamic_business_context';
  const LABEL = { project_business_public_phone: 'Business phone number', project_business_name: 'Business name', project_business_type: 'Business type', project_business_address: 'Business address', project_business_country: 'Country', project_business_website_url: 'Website URL' };
  const EMPTY = /^(null|none|undefined|n\/a|-)?$/i;
  function ownFacts(rows, S, T, open) {
    const out = byIdn(rows), about = out.get(ABOUT), from = out.get(`${ABOUT}_sources`);
    if (!about || blank(about.value) || str(about.value) === str(T.get(ABOUT)?.value)) return [];
    let sources = {}; try { sources = JSON.parse(str(from?.value)) || {}; } catch { /* an older core keeps no list */ }
    const done = [];
    for (const k of new Set([...Object.keys(sources), ...Object.keys(LABEL)])) {
      const was = str(S.get(k)?.value).trim(), now_ = str((out.get(k) || T.get(k))?.value).trim();
      if (was === now_) continue;
      const line_ = LABEL[k] && new RegExp(`^(\\s*- \\*\\*${LABEL[k]}:\\*\\*)[ \\t]*(.*)$`, 'm'), at = line_ && str(about.value).match(line_);
      let text = str(about.value); const list = str(from?.value);
      if (at && (at[2].trim() === was || EMPTY.test(at[2].trim()))) text = text.replace(line_, (_, a) => `${a} ${now_ || 'null'}`);
      if (was.length > 5 && now_) text = text.split(was).join(now_);
      if (text === str(about.value) && !text.includes(now_ || 'null')) { open.push(`${k}: production has its own value, and the text about the business was built with another one. Put the same value into the test account, install there, and plan again`); continue; }
      if (k in sources) from.value = str(from.value).replace(`${JSON.stringify(k)}: ${JSON.stringify(sources[k])}`, () => `${JSON.stringify(k)}: ${JSON.stringify(now_)}`);
      if (text !== str(about.value) || str(from?.value) !== list) done.push(k);
      about.value = text;
    }
    return done;
  }

  // ---- the image
  function build(M, src, dst, runs) {
    const KEEP = rx(M.keep), SKIP = rx(M.skip), REMOVE = rx(M.remove), LEAVE = rx(M.leave);
    const swap = (v) => (M.replace || []).reduce((t, [a, b]) => t.split(a).join(b), v);
    const S = byIdn(attrsOf(src, M.source)), T = byIdn(attrsOf(dst, M.target));
    const theirs = (v) => (typeof v === 'string' && v.startsWith('@') ? str(T.get(v.slice(1))?.value) : v);
    const cls = {}, rows = [], open = [];
    const put = (c, k) => (cls[c] ||= []).push(k);
    for (const k of new Set([...S.keys(), ...T.keys(), ...Object.keys(M.set || {})])) {
      const s = S.get(k), t = T.get(k);
      if (M.set && k in M.set) {
        if (!s && !t) { open.push(`${k}: named in set, but neither account has it`); continue; }
        const v = theirs(M.set[k]);
        if (typeof M.set[k] === 'string' && M.set[k].startsWith('@') && blank(v)) open.push(`${k}: the target has no value in ${M.set[k].slice(1)}`);
        rows.push({ ...(s || t), value: String(v) }); put('set', k);
      } else if (hit(KEEP, k)) { if (t) rows.push(t); else if (!/_private_/.test(k)) open.push(`${k}: marked keep, but the target has no such setting`); put(t ? 'keep' : 'skip', k); }
      else if (hit(SKIP, k)) put('skip', k);
      else if (s) {
        const v = s.value === null || s.value === undefined ? s.value : swap(str(s.value));
        for (const f of M.source_marks || []) if (str(v).includes(f)) open.push(`${k}: still names the source account`);
        rows.push({ ...s, value: v }); put(str(v) === str(t?.value) ? 'same' : 'copy', k);
      } else if (hit(REMOVE, k)) put('remove', k);
      else if (hit(LEAVE, k)) put('leave', k);
      else open.push(`${k}: exists only on the target and has no class`);
    }
    const facts = ownFacts(rows, S, T, open), other = (cls.keep || []).filter((k) => [S, T].some((x) => /^(true|false)$/i.test(str(x.get(k)?.value).trim())) && str(S.get(k)?.value).trim().toLowerCase() !== str(T.get(k)?.value).trim().toLowerCase());
    const files = [], head = yaml.load(src.get('customer.yaml').toString()), knows = [];
    for (const p of head.projects) Object.assign(p, (M.projects || {})[p.idn] || {});
    files.push({ name: 'customer.yaml', data: Buffer.from(yaml.dump(head, { lineWidth: -1 })) });
    for (const [n, d] of src) {
      if (n === 'customer.yaml' || n === `${M.source}/attributes.yaml`) continue;
      const to = n.replace(M.source, M.target), mine = dst.get(to);
      const m = n.match(/^[^/]+\/([^/]+)\/project\.yaml$/);
      let data = d;
      if (m && (M.projects || {})[m[1]]) data = Buffer.from(yaml.dump({ ...yaml.load(d.toString()), ...M.projects[m[1]] }, { lineWidth: -1 }));
      if (/^[^/]+\/akb\//.test(n) && mine && Object.values(unlike(yaml.load(d.toString()) || [], yaml.load(mine.toString()) || [])).some((l) => l.length)) { knows.push(path.basename(n, '.yaml')); if (M.knowledge === 'production') data = mine; }
      files.push({ name: to, data });
    }
    if (knows.length && !['staging', 'production'].includes(M.knowledge)) open.push(`knowledge of ${knows.join(', ')} differs: write "knowledge": "staging" (what was tested) or "production" (what is there now) into the manifest`);
    const coming = head.projects.map((p) => p.idn);
    const drop = running(dst, M.target, runs).map((p) => p.idn).filter((p) => !coming.includes(p));
    for (const p of drop) if (!(M.drop_projects || []).includes(p)) open.push(`project ${p}: exists only on the target, the move switches it off; name it in drop_projects when that is right`);
    rows.sort((a, b) => (a.idn < b.idn ? -1 : 1));
    files.push({ name: `${M.target}/attributes.yaml`, data: Buffer.from(yaml.dump({ attributes: rows }, { lineWidth: -1 })) });
    files.sort((a, b) => (a.name < b.name ? -1 : 1));
    return { files, cls, open, rows, facts, other, projects: coming, drop };
  }
  function connectorPlan(M, S, T) {
    const C = M.connectors || {}, plan = [], open = [];
    const mine = rx(C.own_settings), same = rx(C.target_only), skip = rx(C.skip);
    const swap = (v) => (M.replace || []).reduce((t, [a, b]) => t.split(a).join(b), v);
    for (const [k, s] of S) {
      const t = T.get(k), forced = (C.set || {})[k] || {};
      if (hit(skip, k)) { plan.push({ k, act: 'skip' }); continue; }
      if (t && hit(same, k)) { plan.push({ k, act: 'own' }); continue; }
      const b = t ? settings(t) : new Map(), next = new Map(b), changed = [];
      for (const [n, v] of settings(s)) {
        if (t && hit(mine, n)) continue;
        if (!b.has(n) && (blank(v) || str(v) === 'null')) continue; // an empty setting of an older connector: the platform may not know it any more
        next.set(n, typeof v === 'string' ? swap(v) : v);
      }
      for (const [n, v] of Object.entries(forced)) next.set(n, v);
      for (const [n, v] of next) {
        if (str(v) !== str(b.get(n))) changed.push(n);
        if (!t && hit(mine, n) && !blank(v) && !(n in forced)) open.push(`${k}: a new connector would carry the source's own ${n}`);
        for (const f of M.source_marks || []) if (str(v).includes(f)) open.push(`${k}.${n}: still names the source account`);
      }
      plan.push({ k, act: !t ? 'create' : changed.length ? 'update' : 'same', changed, title: (C.titles || {})[k] || (t || s).title, settings: [...next].map(([idn, value]) => ({ idn, value })), status: t?.status || 'running' });
    }
    for (const k of T.keys()) if (!S.has(k) && !hit(rx(C.leave), k)) open.push(`connector ${k}: exists only on the target and has no class`);
    return { plan, open };
  }
  function webhookPlan(M, S, T) {
    const have = new Set(['outgoing', 'incoming'].flatMap((d) => T[d].map((x) => `${d}/${x.idn}`))), leave = rx(M.webhooks?.leave);
    return ['outgoing', 'incoming'].flatMap((d) => S[d].map((x) => `${d}/${x.idn}`)).filter((k) => !have.has(k) && !hit(leave, k))
      .map((k) => `webhook ${k}: only the source has it and the move does not carry webhooks; create it on the target or name it in webhooks.leave`);
  }

  // ---- the code: what has to be loaded ahead, and why the quick way is closed
  const inside = (files, idn, p) => new Map([...files].filter(([n]) => n.startsWith(`${idn}/${p}/`)).map(([n, d]) => [n.slice(idn.length + p.length + 2), d]));
  const agentsIn = (files, idn, p) => [...new Set([...inside(files, idn, p).keys()].map((n) => n.match(/^agents\/([^/]+)\//)?.[1]).filter(Boolean))];
  const offFiles = (names) => new Map([['project.yaml', Buffer.from(yaml.dump({ name: OFF, agents: Object.fromEntries((names.length ? names : ['Off']).map((a) => [a, { title: a, description: OFF, flows: {} }])) }))]]);
  function codePlan(M, b, dst, runs) {
    const img = new Map(b.files.map((f) => [f.name, f.data])), now_ = new Map(codes(dst, M.target, runs).map((x) => [x.split(':')[0], x]));
    const load = [], why = [];
    for (const x of codes(img, M.target)) {
      const idn = x.split(':')[0], p = projectsOf(img).find((q) => q.idn === idn), have = now_.get(idn);
      if (have === x) continue;
      if (!own(p)) load.push({ idn, link: { type: 'registry', data: { registry_idn: p.version.registry_idn, module_idn: p.version.module_idn, module_version: p.version.module_version ?? null } } });
      else if (have && have.split(':')[1] === x.split(':')[1]) why.push(`${idn}: only its automatic update differs (${have.split(':')[2]} on the target, ${x.split(':')[2]} in the release); make both equal in manifest.projects or on the target`);
      else load.push({ idn, files: inside(img, M.target, idn), title: p.title, prefix: p.version?.version_prefix, isNew: !have });
    }
    const old = articlesOf(dst, M.target), learn = [];
    for (const [agent, want] of articlesOf(img, M.target)) { const d = unlike(want, old.get(agent) || []); if (d.add.length || d.del.length) learn.push({ agent, want, add: d.add.length, del: d.del.length }); }
    const gone = learn.reduce((n, l) => n + l.del, 0);
    if (gone > ARTICLES) why.push(`${gone} articles of the knowledge have to go, more than ${ARTICLES}`);
    return { load, off: b.drop.map((idn) => ({ idn, files: offFiles(agentsIn(dst, M.target, idn)) })), learn, why };
  }

  // ---- plan: the tested agent is frozen in a file; what is installed later is this file, also when staging goes on
  function draft(M, source, target) {
    const src = unzip(source.zip), dst = unzip(target.zip);
    const b = build(M, src, dst, target.runs), c = connectorPlan(M, source.connectors, target.connectors);
    return { b, c, code: codePlan(M, b, dst, target.runs), open: [...b.open, ...c.open, ...webhookPlan(M, source.webhooks, target.webhooks)] };
  }
  // the next command, complete: a session that writes it from memory forgets a flag
  let given = '';
  const next = (mode, M, whole) => {
    const q = (x) => (/[^\w./~-]/.test(x) ? `"${x}"` : x), yes = '--allow-live "<who said yes, when>"';
    const rest = { prepare: yes, backup: '--by "<the person whose computer this is>"', switch: `--confirm ${M.target} ${yes} --row "<link to the row of the copy>" --wait 30${whole ? ' --whole' : ''}` }[mode];
    return `Next: node ${q(fileURLToPath(import.meta.url))} ${mode} ${q(given)} ${rest}`;
  };
  async function plan(M) {
    const [cs, ct] = await Promise.all([client(M.source), client(M.target)]);
    const [source, target] = await Promise.all([readAll(cs), readAll(ct)]);
    const d = draft(M, source, target);
    const release = `${now().toISOString().slice(0, 16).replace(/[:T-]/g, '')}-${sha(source.zip).slice(0, 6)}`;
    save(M.target, 'release.zip', source.zip);
    save(M.target, 'release.json', JSON.stringify({ release, source: M.source, at: now().toISOString(), sha256: hash(source.zip), manifest: sha(JSON.stringify(M)), target: fingerprint(M.target, target), open: d.open, connectors: [...source.connectors], webhooks: source.webhooks, whole: d.code.why.length > 0 }));
    const f = save(M.target, 'plan.json', JSON.stringify({ release, classes: d.b.cls, connectors: d.c.plan.map(({ k, act, changed }) => ({ k, act, changed })), open: d.open }, null, 1));
    save(M.target, 'image.zip', createZip(d.b.files));
    log(`${M.source} -> ${M.target}   release ${release}`);
    for (const n of ['copy', 'same', 'keep', 'set', 'skip', 'remove', 'leave']) log(`  settings ${n.padEnd(7)}${(d.b.cls[n] || []).length}`);
    // the contract is built from settings too: a switch that production keeps can build another agent than the tested one
    if (d.b.other.length) log(`  LOOK: switches that production keeps, and the tested agent had them the other way: ${d.b.other.join(', ')}. The contract is built with production's value. Not meant: take the name out of keep, or write the value into set`);
    if (d.b.facts.length) log(`  production's own facts in the text about the business: ${d.b.facts.join(', ')}`);
    log(`  projects        ${d.b.projects.join(', ')}`);
    log(`  code            ${d.code.load.length ? `${d.code.load.map((p) => p.idn + (p.link ? ' (registry)' : '')).join(', ')}: new` : 'nothing new'}${d.code.off.length ? `; switched off: ${d.code.off.map((p) => p.idn).join(', ')}` : ''}`);
    for (const l of d.code.learn) log(`  knowledge       ${l.agent}: ${l.add} articles come, ${l.del} go`);
    log(d.code.why.length ? `  WAY: the whole import (switch --whole), because ${d.code.why.join('; ')}` : '  WAY: quick');
    for (const p of d.c.plan) if (['create', 'update'].includes(p.act)) log(`  connector ${p.act.padEnd(7)}${p.k}${p.changed?.length ? ` (${p.changed.length} settings)` : ''}`);
    log(d.open.length ? `OPEN, ${d.open.length}:\n  ${d.open.join('\n  ')}` : 'Nothing open: the plan is complete. The tested agent is frozen: this is what will be installed.');
    log(`Names of every setting by class: ${f}`);
    if (!d.open.length) log(d.code.why.length ? next('backup', M) : next('prepare', M));
    return !d.open.length;
  }

  // ---- prepare: the code lies ready on production, nobody runs it
  async function frozen(M) {
    const R = json(M.target, 'release.json') || stop('run plan first'), zip = load(M.target, 'release.zip');
    if (hash(zip) !== R.sha256) stop('the frozen release was changed; run plan again');
    if (R.manifest !== sha(JSON.stringify(M))) stop('the manifest was changed after the plan; run plan again and read it');
    return { R, source: { zip, connectors: new Map(R.connectors), webhooks: R.webhooks } };
  }
  async function prepare(M, f) {
    const { R, source } = await frozen(M), c = await client(M.target), target = await readAll(c), d = draft(M, source, target);
    if (d.open.length) stop(`the plan has open points: ${d.open.join('; ')}`);
    if (d.code.why.length) stop(`the quick way is closed: ${d.code.why.join('; ')}. Use switch --whole.`);
    const done = {}, t0 = now(), said = (n) => log(`  ${((now() - t0) / 1000).toFixed(1).padStart(5)} s  ${n}`);
    for (const p of d.code.load) {
      if (p.link) { await versions.known(c, p.link.data); done[p.idn] = p.link; said(`${p.idn}: comes from the registry, nothing to load`); } else {
        done[p.idn] = await versions.load(c, p); said(`${p.idn}: loaded and checked by the platform, not active`);
      }
    }
    for (const p of d.code.off) { done[p.idn] = await versions.load(c, { ...p, prefix: 'off' }); said(`${p.idn}: a version without flows is ready`); }
    const back = {};
    for (const p of d.code.load.filter((x) => x.isNew)) back[p.idn] = await versions.load(c, { idn: p.idn, prefix: 'off', files: offFiles(p.files ? [...new Set([...p.files.keys()].map((n) => n.match(/^agents\/([^/]+)\//)?.[1]).filter(Boolean))] : []) });
    save(M.target, 'loaded.json', JSON.stringify({ release: R.release, at: now().toISOString(), yes: f.live, activate: done, off: back }, null, 1));
    log('Production runs as before.');
    log(next('backup', M));
    return true;
  }

  // ---- the copy
  const pack = (idn, a, meta) => {
    const files = [
      { name: 'account.zip', data: a.zip },
      { name: 'connectors.json', data: Buffer.from(JSON.stringify([...a.connectors.values()])) },
      { name: 'webhooks.json', data: Buffer.from(JSON.stringify(a.webhooks)) },
    ];
    return createZip([...files, { name: 'copy.json', data: Buffer.from(JSON.stringify({ ...meta, idn, runs: [...a.runs], files: Object.fromEntries(files.map((f) => [f.name, hash(f.data)])) }, null, 1)) }]);
  };
  const open = (buf) => {
    const f = unzip(buf), meta = JSON.parse(f.get('copy.json') || stop('this zip is not a copy made by `backup`'));
    for (const [n, h] of Object.entries(meta.files)) if (!f.has(n) || hash(f.get(n)) !== h) stop(`the copy is damaged: ${n}`);
    const list = JSON.parse(f.get('connectors.json'));
    return { meta, runs: meta.runs ? new Map(meta.runs) : null, zip: f.get('account.zip'), connectors: new Map(list.map((x) => [`${x.integration_idn}/${x.connector_idn}`, x])), webhooks: JSON.parse(f.get('webhooks.json')) };
  };
  async function backup(idn, by) {
    if (blank(by)) stop('pass --by "<the person whose computer this is>": only this person can bring the copy back');
    const c = await client(idn), a = await readAll(c);
    const masked = [...a.connectors].flatMap(([k, x]) => [...settings(x)].filter(([, v]) => v === '***').map(([n]) => `${k}.${n}`));
    if (masked.length) stop(`no full copy: the platform hides ${masked.join(', ')}; they could not be brought back`);
    const files = unzip(a.zip), attrs = attrsOf(files, idn);
    if (!attrs.length || !projectsOf(files).length || !a.runs.size || !a.connectors.size) stop('no full copy: the account came without settings, projects or connectors');
    const at = now().toISOString(), name = `PROD_${idn}_${at.slice(0, 19).replace(/[:-]/g, '').replace('T', '_')}Z.zip`;
    const count = { settings: attrs.length, projects: projectsOf(files).length, connectors: a.connectors.size, webhooks: a.webhooks.outgoing.length + a.webhooks.incoming.length };
    const f = save(idn, name, pack(idn, a, { at, by, computer: who.computer, user: who.user, count }));
    // proof: the file from the disk shows the account as it is on the platform at this moment
    const disk = fs.readFileSync(f), back = open(disk), print = fingerprint(idn, back), live = fingerprint(idn, await readAll(c));
    if (print !== live) { fs.renameSync(f, `${f}.not-proven`); stop('the copy and the account differ: somebody changes the account now. Make the copy again when it is quiet.'); }
    const rec = { file: name, folder: dir(idn), sha256: hash(disk), at, by, computer: who.computer, user: who.user, fingerprint: print, count };
    save(idn, 'copy.json', JSON.stringify(rec, null, 1));
    log(`Copy made, opened again and equal to the account: ${f}`);
    log(`  ${count.settings} settings, ${count.projects} projects with their code and knowledge, ${count.connectors} connectors, ${count.webhooks} webhooks`);
    log('Row for the Implementation Log of the Flight Book, before anything else:');
    log(`  Production copy: ${name}, sha256 ${rec.sha256.slice(0, 16)}. Account ${idn}, ${count.settings} settings, ${count.projects} projects, ${count.connectors} connectors, ${count.webhooks} webhooks; opened again and equal to the account. It is on the computer "${who.computer}" of ${by}, folder ${rec.folder.replace(home, '~')}. Only ${by} can bring it back: promote_agent.mjs rollback ${idn} --file ${name}`);
    log(`It holds the keys of the account: it stays on this computer, never in a chat, a repository or a shared folder. Good for an update for ${COPY_MINUTES} minutes.`);
    return rec;
  }
  function copies(idn) {
    const list = fs.readdirSync(dir(idn)).filter((n) => /^PROD_.*\.zip$/.test(n)).sort();
    for (const n of list) { try { const m = open(load(idn, n)).meta; log(`${n}  by ${m.by}, ${m.count.settings} settings, whole`); } catch (e) { log(`${n}  NOT USABLE: ${e.message}`); } }
    if (!list.length) log(`No copy of ${idn} on this computer. The Implementation Log says on whose computer one is ("Production copy").`);
  }
  // the gate: every reason why production may not be touched
  function gate(idn, rec, live, row) {
    const no = (m) => stop(`NO COPY, NO UPDATE: ${m}. Nothing was changed.`);
    if (!rec) no('there is no copy of production on this computer; run `backup` first');
    const f = path.join(rec.folder, rec.file);
    if (!fs.existsSync(f)) no(`the file ${rec.file} is gone; run \`backup\` again`);
    const buf = fs.readFileSync(f);
    if (hash(buf) !== rec.sha256) no(`the file ${rec.file} was changed; run \`backup\` again`);
    if (now() - Date.parse(rec.at) > COPY_MINUTES * 60e3) no(`the copy is older than ${COPY_MINUTES} minutes; run \`backup\` again`);
    if (rec.fingerprint !== live) no('production was changed after the copy; run `backup` again and look at what changed');
    if (!/^https:\/\/docs\.google\.com\/spreadsheets\/.+range=/.test(str(row))) no('pass --row "<link to the row of this copy in the Implementation Log>": others must be able to see who has it');
    return open(buf);
  }

  // ---- writing
  // The platform replaces the whole list: a setting left out falls back to its default, the phone number too. So: always the full list, then read back.
  async function putSettings(c, t, next) {
    const want = new Map(t.settings.map((s) => [s.idn, s.value]));
    for (const s of next) want.set(s.idn, s.value);
    const key = `${t.integration_idn}/${t.connector_idn}`;
    if ([...want.values()].some((v) => v === '***')) stop(`${key}: a value came masked; its settings were not written`);
    let gone = [];
    for (let i = 0; ; i += 1) {
      try { await c.post(`/api/v1/integrations/connectors/${t.id}/settings`, [...want].filter(([k]) => !gone.includes(k)).map(([idn, value]) => ({ idn, value }))); break; } catch (e) {
        // settings the platform no longer describes cannot be sent; leave out exactly the named ones, none that is to change
        const d = e.response?.data, reason = str(d?.reason ?? d?.detail?.reason ?? d?.detail?.[0]?.msg);
        const old = e.response?.status === 400 ? (reason.match(/idns - (.+) not found/)?.[1] || '').split(',').map((x) => x.trim()).filter(Boolean) : [];
        if (!old.length || i > 2) stop(`${key}: the settings were refused (${e.response?.status || e.code || e.message}) ${reason.slice(0, 300)}`);
        const lost = old.filter((k) => str(want.get(k)) !== str(t.settings.find((x) => x.idn === k)?.value));
        if (lost.length) stop(`${key}: the platform does not take ${lost.join(', ')}`);
        gone = [...gone, ...old];
      }
    }
  }
  async function create(c, all, p) {
    const integ = all.find((i) => i.idn === p.k.split('/')[0]) || stop(`the target has no integration ${p.k.split('/')[0]}`);
    let list = p.settings;
    for (let i = 0; ; i += 1) {
      try { await api.createConnector(c, integ.id, { title: p.title, connector_idn: p.k.split('/')[1], integration_idn: integ.idn, settings: list }); break; } catch (e) {
        const old = (str(e.response?.data?.reason).match(/idns - (.+?) not found/)?.[1] || '').split(',').map((x) => x.trim()).filter(Boolean);
        const lost = old.filter((k) => !blank(list.find((x) => x.idn === k)?.value));
        if (!old.length || i > 2 || lost.length) stop(`${p.k}: not created (${e.response?.status || e.message})${lost.length ? `: the platform does not know ${lost.join(', ')}` : ''}`);
        list = list.filter((x) => !old.includes(x.idn));
      }
    }
    const made = (await connectorsOf(c)).get(p.k);
    if (made.status !== 'running') await c.post(`/api/v1/integrations/connectors/${made.id}/run`, {});
  }
  async function createMissing(c, list) {
    if (!list.length) return;
    const all = await api.listIntegrations(c);
    for (const p of list) { await create(c, all, p); log(`  connector created, not used by the running agent: ${p.k}`); }
  }
  // the import is one step on the platform: the running agent works until the new one is published
  async function upload(c, zip, want) {
    const before = await links(c);
    try { await archive.importCustomerArchive(c, zip); } catch (e) {
      const code = e.response?.status;
      if (code && code >= 400 && code < 500) stop(`the platform refused the image (${code}); nothing was replaced`);
      log(`  the import answered ${code || e.code || e.message}; it may still finish on the server, looking`);
    }
    for (let i = 0; i < 300; i += 1) {
      const have = await links(c);
      if ([...have.keys()].sort().join() === [...want].sort().join() && want.every((p) => have.get(p) !== before.get(p))) return;
      await sleep(1000);
    }
    stop('the new projects are not there after 5 minutes');
  }
  async function connect(c, list) {
    const T = await connectorsOf(c);
    const work = () => Promise.all(list.filter((p) => T.has(p.k)).map((p) => putSettings(c, T.get(p.k), p.settings)));
    try { await work(); } catch (e) { log(`  connectors, second try: ${e.message}`); await sleep(2000); await work(); }
  }
  async function removeSettings(c, names) {
    const gone = (await api.getCustomerAttributes(c, true)).attributes.filter((a) => names.includes(a.idn));
    await Promise.all(gone.map((a) => c.delete(`/api/v1/customer/attributes/${a.id}`)));
    return gone.length;
  }
  // only what differs; a setting that is not there yet is created, also one that holds a single space: the agent tells it from a missing one
  async function writeRows(c, rows, skip) {
    const have = byIdn((await api.getCustomerAttributes(c, true)).attributes);
    const off = rows.filter((a) => str(have.get(a.idn)?.value) !== str(a.value) && !hit(skip, a.idn) && a.value !== '***');
    await pool(off, (a) => (have.has(a.idn) ? api.updateCustomerAttribute(c, { ...have.get(a.idn), value: a.value }) : api.createCustomerAttribute(c, { possible_values: [], value_type: 'string', is_hidden: false, title: a.idn, description: '', group: '', ...Object.fromEntries(Object.entries(a).filter(([k, v]) => k !== 'id' && v !== null && v !== undefined)) })));
    return off.length;
  }
  // the articles that are missing are added; what has to go is given back and taken away after the switch. An agent that does not run yet comes later.
  async function teach(c, learn) {
    const who = await know.agents(c), later = [], gone = [];
    await pool(learn, async ({ agent, want }) => {
      const id = who.get(agent);
      if (!id) { if (want.length) later.push({ agent, want }); return; }
      const d = unlike(want, await know.articles(c, id));
      if (d.add.length) await know.add(c, id, d.add);
      gone.push(...d.del.map((t) => t.topic_id));
    }, 4);
    return { later, gone };
  }
  async function forget(c, t) {
    for (let i = 0; t.later.length && i < 15; i += 1) { const next = await teach(c, t.later); t.gone.push(...next.gone); t.later = next.later; if (t.later.length) await sleep(2000); }
    if (t.later.length) stop(`the agent ${t.later.map((l) => l.agent).join(', ')} did not start: its knowledge is not there`);
    await pool(t.gone, (id) => know.remove(c, id), 4);
    return t.gone.length;
  }
  // settings, connectors and new articles first: a version reads them in the first seconds after it is activated. Also the texts that the agent builds
  // from other settings (greeting, persona, contract, business facts): they come built from the tested agent, or the callers would hear the earlier ones
  async function quick(c, { rows, skip, connectors, learn, activate, lap }) {
    const [n, , t] = await Promise.all([writeRows(c, rows, skip), connect(c, connectors), teach(c, learn)]);
    await pool(Object.entries(activate), ([idn, link]) => versions.activate(c, idn, link));
    const runs = await versions.active(c);
    for (const [idn, link] of Object.entries(activate)) if (JSON.stringify(runs.get(idn)) !== JSON.stringify(link)) stop(`${idn} does not run the version that was activated`);
    lap(`the agent runs: ${n} settings, ${connectors.length} connectors, ${Object.keys(activate).length} projects`);
    const gone = await forget(c, t);
    if (learn.length) lap(`knowledge complete, ${gone} earlier articles taken away`);
  }

  // The platform builds the contract anew only after some activations, so the tool asks for it every time and waits for the report of this very install.
  const REPORT = 'project_attributes_private_dynamic_cv2_install_report';
  async function compile(c) {
    const t0 = now().getTime();
    await install(c);
    for (let i = 0; i < 40; i += 1) {
      await sleep(3000);
      const rep = str(byIdn((await api.getCustomerAttributes(c, true)).attributes).get(REPORT)?.value), ran = Date.parse(rep.match(/["']ran["']\s*:\s*["']([^"']+)/)?.[1] || '');
      if (ran >= t0 - 2000) return /["']installed["']\s*:\s*(true|True)/.test(rep);
    }
    return false;
  }

  // the first start of the projects installs the contract anew and may write its own defaults: put the image's values back until two readings are equal
  async function settle(c, rows, skip) {
    let n = 0;
    for (let i = 0, still = 0; i < 24 && still < 2; i += 1) {
      const have = byIdn((await api.getCustomerAttributes(c, true)).attributes);
      const off = rows.filter((a) => have.has(a.idn) && str(have.get(a.idn).value) !== str(a.value) && !hit(skip, a.idn) && a.value !== '***');
      await pool(off, (a) => api.updateCustomerAttribute(c, { ...have.get(a.idn), value: a.value }));
      n += off.length; still = off.length ? 0 : still + 1;
      if (still < 2) await sleep(5000);
    }
    return n;
  }

  // ---- comparing
  function differences(idn, want, have, skip, conSkip, marks = []) {
    const bad = [], anew = [], I = byIdn(attrsOf(want.files, idn)), A = byIdn(attrsOf(have.files, idn));
    let equal = 0;
    for (const [k, a] of I) { if (str(A.get(k)?.value) === str(a.value)) equal += 1; else if (!hit(skip, k)) bad.push(`setting ${k} differs`); else if (want.before && str(A.get(k)?.value) === str(want.before.get(k)?.value)) bad.push(`setting ${k} still has the value of the earlier agent`); else anew.push(k); }
    for (const k of want.gone || []) if (A.has(k)) bad.push(`leftover ${k} is back`);
    for (const [k, a] of A) for (const f of marks) if (str(a.value).includes(f)) bad.push(`setting ${k} names the source account`);
    const x = codes(want.files, idn, want.runs), y = codes(have.files, idn, have.runs);
    x.filter((p) => !y.includes(p)).forEach((p) => bad.push(`project ${p.split(':')[0]} is not as installed`));
    y.filter((p) => !x.some((w) => w.split(':')[0] === p.split(':')[0])).forEach((p) => bad.push(`project ${p.split(':')[0]} is left over`));
    for (const c of want.connectors) {
      const t = have.connectors.get(c.k);
      if (!t) { bad.push(`connector ${c.k} is missing`); continue; }
      if (t.status !== c.status) bad.push(`connector ${c.k} is ${t.status}`);
      const s = settings(t);
      for (const v of c.settings) if (str(s.get(v.idn)) !== str(v.value) && !hit(conSkip, `${c.k}.${v.idn}`)) bad.push(`connector ${c.k}: ${v.idn} differs`);
    }
    const learned = articlesOf(have.files, idn);
    for (const [n, l] of articlesOf(want.files, idn)) { const d = unlike(l, learned.get(n) || []); if (d.add.length || d.del.length) bad.push(`knowledge of ${n}: ${d.add.length} articles missing, ${d.del.length} too many`); }
    if (want.hooks && JSON.stringify(want.hooks) !== JSON.stringify(hooks(have.webhooks))) bad.push('the webhooks differ');
    return { bad, anew, equal, all: I.size };
  }
  const told = (d) => { log(`  ${d.equal} of ${d.all} settings equal; ${d.bad.length} problem(s)`); if (d.anew.length) log(`    written anew by the agent since its start: ${d.anew.join(', ')}`); d.bad.forEach((x) => log(`    ${x}`)); return !d.bad.length; };
  async function verify(M) {
    const a = json(M.target, 'installed.json') || stop('nothing was installed from this computer yet');
    const have = await readAll(await client(M.target));
    have.files = unzip(have.zip);
    const old = load(M.target, a.copy), before = old && byIdn(attrsOf(unzip(open(old).zip), M.target)); // what the earlier agent had: a value of it must not survive
    const d = differences(M.target, { files: unzip(load(M.target, 'installed.zip')), connectors: a.connectors, gone: a.gone, hooks: a.hooks, before }, have, rx(M.recomputed), rx(M.connectors?.recomputed), M.source_marks);
    const rep = str(byIdn(attrsOf(have.files, M.target)).get('project_attributes_private_dynamic_cv2_install_report')?.value);
    if (M.contract !== false && !/["']?installed["']?\s*:\s*(true|True)/.test(rep)) d.bad.push('the contract report does not say "installed"');
    return told(d);
  }

  // ---- the one button
  async function doSwitch(M, f) {
    const { R, source } = await frozen(M);
    const c = await client(M.target), target = await readAll(c), print = fingerprint(M.target, target);
    const copy = gate(M.target, json(M.target, 'copy.json'), print, f.row); // nothing above this line writes, nothing below runs without it
    if (print !== R.target) stop('production was changed after the plan; run plan again and read it. Nothing was changed.');
    const d = draft(M, source, target);
    if (d.open.length) stop(`the plan has open points: ${d.open.join('; ')}`);
    const L = json(M.target, 'loaded.json'), need = [...d.code.load, ...d.code.off].map((p) => p.idn);
    if (!f.whole) {
      if (d.code.why.length) stop(`the quick way is closed: ${d.code.why.join('; ')}. Use switch --whole. Nothing was changed.`);
      if (need.length && (L?.release !== R.release || need.some((p) => !L.activate[p]))) stop('the code of this release is not loaded yet; run prepare. Nothing was changed.');
      for (const p of need) if (!await versions.ready(c, L.activate[p])) stop(`the loaded version of ${p} is not there any more; run prepare again. Nothing was changed.`);
    }
    const activate = Object.fromEntries(need.map((p) => [p, L?.activate[p]]));
    const image = createZip(d.b.files), gone = d.b.cls.remove || [];
    await quiet(c, f.wait);
    log(`Copy ${json(M.target, 'copy.json').file} is whole and up to date. Installing release ${R.release}.`);
    await createMissing(c, d.c.plan.filter((p) => p.act === 'create'));
    save(M.target, 'installed.zip', image);
    save(M.target, 'installed.json', JSON.stringify({ release: R.release, at: now().toISOString(), yes: f.live, row: f.row, copy: json(M.target, 'copy.json').file, gone, hooks: hooks(target.webhooks), connectors: d.c.plan.filter((p) => ['create', 'update', 'same'].includes(p.act)) }));
    await quiet(c, f.wait); // once more, right before the switch
    const t0 = now(), lap = (n) => log(`  ${((now() - t0) / 1000).toFixed(1).padStart(5)} s  ${n}`);
    let built = true;
    try {
      const list = d.c.plan.filter((p) => p.act === 'update');
      if (f.whole) { await upload(c, image, d.b.projects); lap('the new agent is published'); await connect(c, list); lap('its connectors are set: it is complete'); } else {
        await quick(c, { rows: d.b.rows, skip: [], connectors: list, learn: d.code.learn, activate, lap });
      }
      await removeSettings(c, gone);
      if (M.contract !== false) { built = await compile(c); lap(built ? 'the contract is built anew' : 'the contract was NOT built anew within two minutes'); }
      const n = await settle(c, d.b.rows, rx(M.recomputed)); lap(`settings at rest, ${n} put back after the start`);
    } catch (e) {
      log(`FAILED: ${e.message}. Bringing the copy back now.`);
      const ok = await restore(M.target, c, copy);
      stop(ok ? 'the switch failed, production is back as it was before' : 'the switch failed and the way back is not clean: read the list above and act now');
    }
    const ok = await verify(M) && built; lap('compared');
    log(ok ? 'DONE: production carries the tested agent.' : `NOT CLEAN: read the list. Way back: rollback ${M.target}.`);
    log('Row for the Implementation Log:');
    log(`  Production updated: release ${R.release} from ${M.source} on ${M.target}, ${now().toISOString().slice(0, 16).replace('T', ' ')} UTC, yes by ${f.live}. ${ok ? 'Compared: no difference' : 'Compared: differences, see the answer'}. Way back: ${json(M.target, 'copy.json').file}`);
    return ok;
  }

  // ---- the way back
  async function restore(idn, c, copy, whole = false) {
    const old = unzip(copy.zip), rows = attrsOf(old, idn), keep = new Set(rows.map((a) => a.idn));
    const t0 = now(), lap = (n) => log(`  ${((now() - t0) / 1000).toFixed(1).padStart(5)} s  ${n}`);
    const want = [...copy.connectors].map(([k, x]) => ({ k, settings: x.settings, status: x.status, title: x.title }));
    const different = (T) => want.filter((p) => T.has(p.k) && sorted(settings(T.get(p.k))) !== sorted(new Map(p.settings.map((s) => [s.idn, s.value]))));
    const finish = async () => {
      await removeSettings(c, (await api.getCustomerAttributes(c, true)).attributes.map((a) => a.idn).filter((k) => !keep.has(k)));
      await settle(c, rows, []);
      const have = await readAll(c);
      have.files = unzip(have.zip);
      for (const k of have.connectors.keys()) if (!copy.connectors.has(k)) log(`  a connector of the newer agent stays, the earlier one does not use it: ${k}`);
      const d = differences(idn, { files: old, runs: copy.runs, connectors: want, hooks: hooks(copy.webhooks) }, have, rx(['.*_private_dynamic_.*']), []);
      lap('compared');
      return told(d);
    };
    let why = whole ? 'you asked for it' : copy.runs ? '' : 'the copy does not name the versions';
    if (!why) {
      const runs = await versions.active(c), activate = {}, L = json(idn, 'loaded.json');
      for (const [p, link] of copy.runs) {
        if (!await versions.ready(c, link)) { why = `the earlier version of ${p} is not on the platform any more`; break; }
        if (JSON.stringify(runs.get(p)) !== JSON.stringify(link)) activate[p] = link;
      }
      for (const p of why ? [] : runs.keys()) if (!copy.runs.has(p)) activate[p] = L?.off?.[p] || await versions.load(c, { idn: p, prefix: 'off', files: offFiles([]) });
      if (!why) {
        try {
          const T = await connectorsOf(c);
          await createMissing(c, want.filter((p) => !T.has(p.k)));
          await quick(c, { rows, skip: [], connectors: different(T), learn: [...articlesOf(old, idn)].map(([agent, l]) => ({ agent, want: l })), activate, lap });
          if (await finish()) return true;
          why = 'the quick way back is not clean';
        } catch (e) { why = `the quick way back failed: ${e.message}`; }
      }
    }
    log(`  Bringing the whole account back from the zip: ${why}`);
    // a project that was only loaded did not run: it is not brought back, or the import would start it
    const head = yaml.load(old.get('customer.yaml').toString()), all = head.projects.map((p) => p.idn), on = all.filter((p) => !copy.runs || copy.runs.has(p));
    const zip = on.length === all.length ? copy.zip : createZip([...old].filter(([n]) => !all.some((p) => !on.includes(p) && n.startsWith(`${idn}/${p}/`))).map(([name, data]) => ({ name, data: name === 'customer.yaml' ? Buffer.from(yaml.dump({ ...head, projects: head.projects.filter((p) => on.includes(p.idn)) }, { lineWidth: -1 })) : data })));
    await upload(c, zip, on); lap('the earlier agent is published');
    const T = await connectorsOf(c);
    await createMissing(c, want.filter((p) => !T.has(p.k)));
    await connect(c, different(T)); lap('its connectors are set: it is complete');
    return finish();
  }
  async function rollback(idn, f) {
    const name = f.file || json(idn, 'copy.json')?.file || stop(`no copy of ${idn} on this computer. The Implementation Log says on whose computer one is ("Production copy").`);
    const buf = fs.existsSync(name) ? fs.readFileSync(name) : load(idn, path.basename(name)) || stop(`${name} is not on this computer; the Implementation Log says who has it`);
    const copy = open(buf);
    if (copy.meta.idn !== idn) stop(`this copy belongs to another account, not to ${idn}`);
    const c = await client(idn);
    await quiet(c, f.wait);
    const ok = await restore(idn, c, copy, f.whole);
    log(ok ? `BACK: ${idn} is as it was at ${copy.meta.at}.` : 'NOT CLEAN: read the list above.');
    log(`Row for the Implementation Log:\n  Production brought back: ${path.basename(name)} on ${idn}, ${now().toISOString().slice(0, 16).replace('T', ' ')} UTC, yes by ${f.live}.`);
    return ok;
  }

  // ---- the command
  return async function run(argv) {
    const [mode, what, ...rest] = argv;
    const flag = (n) => { const i = rest.indexOf(n); return i < 0 ? '' : rest[i + 1] || ''; };
    const M = what && fs.existsSync(what) ? JSON.parse(fs.readFileSync(what, 'utf8')) : null;
    const idn = M?.target || what || '';
    given = what || '';
    if (!['plan', 'prepare', 'backup', 'switch', 'verify', 'rollback', 'copies'].includes(mode) || !idn) stop('plan | prepare | backup | switch | verify | rollback | copies, then the manifest or the account ID');
    if (!/^[A-Za-z0-9_]+$/.test(idn)) stop('the file is not there, and this is no account ID');
    if (['plan', 'prepare', 'switch', 'verify'].includes(mode) && !M) stop(`${mode} needs the manifest`);
    const f = { live: flag('--allow-live'), row: flag('--row'), file: flag('--file'), whole: rest.includes('--whole'), wait: Number(flag('--wait') || 0) };
    if (['switch', 'rollback'].includes(mode)) {
      if (flag('--confirm') !== idn) stop(`pass --confirm ${idn}`);
    }
    if (['prepare', 'switch', 'rollback'].includes(mode) && blank(f.live)) stop('pass --allow-live "<who said yes, when>"');
    if (mode === 'plan') return plan(M);
    if (mode === 'prepare') return prepare(M, f);
    if (mode === 'backup') { await backup(idn, flag('--by')); const R = M && json(idn, 'release.json'); if (R) log(next('switch', M, R.whole)); return true; }
    if (mode === 'copies') { copies(idn); return true; }
    if (mode === 'verify') return verify(M);
    return mode === 'switch' ? doSwitch(M, f) : rollback(idn, f);
  };
}

// one line for every failure: the library's own error carries the request with its access token
export const line = (e) => (e instanceof Stop ? `STOPPED: ${e.message}` : e?.response ? `FAILED: ${e.response.status} ${str(e.config?.method).toUpperCase()} ${e.config?.url}` : `FAILED: ${e?.message || e}`);

async function platform() {
  let cli;
  try { cli = fs.realpathSync(execFileSync(process.platform === 'win32' ? 'where' : 'which', ['newo'], { encoding: 'utf8' }).split(/\r?\n/)[0].trim()); } catch { stop('the Newo CLI is not on this computer: `npm i -g newo`, then `newo login`'); }
  const dist = path.dirname(cli), get = (n) => import(pathToFileURL(path.join(dist, n)).href);
  const env = await get('env.js');
  env.initializeEnvironment?.();
  const [api, auth, archive, zip, v2, store] = await Promise.all(['api.js', 'auth.js', 'designer-v2/customer-archive.js', 'zip.js', 'designer-v2/api.js', 'designer-v2/storage.js'].map(get));
  const md5 = (d) => crypto.createHash('md5').update(d).digest('base64');
  const linkOf = async (c, idn) => {
    const l = (await v2.listCustomerLinks(c, idn))[0];
    if (!l) return null;
    return l.registry_idn && l.module_idn ? { type: 'registry', data: { registry_idn: l.registry_idn, module_idn: l.module_idn, module_version: l.module_version ?? null } } : { type: 'local', data: { project_version_id: l.project_version_id } };
  };
  const versions = {
    active: async (c) => new Map((await Promise.all((await v2.listV2Projects(c)).map(async (p) => [p.idn, await linkOf(c, p.idn)]))).filter(([, l]) => l).sort(([a], [b]) => (a < b ? -1 : 1))),
    activate: (c, idn, link) => v2.createCustomerLink(c, idn, link),
    ready: async (c, link) => link.type === 'registry' || v2.getProjectVersion(c, link.data.project_version_id).then((v) => v.status === 'published', (e) => { if (e.response?.status === 404) return false; throw e; }),
    known: async (c, d) => { if (d.module_version && !(await v2.listModuleReleases(c, d.registry_idn, d.module_idn)).some((r) => r.version === d.module_version)) stop(`the registry has no ${d.registry_idn}/${d.module_idn} ${d.module_version}`); },
    // a draft made from the running version, so only the files that differ travel; published = checked and built, not active
    load: async (c, { idn, files, title, prefix }) => {
      const there = (await v2.listV2Projects(c)).some((p) => p.idn === idn);
      if (!there) await v2.createV2Project(c, { idn, title: title || idn, description: '' });
      const from = there ? (await linkOf(c, idn))?.data.project_version_id : null;
      const id = await v2.createProjectVersion(c, { project_idn: idn, version_prefix: prefix || idn, ...(from ? { source_project_version_id: from } : {}) });
      const V = new store.VersionFiles(c, id), have = async () => new Map((await V.list()).map((x) => [x.path, x.md5Hash]));
      const old = await have();
      await pool([...files].filter(([n, d]) => old.get(n) !== md5(d)), ([n, d]) => V.write(n, d), 8);
      await pool([...old.keys()].filter((n) => !files.has(n)), (n) => V.remove(n), 8);
      const got = await have();
      if (got.size !== files.size || [...files].some(([n, d]) => got.get(n) !== md5(d))) stop(`${idn}: the files of the new version are not complete; run prepare again`);
      try { await v2.publishProjectVersion(c, id); } catch (e) { const code = e.response?.status; if (code >= 400 && code < 500) stop(`${idn}: the platform refused the version: ${str(e.response.data?.reason).slice(0, 400)}`); }
      for (let i = 0; i < 150; i += 1) {
        const v = await v2.getProjectVersion(c, id);
        if (v.status === 'published') return { type: 'local', data: { project_version_id: id } };
        if (v.latest_error_message) stop(`${idn}: the platform refused the version: ${str(v.latest_error_message).slice(0, 400)}`);
        await new Promise((r) => setTimeout(r, 2000));
      }
      return stop(`${idn}: the version was not built within 5 minutes`);
    },
  };
  const all = async (c, url, params) => { const out = []; for (let page = 1; page < 200; page += 1) { const d = (await c.get(url, { params: { ...params, page, per: 100 } })).data, l = Array.isArray(d) ? d : d.items || []; out.push(...l); if (l.length < 100) break; } return out; };
  const know = {
    agents: async (c) => new Map((await all(c, '/api/v1/bff/personas/search', { is_linked_to_agent: true })).filter((p) => p.agent?.idn).map((p) => [p.agent.idn, p.id])),
    articles: async (c, id) => (await all(c, '/api/v1/akb/topics', { persona_id: id, order_by: 'created_at' })).map((t) => t.topic || t),
    add: async (c, id, list) => {
      const at = new Date().toISOString().replace('Z', '000');
      const rows = list.map((t) => ({ topic_name: t.topic_name, topic_summary: t.topic_summary, topic_facts: t.topic_facts || [], source: t.source, labels: t.labels || [], confidence: t.confidence ?? 100, created_at: at, updated_at: at }));
      for (let i = 0; i < rows.length; i += 100) await c.post('/api/v1/akb/import', rows.slice(i, i + 100), { params: { persona_id: id } });
    },
    remove: async (c, id) => {
      for (let i = 0; ; i += 1) {
        try { await c.delete(`/api/v1/akb/topics/${id}`); return; } catch (e) {
          if (e.response?.status === 404) return;
          if (e.response?.status !== 429 || i > 4) throw e;
          await new Promise((r) => setTimeout(r, 1000 * Number(e.response.headers?.['retry-after'] || 10)));
        }
      }
    },
  };
  // the event that builds the contract anew from the settings of the account
  const install = (c) => c.post('/api/v1/events/connector', { event_idn: 'cv2_install', connector_idn: 'system', integration_idn: 'system', project_idn: 'naf' });
  return {
    api, archive, versions, know, install, createZip: zip.createZip, yaml: createRequire(cli)('js-yaml'),
    client: async (idn) => api.makeClient(false, await auth.getValidAccessToken({ idn }), { idn }),
    links: async (c) => new Map(await Promise.all((await api.listProjects(c)).map(async (p) => [p.idn, JSON.stringify((await v2.listCustomerLinks(c, p.idn)).map((l) => [l.project_version_id, l.updated_at]))]))),
  };
}

if (process.argv[1] && import.meta.url === pathToFileURL(fs.realpathSync(process.argv[1])).href) {
  process.umask(0o077);
  const end = (e) => { console.error(line(e)); process.exit(2); };
  process.on('uncaughtException', end).on('unhandledRejection', end);
  try { process.exit(await promote(await platform())(process.argv.slice(2)) ? 0 : 1); } catch (e) { end(e); }
}
