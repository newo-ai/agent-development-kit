# Rules for every apply and deploy

- G3. Never re-create or wipe a Studio-created agent to apply a contract. The layer goes into its one attribute (5A step 5); every §6 setting and the Studio knowledge base stay as they are. After each apply run the §7 read-back (check O).

- G5. Platform health before every deploy and every run (new check Z for §7). "Subscriptions not found" stopped a reference run for over five hours and was found only after a silent call. Before a deploy and before each run, fire one probe event on the target and on each caller org and see it handled in the log; if any org answers "Subscriptions not found", stop, do not deploy, and ask the user for Update in the Builder UI on the named orgs (only the UI restored it so far).

- G7. The model matters. S, T, X and Y were found on Gemini 3.8 with native tools. On another model or with native tools off, verify each of them in the first call instead of assuming it holds or does not apply.

- G15. Two more read-backs after a deploy: the knowledge-base topic count is unchanged by the apply, and the install report shows no "no such slot in the template".

---
Where the § references lead (open one only when the step needs it):
- §5A: `../../nfb-design/SKILL.md`
- §6: `../SKILL.md`
- §7: `checks-a-r.md`
- checks A-R, AL: `checks-a-r.md`; S-AK: `checks-s-ak.md`; AM-AO: `checks-from-runs.md`
