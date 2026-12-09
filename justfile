# Run with `dots` (.zshrc). Whatever a recipe writes to >&3, dots runs in your shell.

set positional-arguments
set quiet

commands := justfile_directory() / "scripts/commands"

[default]
[private]
list:
    just --justfile "{{justfile()}}" --list

# Copy the JetBrains Air commit prompt into all projects and IDE defaults
[group('jetbrains')]
sync-air-commit-prompt *args:
    uv run --script "{{commands}}/sync-air-commit-prompt.py" "$@"

# Load .env files into your shell (default: every .env* in this folder)
[group('shell')]
[no-exit-message]
set-dot-envs *files:
    "{{commands}}/set-dot-envs.sh" "$@" >&3
