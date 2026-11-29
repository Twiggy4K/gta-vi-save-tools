# GTA VI Story Workbench — START HERE

**Experimental local-file edition, 0.10.0-desktop-preview.1.**

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)

This is a modified version of Save Garage, not the official one. NotHGM does not make, check or support this edition. The broader editing engine and editing interface are upstream implementations, not independent discoveries by this project. See LICENSE, NOTICE, CREDITS.md and WORKBENCH-CHANGES.md. This GPL edition is separate from the independently written MIT editor.

## Start here

1. Double-click **Start-Desktop.cmd** (or desktop/StoryWorkbench.exe). The editor opens in its own Windows window.
2. No browser tab or address bar is needed. A Microsoft WebView2 Evergreen Runtime is required; Windows often already has it. Start-Workbench.cmd remains a browser fallback at `http://127.0.0.1:7285`.
3. Choose **Open a local save**, then choose your **decoded ZIP**. You may also open an already decoded JSAV/SARC or `memory.dat` file. A ZIP preserves the support files needed for the later encryption workflow.
4. Pick the save slot you actually intend to load in the game. An autosave and a manual save are different files.
5. Use the Money, Ammo, Stats, Completion or World tabs. The All stats and Save data tabs are advanced experimental tools. Change only what you intend to test.
6. Choose **Review** to see all pending changes, then **Build local export**. Confirm the notice.
7. Go to **Export** and download **edited-decoded-save.zip** and its change manifest. Every export combines the last saved choices for all slots in this import; unsaved choices are excluded.
8. The result is **still decoded**. Use a compatible game-encoding and PS5-container encryption workflow separately. Do not send the decoded ZIP or SARC directly to your console.
9. Before restoration, decrypt a copy of the encrypted result and verify the returned game/support files against the intended export using the existing strict editor checker. Match the original account ID; the website may display its bytes in reverse order. Use Swap Endian only when you have established that it is reversed.
10. Restore manually with your established backup/transfer process, load the matching slot, check the feature, save, reload and confirm persistence. A valid JSON structure or successful export is not gameplay acceptance.

**No import, encryption, console restoration or public publishing is automatic.** This edition does not log in, upload, discover consoles, open transfer ports or install updates. A service used separately in your browser has its own privacy implications.

## What is available

The inherited engine provides money accounts, existing ammo, adding supported guns, named statistics, completion activities/checklists, world time, health/armour, player skills/meters/profile/relationship/owned vest, map fog, and advanced field editing. Availability depends on the save layout. Upstream validation labels remain visible and are attributed to upstream reports, not our own validation.

Vehicle **compendium discovery** is different from owning or spawning a vehicle. This source does not provide a garage/owned-vehicle generator. Trophies are not directly edited. Disabled upstream options stay disabled. A cash/stash field unavailable in this engine is not a reason to guess another field; the separate MIT stash preview remains available.

The bank can contain money shown in the phone but not spendable in shops. Extra stacks remain an explicitly experimental upstream option. Do not interpret the numeric maximum as a verified gameplay limit. Completion edits can change progression records and are more invasive than cash or ammo.

## Original files and private data

The file picker sends bytes only to the local server on this PC. The original input is copied into **private-workbench/session-…**. Each export has its own folder, decoded ZIP and manifest. Imported game files, account metadata and manifests remain private. This is **not** an anonymization tool.

Changes always start from the original imported slot. Saved choices for other slots are included in the next export. Older exports are retained. Opening a different input starts a new session and discards unsaved choices in the browser. Old files remain on disk.

Close the desktop window to stop its own local service. Pending choices prompt before closing, and a running export blocks normal closure. For the browser fallback, close its launcher or use Stop local server. The editor is bound to loopback only and uses port 7285 for the browser fallback and a separate temporary loopback port for each desktop window, separate from Save Garage's usual port. If that port is occupied, this launcher reports an error; it does not kill another program.

## Common problems

- **ASAV message:** PS5 container decryption did not decode the game's inner layer. Supply a decoded JSAV export from a compatible processor. No proprietary decoder or game inputs are bundled.
- **No save slots:** use the decrypted story-save ZIP containing `SARC0000`, another numbered SARC, or `memory.dat`, not Player, Settings, an encrypted container, or the entire console library.
- **Feature unavailable/layout error:** that feature cannot safely interpret this save. Leave it unchanged and keep the error for investigation.
- **No changes after loading:** verify the actual slot loaded; Continue often loads the autosave.
- **Exported ZIP is not encrypted:** expected. Local editing and console encryption are separate.
- **The browser cannot connect:** keep the launcher open; inspect its error. Do not run the old native launcher expecting the new web interface.

## Local validation

Read VALIDATION-WORKBENCH.md for what was actually exercised. New upstream features are experimental in this edition until separately confirmed in game. Our earlier money/stash successes do not certify every inherited writer or every save.

### Neon interface
The updated layout uses Wallet for money, Arsenal for ammo and guns, Progress for completion, and Player & world for world/player features. The sidebar takes you between Open, Edit and Export. About/credits remain available at the bottom. Editing and encryption requirements remain unchanged.

## Desktop edition

Custom Manrope/Rajdhani typography, violet/charcoal/peach identity and an original cosmic backdrop. The editable feature engine is still the credited GPL derivative. WebView2 SDK 1.0.4370.26 and font licenses are retained. The host has no native file-access bridge; the normal local file picker supplies selected bytes. Exports use a Windows Save dialog. External HTTPS links open in your regular browser only when clicked. Source: desktop/StoryWorkbench.cs. Build: scripts/build_desktop.ps1.

Upstream reviewed: Save Garage 1.32.1, commit 1ffbe0e15016d66dac0babc2f5cff7e472bc9a31. Its extra-bank-stack cap of 100 is integrated; the option remains experimental and spendability is not certified. Run scripts/Check-Upstream.ps1 for a read-only check before future updates. No automatic upstream code installation is enabled.
