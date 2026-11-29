# Workbench validation — 2026-11-27

Version: 0.9.0-local-preview.1. Engine: Save Garage be272cbf4d99fd399bd4a9342287bd05514ff5a5.

## Verified locally

- Nine synthetic import/export tests pass: bounded raw input, explicit ASAV rejection, version/index bounds, support preservation, archive paths/duplicate names, slot collisions, slot count, atomic refusal and exact no-op entry bytes.
- 31 offline integration checks pass on a preserved decoded story sample. These exercise no-op; cash; ammo; health; synchronized time; existing armour; player meter/skills; criminal profile; relationship; levels; fog; one offered gun addition; one gym membership; a named statistic; and a combined edit.
- Five local API readers (slot, world, completion, full statistics and save sections) return successfully with no reported reader errors on that sample.
- Foreign Origin, a missing custom request header, a hostile Host header and a stale source hash are refused.
- Console discovery/transfer, service sign-in/network checks and updater actions are rejected by this entry point. No console or external service was contacted during local sample processing.
- Combined HTTP export reparses with the expected health and changed cash. A browser-selected gun addition also successfully creates a second local export through the review/confirmation workflow.
- All 15 standalone feature outputs pass the independent MIT JSAV parser and inventory-array reader, with 82 indexed blocks each. This is structural corroboration, not evidence that every gameplay invariant is satisfied.
- Original preserved input SHA-256 remains unchanged throughout experiments.
- A two-slot ZIP test combines health edits to a banked sample and an early-story sample, preserving both support entries and original input bytes.
- The downloaded Python executable has a valid Authenticode signature from the Python Software Foundation.

## Not established

No new console restoration, game load, spending, gun usage, completion/progression behavior or save/reload acceptance test has been performed for this edition. Not every upstream completion option, every advanced scalar, every gun or every save layout has been exhaustively tested. Upstream labels are reports from upstream, not this project's own certification. Owned-vehicle editing is absent. Exported files remain decoded.

Private fixtures, detailed manifests and test outputs are outside the source/package. The package contains source and a portable runtime, never those private samples.

## Desktop 0.10.0 follow-up

The 31 offline integration checks pass again against the updated money engine. Nine local input/export tests and four new desktop-authentication/stack-cap tests pass. The compiled desktop startup/close self-test exits 0: WebView2 loaded the local document, the host closed, and its own listener stopped (independently probed afterward). The user also observed the native desktop window. Violet palette was visually checked through the same local UI assets. Native file-picker and Save-dialog interaction and all gameplay acceptance remain for user testing; no console restoration was performed.

## 2026-11-28 release follow-up

The earlier "not established" sections describe the historical test state at their dates. The project owner now reports selected health/stamina/focus levels and values, weapons and challenges (stunts, hoops, animals and some others) working on their identified post-story PS5 save. Exact settings for every option were not enumerated. Do not generalize this report to all features or cross-platform gameplay.

The frozen-account private regression confirms an empty checking inventory, zero checking statistic mirrors, a separate `bank_frozen` parent, a retained historical ledger, byte-identical no-op reconstruction and unchanged original ZIP. Nine import/export safety tests pass after the correction. See docs/UPDATE-2026-11-28.md for the other automated checks and known untested areas.
