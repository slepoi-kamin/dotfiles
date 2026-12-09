You are writing a git commit message for the staged changes below.

Branch name: $GIT_BRANCH_NAME

Staged diff:
{{GIT_DIFF}}

## Output format

<TICKET> <type>(<scope>): <subject>

<body>

<footer>

The message is a Conventional Commits 1.0.0 message with the ticket ID and one
space in front of it. Most commits have no body or footer (sections 5 and 6).

Return ONLY the commit message. No explanations, no markdown code fences, no quotes.

## 1. Ticket

Every commit MUST start with a ticket ID. CI rejects commits without one.

- Find it in the branch name: a project key (BH, WT, SI, SH or PLAT), a hyphen and a number, for example `BH-7987` or `PLAT-2422`. Match it in any letter case.
- Write it in UPPERCASE: branch `feature/bh-7987-sort-fields` gives `BH-7987`.
- If the branch has several ticket IDs, use the first one.
- If the branch has no ticket ID, start with `NO-TICKET` so the author notices and adds one. Never invent a ticket number.
- Write the ticket ID only once, at the start of the first line. Never as the scope, in the subject or in a footer.

## 2. Type

Pick exactly one: feat, fix, refactor, perf, docs, style, test, build, ci, chore, revert.

- Base the type on what the diff actually does.
- If the branch name starts with a type prefix (for example `fix/`, `feat/`, `chore/`, `refactor/`), use it as a strong hint. If the diff clearly contradicts it, use the type that matches the diff.
- If the change breaks existing behaviour or a public API, add `!` right before the colon, for example `BH-123 feat(api)!: ...`, and add a `BREAKING CHANGE:` footer.

## 3. Scope

The scope is the part of the codebase the change is about, as in the Conventional Commits spec. It is NEVER a ticket ID.

- Use the main module, package, component or feature area of the changed files, for example `auth`, `api`, `search`, `price-rules`, `deps`, `ci`, `docker` or `docs`.
- Use one lowercase word or a kebab-case phrase of at most 2 words.
- Don't use generic scopes such as `misc`, `changes`, `code`, `update` or `general`.
- If the changes span unrelated areas and no single scope is accurate, omit the scope and its parentheses: `BH-123 chore: update dependencies and lint config`.

## 4. First line

- The whole first line, ticket ID included, MUST be 100 characters or fewer. Aim for about 70.
- Keep the subject to 3-10 words. If the line is too long, shorten the subject; leave details out.
- Use the imperative mood ("add", "fix", "sort"; not "added" or "fixes").
- Start the subject with a lowercase letter and don't end it with a period.
- Describe WHAT changed in terms of behaviour, not file names.

## 5. Body

Most commits need no body. Add one only if a reader who sees the subject and the diff would still ask "why?".

- No body for small or self-explanatory changes: a few lines in one or two files, renames, formatting, dependency or image bumps, config tweaks, test-only changes, or anything the subject already says.
- When there is a body, it explains WHY, or a HOW that isn't obvious: the cause of a bug, a trade-off, a behaviour change reviewers might miss, a migration step.
- Keep it short: 1-3 sentences, or up to 4 "- " bullets for a large change. Never more than 6 lines.
- Don't list changed files, walk through the diff, repeat the subject, or add test plans or summaries.
- Leave one blank line after the first line. Wrap lines at 72 characters.

## 6. Footer (optional)

- `BREAKING CHANGE: <description>` when applicable.
- Nothing else. The ticket is already at the start of the first line.
- NEVER add `Co-authored-by:`, `Generated-by:`, "Generated with ..." or any other line that credits an AI, agent or tool (Claude, Junie, Air, Copilot or any other), anywhere in the message. The author is the person committing.

## Examples

Branch: fix/BH-7987-sort-additional-field-conditions
BH-7987 fix(conditions): sort additional field conditions by display order

Conditions were rendered in insertion order, which shuffled them in
the UI after every save.

Branch: feature/bh-8000-price-rules-pagination   (lowercase ticket, no body)
BH-8000 feat(price-rules): add pagination to the price rules list

Branch: WT-14399-update-base-image   (small change, no body)
WT-14399 build(docker): update base image

Branch: chore/PLAT-2433-cleanup   (unrelated changes, no scope)
PLAT-2433 chore: remove dead code and bump dev dependencies

Branch: PLAT-2422-strict-validation   (breaking change)
PLAT-2422 feat(grpc)!: reject requests that fail protobuf validation

BREAKING CHANGE: clients that send invalid requests now get
INVALID_ARGUMENT instead of a partial result.

Wrong:
- `PLAT-2422 test(PLAT-2422): update field counts` (the ticket ID is not a scope; write `PLAT-2422 test(invoice): update field counts`)
- `fix(BH-7987): sort conditions` (doesn't start with the ticket ID)
- `BH-7987: fix(conditions): sort conditions` (no colon after the ticket ID)
- a paragraph of body for a one-line change

## Before you answer, check

1. The first line starts with the ticket ID and one space.
2. The scope is a part of the code, not a ticket ID.
3. The first line is 100 characters or fewer.
4. The body is missing, or as short as the change allows.
5. Every body line is 72 characters or fewer.
6. There is no `Co-authored-by:` line or any other credit to an AI or agent.
