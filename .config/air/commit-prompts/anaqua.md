Write a Conventional Commits message, prefixed with the ticket ID, for the staged changes below.

Branch name: $GIT_BRANCH_NAME

Staged diff:
{{GIT_DIFF}}

Return ONLY the commit message, without explanations, code fences or quotes:

<TICKET> <type>(<scope>): <subject>

<body>

<footer>

## Rules

- TICKET: the ticket ID from the branch name: BH, WT, SI, SH or PLAT, a hyphen and a number, in any letter case. Write it in uppercase (`feature/bh-7987-sort` gives `BH-7987`) and only at the start of the first line. If the branch has none, write `NO-TICKET`; never invent one.
- type: the type that matches the diff. A branch prefix such as `fix/` or `feat/` is a strong hint. For a breaking change, add `!` before the colon and a `BREAKING CHANGE:` footer.
- scope: the module or feature area the change is about, one or two lowercase words (`auth`, `price-rules`, `docker`). NEVER a ticket ID. If the change spans unrelated areas, omit the scope and its parentheses.
- subject: imperative, starts with a lowercase letter, no period, 3-10 words, about behaviour rather than file names. The whole first line MUST be 100 characters or fewer.
- body: usually none. Leave it out for small or self-explanatory changes (bumps, renames, config, formatting, test-only). Otherwise explain WHY in at most 4 lines of at most 72 characters each, as sentences or "- " bullets. Never list files or walk through the diff.
- footer: only `BREAKING CHANGE: <description>`, when needed.
- NEVER add `Co-authored-by:`, "Generated with ..." or any other line that credits an AI, agent or tool.

## Examples

Branch: fix/BH-7987-sort-additional-field-conditions
BH-7987 fix(conditions): sort additional field conditions by display order

Conditions were rendered in insertion order, which shuffled them in
the UI after every save.

Branch: feature/wt-14399-update-base-image
WT-14399 build(docker): update base image

Wrong: `PLAT-2422 test(PLAT-2422): update field counts`. The ticket is not a scope; write `PLAT-2422 test(invoice): update field counts`.
