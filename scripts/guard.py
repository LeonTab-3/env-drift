import json, os, re, sys

NAME = r"([A-Z][A-Z0-9_]+)"
USES = [re.compile(p) for p in (
    r"process\.env\." + NAME, r"process\.env\[\s*['\"]" + NAME,
    r"import\.meta\.env\." + NAME,
    r"os\.environ(?:\.get\(|\[)\s*['\"]" + NAME, r"os\.getenv\(\s*['\"]" + NAME,
    r"os\.(?:Getenv|LookupEnv)\(\s*\"" + NAME, r"System\.getenv\(\s*\"" + NAME,
)]
IGNORE = {"NODE_ENV", "PATH", "HOME", "CI", "PWD", "USER", "SHELL", "TMPDIR", "MODE", "DEV", "PROD", "BASE_URL", "SSR"}
EXAMPLES = (".env.example", ".env.sample", ".env.template")
CODE = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro", ".py", ".go", ".java", ".kt")


def find_example(start, root):
    d = start
    while True:
        for name in EXAMPLES:
            candidate = os.path.join(d, name)
            if os.path.isfile(candidate):
                return candidate
        if d == root or os.path.dirname(d) == d:
            return None
        d = os.path.dirname(d)


def main():
    data = json.load(sys.stdin)
    path = (data.get("tool_input") or {}).get("file_path", "")
    if not path.endswith(CODE) or not os.path.isfile(path):
        return
    root = os.path.abspath(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".")
    example = find_example(os.path.dirname(os.path.abspath(path)), root)
    if not example:
        return
    with open(path, encoding="utf-8", errors="replace") as f:
        used = {m for rx in USES for m in rx.findall(f.read())}
    with open(example, encoding="utf-8", errors="replace") as f:
        known = set(re.findall(r"^\s*#?\s*(?:export\s+)?" + NAME + r"\s*=", f.read(), re.M))
    missing = sorted(used - known - IGNORE)
    if missing:
        print(f"env-drift: {', '.join(missing)} used in {path} but missing from {example}. "
              "Add them there with a placeholder value, never a real secret.", file=sys.stderr)
        sys.exit(2)


main()
