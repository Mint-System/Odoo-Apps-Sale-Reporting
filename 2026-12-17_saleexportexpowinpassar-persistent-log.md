---
commit_ref: efefc1d740c45125007118bd2376e480f3b7921c
title: "sale_export_expowin_passar-persistent-log"
author: "laurens kooijman <laurenskooijman@gmail.com>"
session_id: 01a282f5-17be-776c-b590-0b0ad376a1ea
action: implement
state: completed
date_completed: 2025-12-17
harness: Pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 557746
output_tokens: 81761
---

# sale_export_expowin_passar-persistent-log

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos
- Update the todo list while working on task

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

In the module `sale_export_expowin_passar` a message is posted in the chatter. I want to make it so that only one message is shown in the chatter. 

To do that, store the attachment link in the field `passar_xml_id` on the sale order. Add the storage to the attachment creation. 

Create a separate function that is responsible for finding the previous message using the new field and unlink the message + attachment when available. Include this in the function `generate_expowin_passar`.


## Worklog

@Clanker Add a summary here once the task has been completed.

- Final design: the XML file is linked to the sale order, not posted in the chatter.
- `generate_expowin_passar` creates the file and posts the message "ExpoWin Export XML created", appending the validation errors when the validation fails.
- `_create_attachment` unlinks the attachments of the previous export first, so the order always holds a single file.
- `_get_expowin_passar_attachments` finds the previous export attachments by name (`export_expowin_passar.xml`, `error.xml`).
- `passar_message_id` and the chatter message lookup are gone; the field removal needs a module upgrade.
- Bumped the module version to `20.0.1.0.2` and rewrote `tests/TEST_INSTRUCTIONS.rst` and the `CHANGELOG.md` entry.
- Verified over JSON-RPC on the local database: three exports leave one attachment on the order and post one message each; the error to success flow replaces `error.xml` with `export_expowin_passar.xml`.
- Note for the author: earlier attempts to remove the old chatter message failed because `mail.message.unlink()` only notifies partners and users of the message (`odoo/addons/mail/models/mail_message.py:905`), and `Store` bus payloads built in a button call are serialized empty. The attachment-list approach avoids both problems.

@Clanker If author confirms results set frontmatter state to completed, otherwise to aborted. Update date, harness, sandbox, provider and model. If you have access to session info update token count. Finally, update the changelog with the most important changes.
