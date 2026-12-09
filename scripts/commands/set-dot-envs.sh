#!/usr/bin/env bash
# Prints shell code that loads .env files to stdout; messages go to stderr.
set -euo pipefail

usage() {
  cat >&2 <<'EOF'
Usage: dots set-dot-envs [FILE...]

Load .env files into your shell and export their variables.
FILE can also be a comma-separated list: .env,.env.local
Without FILE, load every .env* file in the current folder.
If any FILE is missing, nothing is loaded.
EOF
}

if [[ ${1:-} == -h || ${1:-} == --help ]]; then
  usage
  exit 0
fi

files=()
if (( $# > 0 )); then
  for arg in "$@"; do
    IFS=',' read -ra parts <<< "$arg"
    for part in "${parts[@]}"; do
      if [[ -n $part ]]; then
        files+=("$part")
      fi
    done
  done
else
  for file in .env*; do
    if [[ -f $file ]]; then
      files+=("$file")
    fi
  done
fi

if (( ${#files[@]} == 0 )); then
  echo "set-dot-envs: no .env* files in $PWD" >&2
  exit 1
fi

for file in "${files[@]}"; do
  if [[ ! -f $file ]]; then
    echo "set-dot-envs: file not found: $file" >&2
    exit 1
  fi
done

echo "set -a"
for file in "${files[@]}"; do
  echo "→ sourcing $file" >&2
  printf 'source %q\n' "$file"
done
echo "set +a"
