# Dotfiles

Reproducible shell environment managed with GNU Stow.

## What This Is

A version-controlled, portable shell setup for macOS/Linux featuring:

- **Zsh** with zinit plugin manager + Powerlevel10k prompt
- **Tmux** with Catppuccin theme and TPM plugins
- **Alacritty** GPU-accelerated terminal
- **Homebrew** package management with Brewfile
- **Safe stow** with auto-backup on conflicts

## Quick Start

### Prerequisites

```bash
# macOS
brew install stow

# Linux
sudo apt install stow  # Debian/Ubuntu
sudo dnf install stow  # Fedora
```

### Fresh Install

```bash
# Clone dotfiles
git clone https://github.com/slepoi-kamin/dotfiles.git
cd dotfiles

# Install Homebrew packages
./scripts/install_mac.sh  # macOS
# or
./scripts/install_linux.sh  # Linux

# Create symlinks
stow .

# Reload shell
source ~/.zshrc
```

## What's Included

| Config | Purpose | Location |
|--------|---------|----------|
| `.zshrc` | Shell config | Zsh + zinit plugins |
| `.tmux.conf` | Terminal multiplexer | Tmux + Catppuccin |
| `.alacritty.toml` | Terminal emulator | GPU-accelerated |
| `.p10k.zsh` | Prompt theme | Powerlevel10k |
| `.Brewfile` | Packages | Homebrew |

## Key Tools

| Tool | Purpose | Docs |
|------|---------|------|
| **stow** | Symlink manager | `man stow` |
| **zinit** | Zsh plugin manager | [zinit docs](https://github.com/zdharma-continuum/zinit) |
| **tmux** | Session manager | `Ctrl+b ?` for help |
| **zoxide** | Smart cd | `z --help` |
| **fzf** | Fuzzy finder | `Ctrl+r` history |

## Common Tasks

### Add a Package

```bash
# Install package
brew install package-name

# Update Brewfile
brew bundle dump --force
```

### Add a Config File

```bash
# Create file in dotfiles/
touch .newconfig

# Stow it
stow .
```

### Safe Stow

The `safe-stow.sh` script auto-backs up conflicting files:

```bash
# Normal stow
./scripts/safe-stow.sh .

# Verbose mode
./scripts/safe-stow.sh -v .

# Simulate first
./scripts/safe-stow.sh -n .

# Delete symlinks
./scripts/safe-stow.sh -D .
```

### Delete Symlinks

```bash
stow -D .
```

## Dotfiles Commands

The commands are recipes in the [`justfile`](justfile), run with
[just](https://just.systems). The `dots` function (in `.zshrc`) runs that
justfile from the current folder, so it works anywhere. Tab completes the
command names.

```bash
dots                                  # list the commands with descriptions
dots air-commit-prompt --help         # run a command; arguments pass through
dots set-dot-envs .env.local          # load .env files into this shell
```

To add a command, add a recipe to the `justfile`. The comment line above it is
what `dots` lists:

```just
# Show disk usage of the current folder
[group('files')]
du-here *args:
    du -sh "$@" .
```

Small commands can live in the recipe itself. Bigger ones are Python scripts
in `scripts/commands/`, and their recipe just calls them (see
`air-commit-prompt`).

Recipes run in a separate process, so they can't change your shell (set
variables, `cd`), and just has no setting for that. A recipe that needs to
writes shell code to file descriptor 3 (`>&3`), and `dots` runs that code in
your shell when the recipe ends. `set-dot-envs` works this way: its script,
`scripts/commands/set-dot-envs.sh`, prints the code and its recipe sends it to
`>&3`. Such recipes only work through `dots`.

### Writing a Python Command

Python commands use [Typer](https://typer.tiangolo.com) for arguments and
`--help`, and run with `uv run --script`, which installs the packages listed in
the `# /// script` block. Start from this skeleton, saved as
`scripts/commands/<name>.py`:

```python
#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["typer>=0.29"]
# ///
from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(add_completion=False, context_settings={"help_option_names": ["-h", "--help"]})


@app.command()
def main(
    name: Annotated[str, typer.Argument(help="Who to greet.")],
    loud: Annotated[bool, typer.Option("--loud", help="Shout.")] = False,
) -> None:
    """What the command does. This docstring is the --help text."""
    typer.echo(f"Hello {name}" + ("!" if loud else "."))


if __name__ == "__main__":
    app(prog_name="dots " + Path(__file__).stem)
```

Then add its recipe to the `justfile`:

```just
# What the command does, in one line
<name> *args:
    uv run --script "{{commands}}/<name>.py" "$@"
```

With one `@app.command()` the command takes its arguments directly. If you
add a second one, each becomes a subcommand (`dots <name> <subcommand>`), so
existing calls change. `air-commit-prompt.py` is a full example with two. The
first run on a new machine needs internet access, so uv can download Typer.

### JetBrains Air Commit Prompt

Air commit-message prompts live in `.config/air/commit-prompts/`, one
`<name>.md` file per prompt. `default.md` is used unless you pick another; to
add one, add a file. JetBrains saves the prompt separately in each project, so
`dots air-commit-prompt sync` copies one into the projects you name (a project,
or a folder of projects):

```bash
dots air-commit-prompt list                                   # show the prompts
dots air-commit-prompt sync ~/IdeaProjects                    # dry run, default prompt
dots air-commit-prompt sync --prompt anaqua ~/work --apply    # write the anaqua prompt
```

The dry run shows which prompt each file has now. With `--with-defaults` it
also updates each IDE's defaults for new projects. Close the IDEs before
`--apply`, or they write their in-memory settings back over the files.

## Tmux Quick Reference

| Key | Action |
|-----|--------|
| `Ctrl+f d` | Detach session |
| `Ctrl+f c` | New window |
| `Ctrl+f %` | Split vertical |
| `Ctrl+f "` | Split horizontal |
| `Alt+arrows` | Switch panes |
| `Ctrl+f [` | Copy mode |

## Troubleshooting

**Shell slow?**
- Check `.zshrc` zinit plugin block
- Plugins load async, should be <1s

**Stow conflict?**
- Backups saved to `~/.dotfiles_backup_TIMESTAMP/`
- Restore with `cp -a ~/.dotfiles_backup_*/file ~`

**Tmux broken?**
- Reset: `tmux kill-server`
- Config: `.tmux.conf`

## Documentation

For AI agents and deep dives:

```
.opencode/context/project-intelligence/
├── navigation.md        # Start here
├── technical-domain.md  # Stack & setup
├── decisions-log.md     # Why each tool
├── business-domain.md   # Goals & philosophy
└── living-notes.md      # Current state
```

## License

MIT
