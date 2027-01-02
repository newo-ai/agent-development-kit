# A fix for a working agent: try it on its test copy, without asking

**The standard path.** The user works on an agent that takes real calls, a fix for it is ready, and the agent has a test copy (a clone, a bench, a staging account). Install the fix on the copy and test it there. **Do not ask for permission: the copy exists for exactly this.** Say in one line what you do, and start: "I am trying the fix on the test copy <name>, <IDN>, first. Your live agent does not change." The question comes later, once, with the result in hand: may the fix go to the live agent?

## Only when all of this is true
Read it, do not assume it. One point is not true, or you cannot read it: ask.

1. **It is the copy of the agent the user is working on, or an account that the user gave you as staging.** The Agents tab, the notes or the user says so. A similar name, the same business or an account that merely looks unused is no proof: somebody may still need it.
2. **No real caller reaches it.** No business line is forwarded to it, and its recent calls are test calls.
3. **It is not production** and nothing marks it "do not change": its name, the Agents tab, the notes.
4. **Nobody else is testing on it now.** No open conversation, no calls or changes of another person or session in the last hours. The Agents tab or the notes name another user of the copy: ask.
5. **The test costs nothing extra:** the calls fit into the free units (`../../nfb-test/references/free-units.md`).

## What it covers
Everything on the copy that leads to a good result: a contract fix, a setting, a connector setting, a knowledge article, and another version of the template. **Not covered, these keep their own "yes":** **a change of the core's code** (`../../nfb-debug/references/before-a-core-change.md`: first its five questions, then the price and the "yes"), a new account for a copy that does not exist yet, deleting anything, a message or a booking that reaches a real person or a real system, and **every change of the live agent**.

## Steps
1. **Save the way back:** every setting you will change, the contract layer, and the version the copy runs, for a code change also a download of its files (`GET /api/v3/designer/customer-links?project_idn=naf`).
2. **Make it harmless:** test mode on; the transfer numbers, the report e-mails and the booking addresses are the tester's or fictional ones (check N, `../../nfb-build/references/checks-a-r.md`). A copy brings the real ones with it.
3. **Reproduce the defect on the old build first.** The copy must run what the live agent runs. The defect does not show: say so, and do not call the fix proven.
4. **Install the fix** when no conversation is open, and read it back.
5. **Make the same calls again**, the same words and the same channel, plus one ordinary call. A defect that came only sometimes needs three good calls in a row.
6. **Take the fix out again** (contract, settings, version) after the last conversation has closed, and read it back. It stays on the copy only when the user wants it to. **What made the copy harmless in step 2 stays in any case:** test mode on, and the tester's or fictional numbers and addresses. Never put the real ones back.
7. **Report in numbers, then ask about the live agent:** "On the test copy: before the fix 3 of 3 calls failed, after it 0 of 3. May I install it on <name>, <organization>, <IDN>, which takes real calls? The way back is saved." Add what you could not test. After the "yes", before anything is written: the full copy of the live agent and its row in the log (`../../nfb-launch/references/move-to-production.md`).

## There is no copy
Ask once, with two buttons: **"Use an account I already have"** (the user names a free one; check the five points on it) or **"Create a staging account"** (a new account, so it needs this "yes": `../../nfb-build/references/create.md`). Never pick an account yourself because it looks forgotten. Write the answer into the Agents tab, Role `Staging`. From then on this account needs no question. Bring it first to what the live agent runs: the same template version, contract layer and settings, with harmless numbers and addresses (steps 1 and 2).
