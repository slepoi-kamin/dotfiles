# Run with `dots` (.zshrc). Whatever a recipe writes to >&3, dots runs in your shell.

set positional-arguments
set quiet

commands := justfile_directory() / "scripts/commands"

[default]
[private]
list:
    just --justfile "{{justfile()}}" --list

# JetBrains Air commit prompts: list them, or sync one into projects
[group('jetbrains')]
[no-exit-message]
air-commit-prompt *args:
    uv run --script "{{commands}}/air-commit-prompt.py" "$@"

# Load .env files into your shell (default: every .env* in this folder)
[group('shell')]
[no-exit-message]
set-dot-envs *files:
    "{{commands}}/set-dot-envs.sh" "$@" >&3
