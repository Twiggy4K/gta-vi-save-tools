# GTA VI Story Workbench — START HERE

## 1. Download the current desktop editor

**[Download Story Workbench for Windows x64](https://github.com/Twiggy4K/gta-vi-save-tools/releases/tag/v0.11.0-desktop-preview.3)** — a separate, broader experimental editor with a native desktop window, Wallet, Arsenal, Stats, Progress, Player & world and advanced inspection.

**[START HERE: Workbench instructions and screenshots](story-workbench/README.md)** · [Changelog](story-workbench/CHANGELOG.md) · [Tested features and limits](story-workbench/VALIDATION-WORKBENCH.md)

Under **Assets**, download **GTA6-Story-Workbench-0.11.0-desktop-preview.3-Windows-x64-GPL.zip**. **Do not choose Source code, the checker, or the older 0.5.1 editor.** Right-click the ZIP → **Extract All** → open **Start-Desktop.cmd**. Close old editor windows first.

Python is included; **no Node.js installation is needed for Workbench**. Microsoft WebView2 is required; Windows often already has it.

## 2. Follow the current HOW-TO

### [HOW TO USE STORY WORKBENCH — STEP-BY-STEP](story-workbench/README.md#start-here)

**Back up → get your story save → decode → edit → encode/encrypt → verify → restore → save/reload.**

Open your own decoded story-save ZIP and select the exact slot you intend to load. Review changes and export **edited-decoded-save.zip**. The export is still decoded: compatible game encoding and PS5-container encryption are separate steps. Decrypt a copy of the encrypted result and verify it against the intended export before restoring. Transfer the encrypted container, never the decoded SARC/ZIP. Keep the encrypted download paired with its verified return.

Use separate **Original**, **Edited**, **Encrypted**, and **Verification** folders. Keep untouched backups. Workbench itself does not upload saves or restore console data. An external service used separately may require sign-in and receive your save/account metadata. Match the original account profile; only use **Swap Endian** if you have established that its bytes were reversed.

## Features and tested results

Wallet, Arsenal, Stats, Progress, Player & world, advanced statistics, save inspection, research names and supported cross-slot editing are available. Feature availability depends on the save. No owned-vehicle/garage generator or direct trophy editor is included.

The project owner reports selected health, stamina and focus levels/values, weapons, and challenges including stunts, hoops and animals working on a post-story PS5 save. Other features and layouts remain experimental. Sixteen automated Workbench tests, a private frozen-account regression and packaged desktop startup checks passed.

**Story account freeze:** money held under `bank_frozen` is separate from checking and remains read-only. An older ledger balance is not necessarily available checking money. Unknown layouts are labelled rather than guessed.

[Current changelog](story-workbench/CHANGELOG.md) · [Validation and limits](story-workbench/VALIDATION-WORKBENCH.md) · [Frozen-account findings](story-workbench/docs/FROZEN-ACCOUNT-2026-11-28.md)

## Need help?

Send the version, exact error, selected slot, step that failed and balances shown in game. Do not post private saves, account IDs or keys publicly. **ASAV** needs another game-level decoding step; **wrong balances** may mean the wrong manual save/autosave; **unknown or disabled fields** should remain unchanged.

This is an unofficial modified Save Garage edition, **GPL-3.0 with retained NOTICE**, not the independently written MIT editor below. Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage). No private saves, account identifiers or proprietary game inputs are included. See [license scope](LICENSE-SCOPE.md) and [credits](story-workbench/CREDITS.md).

![Story Workbench desktop](story-workbench/docs/images/desktop-home.png)

## Older independent editor — legacy only

**0.5.1 is not the current Workbench download.** Its separate money/stash workflow and strict return checker remain available below. The limits, testing counts and Node.js requirements in this collapsed section apply to that older tool, not Workbench.

<details>
<summary>Show legacy 0.5.1 download and instructions</summary>


Edit supported **story-mode** cash, checking, Family Savings and bed stash values on your PC.

