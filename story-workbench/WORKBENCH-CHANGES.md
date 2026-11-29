# Modified edition provenance

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)

Modified version, not official and not made, checked or supported by NotHGM.

Baseline: Save Garage commit **be272cbf4d99fd399bd4a9342287bd05514ff5a5**, upstream engine version 1.32.0. Source snapshot retrieved and inspected in the local research workspace on 2026-11-27. No upstream implementation code is placed in the independent MIT editor.

## Changes by this project

- Added `engine/workbench.py`, a loopback-only local-file host.
- Added bounded JSAV/ZIP import with index/JSON validation, duplicate/path checks and no archive-path extraction.
- Added original snapshots and atomic combined exports for multiple imported slots, with hashes and change manifests.
- Added same-origin Host/Origin checks, session cookie and custom request-header requirements for writes, and local-only API routing.
- Adapted the existing upstream UI to Open / Edit / Export, with explicit experimental export confirmation and no automatic network/console workflow.
- Replaced the app name and icon, retained copyright and required attribution, and marked the modified edition.
- Included official Python 3.13.7 Windows x64 embeddable runtime, its license, and a local launcher. The downloaded Python executable's Authenticode signature was checked as Valid, signed by the Python Software Foundation.
- Added local import/export tests and a beginner guide.

## Inherited implementation

The money, ammo, gun-addition, stats, completion, world/player, map and raw-field implementations, original UI design/logic, and underlying research come from Save Garage and its credited contributors. Their existing copyright, GNU GPL v3, additional NOTICE terms, and third-party notices are retained. See CREDITS.md for CoreyLyu76, earthonion and other contributors. This edition does not claim their work as ours.

The inherited source includes transfer/service/updater modules for source completeness, but the workbench entry point does not start them and its API rejects those operations. Use Start-Workbench.cmd, not engine/main.py.

## Not included

No proprietary game files, codec inputs, original or tester saves, account identifiers, service credentials or private runtime keys are included in the source/package. Private sessions and tests are separate. No owned-vehicle generator, automatic PS5 transfer, game-level codec, or platform encryption is newly implemented here.

## Distribution

This is a **GPL v3 + NOTICE** derivative. Retain the full corresponding source, license, NOTICE, credits, modifications record and different name/icon if distributing it. The bundled Python runtime retains its own license. The prior MIT editor remains separate. This preview has not been published to GitHub.

## Neon interface revision — 2026-11-27

Replaced the inherited page shell with a custom sidebar, original sunset/palm vector artwork, purple/peach identity, balance overview, horizontal editing categories, and new import/export layouts. Existing feature data attributes and engine requests are retained. About/credits are expandable, with the required upstream attribution still visible in the footer. Added smaller-screen layout rules and reduced-motion handling. Verified cash draft persistence across Wallet/Arsenal navigation and restored the prior saved selection after testing; no new save export or console operation was performed during the visual revision. Source/license provenance is unchanged.

## Desktop edition — 2026-11-27

Added a WinForms/WebView2 desktop host with a separate owned loopback service per window, instance-authenticated readiness/shutdown, process job cleanup, pending-choice confirmation and export-in-progress close refusal. Normal Windows file and export dialogs; external navigation is restricted. The violet/charcoal/peach palette follows user preference, with original cosmic vector artwork and Manrope/Rajdhani fonts. App source and build script are included. Microsoft WebView2 SDK and font licenses are retained. Integrated only the reviewed upstream 1.32.1 engine/money.py stack-cap changes (1ffbe0e15016d66dac0babc2f5cff7e472bc9a31) and corresponding UI warning; retained our own interface. No automatic upstream replacement. Browser fallback is port 7285; the old browser preview on 7284 is unchanged.
