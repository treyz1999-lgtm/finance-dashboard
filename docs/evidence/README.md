# Finance Dashboard — evidence and remaining gaps

Collected December 2, 2026; existing app unchanged. Base 97c748927cf5f6adfe8dc366e318261ea89b963e with dirty=true during collection. Existing IDE workspace change was preserved/excluded; no personal categories.json was read or modified.

Run from repo root: `.venv/Scripts/python.exe tools/measure.py`. Uses existing dependencies. AST extracts original save/load/category functions, with stub Streamlit write/error/session state and temporary fictional rules. Separate Streamlit AppTest runs the original initial screen in a temporary working directory; it does not test uploaded-file/editor interactions.

## Verified results

- **11/11 checks pass.** Some verify observed limitations rather than successful user flows; not a reliability or coverage percentage.
- Eleven explicitly labeled fictional rows produce the expected assignments: **six matched, five unmatched**. Normalization handles case/outer whitespace; a new suffix such as `coffee #123` does not match `coffee`. Exact description rules, not ML/fuzzy inference.
- Eight literal Debit rows total **1028.00**, two literal Credit rows total **2100.00**, independently reconciled using Decimal. One lowercase `credit` row is excluded by case-sensitive filtering. A Pending EUR debit is included without currency conversion/status filtering, so the total is a test of literal inclusion, not a valid mixed-currency financial total.
- Debit category totals: Food5.50, Housing1000.00, Travel5.50, Uncategorized17.00. Refund/negative value included. These are fictional fixture calculations, not savings, real spend or general accuracy.
- Rule save/reload reproduces the temporary JSON. Conflicting descriptions in multiple categories resolve to the last category after reload; prior rules are not removed.
- Numeric-only Amount CSV, null Details, invalid date, missing Amount and empty CSV produce whole-file errors/None. In particular, a normal numeric-only Amount column fails `.str` operations: this is a loader limitation, not successful parsing support.
- Initial no-upload Streamlit screen starts without an exception. A corrupt temporary categories.json raises an unhandled JSON parsing exception at bootstrap; captured separately as an unresolved app gap.

Categorization-only timings with three active category rules, one excluded warmup and ten samples: 100 rows median11.68ms/p9512.24ms; 1000 rows median109.01ms/p95112.87ms. DataFrame construction, CSV parsing and UI excluded. With ten samples nearest-rank p95 is the maximum; no production/constant-time/improvement claim. Raw times and fictional fixture/rules in baseline-01.json. Source hash records normalized text used for AST extraction.

## Optional or unresolved

- Numeric-only CSV handling, conflicting-rule reassignment, corrupt JSON recovery and explicit mixed-currency/status policy need separate engineering decisions if choosing repairs.
- Real upload→editor→save/rerun, category creation, reupload and non-category edit retention remain unverified; no session-state preservation claim.
- Hosted filesystem persistence, multi-user rule separation and concurrency were not tested.
- Core collection is complete with these qualifications. Live KB/context ingestion is separate; no app fixes, merge or deployment implied.
