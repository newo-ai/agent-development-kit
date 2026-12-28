# Scenario blocks tab (R3)

### 5A.4 Scenario blocks tab (R3)
Built from the **real** `update_session` the model received in a call that went through every scenario (the session's events and logs, read with `newo_request`), not from the contract source. One Lego element per row: `Layout | Scenario | Block | Kind | Text the model reads | Source in the contract | Chars`. Each step and each commit-phrase rule is its own row; each tool declaration is its own row; then the contract data that decides when the scenario runs (applies_when, auto_start, exit gate, entered by) and the gates.

_Repeated blocks._ A block identical to an earlier one reads `Same text as row N` (never start a cell with "=": Sheets takes it for a formula).

The SECTION row that opens a layout holds in Chars, in bold, the total of all blocks of that layout, tool declarations included, as a formula over the rows below it - on row 4: `=SUMIFS(G5:G$150,A5:A$150,A4,B5:B$150,B4)`, the same on every SECTION row with its own row numbers - so the size of each layout is seen at a glance.
