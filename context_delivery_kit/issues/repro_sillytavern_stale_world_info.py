"""Minimal repro: an open chat keeps sending the World Info content it cached, after the entry was changed elsewhere.

Runs the user steps of the issue in a real browser (Playwright), typing only into the chat box and the World Info
panel. No LLM: the Custom (OpenAI-compatible) source points to a port where nothing listens; SillyTavern prints the
outgoing request ("Chat Completion request:") on the server console before it fails, and that is what is checked.
Run: python repro_sillytavern_stale_world_info.py <SillyTavern folder> <empty data folder>
"""
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ST, DATA = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
PORT, URL = 8125, "http://127.0.0.1:8125/"
QUESTION = "What does Sergeant Vane say about the gate?"
CONSOLE = DATA / "server_console.txt"


def last_prompt_state():
    """Which state the last request printed by the server carries."""
    reqs = CONSOLE.read_text(encoding="utf-8", errors="replace").split("Chat Completion request:")
    last = reqs[-1] if len(reqs) > 1 else ""
    return f"request #{len(reqs) - 1}: " + ", ".join(re.findall(r"Sergeant Vane is (\w+)", last) or ["(no request)"])


def type_and_send(page, text):
    page.fill("#send_textarea", text)
    if page.is_visible("#send_but"):
        page.click("#send_but")
    else:
        page.press("#send_textarea", "Enter")
    time.sleep(4)


def open_tab(browser):
    page = browser.new_page()
    page.goto(URL)
    page.wait_for_selector("#send_textarea", timeout=60000)
    time.sleep(3)
    ok = page.locator(".popup .popup-button-ok").first  # first-run welcome dialog (language and name): accept it
    if ok.is_visible():
        ok.click()
        time.sleep(1)
    return page


DATA.mkdir(parents=True, exist_ok=True)
log = open(CONSOLE, "w", encoding="utf-8")
server = subprocess.Popen(["node", "server.js", "--port", str(PORT), "--listen", "false", "--browserLaunchEnabled",
                           "false", "--dataRoot", str(DATA)], cwd=ST, stdout=log, stderr=subprocess.STDOUT)
try:
    for _ in range(90):
        try:
            urllib.request.urlopen(URL, timeout=2)
            break
        except Exception:  # noqa: BLE001
            time.sleep(1)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel="msedge")
        a = open_tab(browser)
        # 1. Connection: Custom source on a closed port (status check is bypassed for Custom).
        type_and_send(a, "/api custom")
        type_and_send(a, "/api-url api=custom http://127.0.0.1:9/v1")
        # 2. Lorebook: World Info panel > "Create" > name it VaneState; then one entry and make it active.
        a.click("#WIDrawerIcon")
        a.click("#world_create_button")
        a.fill(".popup-input", "VaneState")
        a.click(".popup-button-ok")
        time.sleep(2)
        a.click("#WIDrawerIcon")
        type_and_send(a, '/createentry file=VaneState key="Sergeant Vane" Sergeant Vane is alive.')
        type_and_send(a, "/world silent=true VaneState")
        # 3. Open a chat with the bundled character and ask about the NPC.
        type_and_send(a, "/go Seraphina")
        type_and_send(a, QUESTION)
        print("tab A, first message           ->", last_prompt_state())
        # 4. Second tab on the same SillyTavern: change the entry.
        b = open_tab(browser)
        type_and_send(b, "/setentryfield file=VaneState uid=0 field=content Sergeant Vane is dead.")
        disk = json.loads((DATA / "default-user" / "worlds" / "VaneState.json").read_text(encoding="utf-8"))
        print("file on disk after tab B edit  ->", [e["content"] for e in disk["entries"].values()])
        # 5. Back in tab A, without reloading.
        type_and_send(a, QUESTION)
        print("tab A, after the edit in tab B ->", last_prompt_state())
        # 6. Same thing when the file is edited on disk (text editor, sync tool, script).
        f = DATA / "default-user" / "worlds" / "VaneState.json"
        f.write_text(f.read_text(encoding="utf-8").replace("is dead.", "is wounded."), encoding="utf-8")
        type_and_send(a, QUESTION)
        print("tab A, after editing the file  ->", last_prompt_state())
        # 7. Reload tab A.
        a.reload()
        a.wait_for_selector("#send_textarea", timeout=60000)
        time.sleep(3)
        type_and_send(a, "/api-url api=custom http://127.0.0.1:9/v1")  # reconnect and reopen the chat, as after any reload
        type_and_send(a, "/go Seraphina")
        type_and_send(a, QUESTION)
        print("tab A, after reloading         ->", last_prompt_state())
        browser.close()
finally:
    server.terminate()