### Legacy 0.5.1 download

**[DOWNLOAD THE WINDOWS PORTABLE EDITOR](https://github.com/Twiggy4K/gta-vi-save-tools/releases/tag/v0.5.1-stash-preview.1)**

Under **Assets**, choose **GTA6-Decoded-Editor-0.5.1-stash-preview.1-Windows-x64-Portable.zip**. **Do not choose “Source code” or the checker.** Right-click → **Extract All** → open **Start-Editor.cmd**. Node.js is included.

**Close old editor windows.** The new window title says **0.5.1-stash-preview.1**, and it includes a **Bed stash** field. Older three-field editors can reject early-game saves.

### Legacy HOW-TO

**[LEGACY 0.5.1 STEP-BY-STEP GUIDE](docs/START-HERE.md)**

**Back up → get your story save → decrypt → edit → encrypt → verify → transfer → save/reload.**

You need your own save, Windows x64, GarlicTransfer and compatible decoding/encryption. The tested website route needs GarlicSaves sign-in and shares your uploaded save/account metadata with that service; you do not need your own jailbroken PS5 for that route. Local GarlicMgr exports may need another game-level decoding step. Our editor does not bundle an ASAV decoder or request a worker key.

## Three things to get right

1. **Choose a story save:** its entry contains **SAVEDATASARC**. Not Player, SettingsProfileSettings or sce_sdmemory.
2. **Encrypt the editor's output:** upload **edited-decoded-save.zip**, not the original decrypted ZIP. If the website reversed your profile ID, follow the guide's conditional **Swap Endian** steps.
3. **Transfer the encrypted container:** use **SAVEDATASARC… from the encrypted download**. Never transfer **SARC… from a decrypted ZIP**.

Keep separate **Original**, **Edited**, **Encrypted**, and **Verification** folders. Keep untouched recovery backups.

## What can I edit?

| Supported layout | Editable amounts | Limits |
|---|---|---|
| Bank-era save | Cash, checking, Family Savings | 20,000 / 2M / 1M |
| Experimental stash save | Bed stash and an existing supported cash wallet | Stash preview policy 20,000; cash 20,000 |

In stash mode, bank/savings stay read-only. Missing cash wallets are not created. Unknown or ambiguous layouts refuse editing. The stash policy is not a verified game maximum.

## Stuck or seeing disabled boxes?

**[Troubleshooting and what to send us](docs/START-HERE.md#need-help-send-these-details)**

ASAV means the game file still needs decoding. An ambiguous mapping means this layout is not confidently supported—it does not mean you should force the values. Tell us the editor version, error and displayed game balances. Never post private saves, account IDs or keys publicly.

## Tested results and limits

A controlled PS5 bank-workflow test loaded the edits and preserved them after saving/reloading. An external volunteer also reported stash edit persistence; that sample used private local game-level rebuilding. Neither establishes support for every save. The separate **0xSavior** report of a PS5-derived save loading/saving/reloading in an Xbox-derived PC build does not establish general bidirectional conversion or retail Xbox support.

**70 automated checks pass.** Private samples and game-derived runtime inputs are not published. See [validation](docs/VALIDATION.md), [findings](docs/CURRENT-FINDINGS.md), [stash research](docs/STASH-RESEARCH.md), and [changelog](CHANGELOG.md).

## Developers and older tools

Source-only checkouts require Node.js 22+. Run the test command in [package.json](package.json). The read-only checker is separate from the editor. [Architecture](docs/ARCHITECTURE.md) · [advanced/historical workflow](docs/ADVANCED-WORKFLOW.md) · [legacy guide](docs/LEGACY-WORKFLOWS.md).

MIT for our independently written source; forks welcome. [License](LICENSE) · [credits](CREDITS.md) · [third-party notices](THIRD-PARTY-NOTICES.md). No affiliation with game/platform publishers. No saves, credentials, game executables or private codec inputs are bundled.

</details>
