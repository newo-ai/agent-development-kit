# Agent snapshot (`work/<agent>/testing/snapshot/`)

The static check reads the agent's configuration from a snapshot: files the assistant saves after
reading the agent through the **Newo Customer MCP**. No CLI, no export. The folder is under
`work/`, which git ignores. Nothing on the platform changes while the snapshot is taken.

## How to take it

1. **Account check.** **(to confirm: MCP arguments)** `get_customers` with `customer_idn`: say the
   business name and the IDN back
   to the person and get a "yes" (once per session).
2. **Settings.** **(to confirm: MCP arguments and fields)** `search_customer_attributes` without
   `query` returns every attribute. Save each
   one into `attributes.json` with `idn`, `title`, `group`, `value_type`, `value` and `truncated`
   as the tool returned them, with two changes:
   - **Mask secrets.** When an IDN contains `token`, `secret`, `password`, `passwd`, `api_key`,
     `apikey`, `auth`, `credential`, `private_key` or `bearer`, write `"<set>"` for a non-empty
     value (keep `""`, `true` and `false` as they are). The script refuses a snapshot with an
     unmasked value and names the IDN, never the value. Masking by IDN is the minimum: also replace
     any value visibly holding a credential with `"<set>"`, including a key or token inside a URL,
     JSON config with key, token or password fields, or a bearer header. Do not repeat it in chat.
   - **Private attributes** (`_private_` in the IDN) can be saved with `"value": null`: the checks
     read only the canvas among them, and it goes into its own file.
3. **Whole values where they matter.** **(to confirm: MCP fields)** For a `truncated` attribute that
   the checks read (phones,
   transfer settings, working hours, time zone, languages, FAQ, link settings, greetings), read
   it whole with `get_customer_attribute` and save the whole value with `"truncated": false`.
4. **Canvas.** **(to confirm: MCP arguments)** `get_customer_attribute` with
   `project_attributes_private_dynamic_workflow_builder_canvas`: before saving its value in
   `canvas.json`, replace any value visibly holding a credential (a key or token in a URL,
   bearer header or password) with `"<set>"`, as for attributes. No canvas: skip the file.
   The snapshot and `agent-profile.json` are private and stay in `work/` only. Reports may
   show canvas card titles: shorten any title holding personal data before saving it.
5. **Projects.** **(to confirm: MCP tools, arguments and fields)** `list_projects`, then
   `read_project_version_files` without `path` for each
   active version to list files. Use `auto_update` from `list_projects` if returned; otherwise
   read `project.yaml` and use `is_auto_update_enabled`. If neither returns it, write `null`;
   the check skips auto-update findings for that project.
6. **Knowledge.** **(to confirm: MCP tool and arguments)** For each agent folder
   (`agents/<agent_idn>` in the project's files), call
   `list_knowledge_base_topics` with `per=100`, paging until a page has fewer than 100 topics.
   Sum the pages and save the counts in `knowledge.json`. If the tool fails, leave that file
   out; the check reports knowledge as not read.

Then run:

```bash
python scripts/testing/static_check.py --snapshot work/<agent>/testing/snapshot --out work/<agent>/testing
```

## Files

`attributes.json` (required):

```json
{"customer_idn": "C_XX_EXAMPLE", "taken": "2026-12-04T10:00:00+00:00",
 "attributes": [
   {"idn": "project_business_name", "title": "Business name", "group": "Business",
    "value_type": "string", "value": "Example Dental", "truncated": false},
   {"idn": "example_integration_api_key", "title": "...", "group": "...",
    "value_type": "string", "value": "<set>", "truncated": false}]}
```

`canvas.json` (optional): the canvas value as JSON, with credentials masked and personal data shortened in titles.

`projects.json` (optional):

```json
{"projects": [{"idn": "naf", "version": "1.4.2", "auto_update": true,
               "files": ["project.yaml", "agents/ConvoAgent/flows/MainFlow.yaml"]}]}
```

`files` lists paths (strings, or objects with `path`); the check counts script files
(`.nsl`, `.nslg`, `.guidance`, `.jinja`, `.py`) and never reads them.

`knowledge.json` (optional):

```json
{"agents": [{"project_idn": "naf", "agent_idn": "ConvoAgent", "topics": 17}]}
```

A missing `canvas.json` uses the canvas attribute if it is whole; otherwise the check reports
`canvas-truncated` or `no-canvas` (the canvas was not saved and could be missing or not read).
A missing `projects.json` reports `projects-not-read`. Missing or invalid knowledge counts report
`knowledge-not-read`; no knowledge is reported only when the topic count is known to be zero.

## After a change

The snapshot is a copy. After any change to the agent, take the parts that changed again before
the next static check.
