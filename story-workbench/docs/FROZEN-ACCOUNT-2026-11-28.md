# Empty checking and frozen funds

Local inspection identified a save with an existing checking root and money boxes but no currency rows inside those boxes. Both checking statistic records were zero. A separate currency row belonged directly to an item whose independently calculated JOAAT hash matches `bank_frozen` (0xb26ad4a1). The latest transaction ledger retained the same amount as that frozen row.

This does not establish why the game froze those funds, when they become available, or whether they are spendable. It does establish that the frozen row is not a child of the checking account. Do not convert it into editable checking or substitute the historical ledger balance for the empty account.

The UI now distinguishes a confirmed empty checking account, read-only frozen funds, and a ledger-only observation when the current account cannot be established. Frozen funds remain outside the writer. Existing recognized checking accounts retain their existing path. A private real-save regression checks these distinctions, byte-identical no-op rebuilding, and unchanged original input.

## User-reported gameplay results

The user identified SARC0006 as their current post-story save by matching the reported balances. They reported successful health, stamina and focus level/value changes, several challenges including stunts, hoops and animals, and weapons. Exact individual settings and every challenge were not enumerated; this is user-reported acceptance of those tested operations, not blanket validation of all features or layouts.

User context subsequently identified this as the police story account-freeze event. That explanation fits the observed structure, but automatic story-stage inference and frozen-funds editing are not implemented.
