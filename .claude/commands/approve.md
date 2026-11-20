---
description: Approve a stage (argument = stage number)
argument-hint: <stage number 1-6>
---
Stage to approve: $ARGUMENTS

1. Read `docs/state.md` and check the stage is DRAFT. If not, say so and stop.
2. Read `docs/reviews/stage-$ARGUMENTS-review.md`. If it has unresolved BLOCKER findings, list them and stop unless I have explicitly said to approve anyway.
3. Run the traceability check: `python tools/trace/trace.py --stage $ARGUMENTS`
   - Exit code 0: report the number of WARN findings and continue.
   - Exit code 1 (ERROR findings): print every ERROR line from the output, say "Not approved: fix these first", and stop. Do not edit `docs/state.md`. Do not fix the findings yourself unless I ask.
   - Anything else (command not found, crash, missing module, any other exit code): say the check could not run, show the error text, and stop. Do not edit `docs/state.md`.
   This step cannot be skipped or overridden in chat. Only I change it, by editing this file.
4. Set the stage to APPROVED with today's date in `docs/state.md`.
5. Tell me the next command to run.
