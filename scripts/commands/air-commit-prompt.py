#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["typer>=0.29"]
# ///
import glob
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(
    add_completion=False,
    context_settings={"help_option_names": ["-h", "--help"]},
    rich_markup_mode="markdown",
)

PROMPTS_DIR = Path("~/.config/air/commit-prompts").expanduser()
DEFAULT_PROMPT = "default"
COMPONENT = "AgentCommitMessageProject"
COMPONENT_RE = re.compile(
    r'[ \t]*<component name="%s"><!\[CDATA\[(.*?)\]\]></component>\n?' % COMPONENT, re.S
)
PARENT_RE = re.compile(r"<(?:project|defaultProject)\b[^>]*(?<!/)>\n?")
EMPTY_VCS_XML = '<?xml version="1.0" encoding="UTF-8"?>\n<project version="4">\n</project>\n'
EMPTY_DEFAULTS_XML = (
    "<application>\n"
    '  <component name="ProjectManager">\n'
    "    <defaultProject>\n"
    "    </defaultProject>\n"
    "  </component>\n"
    "</application>\n"
)
HOME = os.path.expanduser("~")
STATUS_COLORS = {"ok": "green", "would": "yellow", "write": "cyan", "skip": "bright_black",
                 "fail": "red"}


def short(path):
    path = os.fspath(path)
    return "~" + path[len(HOME):] if path.startswith(HOME + os.sep) else path


def report(status, path, note=""):
    word = typer.style(status.ljust(6), fg=STATUS_COLORS[status])
    typer.echo("%s %s%s" % (word, short(path), note))


def fail(message):
    typer.secho("error: " + message, fg="red", err=True)
    raise typer.Exit(1)


def load_prompts():
    """The prompt library as {name: text}."""
    prompts = {f.stem: f.read_text(encoding="utf-8").rstrip("\n")
               for f in sorted(PROMPTS_DIR.glob("*.md"))}
    if not prompts:
        fail("no prompts in %s. Add one as <name>.md." % short(PROMPTS_DIR))
    return prompts


def ide_config_dirs():
    """Config folder of each installed JetBrains IDE (IntelliJIdea2026.3, ...)."""
    if sys.platform == "darwin":
        base = os.path.join(HOME, "Library", "Application Support", "JetBrains")
    else:
        xdg = os.environ.get("XDG_CONFIG_HOME") or os.path.join(HOME, ".config")
        base = os.path.join(xdg, "JetBrains")
    dirs = glob.glob(os.path.join(glob.escape(base), "*", "options"))
    return sorted(os.path.dirname(d) for d in dirs if os.path.isdir(d))


def pid_alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def running_ides(ide_dirs):
    """IDEs that are open now. An open IDE keeps its PID in <config dir>/.lock."""
    running = []
    for d in ide_dirs:
        try:
            with open(os.path.join(d, ".lock"), encoding="utf-8") as f:
                pid = f.read().strip()
        except FileNotFoundError:
            continue
        except (OSError, ValueError):
            pid = ""
        name = os.path.basename(d)
        if not pid.isdigit():
            running.append(name)
        elif pid_alive(int(pid)):
            running.append("%s (pid %s)" % (name, pid))
    return running


def projects_in(folder):
    """The folder itself if it is a project, else the projects directly inside it."""
    if os.path.isdir(os.path.join(folder, ".idea")):
        return [folder]
    ideas = glob.glob(os.path.join(glob.escape(folder), "*", ".idea"))
    return [os.path.dirname(i) for i in ideas if os.path.isdir(i)]


def find_projects(dirs):
    found = []
    for d in dirs:
        d = os.path.abspath(os.path.expanduser(d))
        projects = projects_in(d) if os.path.isdir(d) else []
        if not projects:
            why = "no IntelliJ projects in it" if os.path.isdir(d) else "not a folder"
            report("skip", d, " (%s)" % why)
        found += projects
    unique = {}
    for p in found:
        unique.setdefault(os.path.realpath(p), p)
    return sorted(unique.values())


def vcs_files(project):
    """The project's vcs.xml. Rider keeps it in .idea/.idea.<solution>/.idea/."""
    rider = sorted(glob.glob(os.path.join(glob.escape(project), ".idea", ".idea.*", ".idea")))
    return [os.path.join(d, "vcs.xml") for d in rider or [os.path.join(project, ".idea")]]


def sync_files(targets, prompt, apply, names):
    """Set the prompt in each (path, empty_xml) target. Returns (changed, failed)."""
    changed = failed = 0
    for path, empty in targets:
        exists = os.path.exists(path)
        try:
            old = open(path, encoding="utf-8").read() if exists else empty
            new = updated(old, prompt)
        except (OSError, ValueError) as e:
            report("skip", path, " (%s)" % e)
            continue
        if new == old:
            report("ok", path)
            continue
        replaced = current_prompt(old)
        if not exists:
            note = " (new file)"
        elif replaced is not None:
            note = " (replaces %s)" % names.get(replaced, "a custom prompt")
        else:
            note = ""
        report("write" if apply else "would", path, note)
        if apply:
            try:
                if exists:
                    shutil.copy2(path, path + ".bak")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)
            except OSError as e:
                report("fail", path, " (%s)" % e)
                failed += 1
                continue
        changed += 1
    return changed, failed


