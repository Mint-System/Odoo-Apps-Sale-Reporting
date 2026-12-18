---
commit_ref: 20de6957946386997b7b77d4467a8952f91b843d
title: "sale_export_expowin_passar remove points from tariff"
author: "laurens kooijman <laurenskooijman@gmail.com>"
session_id: 01a289d2-cecf-7594-b297-0875e9732033
action: implement
state: completed
date_completed: 2026-12-18
harness: pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 17533
output_tokens: 4087
---

# sale_export_expowin_passar remove points from tariff

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos
- Update the todo list while working on task

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

In the module `sale_export_expowin_passar` The field HS-code, which goes into tariffNumber, can contain points. But the Schema does not allow this.

Make sure that the HS-Code has its points removed.

eg
"1324.12.34" should become "13241234"


## Worklog

@Clanker Add a summary here once the task has been completed.

- Added `_prepare_expowin_tariff_number()` to `SaleOrder`, returning the HS code with dots removed (`(hs_code or "").replace(".", "")`).
- `tariffNumber` in `_prepare_expowin_order_items()` now uses this helper, so `1324.12.34` is exported as `13241234`.
- Mirrored the helper into `tests/test_expowin_passar.py` (the standalone copy of the model methods), changed the sample line to a dotted HS code `8523.49.10`, and added `test_tariff_number()` covering dotted, plain, empty and `None` input.
- `python3 tests/test_expowin_passar.py`: all checks pass, including XSD validation of the dotted HS code. `pre-commit run --files ...`: ruff check/format pass; the remaining pylint `print-used` warnings are pre-existing in the standalone test script.

@Clanker If author confirms results set frontmatter state to completed, otherwise to aborted. Update date, harness, sandbox, provider and model. If you have access to session info update token count. Finally, update the changelog with the most important changes.

### Changelog

- **Fix:** the HS code is exported without points in `tariffNumber`, so `1324.12.34` becomes `13241234` and passes the ExpoWin Passar XSD.
