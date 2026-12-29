"""Offline checks for the handbook's Markdown conventions. No examples are executed."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import collections
import re
import sys

root = Path(__file__).resolve().parents[1]
pages = {p.resolve(): p.read_text(encoding="utf-8") for p in root.rglob("*.md")}
errors = []
headings = {}
links = []
external = set()
ids = collections.Counter()
prompts = collections.Counter()
focused = 0
cases = 0
blocks = 0
for path, body in pages.items():
    rel = path.relative_to(root)
    if body.count("```") % 2 or body.count("<details>") != body.count("</details>"):
        errors.append(f"{rel} has an unclosed block")
    blocks += body.count("```bash\n")
    clean = re.sub(r"```.*?```", "", body, flags=re.S)
    if not clean.startswith("# "):
        errors.append(f"{rel} has no title")
    labels = re.findall(r"^#{1,6} (.+)$", clean, re.M)
    headings[path] = {re.sub(r"[^\w -]", "", x.lower()).replace(" ", "-") for x in labels}
    for link in re.findall(r"\]\(([^)\n]+)\)", clean):
        parts = urlsplit(link)
        if parts.scheme == "https":
            external.add(link)
            continue
        if parts.scheme or parts.netloc:
            errors.append(f"{rel} unexpected link scheme")
            continue
        target = (path.parent / unquote(parts.path)).resolve() if parts.path else path
        links.append((rel, target, unquote(parts.fragment)))
    for code, question in re.findall(r"^## ([LBNG]\d{3})\n\n\*\*(.+?)\*\*", clean, re.M):
        ids[code] += 1
        prompts[question.lower()] += 1
        if code[1] == "4":
            cases += 1
    if "## Scenario\n" in clean and "## Tricky\n" in clean:
        focused += 1
        for heading in ["Basic", "Intermediate", "Advanced", "Scenario", "Tricky"]:
            section = clean.split("## " + heading + "\n", 1)[-1].split("\n## ", 1)[0]
            question = re.search(r"^\*\*(.+?\?)\*\*", section, re.M)
            if question:
                prompts[question[1].lower()] += 1
            else:
                errors.append(f"{rel} missing {heading} question")
        if "**Rollback**" not in clean or "**Result I’d verify**" not in clean:
            errors.append(f"{rel} missing recovery boundary")
for source, target, anchor in links:
    if target not in pages or (anchor and anchor not in headings[target]):
        errors.append(f"{source} -> {target.name}#{anchor}")
for counts in [ids, prompts]:
    for key, count in counts.items():
        if count > 1:
            errors.append(f"Repeated {key}")
print(f"{len(pages)} Markdown files, {len(links)} local links, {len(external)} distinct external URLs")
print(f"{len(ids)} expanded prompts, {cases} expanded scenarios, {focused} focused rounds")
print(f"{sum(prompts.values())} primary prompts, {blocks} Bash fences")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print("Local documentation checks passed.")
