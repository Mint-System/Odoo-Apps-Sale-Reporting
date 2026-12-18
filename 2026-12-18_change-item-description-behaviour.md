---
commit_ref: d51c9a727fefd5610ef2e24f7d337f81e6267a4c
title: "change item description behaviour"
author: "laurens kooijman <laurenskooijman@gmail.com>"
session_id: 01a288ab-0d93-7515-9abe-2262cc204e11
action: implement
state: completed
date_completed: 2026-12-18
harness: Pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 58365
output_tokens: 7970
---

# change item description behaviour

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos
- Update the todo list while working on task

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

In Module `sale_export_expowin_passar`, the one description line (description1) is limited to 35 characters, which is to little for most descriptions. There are in total 5 description lines available with 35 characters each.

Make the field mapped to item/description1 is split over the 5 description lines (description1, description2, description3, description4 and description5). Only add a next line to the xml file when it is necessary and when the description is larger than 5 times 35, truncate the text to fit the 5 fields.

Then, change the field mapping for the description to `sale_order.sale_order_line.product_id.display_name`.

## Worklog

- `models/sale_order.py`: the item description is now taken from
  `sale_order.line.product_id.display_name` and split over `description1` to
  `description5` by the new `_prepare_expowin_descriptions()` helper. Every line
  holds up to 35 characters and the text is cut at 5 x 35 = 175 characters.
  Empty lines are skipped, so `description2` to `description5` are only written
  when needed.
- Added the module constants `EXPOWIN_PASSAR_DESCRIPTION_LINES` (5) and
  `EXPOWIN_PASSAR_DESCRIPTION_LENGTH` (35).
- `tests/test_expowin_passar.py`: mirrored the model change and added
  `test_descriptions()` covering short, exact 35, 36, 175 and 200 character
  descriptions plus the resulting XML. The obsolete "description longer than 35
  characters" invalid-order case was removed, a long description is now valid.
- Verified with `python3 tests/test_expowin_passar.py` (all cases pass) and
  `pre-commit` for the module (all hooks pass).

Not verified: import into a running Odoo database (`task test-module`) because
no database was started.

@Clanker If author confirms results set frontmatter state to completed, otherwise to aborted. Update date, harness, sandbox, provider and model. If you have access to session info update token count. Finally, update the changelog with the most important changes.
