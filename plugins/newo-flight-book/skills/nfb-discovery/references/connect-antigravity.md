# Connect Knowledge Studio in Antigravity

Correct on 23.12.2026: checked against Google's own pages ([MCP](https://antigravity.google/docs/mcp), [settings](https://antigravity.google/docs/settings), [marketplace](https://antigravity.google/docs/marketplace)) and the app itself. Google changes this app often: if a screen looks different, open the MCP page again, and correct this file.

**Do not explain it from memory.** Asked how to connect a server, Antigravity's agent answers "Additional Options (...) → MCP Servers". That menu is in the Antigravity **IDE**, another program. In the Antigravity **app** the user looks for it and finds nothing. A second trap: for a user who chose "Knowledge Work" at the first start, the app **hides** the list of MCP servers until one setting is changed.

## 1. Your part: add the server yourself

Do this before you send the steps, so that the user only has to sign in. The file belongs to the user and holds their other servers too, so ask first, in one line: "May I add Newo Knowledge Studio to the settings of your Antigravity? Nothing else in them changes." After the "yes", save a copy of the file next to it, open `~/.gemini/config/mcp_config.json` (Windows: `%USERPROFILE%\.gemini\config\mcp_config.json`), keep everything that is there, and add this one entry under `mcpServers`:

```json
{
  "mcpServers": {
    "newo-knowledge": {
      "serverUrl": "https://app.knowledge.newo.ai/mcp"
    }
  }
}
```

- The key is `serverUrl`. `httpUrl` and `sseUrl` do not work in Antigravity. No key, no token, no `headers`: the user signs in with Google.
- Read the file back: valid JSON, the other servers still there, `newo-knowledge` only once, and not also in the project's `.agents/mcp_config.json`.
- Installing the plugin `newo-knowledge` does not add the server here: Antigravity ignores the plugin's `.mcp.json`.
- The user says no, or you may not write the file: the user adds the server by hand (section 3).
- **Then the restart, before the steps of section 2** (why: `connectors.md`, "Restart the app after adding a server"). Write `session-log.md`, and send only this: "I have added Newo Knowledge Studio. Please quit Antigravity completely (Cmd+Q on a Mac; closing the window is not enough), open it again with the same project folder, and write: Continue <business>." The sign-in steps come after the restart.

## 2. The user's part: the message

Send it in the user's language, as it is: one action per line, with what they will see. It is longer than a usual connector message; that is fine, and the welcome message may end with it. Leave no step out. Keep the names of the buttons in English, as they are on the screen.

> I have added Newo Knowledge Studio to your Antigravity. What is left is to sign in, about two minutes:
>
> **Make the list of servers visible**
> 1. At the bottom left, click **Settings** (the gear).
> 2. Open **General** and find **Interface Layout**.
> 3. Choose **Software Engineering**. Nothing else changes for you, and you can switch back later. *(No "Interface Layout" there? Then you have a work account and need no change: go to step 4.)*
>
> **Sign in**
>
> 4. Close the settings. On the left, click **Plugins**.
> 5. At the top right, switch from **Marketplace** to **Installed**.
> 6. Scroll down to **MCP Servers**. You will see **newo-knowledge** with a red dot and a red line "Error: … Unauthorized". This is fine: it only means that you have not signed in yet.
> 7. Click **Authenticate** next to it. Your browser opens.
> 8. Sign in with Google. On the next page keep **All my organizations, including future ones**, leave the ticks as they are and press **Allow** once. If the page shows an error, do not press Back: tell me.
> 9. The browser shows a code. **Copy it**, go back to Antigravity, paste it into **Enter authorization code** and click **Submit**.
>
> When the red line is gone, write "done" here.

Then call `whoami`. If the tools are not there: ask the user to quit Antigravity completely once more, open it again in the same project folder and write "Continue <business>" (write `session-log.md` first). The browser shows `{"error":"invalid_request"}` in place of the code: `connectors.md`, the paragraph with this error.

## 3. When something is different

Give the user only the row that fits, not the table.

| What the user sees | What it is, and what to say |
|---|---|
| There is no **MCP Servers** under Installed, only Plugins | The layout is still Knowledge Work: steps 1 to 3. The change works at once, without a restart. |
| "No plugins found for newo-knowledge" and a button "Search … in the Marketplace" | They used the search field. Knowledge Studio is not in the Marketplace: do not press the button. The server is lower on the same page, under **MCP Servers**. |
| "MCP Servers" is there, but without `newo-knowledge` | The app was not quit after the server was added: quit it completely and open it again. Still missing: your entry is not in the file, or the JSON is broken; check section 1 yourself. |
| Red "Unauthorized" | Not signed in yet: step 7. |
| Another red error | Look for `httpUrl` or `sseUrl` in the file, change it to `serverUrl`, then **⋮ → Restart**. |
| The browser said Allow was given, but the red line stays | The code was not pasted: step 9. If the field is gone, press **Authenticate** again. |
| "Customizations" in place of "Plugins" | An older version of the app: the same page under its old name, or update the app. |
| The user cannot find "Additional Options (...)" | That was the menu of the IDE. Say sorry in half a sentence and send the steps above. |

**Adding the server by hand** (only if you could not write the file). After steps 1 to 5, under **MCP Servers**: click **+**, then **+ Custom** next to the search field; paste `https://app.knowledge.newo.ai/mcp` into **Server URL** and click **Continue**; as **Name** write `newo-knowledge`; leave **OAuth client** on **Automatic**; click **Add**. Then steps 7 to 9.

**Antigravity IDE** (a code editor; the chat is in a side panel): the same file. **…** at the top of the agent's side panel → **MCP Servers**, and sign in there. **Antigravity CLI:** type `/mcp`, press Enter, choose `newo-knowledge` ("Auth Needed"), press Enter, choose **Authenticate**, paste the code into the terminal.

## 4. Then Google Sheets

Only after `whoami` answered, in its own message. Google Sheets is a plugin of the Marketplace, not an MCP server that you add:

> 1. On the left, click **Plugins**, then **Marketplace** at the top right.
> 2. Find **Google Sheets** (by Google) and click **Add**.
> 3. If a sign-in opens, choose the Google account in which the project's sheet should be.

*(To confirm on a real project: the sign-in screens, and that the plugin can do everything the Flight Book needs, coloured text and conditional formats included.)* Check with a small write and a format in the new Flight Book before you rely on it.

---
Where this file is used: `connectors.md` (d), the order of the connectors and the rules for the consent screen; `../../nfb-harness/SKILL.md`, preflight steps 1 and 3.
