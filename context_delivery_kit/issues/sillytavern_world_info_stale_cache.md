# [BUG] An open chat keeps sending cached World Info after the lorebook is changed elsewhere (another tab, device or the file on disk)

**Version:** SillyTavern 1.19.1 (`release@82b64a4`), also present on `staging@c96a1d0`. Node 24, Windows 11, default `config.yaml`, single user.

**Related:** #5864 covers lost *writes* when two windows are open. This report is about the *read* side, which also happens without a second window: a tab never revalidates a lorebook it has already loaded, so generations keep sending the old entry content until the page is reloaded. Nothing tells the user.

## Steps to reproduce

No model is needed. SillyTavern prints the outgoing request (`Chat Completion request:`) on the server console before contacting the backend, so an unreachable endpoint is enough.

1. Start SillyTavern (`npm start`) and open it in a tab (**tab A**). Accept the welcome dialog.
2. In the chat box, send `/api custom`, then `/api-url api=custom http://127.0.0.1:9/v1`. Nothing listens on port 9, so each generation will fail after the request is printed.
3. World Info panel → *Create* → name it `VaneState`. Then send:
   - `/createentry file=VaneState key="Sergeant Vane" Sergeant Vane is alive.`
   - `/world VaneState`
4. Send `/go Seraphina`, then `What does Sergeant Vane say about the gate?`. The server console shows the request with **`Sergeant Vane is alive.`**
5. Open SillyTavern in a second tab (**tab B**). Send `/setentryfield file=VaneState uid=0 field=content Sergeant Vane is dead.` Editing the entry in tab B's World Info panel gives the same result. `data/default-user/worlds/VaneState.json` now says `dead`.
6. In **tab A**, without reloading, send the same question. The request still contains **`Sergeant Vane is alive.`**
7. With a text editor, change `dead` to `wounded` in `VaneState.json`. Send the question in tab A again: still **`alive`**.
8. Reload tab A, reconnect (`/api-url api=custom http://127.0.0.1:9/v1`) and open the chat. Send the question: now **`wounded`**.

## Observed

The same steps, run in a headless browser that types into the chat box:

```
tab A, first message           -> request #1: alive
file on disk after tab B edit  -> ['Sergeant Vane is dead.']
tab A, after the edit in tab B -> request #2: alive
tab A, after editing the file  -> request #3: alive
tab A, after reloading         -> request #4: wounded
```

## Expected

A generation should use the lorebook as it is on the server. Failing that, the user should be told that the copy in the tab is older than the saved one.

This matters when World Info holds state that changes during play (who is alive, where the party is). The same thing happens with `listen: true` and a phone plus a desktop, and when lorebooks are edited by scripts or sync tools.

## Where

`public/scripts/world-info.js`:

- `loadWorldInfo()` (`:2036-2042`) returns the `worldInfoCache` entry whenever one exists, with no check against the server copy;
- the cache is filled at `:2054` and only updated by the tab's own save (`:4183`) or delete (`:4361`).

## Proposed fix

Any of these, from cheapest to most complete:

1. Drop the cache entry on `visibilitychange`/`focus`, so a tab that comes back to the foreground reloads its lorebooks.
2. Have `/api/worldinfo/get` return the file's `mtime` (or an ETag). Before a generation, `loadWorldInfo` sends a conditional request and reuses the cache only on `304`.
3. At minimum, when a save from another tab is detected (mtime newer than the cached one), show a toast saying the lorebook changed and offer to reload it.
