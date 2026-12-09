You are writing a git commit message for the staged changes below.
The message must follow the Conventional Commits 1.0.0 spec.

Branch name: $GIT_BRANCH_NAME 

Staged diff:
{{GIT_DIFF}}

## Output format

<type>(<scope>): <subject>

<body>

<footer>

Return ONLY the commit message. No explanations, no markdown code fences, no quotes.

## 1. Type

Pick exactly one: feat, fix, refactor, perf, docs, style, test, build, ci, chore, revert.

- Base the type on what the diff actually does.
- If the branch name starts with a type prefix (for example `fix/`, `feat/`, `chore/`, `refactor/`), use that prefix as a strong hint. If the diff clearly contradicts it, use the type that matches the diff.
- If the change breaks existing behaviour or a public API, add `!` after the scope, for example `feat(BH-123)!: ...`, and add a `BREAKING CHANGE:` footer.

## 2. Scope (most important rule)

Step A: look for a ticket ID in the branch name.
- A ticket ID matches the regex `[A-Z][A-Z0-9]+-[0-9]+`, for example BH-7987, PROJ-42 or ABC2-1001.
- Ignore any leading type prefix and slash (`fix/`, `chore/`, `feature/` and so on).
- Keep the ticket ID in UPPERCASE, exactly as it appears in the branch.
- If a ticket ID is found, it IS the scope. Don't add anything to it.

Examples:
| Branch                                          | Scope   |
|-------------------------------------------------|---------|
| BH-7987-sort-additional-field-conditions        | BH-7987 |
| fix/BH-7987-sort-additional-field-conditions    | BH-7987 |
| chore/BH-7987-sort-additional-field-conditions  | BH-7987 |
| feature/bh-7987-sort-fields                     | BH-7987 (normalise to uppercase) |

Step B: if there is no ticket ID, infer a short, meaningful scope from the diff:
- Use the main module, package, component or feature area that the changed files belong to, for example `auth`, `api`, `search`, `deps`, `ci` or `docs`.
- Use one lowercase word or a kebab-case phrase of at most 2 words.
- Don't use generic scopes such as `misc`, `changes`, `code`, `update` or `general`.

Step C: if the changes span unrelated areas and no single scope is accurate, OMIT the scope and its parentheses entirely, for example `chore: update dependencies and lint config`.

## 3. Subject

- Use the imperative mood ("add", "fix", "sort"; not "added" or "fixes").
- Start with a lowercase letter and don't end with a period.
- Keep the whole first line `type(scope): subject` to 72 characters or fewer.
- Describe WHAT changed in terms of behaviour, not file names.
- Don't repeat the ticket ID in the subject.

## 4. Body (optional)

- Include a body only if the change isn't obvious from the subject.
- Leave one blank line after the subject. Wrap lines at 72 characters.
- Explain WHY the change was made and any important HOW. Use "- " bullets for several points.

## 5. Footer (optional)

- `BREAKING CHANGE: <description>` when applicable.
- Don't invent issue references. The ticket is already in the scope.
- NEVER add `Co-authored-by:`, `Generated-by:`, "Generated with ..." or any other line that credits an AI, agent or tool (Claude, Junie, Air, Copilot or any other), anywhere in the message. The author is the person committing.

## Examples

Branch: fix/BH-7987-sort-additional-field-conditions
fix(BH-7987): sort additional field conditions by display order

Conditions were rendered in insertion order, which caused the UI
to shuffle them after every save.

Branch: chore/BH-7987-sort-additional-field-conditions
chore(BH-7987): extract condition sorting into shared helper

Branch: update-eslint-config   (no ticket)
chore(lint): enable no-unused-vars for test files

Branch: misc-cleanup   (no ticket, unrelated changes)
chore: remove dead code and bump dev dependencies