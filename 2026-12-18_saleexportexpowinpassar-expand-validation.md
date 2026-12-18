---
commit_ref: 20de6957946386997b7b77d4467a8952f91b843d
title: "sale_export_expowin_passar expand validation"
author: "laurens kooijman <laurenskooijman@gmail.com>"
session_id: 01a289c7-c270-76e1-84a3-829c93cceb60
action: implement
state: completed
date_completed: 2026-12-18
harness: pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 25791
output_tokens: 8173
---

# sale_export_expowin_passar expand validation

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos
- Update the todo list while working on task

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

In `sale_export_expowin_passar` models/sale_order.py the validation is done like this. The error that comes back is only one, even if there are multiple errors. Can "assertValid" give an exception for all errors? or is the printing of the error variable wrong?

Find out if all errors can be posted in the body and implement.

Validation:
``` python
    def _validate_expowin_passar_xml(self, root):
        """
        Validate the given XML root with the ExpoWin Passar XSD schema.

        :return: The validation error, or ``None`` when the XML is valid.
        """
        self.ensure_one()
        schema_file_path = file_path("sale_export_expowin_passar/data/XMLImportSchema_V2.0.xsd", check_exists=False)
        if not Path(schema_file_path).exists():
            return self.env._("The validation schema could not be found.")

        schema_root = etree.parse(schema_file_path)
        schema = etree.XMLSchema(schema_root)
        try:
            schema.assertValid(root)
            return None
        except etree.DocumentInvalid as err:
            return err
```

How `errors` is transfered into text:
``` python
      if errors:
            body += self.env._(
                "%(br)sThe generated XML file failed to pass the validation.%(br)s%(errors)s",
                br=Markup("<br/>"),
                errors=errors,
            )
```

## Worklog

@Clanker Add a summary here once the task has been completed.

### Investigation

`schema.assertValid()` does collect every error, but the raised
`etree.DocumentInvalid` only exposes the *first* one through `str(err)` (and
`err.args[0]`). The full set sits in `err.error_log` / `schema.error_log`, so
both the exception and the printing were at fault: only error #1 was strung
into the chatter body.

### Changes

- `models/sale_order.py`
  - `_validate_expowin_passar_xml` now uses `schema.validate(root)` and returns
    a list with the message of *every* entry in `schema.error_log`, or `[]`
    when the XML is valid (the missing-schema message is wrapped in a list too).
  - `generate_expowin_passar` joins the errors with `<br/>` and escapes each
    message, so every error gets its own line and XML content cannot break the
    chatter markup.
- `tests/test_expowin_passar.py`
  - Mirrored the new function and updated the three call sites.
  - Added `assert_all_errors_are_reported()`: an order with a too long client
    number, a lower case country code, a two letter incoterm and an unknown
    language returns five errors in one run.

### Verification

`python tests/test_expowin_passar.py` passes all groups. A rendered body looks
like:

```html
ExpoWin Export XML created<br/>The generated XML file failed to pass the validation.<br/>error 1<br/>error 2
```

@Clanker If author confirms results set frontmatter state to completed, otherwise to aborted. Update date, harness, sandbox, provider and model. If you have access to session info update token count. Finally, update the changelog with the most important changes.
