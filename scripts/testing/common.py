"""Shared helpers for the testing scripts: read an agent snapshot, the test library, JSON files.

A snapshot is the agent's configuration that the assistant read through the Newo Customer MCP and
saved in work/<agent>/testing/snapshot/ (format: test-library/schema/snapshot-format.md). Secret-like
attribute values are masked there. Nothing here prints a value: callers report attribute IDNs,
counts and yes/no facts only.

Needs PyYAML (pip install pyyaml).
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

import yaml

ROOT = Path(__file__).resolve().parents[2]
LIBRARY = ROOT / "test-library" / "industries"

INDUSTRY_MAP = {
    "restaurant_industry": "restaurant",
    "dental_industry": "dental",
    "general_industry": "general",
    "beauty_industry": "beauty",
    "sales_industry": "sales",
    "home_service_industry": "home_service",
    "home_services_industry": "home_service",
    "cleaning_industry": "cleaning",
    "catering_industry": "catering",
    "hospitality_industry": "hospitality",
    "hotel_industry": "hospitality",
}
SECRET_IDN = re.compile(r"(token|secret|password|passwd|api_key|apikey|auth|credential|private_key|bearer)", re.I)
CANVAS_IDN = "project_attributes_private_dynamic_workflow_builder_canvas"


class SnapshotError(Exception):
    pass


class _Loader(yaml.SafeLoader):
    """Accepts the platform's custom tags (!enum "...") as plain values."""


_Loader.add_multi_constructor(
    "!", lambda loader, suffix, node: loader.construct_scalar(node) if isinstance(node, yaml.ScalarNode)
    else loader.construct_sequence(node) if isinstance(node, yaml.SequenceNode)
    else loader.construct_mapping(node))


def load_yaml_text(text: str):
    return yaml.load(text, Loader=_Loader)


def load_yaml(path: Path):
    return load_yaml_text(path.read_text(encoding="utf-8", errors="replace"))


def stdout_utf8() -> None:
    """Windows consoles default to a legacy code page; card titles can hold any language."""
    import sys
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- snapshot reading

MASK = "<set>"  # what a secret-like attribute's value is replaced with in the snapshot
SCRIPT_SUFFIXES = {".nsl", ".nslg", ".guidance", ".jinja", ".py"}


@dataclass
class Project:
    idn: str
    auto_update: bool | None = None
    version: str | None = None
    scripts: list[str] = field(default_factory=list)


@dataclass
class Snapshot:
    """The agent's configuration as the assistant read it through the Newo Customer MCP."""
    name: str
    customer_idn: str
    taken: str
    attributes: dict[str, dict]
    projects: dict[str, Project]
    knowledge_topics: int | None  # None: not read
    read: dict[str, bool] = field(default_factory=dict)

    def value(self, idn: str) -> str:
        v = (self.attributes.get(idn) or {}).get("value")
        if v is None:
            return ""
        return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)

    def flag(self, idn: str) -> bool | None:
        v = self.value(idn).strip().lower()
        if v in ("true", "1", "yes", "on"):
            return True
        if v in ("false", "0", "no", "off"):
            return False
        return None


def _items(data, key: str) -> list:
    if isinstance(data, dict):
        data = data.get(key, data.get("items"))
    return data if isinstance(data, list) else []


def _read(path: Path):
    try:
        return read_json(path)
    except json.JSONDecodeError as error:
        raise SnapshotError(f"{path.name} is not valid JSON (line {error.lineno})") from None


