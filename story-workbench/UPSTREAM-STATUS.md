# Upstream source review — 2026-11-27

Reviewed Save Garage v1.32.1, commit 1ffbe0e15016d66dac0babc2f5cff7e472bc9a31, against our previous be272cbf4d99fd399bd4a9342287bd05514ff5a5 snapshot.

The functional change is a cap of 100 extra 85,000 bank stacks. Upstream issue #21 reports severe payment slowdowns with 3,218 stacks; a separate 12-stack example reportedly ran normally. These are upstream reports, not our gameplay tests, and they do not establish that 100 stacks are always safe or spendable.

Integrated the updated engine/money.py and added the corresponding warning to our customized UI. Did not overwrite our desktop interface, disable validation or install the upstream auto-updater. Existing originals and private sessions are excluded from source/package.

Source: https://github.com/NotHGM/save-garage/commit/1ffbe0e15016d66dac0babc2f5cff7e472bc9a31

Future checks: scripts/Check-Upstream.ps1 reads the public latest-commit metadata and compares it to this pinned baseline. New changes require source-diff review and relevant regression checks before adoption. This does not schedule background monitoring or automatically install new code.

## 28 November update
Integrated Save Garage 1.34.0 through 3b75acabfef0e00d122a3f82bea7bb74b68670de: capacity bars, mirror repair, bank limit repair, translated cross-slot drafts. Local-only routes remain enforced. See docs/UPDATE-2026-11-28.md for tests, licensing and gameplay limits. Hash reference c6869d5. Americas source accessible again, development discontinued by its author; not incorporated.

