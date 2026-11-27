---
name: log
description: Save a concise end-of-session handoff in the piVault Obsidian vault when the user sends /log or asks to log the session for a fresh Codex chat.
---

# Log the session

Treat the request as the session's final task. Use the conversation available to you and the current workspace state when it helps verify what happened.

1. Open `piVault/Topic Router.md` and the notes relevant to this session. Update those notes with durable facts, decisions, and verified outcomes that the conversation establishes. Preserve existing details and flag unresolved conflicts. Add a topic to the router when the session establishes a distinct topic worth finding again.
2. Write `piVault/Latest Session.md` as a concise handoff. Include the date, a short summary, links to relevant vault notes, what was completed and verified, any open questions or blockers, and the next actionable step. Clearly label pending plans. Include useful paths and commands when available. If the previous handoff has an unresolved item that still matters, carry it forward.
3. Keep credentials, secrets, and raw transcripts out of the vault. Use only details available to the current session. If missing context affects the handoff, say so in the note.
4. Verify the handoff and affected topic notes were saved. Reply with a brief confirmation and a link to the handoff, then end the turn.

For a fresh session, “resume from my last session” routes to the latest handoff through `AGENTS.md`.