def current_settings(text):
    """The Air component in text, and its JSON settings: (match or None, dict)."""
    cur = COMPONENT_RE.search(text)
    try:
        data = json.loads(cur.group(1)) if cur else {}
    except ValueError:
        data = {}
    return cur, data if isinstance(data, dict) else {}


def current_prompt(text):
    """The custom prompt set in text, or None."""
    _, data = current_settings(text)
    if data.get("mode") == "CUSTOM":
        return str(data.get("instruction", "")).rstrip("\n")
    return None


def updated(text, prompt):
    """Return text with the Air component set to prompt (text itself if already set)."""
    if current_prompt(text) == prompt:
        return text
    cur, data = current_settings(text)
    data.update(mode="CUSTOM", instruction=prompt)
    # "]]>" would end the CDATA section, so escape ">" as a JSON unicode escape.
    body = json.dumps(data, indent=2, ensure_ascii=False).replace("]]>", "]]\\u003e")
    block = '  <component name="%s"><![CDATA[%s]]></component>\n' % (COMPONENT, body)
    if cur:
        return text[: cur.start()] + block + text[cur.end():]
    m = PARENT_RE.search(text)
    if not m:
        raise ValueError("no <project> or <defaultProject> element")
    head = text[: m.end()] if text[m.end() - 1] == "\n" else text[: m.end()] + "\n"
    return head + block + text[m.end():]


@app.callback(invoke_without_command=True)
def overview(ctx: typer.Context) -> None:
    """JetBrains Air commit-message prompts.

    The library is `~/.config/air/commit-prompts/`, one `<name>.md` file per
    prompt. `list` shows them, `sync` copies one into projects.
    """
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


@app.command("list")
def list_prompts() -> None:
    """Show the prompts in the library."""
    typer.echo("Prompts in %s:" % short(PROMPTS_DIR))
    for name in load_prompts():
        typer.echo("  %s%s" % (name, "  (default)" if name == DEFAULT_PROMPT else ""))


@app.command()
def sync(
    dirs: Annotated[
        list[Path],
        typer.Argument(metavar="DIR", help="A project, or a folder of projects. At least one."),
    ],
    prompt_name: Annotated[
        str, typer.Option("--prompt", "-p", metavar="NAME", help="The prompt to copy. See `list`.")
    ] = DEFAULT_PROMPT,
    apply: Annotated[
        bool, typer.Option("--apply", help="Write the files. Without it, only show what would change.")
    ] = False,
    force: Annotated[
        bool, typer.Option("--force", help="Write even if a JetBrains IDE seems to be open.")
    ] = False,
    with_defaults: Annotated[
        bool,
        typer.Option("--with-defaults",
                     help="Also update each IDE's defaults for projects opened for the first time."),
    ] = False,
) -> None:
    """Copy a prompt from the library into JetBrains projects.

    Air saves the setting *AI → Air → Commit Message → Prompt for generation*
    separately in each project, in `.idea/vcs.xml`. This command writes the
    prompt chosen with `--prompt` into:

    * every project in DIR. A DIR is one project (it has `.idea/`) or a folder
      of projects.
    * with `--with-defaults`, also each IDE's `options/project.default.xml`,
      so projects opened for the first time get it too.

    Without `--apply` it only shows what would change. Changed files are backed
    up next to the original with a `.bak` suffix. `--apply` refuses to run while
    a JetBrains IDE is open, because the IDE would write its own settings back
    over the files.
    """
    prompts = load_prompts()
    name = prompt_name.removesuffix(".md")
    if name not in prompts:
        fail("no prompt named %r. Prompts: %s" % (name, ", ".join(prompts)))
    prompt = prompts[name]
    prompt_path = PROMPTS_DIR / (name + ".md")
    if not prompt.strip():
        fail("the prompt is empty: %s" % short(prompt_path))
    names = {text: n for n, text in prompts.items()}

    ide_dirs = ide_config_dirs()
    busy = running_ides(ide_dirs)
    if busy and apply and not force:
        fail("close these IDEs first, or they will write over the changes:\n  %s\n"
             "If none of them is really open, use --force." % "\n  ".join(busy))

    typer.echo("prompt %s (%s)" % (name, short(prompt_path)))

    typer.echo("\nProjects:")
    projects = find_projects(dirs)
    changed, failed = sync_files(
        [(f, EMPTY_VCS_XML) for p in projects for f in vcs_files(p)], prompt, apply, names
    )

    if with_defaults:
        typer.echo("\nIDE defaults, used by projects opened for the first time:")
        more_changed, more_failed = sync_files(
            [(os.path.join(d, "options", "project.default.xml"), EMPTY_DEFAULTS_XML)
             for d in ide_dirs],
            prompt, apply, names,
        )
        changed += more_changed
        failed += more_failed

    if apply:
        typer.echo("\n%d file(s) updated." % changed)
    else:
        typer.echo("\n%d file(s) to update. Dry run: add --apply to write them." % changed)
        if busy:
            typer.secho("Close these IDEs before --apply: %s" % ", ".join(busy), fg="yellow")
    raise typer.Exit(1 if failed else 0)


if __name__ == "__main__":
    app(prog_name="dots " + Path(__file__).stem)
