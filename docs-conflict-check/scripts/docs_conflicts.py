"""Find clashes between a project's docs. Read-only. Prints a report.

Usage: python docs_conflicts.py <project_dir> [--log docs/verification-log.md]
Checks (all deterministic, no LLM):
 1. STATUS: item statuses in the verification log table vs "items N ... no work yet / open /
    verified" statements in other docs.
 2. VERSION: the same name with different versions across files (e.g. CHIRPS v2 and v3).
 3. STALE: a doc that states item statuses but was edited before the log.
Skips docs/hub, docs/_generated, and any project with a NO_LLM file.
"""
import re, sys, time
from pathlib import Path

def main():
    args = sys.argv[1:]
    root = Path(args[0]).resolve()
    logp = root / (args[args.index("--log") + 1] if "--log" in args else "docs/verification-log.md")
    if (root / "NO_LLM").exists():
        sys.exit("NO_LLM marker found. Stopping.")
    files = [p for p in (root / "docs").rglob("*.md")
             if p.relative_to(root / "docs").parts[0] not in ("hub", "_generated")]
    files += [p for p in (root / "intent.md",) if p.exists()]
    rel = lambda p: p.relative_to(root).as_posix()
    out = []
    if not logp.exists():
        out.append(f"NOTE: no log found at {rel(logp)}. Checks 1 and 3 skipped. Use --log <file> to point at one.")
        out.append("")

    # 1. status table from the log
    status = {}
    if logp.exists():
        for line in logp.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"\|\s*(\d+)\s*\|[^|]*\|\s*([A-Z][A-Z ()a-z]*?)\s*\|", line)
            if m:
                status[int(m.group(1))] = m.group(2).strip()
    def state(s):
        s = s.upper()
        if s.startswith("OPEN"):
            return "open"
        if s.startswith("PARTLY"):
            return "partly"
        return s.lower()
    out.append("## 1. STATUS clashes (log is the reference)")
    n1 = 0
    pat = re.compile(r"items?\s+((?:\d+(?:,\s*|\s+and\s+|\s+to\s+)?)+)[^.\n]{0,60}?(no work yet|not started|are open|is open)", re.I)
    for p in files:
        if p == logp:
            continue
        for ln, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in pat.finditer(line):
                nums = [int(x) for x in re.findall(r"\d+", m.group(1))]
                for n in nums:
                    if n in status and state(status[n]) not in ("open",):
                        out.append(f"- {rel(p)}:{ln} says item {n} '{m.group(2)}', "
                                   f"but log says item {n} = {status[n]}")
                        n1 += 1
    if not n1:
        out.append("- none found")

    # 2. versioned names
    ver = {}
    IGNORE = {"draft", "version", "plan", "protocol", "report", "release", "revision", "rev"}
    vpat = re.compile(r"\b([A-Z][A-Za-z0-9-]{2,})\s+v(\d+(?:\.\d+)?)\b")
    for p in files:
        for ln, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in vpat.finditer(line):
                if m.group(1).lower() in IGNORE:
                    continue
                ver.setdefault(m.group(1), {}).setdefault(m.group(2), []).append(f"{rel(p)}:{ln}")
    out += ["", "## 2. VERSION clashes (same name, more than one version)"]
    n2 = 0
    for name, vs in sorted(ver.items()):
        if len(vs) > 1:
            n2 += 1
            out.append(f"- {name}: " + "; ".join(f"v{v} in {', '.join(locs[:3])}" for v, locs in sorted(vs.items())))
    if not n2:
        out.append("- none found")

    # 3. stale status docs
    out += ["", "## 3. STALE docs (state item statuses, edited before the log)"]
    n3 = 0
    if logp.exists():
        lt = logp.stat().st_mtime
        for p in files:
            if p != logp and p.stat().st_mtime < lt and pat.search(p.read_text(encoding="utf-8", errors="replace")):
                n3 += 1
                out.append(f"- {rel(p)} edited {time.strftime('%Y-%m-%d %H:%M', time.localtime(p.stat().st_mtime))}, "
                           f"log edited {time.strftime('%Y-%m-%d %H:%M', time.localtime(lt))}")
    if not n3:
        out.append("- none found")
    print("\n".join(out))

main()