def open_snapshot(folder: Path) -> Snapshot:
    """Read work/<agent>/testing/snapshot/ (format: test-library/schema/snapshot-format.md).

    attributes.json is required; canvas.json, projects.json and knowledge.json are optional.
    The masking guard checks IDNs only. A secret-like attribute must hold "", "<set>", true or false: anything else stops the read,
    so a key never reaches the findings or the report.
    """
    if not folder.is_dir():
        raise SnapshotError(f"{folder} is not a folder")
    path = folder / "attributes.json"
    if not path.exists():
        raise SnapshotError(f"{path.name} is missing in {folder}")
    data = _read(path)
    attributes: dict[str, dict] = {}
    for item in _items(data, "attributes"):
        if not isinstance(item, dict) or not item.get("idn"):
            continue
        attributes[str(item["idn"])] = {
            "value": item.get("value"), "value_type": str(item.get("value_type") or ""),
            "title": str(item.get("title") or ""), "group": str(item.get("group") or ""),
            "truncated": bool(item.get("truncated"))}
    if not attributes:
        raise SnapshotError(f"{path.name} holds no attributes")
    unmasked = sorted(idn for idn, a in attributes.items() if SECRET_IDN.search(idn)
                      and str(a["value"] if a["value"] is not None else "").strip().lower()
                      not in ("", MASK, "true", "false"))
    if unmasked:
        raise SnapshotError("secret-like attributes are not masked (write \"<set>\" instead of the "
                            "value): " + ", ".join(unmasked))
    canvas_path = folder / "canvas.json"
    canvas_read = canvas_path.exists()
    if canvas_read:
        _read(canvas_path)
        raw = canvas_path.read_text(encoding="utf-8")
        attributes.setdefault(CANVAS_IDN, {"value_type": "json", "title": "", "group": ""})
        attributes[CANVAS_IDN].update(value=raw, truncated=False)
    elif attributes.get(CANVAS_IDN, {}).get("truncated"):
        attributes[CANVAS_IDN]["value"] = ""
    projects: dict[str, Project] = {}
    projects_read = (folder / "projects.json").exists()
    if projects_read:
        project_data = _read(folder / "projects.json")
        entries = (project_data.get("projects", project_data.get("items"))
                   if isinstance(project_data, dict) else project_data)
        if not isinstance(entries, list):
            raise SnapshotError("projects.json: projects must be a list")
        for item in entries:
            if not isinstance(item, dict):
                raise SnapshotError("projects.json: project item must be an object")
            if not item.get("idn"):
                continue
            auto = item.get("auto_update")
            files = item.get("files", [])
            if not isinstance(files, list):
                raise SnapshotError("projects.json: files must be a list")
            if any(not isinstance(f, (str, dict)) or (isinstance(f, dict) and
                   not isinstance(f.get("path"), str)) for f in files):
                raise SnapshotError("projects.json: files entries must be paths")
            files = [f["path"] if isinstance(f, dict) else f for f in files]
            projects[str(item["idn"])] = Project(
                str(item["idn"]),
                auto_update=None if auto is None else str(auto).lower() == "true",
                version=str(item.get("version") or "") or None,
                scripts=sorted(f for f in files if PurePosixPath(f).suffix in SCRIPT_SUFFIXES))
    topics = None
    knowledge_read = False
    if (folder / "knowledge.json").exists():
        data_knowledge = _read(folder / "knowledge.json")
        agents = (data_knowledge.get("agents", data_knowledge.get("items"))
                  if isinstance(data_knowledge, dict) else data_knowledge)
        # An empty list means no agent was counted: unknown, not zero.
        if isinstance(agents, list) and agents and all(isinstance(a, dict) and
                type(a.get("topics")) is int and a["topics"] >= 0 for a in agents):
            topics = sum(a["topics"] for a in agents)
            knowledge_read = True
    meta = data if isinstance(data, dict) else {}
    return Snapshot(folder.name, str(meta.get("customer_idn") or ""), str(meta.get("taken") or ""),
                    attributes, projects, topics,
                    {"canvas": canvas_read, "projects": projects_read, "knowledge": knowledge_read})


# ---------------------------------------------------------------- canvas

@dataclass
class CanvasItem:
    kind: str  # intent_types | scenarios | procedures | introduction | ...
    idn: str
    origin_idn: str  # the library card it was copied from; mentions often name this one
    title: str
    from_library: bool | None
    mentions: list[dict]
    body: str
    malformed_mentions: int = 0


def canvas_items(export: Snapshot) -> list[CanvasItem] | None:
    """Items of the Workflow Builder canvas, or None when the agent has no readable canvas."""
    if export.attributes.get(CANVAS_IDN, {}).get("truncated"):
        return None
    raw = export.value(CANVAS_IDN)
    if not raw.strip():
        return None
    try:
        canvas = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(canvas, dict):
        return None
    groups = canvas.get("types", canvas.get("groups", []))
    if not isinstance(groups, list):
        return None
    items = []
    for group in groups:
        if not isinstance(group, dict):
            continue
        entries = group.get("items", [])
        if not isinstance(entries, list):
            return None
        for item in entries:
            if not isinstance(item, dict):
                continue
            mentions = item.get("mentions", [])
            if not isinstance(mentions, list):
                return None
            valid = [m for m in mentions if isinstance(m, dict) and all(
                type(m.get(k)) in (str, int, type(None)) for k in ("type", "item_idn", "relation", "intent_id"))]
            items.append(CanvasItem(
                kind=str(group.get("idn")), idn=str(item.get("idn")),
                origin_idn=str(item.get("origin_idn") or ""),
                title=str(item.get("title") or ""), from_library=item.get("is_from_library"),
                mentions=valid, body=str(item.get("body") or ""), malformed_mentions=len(mentions) - len(valid)))
    return items


# ---------------------------------------------------------------- test library

def library_industries() -> list[str]:
    return sorted(p.name for p in LIBRARY.iterdir() if (p / "industry.yaml").exists())


def load_industry(industry: str) -> tuple[dict, dict[str, list[dict]]]:
    """industry.yaml and the cases of each group folder, keyed by the folder name."""
    folder = LIBRARY / industry
    meta = load_yaml(folder / "industry.yaml") or {}
    cases: dict[str, list[dict]] = {}
    for group_dir in sorted(p for p in folder.iterdir() if p.is_dir()):
        items = []
        for f in sorted(group_dir.glob("*.yaml")):
            if f.name == "_group.yaml":
                continue
            case = load_yaml(f) or {}
            case["_file"] = f.relative_to(ROOT).as_posix()
            items.append(case)
        cases[group_dir.name] = items
    return meta, cases


def private_dir(path: Path) -> Path:
    """Stop when a folder that will hold exports, transcripts or results is a tracked repository path.

    Allowed: under work/ (git ignores it) or anywhere outside this repository.
    """
    p = path.resolve()
    if p == ROOT or ROOT in p.parents:
        if p.relative_to(ROOT).parts[:1] != ("work",):
            sys.exit(f"{path}: keep agent files under work/ or outside the repository "
                     "(they can hold configuration, test conversations or secrets)")
    return path
