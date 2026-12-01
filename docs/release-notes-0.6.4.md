# 0.6.4

Rebuild the custom-module DLL (Save ship on a ship with custom modules) and install the work tree after updating.

- Campaign Mk II refits can take 0–99 campaign turns, defaulting to 2. Timed refits charge Tylium up front and keep the ship at the shipyard until completion.

- **Officer skills** retain their extended rank lookup when Save ship rebuilds the DLL, so branches with more than three choices can open in the Academy.

- The Quorum Status income total includes Tylium granted by officers alongside colony income.

- **Ship prefab stats** surfaces marine strength, boarding, repair, DRADIS range, turn rate and munition cooldown for ships with those fields.

- Commander Captain abilities can specify a display row independently of their unlock rank.

- Commander rank extensions report XP overflow before writing any level table.

- The commander editor accepts Command nodes through rank 100 and reports which rank an invalid schedule would end at.

- CIC officers keep Charismatic on campaign load when their configured tree offers it.

- The Academy can respec an officer by replaying earned promotions through the configured skill offers while preserving rank and XP.

- Commanders can learn Cross-Training Captain abilities that share a configurable portion of Fleet Strength with secondary subsystems across their fleet.

- Module subsystem links can target individual ability stats, including jamming range, repair amounts, EMP blast radius, and support ability output.

- The Academy places a compact Respec button alongside the officer’s existing actions.

- Fixed the Academy skill tree failing to open for officers with additional Command nodes and restored Respec button placement on first opening the tree.

- Fixed missile slots staying locked when a combat round ends before a salvo finishes.

- Mercury Mk II salvos fire at a faster cadence when needed to fit the remaining combat round.

- Added configurable, fleet-wide Posture Discipline commander abilities. Learned variants stack up to 100% subsystem posture penalty reduction.

- Matched the Mercury Mk II base CIC posture range to the Mercury Mk I.

- Made the full commander trait and skill descriptions scroll within a bounded box during fleet placement.

- Enabled 3:2 resolutions such as 2256 × 1504 in the fullscreen graphics options.

- Listed built-in patches in the editor’s DLL Settings, including 3:2 fullscreen support and the commander trait scroll box.
