# Session Log

A record of every AI-assisted working session on Unmapped: what was asked, what was done,
what was decided and what comes next. A new session, local or cloud, reads the latest entry
to continue the work without the original chat.

`PROJECT-STATUS.md` stays the source of truth for the state of the project. These files
explain how it got there.

## Sessions (newest first)

| Date | Session | Outcome | Status |
|---|---|---|---|
| 2026-12-20 | [ML training and open data](2026-12-20-ml-training-and-open-data.md) | All six models trained on synthetic plus weak data; discovery and API integration tested; real annotated data still needed | In progress |

Sessions before 2026-12-20 are not logged here. See `PROJECT-STATUS.md` and the git history.

## Rules

1. **One file per session**, named `YYYY-MM-DD-short-topic.md` after the start date. Copy [`_TEMPLATE.md`](_TEMPLATE.md).
2. **Continue the same file** when a session is resumed or moved to the cloud. Do not start a second one.
3. **Update it as you work:** add a row to the prompt log after each request, and refresh *Current state* and *Next steps* before you finish. Commit it with the work it describes.
4. **English only.** Translate Urdu and Roman Urdu prompts into clear English; keep the meaning, not the wording.
5. **Keep it compact:** one or two sentences per prompt and per response. Link to files instead of pasting code or output.
6. **Be accurate.** Record failures, unfinished work and synthetic-only results as such.
7. **Never write** passwords, API keys, tokens, phone numbers, email addresses or raw social-media content.
8. **Add the session to the table above**, newest first.
