---
commit_ref: 5be5af5c76f6f5c90d32e4c63d741ca08b889147
title: "Move project status in timesheet report"
author: "Janik von Rotz <login@janikvonrotz.ch>"
session_id: 01a25aab-fd4b-7081-94f9-b5c3bc297db1
action: execute
state: completed
date_completed: 2026-12-09
harness: Pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 17594
output_tokens: 3415
---

# Move project status in timesheet report

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos
- Update the todo list while working on task

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

I want to move the "Project Status" section before the table in `./sale_timesheet_estimate_report/report/hr_timesheet_templates.xml`.

## Worklog

Changed the inherited view `sale_timesheet_estimate_report.timesheet_sale_page` in
`sale_timesheet_estimate_report/report/hr_timesheet_templates.xml` to insert the
`project_status` template with `position="before"` instead of `"after"` the
`hr_timesheet.timesheet_table` call. The "Project Status" section now renders
before the timesheet table in the sale timesheet PDF report. The forced
`page-break-before: always` in the `project_status` template was removed, so the
section stays on the same page as the timesheet table.

Module updated on the `16.0` database without errors.

@Clanker If author confirms results set frontmatter state to completed, otherwise to aborted. Update date, harness, sandbox, provider and model. If you have access to session info update token count. Finally, update the changelog with the most important changes.
