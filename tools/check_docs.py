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
# Each migrated subject has two study pages and one matching operational guide.
study = root / "interview-questions"
for concepts in study.glob("*-concepts.md"):
    subject = concepts.name.removesuffix("-concepts.md")
    applied = study / f"{subject}-scenarios-and-tricky.md"
    guide = root / "cheatsheets" / f"{subject}.md"
    if applied not in pages or guide not in pages:
        errors.append(f"{subject} missing its applied page or guide")
        continue
    incidents = set()
    for page, categories in [(concepts, "123"), (applied, "45")]:
        seen = set()
        sections = re.split(r"^## ", pages[page], flags=re.M)
        for section in sections:
            code = section.split("\n", 1)[0]
            if not re.fullmatch(r"[A-Z]+\d{3}", code):
                continue
            category = code[-3]
            seen.add(category)
            if "**Follow-up" not in section or "](https://" not in section:
                errors.append(f"{code} needs a follow-up and a technical source")
            if category == "4":
                incidents.add(code)
                for token in ["**Situation and task**", "**Action**", "**Result to verify**",
                              "**Rollback boundary**", f"#case-{code.lower()})"]:
                    if token not in section:
                        errors.append(f"{code} missing {token}")
        if seen != set(categories):
            errors.append(f"{page.name} unexpected question categories {sorted(seen)}")
    cards = re.split(r"^## Case ", pages[guide], flags=re.M)[1:]
    keys = [card.split("\n", 1)[0] for card in cards]
    if set(keys) != incidents or len(keys) != len(incidents):
        errors.append(f"{subject} scenario and incident IDs do not match one-to-one")
    for key, card in zip(keys, cards):
        for token in ["**Interpret**", "**Mitigate", "**Rollback**", "**Verify**",
                      "**Prevent**", f"#{key.lower()})"]:
            if token not in card:
                errors.append(f"{guide.name} case {key} missing {token}")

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
