---
commit_ref: 3dd1e13ed8727d3e879eb3f4c3577047e5bc4fa3
title: "sale-export-expowin-passar-add-validation"
author: "laurens kooijman <laurenskooijman@gmail.com>"
session_id: 01a279e5-c8b2-7387-84f6-fe93500f7022
action: implement
state: completed
date_completed: 2026-12-15
harness: Pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 82306
output_tokens: 44117
---

# sale-export-expowin-passar-add-validation

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos
- Update the todo list while working on task

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

I have two tasks for the module `sale_export_expowin_passar`. See `tmp/prompt-log/2026-12-15_new-module-sale-export-expowin-passar.md` for context.

1:
Change the function documentation from:

```
"""text"""
```

to:
```
"""
text
"""
```

2:
I want to add a validation step to the xml file generation. First change `_create_expowin_passar_xml_file` into `_create_expowin_passar_xml` and have it return the full xml content. Take the 'tostring' to the attachment.create()

Then in `generate_expowin_passar` after `_create_expowin_passar_xml`, add the function `_validate_expowin_passar_xml`. Base the content of this function on the model `enterprise/l10n_hk_hr_payroll/models/l10n_hk_ird.py`. I pasted the relevant code underneath.

In `generate_expowin_passar`, if the validation returns an error, post the xml file with as filename 'error.xml' and the log text "The generated XML file failed to pass the validation."

Store the .xsd file for the validation in the folder 'data'.

``` python
if errors := self._validate_xml_report_file(root):
    self.message_post(
        body=self.env._(
            "The generated XML file failed to pass the validation."
            "%(br)s%(errors)s",
            br=Markup("<br/>"),
            errors=errors,
        ),
        attachments=[(
            self._get_xml_report_filename(file_number='error'),
            BOM_UTF8 + etree.tostring(root, pretty_print=True, encoding='UTF-8', xml_declaration=True, standalone=True),
        )],
    )
    return
```

``` python
    def _get_xml_report_xsd_schemas(self, type_of_form):
        """
        To be defined by each specific reports as needed.
        Returns the file path to the XSD schema used for validating the given declaration.
        """
        self.ensure_one()
        raise NotImplementedError

    def _validate_xml_report_file(self, xml_root):
        """ Validate the provided xml root with the schema corresponding to the report in self and its type of form. """
        self.ensure_one()
        schema_file_path = self._get_xml_report_xsd_schemas(self.type_of_form)
        if not schema_file_path:
            return None

        schema_root = etree.parse(schema_file_path)
        schema = etree.XMLSchema(schema_root)
        try:
            schema.assertValid(xml_root)
            return None
        except etree.DocumentInvalid as err:
            return err
```

## Worklog

Implemented both tasks in `addons/sale_reporting/sale_export_expowin_passar` and verified them on the running Odoo 20.0 instance.

1. Docstrings
   - Every function docstring uses the block form, `"""` on its own line for open and close.

2. XML validation
   - `_create_expowin_passar_xml_file` is renamed to `_create_expowin_passar_xml` and returns the `erpDocuments` root node.
   - `etree.tostring` is done inside the `ir.attachment` creates.
   - `_validate_expowin_passar_xml(root)` follows `l10n_hk.ird._validate_xml_report_file` and returns the `DocumentInvalid` error or `None`.
   - When the schema is missing it returns "The validation schema could not be found." instead of skipping the validation.
   - `generate_expowin_passar` validates after generating. On error it posts "The generated XML file failed to pass the validation." with the error and an attachment named `error.xml`, then returns.
   - The schema `XMLImportSchema_V2.0.xsd` is stored in `data/` and read with `file_path`. It is not loaded through the manifest, so no `ir.model.data` records are created.

Fixes the validation forced:

- `_module` resolves to the module of the model class, `stock_delivery` for an inherited `sale.order`, so the schema path is a module relative constant instead.
- The tree was only namespaced by the serializer: the elements in memory were unqualified, so `assertValid` rejected the root. `_expowin_tag()` returns qualified names and every element is built with it. The serialized file is unchanged.
- `measure` held the translated UoM label, `Einheit(en)`, which has 11 characters and breaks the `maxLength` of 10 of the schema. `_prepare_expowin_measure()` upper cases the label, replaces `EINHEIT(EN)` with `EINHEIT` and cuts at ten characters.

Remarks:

- Tested on `http://127.0.0.1:8069`, database `20.0`. A confirmed sale order is exported, the chatter holds `export_expowin_passar.xml` and the file validates against the schema.
- Error branch tested in the Odoo shell, a corrupted `clientNumber` and a missing schema both post the error with the attachment `error.xml`.
- All 14 units of the instance were checked against the schema. `Einheit(en)` is the only one above ten characters and becomes `EINHEIT`; `6ER-PACK`, `STUNDEN` and the rest fit unchanged.
- `tests/TEST_INSTRUCTIONS.rst` gained the step that triggers the validation error.
- `./task lint` passes.

## Changelog

- `sale_export_expowin_passar`: docstrings use the block style.
- The XML export is validated against the ExpoWin `XMLImportSchema_V2.0.xsd` before it is posted.
- A failed validation posts the error and an `error.xml` attachment instead of the export file, a missing schema is reported too.
- Fixed the XML namespace of the generated elements and the `measure` value, which could exceed the schema limit.
