"""Fail when the Korean site would fall back to English.

Every field the Korean pages read must have a `_ko` twin beside its English
value (`title` -> `title_ko`), and every `_data/ui.yml` key under `en` must
exist under `ko`. A missing twin does not break the build - the template shows
the English text - so this check is what makes the gap visible: it runs in
.github/workflows/pages.yml before the Jekyll build and from
scripts/validate_site.py locally.

    python scripts/check_ko.py        # exit 1 and a list when anything is missing

The lists below name the fields by path; `[]` walks a list. A field is only
required where the English value exists (an entry without `note` needs no
`note_ko`). A `_ko` list must have the same number of items as its English
twin. Member `name` is deliberately absent: an international member keeps the
Latin spelling of their name on both sites.
"""
from pathlib import Path
import re
import sys

try:
    import yaml
except ImportError:  # the fallback parser in validate_site.py cannot read block scalars
    print("check_ko.py needs PyYAML: python -m pip install pyyaml")
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data"

REQUIRED = {
    "lab.yml": [
        "full_name", "institution",
        "hero.mission",
        "research.title", "research.lead",
        "approach.title", "approach.lead", "approach.areas[].title", "approach.areas[].summary",
        "introduction.title", "introduction.overview", "introduction.priorities",
        "introduction.separations.title", "introduction.separations.lead",
        "introduction.separations.items[].title", "introduction.separations.items[].summary",
        "introduction.separations.items[].alt",
        "introduction.principal_investigator.current_period",
        "introduction.principal_investigator.current_positions[].title",
        "introduction.principal_investigator.current_positions[].organization",
        "introduction.principal_investigator.career[].title",
        "introduction.principal_investigator.career[].period",
        "introduction.principal_investigator.career[].affiliation",
        "introduction.principal_investigator.career[].note",
        "introduction.principal_investigator.biography",
        "introduction.principal_investigator.research_interests",
        "projects.title", "projects.lead",
        "projects.ongoing[].title", "projects.ongoing[].sponsor",
        "projects.previous[].title", "projects.previous[].sponsor",
        "technology_transfer.lead",
        "technology_transfer.items[].title", "technology_transfer.items[].summary", "technology_transfer.items[].detail",
        "scale_up.lead", "scale_up.focus",
        "scale_up.items[].title", "scale_up.items[].summary", "scale_up.items[].detail",
        "invited_talks.title", "invited_talks.lead",
        "recognitions.lead",
        "recognitions.items[].title", "recognitions.items[].summary", "recognitions.items[].detail",
        "patents.lead",
        "members.title", "members.lead",
        "publications.title", "publications.lead",
        "news_page.title", "news_page.lead",
        "technology_impact.title", "technology_impact.lead",
        "technology_impact.pages[].title", "technology_impact.pages[].summary",
        "join_us.title", "join_us.body", "join_us.positions.title",
        "join_us.positions.items[].title", "join_us.positions.items[].summary",
        "contact.title", "contact.note", "contact.address",
        "contact.position_inquiry_note", "contact.position_inquiry_items",
    ],
    "research.yml": [
        "[].title", "[].summary", "[].one_liner", "[].why_it_matters", "[].card_image_alt", "[].image_alt",
        "[].visual_caption", "[].application_examples", "[].visual_points", "[].topics", "[].key_methods",
    ],
    "news.yml": ["[].title", "[].summary", "[].note", "[].image_alt", "[].links[].label"],
    "members.yml": ["[].position", "[].affiliation", "[].degree", "[].period", "[].research", "[].achievements"],
    "alumni.yml": ["[].name", "[].degree", "[].institution", "[].period", "[].research", "[].now"],
    "patents.yml": ["[].title"],
}

# Pages: every English page with a layout has a Korean twin and vice versa, so
# the EN/KO switch and the hreflang pair never point at a missing page.
PAGE_EXCEPTIONS = set()


def tokens(path):
    """'approach.areas[].title' -> ['approach', 'areas', '[]', 'title']"""
    return path.replace("[]", ".[].").replace("..", ".").strip(".").split(".")


def walk(node, parts, trail, errors, file):
    """Follow `parts` into `node`; at a leaf require `<key>_ko` where `<key>` exists.
    Returns the number of English fields it reached, so a path that matches
    nothing (a typo here, or a renamed field) can be reported instead of
    passing silently."""
    if not parts:
        return 0
    head, rest = parts[0], parts[1:]
    if head == "[]":
        if not isinstance(node, list):
            return 0
        return sum(walk(item, rest, f"{trail}[{i}]", errors, file) for i, item in enumerate(node))
    if not isinstance(node, dict) or head not in node:
        return 0
    here = f"{trail}.{head}" if trail else head
    if rest:
        return walk(node[head], rest, here, errors, file)
    value, twin = node[head], node.get(head + "_ko")
    if twin in (None, "", []):
        errors.append(f"{file}: {here}_ko is missing")
    elif isinstance(value, list) and (not isinstance(twin, list) or len(twin) != len(value)):
        errors.append(f"{file}: {here}_ko has {len(twin) if isinstance(twin, list) else 'no'} items, the English list has {len(value)}")
    return 1


def flat(d, prefix=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(flat(v, f"{prefix}{k}."))
        else:
            out[f"{prefix}{k}"] = v
    return out


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    return yaml.safe_load(m.group(1)) if m else {}


def main():
    errors = []
    for file, paths in REQUIRED.items():
        data = yaml.safe_load((DATA / file).read_text(encoding="utf-8"))
        for path in paths:
            if walk(data, tokens(path), "", errors, file) == 0:
                errors.append(f"{file}: `{path}` matched no field - renamed in the data, or a typo in check_ko.py")

    ui = yaml.safe_load((DATA / "ui.yml").read_text(encoding="utf-8"))
    en, ko = flat(ui.get("en", {})), flat(ui.get("ko", {}))
    errors += [f"ui.yml: ko.{k} is missing" for k in sorted(set(en) - set(ko))]
    errors += [f"ui.yml: ko.{k} has no en twin" for k in sorted(set(ko) - set(en))]

    english = {p.stem for p in ROOT.glob("*.md") if front_matter(p).get("layout") == "default"}
    korean = {p.stem for p in (ROOT / "ko").glob("*.md")}
    for name in sorted(english - korean - PAGE_EXCEPTIONS):
        errors.append(f"pages: {name}.md has no ko/{name}.md")
    for name in sorted(korean - english):
        errors.append(f"pages: ko/{name}.md has no {name}.md")
    for p in sorted((ROOT / "ko").glob("*.md")):
        fm = front_matter(p)
        if fm.get("lang") != "ko":
            errors.append(f"pages: ko/{p.name} needs `lang: ko` in its front matter")
        if not fm.get("description"):
            errors.append(f"pages: ko/{p.name} has no description")

    if errors:
        print("Korean twins missing:")
        for e in errors:
            print(f"- {e}")
        return 1
    print(f"Korean twins present: {sum(len(v) for v in REQUIRED.values())} field paths, {len(en)} ui keys, {len(korean)} page pairs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
