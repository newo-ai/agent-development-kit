#!/usr/bin/env python3
"""Copy the standard test cases into test-library/, without anything that identifies a business.

For Newo maintainers. Partners never run it: they use test-library/ as it is.

    python scripts/testing/sync_test_library.py --source <checkout of the internal case library> \
        --internal-terms <file outside this repository: internal tool names, one per line>

The source is a local checkout of Newo's internal test case library. Only the standard cases of
each industry are copied; agent-specific cases, candidates and run reports are not. Every text
field goes through scrub(): ticket ids, links to internal tools and repositories, business and
agent names, account IDNs, phone numbers, e-mails and URLs are removed or replaced by a
placeholder. The names to remove are read from the source at run time and are never written
anywhere. The script prints what it changed, so a person can review it, and exits 1 when a
forbidden value is still left after scrubbing.

Needs PyYAML (pip install pyyaml).
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "test-library" / "industries"

CASE_FIELDS = ["id", "title", "labels", "priority", "severity", "group", "applies_to",
               "description", "preconditions", "postconditions", "steps"]
STEP_FIELDS = ["n", "action", "expected", "data", "steps"]
GROUP_FIELDS = ["id", "title", "required", "description", "applies_to", "preconditions"]
TEXT_FIELDS = {"title", "applies_to", "description", "preconditions", "postconditions",
               "action", "expected", "data"}

# Sentences that only make sense inside Newo (tickets, where a case came from, who asked for it).
# The names of internal tools are not written in this repository: the maintainer passes them in a
# file kept outside it (--internal-terms), and build_patterns() adds them here at run time.
DROP_WORDS = (r"source:|example agent|seen in an agent run|candidate from|test plan \(|_shared|"
              r"_common shared|tag: [a-z_]+_cases|requested by|requirement, \d{4}-\d{2}-\d{2}")
DROP_SENTENCE = re.compile(r"[^.;\n]*\b(?:" + DROP_WORDS + r")[^.;\n]*[.;]?", re.I)
INTERNAL: re.Pattern | None = None


def build_patterns(lines: list[str]) -> None:
    """Add internal tool names and brands (read from a file outside the repository) to the scrubber.

    A plain line is an internal tool name: sentences naming it are dropped. A line "brand: <name>"
    is a real brand: it is replaced by BRAND_REPLACEMENT.
    """
    global DROP_SENTENCE, INTERNAL
    brands = [line.split(":", 1)[1].strip() for line in lines if line.lower().startswith("brand:")]
    terms = [line for line in lines if not line.lower().startswith("brand:")]
    if not terms:
        sys.exit("the internal terms file lists no internal tool names")
    for brand in brands:
        REWRITE.append((re.compile(r"\b" + re.escape(brand) + r"\b", re.I), BRAND_REPLACEMENT))
    alt = "|".join(re.escape(t) for t in terms + brands)
    INTERNAL = re.compile(r"\b(?:" + alt + r")\b", re.I)
    DROP_SENTENCE = re.compile(r"[^.;\n]*\b(?:" + alt + "|" + DROP_WORDS + r")[^.;\n]*[.;]?", re.I)
TICKET = re.compile(r"\b(?:PD|ABP|CST|CQ|DEV)-\d+\b")
TEMPLATE_NOTE = re.compile(r"Shared template case \((?:PD|ABP)-\d+\)\.\s*", re.I)
TICKET_IN_PARENS = re.compile(r"\s*\((?:[^()]*?\b(?:PD|ABP)-\d+\b[^()]*)\)")
URL = re.compile(r"https?://[^\s\"'<>)]+")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<![\w-])\+?\d[\d ().-]{8,}\d(?![\w-])")
DATE_LIKE = re.compile(r"^\d{4}-\d{2}-\d{2}")
# North American numbers 555-0100 to 555-0199 are reserved for fiction: safe as test data.
FICTIONAL = re.compile(r"555[ .-]?01\d\d\b")
IDN = re.compile(r"\b(?:C_[A-Z]{2,4}_[A-Z0-9]{6,12}|NEWO_[A-Za-z0-9]{6,}|C\d{5,7}|NE[A-Za-z0-9]{8})\b")
SAFE_HOSTS = ("example.com", "example.org", "example.net")

# Internal process words the partner does not know, put in the ADK's terms. Not leaks: wording.
REWRITE = [
    (re.compile(r"Generic wording; apply to every agent of the industry via its Test Plan\.\s*", re.I), ""),
    (re.compile(r"from the agent's own suite preconditions", re.I), "from the agent's test plan"),
    (re.compile(r"\bTest Plan\b"), "test plan"),
    (re.compile(r"\s*\(tags? [a-z0-9][a-z0-9 /,-]*\)", re.I), ""),
    (re.compile(r"\btagged for the active variants?(?:\s*\([^)]*\))?", re.I),
     "in the groups of the scenario variant active on the agent"),
    (re.compile(r"\bare tagged [a-z0-9][a-z0-9 /-]*?\s+-\s+run\b", re.I), "are optional groups: run"),
    # Who inside Newo asked for a case, and when.
    (re.compile(r"\s*\((?:requested by [^()]*|[^()]*\brequirement, \d{4}-\d{2}-\d{2})\)", re.I), ""),
]
# Brands in caller lines (an insurer, for example) become a neutral fictional name. Like the
# internal tool names, they are listed in the --internal-terms file ("brand: <name>"), not here.
BRAND_REPLACEMENT = "Example Insurance Plan"

# Industry descriptions are rewritten, not scrubbed: the source ones describe the internal process.
INDUSTRY_DESCRIPTION = (
    "Standard test cases for agents of the Newo industry \"{industry}\". They cover the stock "
    "Workflow Builder library of this industry (intent types, scenarios, procedures) for an agent "
    "without custom changes, plus the cross-industry cases every agent gets. Cases whose scenario "
    "is not active on the agent are skipped in its test plan."
)


class Scrubber:
    def __init__(self, deny: list[str]):
        # Longest first, so "Three Sixteen Cafe" goes before "Three Sixteen".
        self.deny = [re.compile(r"(?<![\w])" + re.escape(d) + r"(?![\w])", re.I)
                     for d in sorted(set(deny), key=len, reverse=True)]
        self.changes: list[str] = []

    def __call__(self, text: str, where: str) -> str:
        if not isinstance(text, str):
            return text
        before = text
        for pattern, repl in REWRITE:
            text = pattern.sub(repl, text)
        text = TEMPLATE_NOTE.sub("", text)
        text = DROP_SENTENCE.sub("", text)
        text = TICKET_IN_PARENS.sub("", text)
        text = TICKET.sub("", text)
        text = URL.sub(lambda m: m.group(0) if m.group(0).split("/")[2].endswith(SAFE_HOSTS)
                       else "[link]", text)
        # Test data a tester types stays usable: a placeholder address, a fictional phone number.
        text = EMAIL.sub(lambda m: m.group(0) if m.group(0).lower().endswith(SAFE_HOSTS)
                         else "qa@example.com", text)
        text = PHONE.sub(lambda m: m.group(0) if DATE_LIKE.match(m.group(0)) or FICTIONAL.search(m.group(0))
                         else "[phone number]", text)
        text = IDN.sub("[account IDN]", text)
        for pattern in self.deny:
            text = pattern.sub("[business name]", text)
        if text != before:
            # Tidy only the gaps a removal left; quoted code-phrases ("else ...?") stay as they are.
            text = re.sub(r"(?<=\S)[ \t]{2,}(?=\S)", " ", text)
            text = re.sub(r"\(\s*\)", "", text)
            text = re.sub(r"[ \t]+([.,;:])(?=\s|$)", r"\1", text)
            text = text.strip()
        if text != before:
            self.changes.append(f"{where}: {short(before)!r} -> {short(text)!r}")
        return text


def short(text: str, n: int = 90) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 3] + "..."


def load(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


class Dumper(yaml.SafeDumper):
    pass


def _str(dumper: yaml.SafeDumper, value: str):
    style = "|" if "\n" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


Dumper.add_representer(str, _str)


def dump(data, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.dump(data, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=100),
                    encoding="utf-8")


def deny_list(source: Path) -> list[str]:
    """Business and agent names and IDNs from the source: what must never reach the ADK."""
    names: set[str] = set()
    for industry in (source / "industries").iterdir():
        meta = industry / "industry.yaml"
        if meta.exists():
            for agent in (load(meta) or {}).get("agents") or []:
                for ident in agent.get("agent_ids") or []:
                    names.add(str(ident))
                name = str(agent.get("name") or "")
                name = TICKET.sub("", name)
                for part in re.split(r"\s+[-–—|/(]\s*|[()]", name):
                    part = part.strip(" -\"'")
                    if len(part) >= 4 and part.lower() not in {"agent", "test", "test run", "prod"}:
                        names.add(part)
        for agent_dir in (industry / "agents").glob("*/") if (industry / "agents").exists() else []:
            slug = agent_dir.name
            m = re.match(r"^([A-Za-z0-9_]{8,})-(.+)$", slug)
            if m and re.search(r"\d", m.group(1)):
                names.add(m.group(1))
                slug = m.group(2)
            words = [w for w in slug.split("-") if w]
            if len(words) >= 2:
                names.add(" ".join(words[:2]))
            suite = agent_dir / "suite.yaml"
            if suite.exists():
                agent = (load(suite) or {}).get("agent") or {}
                for key in ("name", "organization", "business_name"):
                    if agent.get(key):
                        names.add(str(agent[key]))
    # Test agents are often named after what they test ("Food order", "Large group reservation"):
    # a name made only of words from the scenario group titles is a scenario, not a business.
    vocab = {"agent", "agents", "test", "tests", "run", "prod", "demo", "e2e", "qa", "the", "and",
             "of", "a", "an", "for", "to", "via", "with", "in", "on", "inbound", "outbound"}
    for meta in (source / "industries").glob("*/industry.yaml"):
        data = load(meta) or {}
        vocab.add(data.get("industry", meta.parent.name).lower())
        for group in (data.get("common") or {}).get("groups") or []:
            vocab.update(re.findall(r"[a-z0-9]+", str(group.get("title", "")).lower()))

    def generic(name: str) -> bool:
        words = re.findall(r"[a-z0-9]+", name.lower())
        return not words or all(w in vocab for w in words)

    return sorted(n for n in names if len(n) >= 4 and not generic(n))


def clean_steps(steps, scrub: Scrubber, where: str):
    out = []
    for step in steps or []:
        item = {}
        for key in STEP_FIELDS:
            if key not in step or step[key] in (None, ""):
                continue
            if key == "steps":
                item[key] = clean_steps(step[key], scrub, where)
            elif key in TEXT_FIELDS:
                item[key] = scrub_value(step[key], scrub, f"{where} step {step.get('n')}")
            else:
                item[key] = step[key]
        out.append(item)
    return out


def clean_case(case: dict, scrub: Scrubber, where: str) -> dict:
    out = {}
    for key in CASE_FIELDS:
        value = case.get(key)
        if value in (None, "", []):
            continue
        if key == "steps":
            out[key] = clean_steps(value, scrub, where)
        elif key in TEXT_FIELDS:
            value = scrub_value(value, scrub, f"{where} {key}")
            if value:
                out[key] = value
        else:
            out[key] = value
    return out


def scrub_value(value, scrub: Scrubber, where: str):
    """Scrub a text field that may also be a list of texts; empty items are dropped."""
    if isinstance(value, list):
        items = [scrub(str(v), where) for v in value]
        items = [v for v in items if v]
        return items[0] if len(items) == 1 else items
    return scrub(str(value), where)


def clean_group(group: dict, scrub: Scrubber, where: str) -> dict:
    out = {}
    for key in GROUP_FIELDS:
        value = group.get(key)
        if value in (None, ""):
            continue
        out[key] = scrub_value(value, scrub, f"{where} {key}") if key in TEXT_FIELDS else value
    return {k: v for k, v in out.items() if v not in ("", None)}


def sync(source: Path, scrub: Scrubber) -> dict:
    stats = {}
    if OUT.exists():
        shutil.rmtree(OUT)
    for industry_dir in sorted((source / "industries").iterdir()):
        meta_path = industry_dir / "industry.yaml"
        common = industry_dir / "common"
        if not meta_path.exists() or not common.is_dir():
            continue
        industry = industry_dir.name
        meta = load(meta_path) or {}
        groups = []
        for group in (meta.get("common") or {}).get("groups") or []:
            folder = str(group.get("dir", "")).split("/", 1)[-1]
            groups.append({k: v for k, v in {
                "id": group.get("id"),
                "dir": folder,
                "title": scrub(str(group.get("title", "")), f"{industry} group title"),
                "required": bool(group.get("required")),
            }.items() if v not in (None, "")})
        how_to_run = scrub(str((meta.get("common") or {}).get("how_to_run") or ""),
                           f"{industry} how_to_run")
        out_meta = {
            "industry": industry,
            "title": meta.get("title") or industry,
            "description": INDUSTRY_DESCRIPTION.format(industry=industry),
            "how_to_run": how_to_run,
            "groups": groups,
        }
        # Only "[...]" strings: a misplaced agent entry in the source list must not come along.
        placeholders = [p for p in meta.get("placeholders") or []
                        if isinstance(p, str) and re.fullmatch(r"\[[^\]\n]{1,60}\]", p)]
        if placeholders:
            out_meta["placeholders"] = placeholders
        count = 0
        for group_dir in sorted(p for p in common.iterdir() if p.is_dir()):
            target = OUT / industry / group_dir.name
            group_file = group_dir / "_group.yaml"
            if group_file.exists():
                dump(clean_group(load(group_file) or {}, scrub, f"{industry}/{group_dir.name}"),
                     target / "_group.yaml")
            for case_file in sorted(group_dir.glob("*.yaml")):
                if case_file.name == "_group.yaml":
                    continue
                case = load(case_file) or {}
                where = f"{industry}/{group_dir.name}/{case.get('id')}"
                dump(clean_case(case, scrub, where), target / case_file.name)
                count += 1
        dump(out_meta, OUT / industry / "industry.yaml")
        stats[industry] = count
    return stats


def leftovers(deny: list[str]) -> list[str]:
    """Forbidden values still present in the output: these stop the sync."""
    patterns = [("ticket id", TICKET), ("account IDN", IDN), ("URL", URL), ("e-mail", EMAIL),
                ("internal tool", INTERNAL)]
    patterns += [("business name", re.compile(r"(?<![\w])" + re.escape(d) + r"(?![\w])", re.I))
                 for d in deny]
    found = []
    for path in sorted(OUT.rglob("*.yaml")):
        text = path.read_text(encoding="utf-8")
        for label, pattern in patterns:
            for m in pattern.finditer(text):
                if label == "URL" and m.group(0).split("/")[2].endswith(SAFE_HOSTS):
                    continue
                if label == "e-mail" and m.group(0).lower().endswith(SAFE_HOSTS):
                    continue
                found.append(f"{path.relative_to(ROOT).as_posix()}: {label}")
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--source", type=Path, required=True,
                    help="local checkout of the internal test case library")
    ap.add_argument("--internal-terms", type=Path, required=True,
                    help="text file outside this repository: one internal tool name per line, and "
                         "'brand: <name>' lines for real brands to replace; the sync fails if one is left")
    ap.add_argument("--show-changes", action="store_true",
                    help="print every scrubbed text (for the reviewer; may be long)")
    a = ap.parse_args()
    if not (a.source / "industries").is_dir():
        sys.exit(f"{a.source} has no industries/ folder")
    if a.internal_terms.resolve().is_relative_to(ROOT):
        sys.exit("keep the internal terms file outside this repository")
    terms = [t.strip() for t in a.internal_terms.read_text(encoding="utf-8").splitlines()
             if t.strip() and not t.startswith("#")]
    if not terms:
        sys.exit(f"{a.internal_terms} lists no terms")
    build_patterns(terms)
    deny = deny_list(a.source)
    scrub = Scrubber(deny)
    stats = sync(a.source, scrub)
    for industry, count in stats.items():
        print(f"{industry}: {count} cases")
    print(f"total: {sum(stats.values())} cases, {len(scrub.changes)} text fields scrubbed, "
          f"{len(deny)} names on the deny list (not saved)")
    if a.show_changes:
        for line in scrub.changes:
            print("  " + line)
    left = leftovers(deny)
    for line in left:
        print("LEFT: " + line)  # never print the value itself
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
