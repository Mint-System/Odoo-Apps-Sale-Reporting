---
commit_ref: 0d3cddf157049d40a5d5df67a74e903391577eaf
title: "sale_export_expowin_passar add test script"
author: "laurens kooijman <laurenskooijman@gmail.com>"
session_id: 01a28819-78e0-74ca-99f7-c7de890af45c
action: implement
state: completed
date_completed: 2026-12-18
harness: pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 193270
output_tokens: 42328
---

# sale_export_expowin_passar add test script

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos
- Update the todo list while working on task

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

Like in the module in this link, I want you to add a test script to the module `sale_export_expowin_passar` in the folder tests. `https://github.com/Mint-System/Odoo-Apps-Vertical-SaaS/blob/18.0/license_ocad/tests/test_ocad.py`

It should be a .py file.

Copy the functions out of sale_order.py.

Create an object, I think a dictionary would be best, that represents the sale order and can be given to the functions.

Fill the fields with relevant data vor a correct and failing xml file.

Then let the functions run on the objects and assert whether the outcome is as expected. 

Through print, report the outcome.

## Worklog

@Clanker Add a summary here once the task has been completed.

- Added `sale_export_expowin_passar/tests/test_expowin_passar.py`, modelled on the
  `license_ocad` test script: a standalone script (`python tests/test_expowin_passar.py`).
- The functions of `models/sale_order.py` are copied one by one, so a single method can be
  pasted over its function. The first parameter is the order object instead of `self`;
  sibling calls are plain function calls. The Odoo API is replaced by its plain
  equivalent (`ensure_one` dropped, `self.env._` a string, `fields.Date.to_string` ->
  `date().isoformat()`, `file_path` -> `SCHEMA_PATH`). No `bind()` and no stub module.
- The sale order is a dict of `SimpleNamespace` records (`make_sale_order()`,
  `make_partner()`, `RecordSet` with `filtered()`); overrides build the failing variants.
- Valid case asserts header, items, packages, exchange rate rounding, unit measure
  shortening (10 chars) and the XSD validation result (no error).
- Failing cases assert the XSD errors: client number > 3 chars, lower case country code,
  two letter incoterm, description > 35 chars, HS code > 8 digits, plus a `ValueError`
  for an unconfirmed order.
- All checks print `True`/`False` with the outcome; the generated XML is printed too.
- No `tests/__init__.py`, since the script is not run by the Odoo test runner.
- Lint passes except the expected `print-used` pylint hint.

@Clanker If author confirms results set frontmatter state to completed, otherwise to aborted. Update date, harness, sandbox, provider and model. If you have access to session info update token count. Finally, update the changelog with the most important changes.
