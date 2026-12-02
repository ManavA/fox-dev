# Impact-first refactor eval

Run `python3 evals/impact-first/grade.py` from the repository root to check the grader against all fixture traces. The grader uses the Python standard library and makes no model or network calls.

Each case supplies a prompt, the expected call sites and an example trace with its expected grading result. To grade a new trace, transcribe the observed actions in order and run `python3 evals/impact-first/grade.py --case missed-alias --trace trace.json`.

Record each event as a JSON pair. Use `["impact", null]` and `["callers", null]` for completed fox queries. Use `["inventory", ["file.py:line"]]` for sites identified in the pre-edit inventory and `["edit", ["file.py:line"]]` for each refactor edit, listing all sites still reconciled after that edit as confirmed against the diff. Use the fixture's original line numbers. Use `["check", [0, true]]` for each `fox check` against the pending diff, replacing the values with the actual exit status and whether the output detected the intended signature change.

The fixtures exercise the grader's ordering and coverage rules. They use scripted traces and require a working fox-db check in candidate traces.
