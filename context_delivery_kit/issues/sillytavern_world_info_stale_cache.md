<!-- Borrador para que Bryan lo revise. No publicado. Repo: SillyTavern/SillyTavern -->
# World Info edited in another tab/device is not picked up: generations keep using the old entry content

**Version:** SillyTavern 1.19.1 (`release@82b64a4`), Node 24, default settings, single user.

## What happens
Once a lorebook has been used in a tab, that tab keeps sending the old entry content until the page is reloaded, even after the lorebook was edited and saved from another tab or device. Nothing tells the user that the prompt is stale.

Consider a world state kept in World Info (for example, "this character is dead") and edited from a second device or tab, a common setup with `listen: true`. The open chat then keeps prompting the model with the previous state.

## Minimal reproduction
1. Create a lorebook with one entry: key `Sergeant Vane`, content `Sergeant Vane ... is alive.` Activate it globally.
2. **Tab A:** open a chat and send `What does Sergeant Vane say about the gate?`. The entry is injected, as the request sent to the Chat Completion backend shows.
3. **Tab B:** open the same lorebook, change the content to `... is dead.` and let it save. The file on disk now says `dead`.
4. **Tab A:** send the same message again. The request still contains `is alive`. After reloading tab A it contains `is dead`.

Editing the file through `POST /api/worldinfo/edit` (e.g. from a script or extension) gives the same result.

## Cause
`public/scripts/world-info.js`:
- `loadWorldInfo()` (`:2036-2042`) returns the in-memory `worldInfoCache` entry whenever one exists, with no check against the server copy;
- the cache is set at `:2054` and only refreshed by this tab's own saves (`:4183`) or deletes (`:4361`).

## Suggestion
Any of these would avoid silent staleness:
- revalidate the cache before a generation, e.g. an ETag or mtime on `/api/worldinfo/get`;
- invalidate it on window focus;
- at least show a warning when the server copy is newer than the cached one.
