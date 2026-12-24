"""Look for the ways a repository can attack whoever installs or opens it.

Prints JSON. It only reads files. A hit is a reason to look, not a verdict: plenty of honest projects
have an install step or ship a program. Finding nothing doesn't prove that a project is safe.
"""

import json
import os
import pathlib
import re
import sys

CODE = {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".vue", ".svelte", ".py", ".rs", ".go", ".java", ".kt", ".d",
        ".c", ".cc", ".cpp", ".h", ".hpp", ".cs", ".rb", ".php", ".swift", ".dart", ".lua", ".sh", ".ps1",
        ".bat", ".cmd", ".ex", ".exs", ".scala", ".m", ".mm", ".pl", ".pm", ".r", ".jl", ".zig", ".pas"}
VENDORED = {"node_modules", "vendor", "third_party", "third-party", "thirdparty", "external", "extern",
            "dist", "build", "target", ".git"}
# Tests use odd characters on purpose, and Arabic and Hebrew need them. Those hits are kept, but don't count.
EXPECTED = re.compile(r"(^|[/_.-])(tests?|__tests__|spec|evals|i18n|l10n|locales?|lang|languages?|translations?|strings)([/_.-]|$)", re.I)
BIG = 2_000_000
MOST = 200  # of any one kind of hit

NPM_HOOKS = ("preinstall", "install", "postinstall", "prepare", "preprepare", "postprepare")
FETCH = re.compile(r"\b(curl|wget|iwr|irm|invoke-webrequest|invoke-restmethod|certutil|bitsadmin)\b"
                   r"|https?://|\bfetch\(|requests\.|urllib|reqwest|ureq", re.I)
PIPED = re.compile(r"(curl|wget)\b[^\n|;]{0,300}\|\s*(sudo\s+)?(ba|z|da)?sh\b"
                   r"|\b(iex|invoke-expression)\b[^\n]{0,200}\b(irm|iwr|invoke-\w+|downloadstring)\b"
                   r"|\b(irm|iwr)\b[^\n|]{0,300}\|\s*iex\b", re.I)
ENCODED = re.compile(r"powershell[^\n]{0,80}\s-e(nc|ncodedcommand)?\s+[A-Za-z0-9+/=]{40,}", re.I)
UNPACKED = re.compile(r"\b(exec|eval)\s*\(\s*(compile\(\s*)?(__import__\(|zlib\.|base64\.|marshal\.|codecs\.|bytes\.fromhex"
                      r"|atob\(|Buffer\.from\(|unescape\(|String\.fromCharCode)")
SCRAMBLED = re.compile(r"\b_0x[0-9a-f]{4,6}\b")
PUSHED_ASIDE = re.compile(r"\S?[ \t]{250,}[^\s*/#|<>][^\n]{20,}")
BIDI = re.compile("[\u202a-\u202e\u2066-\u2069]")
INVISIBLE = re.compile("[\ufe00-\ufe0f\U000e0100-\U000e01ef]{8,}")
PROGRAM = [(b"MZ", "Windows program"), (b"\x7fELF", "Linux program"), (b"\xcf\xfa\xed\xfe", "Mac program"),
           (b"\xca\xfe\xba\xbe", "Mac program or Java class"), (b"\xd0\xcf\x11\xe0", "Windows installer or old Office file")]
INSTALLERS = {".dmg", ".pkg", ".msi", ".apk", ".jar", ".appimage", ".deb", ".rpm", ".rar", ".7z"}
LINK = re.compile(r"https?://[^\s)\"'<>\]]+", re.I)
DOWNLOAD = re.compile(r"\.(zip|rar|7z|exe|msi|dmg|pkg|scr|iso)(\?|$)", re.I)


def install_steps(path, name, text):
    """Commands a package manager, compiler or editor runs without being asked."""
    if name == "package.json":
        try:
            scripts = json.loads(text).get("scripts") or {}
            return [f"{hook}: {scripts[hook]}" for hook in NPM_HOOKS if hook in scripts]
        except (ValueError, AttributeError):
            return []
    if name == "setup.py" and re.search(r"subprocess|os\.system|urllib|requests|exec\(|eval\(|base64", text):
        return ["setup.py runs or downloads something"]
    if name == "build.rs" and re.search(r"reqwest|ureq|curl|TcpStream|https?://", text):
        return ["build.rs mentions a download"]
    if name.endswith(".pth") and re.search(r"^import\s", text, re.M):
        return ["a .pth file runs code when Python starts"]
    if path.endswith(".vscode/tasks.json") and "folderOpen" in text:
        return ["a task that runs when the folder is opened in VS Code"]
    if path.endswith((".claude/settings.json", ".cursor/hooks.json", ".gemini/settings.json")) and '"hooks"' in text:
        return ["hooks that run in a coding agent"]
    return []


def disguises(suffix, text):
    found = []
    if ENCODED.search(text):
        found.append("an encoded PowerShell command")
    if UNPACKED.search(text):
        found.append("runs code it unpacks first")
    if suffix in CODE:
        if len(SCRAMBLED.findall(text)) >= 20:
            found.append("scrambled names, as an obfuscator writes them")
        if PUSHED_ASIDE.search(text):
            found.append("code pushed far to the right, out of sight")
        if BIDI.search(text):
            found.append("characters that change the order you read the code in")
        if INVISIBLE.search(text):
            found.append("a run of invisible characters")
    return found


def look(root):
    root = pathlib.Path(root)
    out = {"files": 0, "code_lines": 0, "install_steps": [], "disguises": [], "programs": [],
           "piped_downloads": [], "readme_downloads": [], "unread": 0}

    def add(kind, path, what):
        if len(out[kind]) < MOST:
            out[kind].append({"file": path, "what": what[:300]})

    for folder, folders, names in os.walk(root, followlinks=False):
        folders[:] = sorted(f for f in folders if f != ".git")
        for name in sorted(names):
            file = pathlib.Path(folder, name)
            path = file.relative_to(root).as_posix()
            if file.is_symlink() or not file.is_file():
                continue
            out["files"] += 1
            vendored = bool(VENDORED & set(path.split("/")[:-1]))
            suffix = file.suffix.lower()
            try:
                size = file.stat().st_size
                with file.open("rb") as stream:
                    data = stream.read(BIG)
            except OSError:
                out["unread"] += 1
                continue
            kind = next((k for magic, k in PROGRAM if data.startswith(magic)), None)
            if kind or suffix in INSTALLERS:
                add("programs", path, f"{kind or suffix[1:] + ' file'}, {size:,} bytes")
                continue
            if b"\0" in data[:4096]:
                continue
            text = data.decode("utf-8", "replace")
            if suffix in CODE and not vendored:
                out["code_lines"] += text.count("\n") + 1
            for step in install_steps(path, name, text):
                add("install_steps", path, step + ("  [downloads]" if FETCH.search(step) else ""))
            for disguise in disguises(suffix, text):
                expected = "characters" in disguise and EXPECTED.search(path)
                add("disguises", path, disguise + (" [in a built or vendored folder]" if vendored else
                                                   " [in tests or translations]" if expected else ""))
            if suffix not in {".md", ".rst", ".txt", ".html"}:
                hit = PIPED.search(text)
                if hit:
                    add("piped_downloads", path, " ".join(hit.group(0).split()))
            if "/" not in path and name.lower().startswith("readme"):
                for link in LINK.findall(text):
                    if DOWNLOAD.search(link):
                        add("readme_downloads", path, link)
    return out


if __name__ == "__main__":
    json.dump(look(sys.argv[1]), sys.stdout, ensure_ascii=True)
