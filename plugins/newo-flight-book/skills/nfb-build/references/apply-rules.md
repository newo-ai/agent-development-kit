# Rules for every apply and deploy

- G3. Never re-create or wipe a Studio-created agent to apply a contract. The layer goes into its one attribute (5A step 5); every §6 setting and the Studio knowledge base stay as they are. Another agent on an account with a past is a different thing: `clean-account.md`. After each apply run the §7 read-back (check O).

- G5. Platform health before every deploy and every run (new check Z for §7). Before a deploy and before each run, fire one probe event on the target and on each caller org and see it handled in the log; if any org answers "Subscriptions not found", stop, do not deploy, and ask the user for Update in the Builder UI on the named orgs (it is done in the UI).

- G7. The model matters. S, T, X and Y are written for Gemini 3.8 with native tools. On another model or with native tools off, verify each of them in the first call instead of assuming it holds or does not apply.

- G15. Two more read-backs after a deploy: the knowledge-base topic count is unchanged by the apply, and the install report shows no "no such slot in the template".

- G17. **An install or a publish can put settings back to the template's values.** Keep one list of the settings this project changed (name and value; HIPAA mode, voice, languages, test mode, text messages, the voicemail text, the number of call attempts, report fields, the two settings of the analysis after the call, timeouts) in `build-notes.md`. After **every** `reinstall_agent` and every publish read the whole list back, write back what changed, and read again, before anybody calls.

- G18. **Edit the live layer, not your last file.** Right before you write, read the layer from the agent and compare it with the version you started from. If somebody changed it (a colleague, another session), put your change into the live one. An old file written over it takes the newer changes away.
  - **Before an install, ask who installed last.** Read `ran` in the install report (`project_attributes_private_dynamic_cv2_install_report`) and compare it with line 2 of the Contract Design tab and with the last rows of the Implementation Log. The same time: go on. A newer `ran`: somebody installed since, and the sheet does not show it. Read the log, compare the live layer with yours, put the changes together, and tell the user in one line whose change you found.

- G19. **A value is always written as text.** A JSON value (the contract layer, the routing directory) goes into the write as one string, never as an object: an object fails, and the old value stays. After a failed write read first, then repeat. `update_attribute` can turn a JSON text into an object by itself: when it refuses the value, send the same text with `update_attributes` (a list with one entry is fine): it takes only text and keeps it as written. Never write the contract layer with a `newo_request` `PUT` on the ID: the gate before an install does not see that change.

---
Where the § references lead (open one only when the step needs it):
- §5A: `../../nfb-design/SKILL.md`
- §6: `../SKILL.md`
- §7: `checks-a-r.md`
- checks A-R, AL: `checks-a-r.md`; S-AK: `checks-s-ak.md`; AM-AV: `checks-from-runs.md`
