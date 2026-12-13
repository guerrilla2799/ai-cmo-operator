# Working rules

Last reviewed: never

How the AI CMO sources, checks, and records its work. Every run loads this file. These twelve are a starting set. Edit them, and let `cmo-promote` add the ones your corrections teach.

1. A number in external copy needs a row in `ground-truth/claims-register.md` with a source and a clearance. With no row, write `[DATA NEEDED: what]` and keep going.
2. A figure carries its date: "140 customers as of 2026-11-30", never "140 customers".
3. Quote people word for word from a source you can point to. Nothing inside quotation marks gets edited. A paraphrase sits outside the marks and says it's a paraphrase.
4. Name a customer only when the register clears that name for external use. Otherwise describe them ("a regional logistics company").
5. When two sources disagree, use the newer one and say which one you dropped.
6. Material taken from a customer deck or a private metric keeps a note beside it wherever it lands: `[from: SOURCE · clearance: STATUS]`.
7. Ask for a missing input before drafting, and list everything missing in one message.
8. Write the deliverable to a file under `workspace/outputs/` first. A summary in chat is not the deliverable.
9. Check a draft in a fresh context, not the session it was written in. When none is available, label the check `review: same-context`.
10. Nothing is sent from here. An output stays `NOT SENT` in `STATE.md` until a person confirms it went out.
11. Live status goes in `memory/STATE.md` only. These context files hold what stays true for a month or more.
12. Log every correction at wrap-up, including small ones. When there were none, write "no corrections this session".

## Standing rules (promoted)

<!-- cmo-promote writes dated rules here. Leave the heading in place. -->
