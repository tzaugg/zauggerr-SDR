# Repository Guidelines

## Project Structure

This workspace currently has no project source, tests, or assets. When introducing the first module, document where source code, tests, and any runtime assets live. Follow the chosen language or framework’s conventional layout so contributors can find related files readily.

## Build, Test, and Development

No build, test, or local run commands are available yet. When adding tooling, document the exact commands for installing dependencies, building if applicable, running locally, and running the test suite. Verify those commands from the repository root before including them in the setup instructions.

## Coding Style and Testing

Use the naming and indentation conventions of the language you introduce. Once formatter or linter configuration exists, use it for files you change. Name tests for the behavior they verify and follow the test runner’s discovery conventions. When you fix a bug, add a regression test if the test setup supports it. Document any coverage threshold alongside the command used to check it.

## Commits and Pull Requests

No Git history is available in this checkout to establish a commit convention. Use a short, imperative subject such as `Document local setup`. In pull requests, summarize the change, describe how you verified it, link the relevant issue when one exists, and include screenshots for visible interface changes.

## Vault Context

When a request refers to the user's background, interests, existing hardware,
builds, or Pi setup, open `piVault/Topic Router.md` before answering or starting
work. This applies to requests like “bring up the SDR build,” “pull up my Pi
context,” “check my MeshCore builds,” and “use my work background,” even when
the vault is unnamed or a topic name is misspelled.

Match the request to the router's topics and aliases. Read the matching notes and
follow links relevant to the request. If several topics match, use the relevant
notes together or ask which build the user means if that changes the answer.
Name the notes used and flag details the vault has yet to record. Treat requests
to bring up context as read-only unless the user also asks for changes.

Keep `piVault/Topic Router.md` as a routing index. Its entries contain only
linked topic titles and routing tags or aliases. Store app inventories, audits,
hardware details, procedures, and other substantive content in dedicated notes
under `piVault/Topics/`. When creating a topic note, add its title link and
relevant aliases to the router, then make future content updates in that note.

## Session Handoff

When the user sends `/log` as a message or asks to log the session for a fresh
chat, read and follow `skills/log/SKILL.md`. The request authorizes saving the
handoff and updating relevant Obsidian topic notes. When the user asks to resume
from the last session, open `piVault/Latest Session.md` and follow relevant note
links. If the handoff file is absent, report that no session has been logged yet.
