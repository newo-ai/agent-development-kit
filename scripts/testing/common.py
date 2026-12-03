"""Shared helpers for the testing scripts: read an agent export, the test library, JSON files.

An export is the agent's configuration downloaded to the partner's machine:
- a ZIP from `newo export` (layout: <customer>/attributes.yaml, <customer>/<project>/..., akb/), or
- a folder from `newo pull` (layout: attributes.yaml, projects/<project>/..., akb/).

Both hold every attribute value of the account, secrets included. Nothing here prints a value:
callers report attribute IDNs, counts and yes/no facts only.

Needs PyYAML (pip install pyyaml).
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import zipfile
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


class ExportError(Exception):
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


# ---------------------------------------------------------------- export reading

def unpack(archive: Path, destination: Path) -> Path:
    """Unpack a ZIP into an empty folder; refuse absolute paths, '..' and symbolic links."""
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    try:
        with zipfile.ZipFile(archive) as bundle:
            for member in bundle.infolist():
                name = PurePosixPath(member.filename)
                if name.is_absolute() or ".." in name.parts:
                    raise ExportError(f"{archive.name} holds an unsafe path")
                if (member.external_attr >> 16) & 0o170000 == 0o120000:
                    raise ExportError(f"{archive.name} holds a symbolic link")
            bundle.extractall(destination)
    except zipfile.BadZipFile:
        raise ExportError(f"{archive.name} is not a valid ZIP archive") from None
    return destination


_ITEM_START = re.compile(r"^(\s*)- idn:\s*(\S+)\s*$", re.M)


def parse_attributes(text: str) -> dict[str, dict]:
    """Attribute IDN -> {value, value_type, title, group}. Survives a file that is not valid YAML.

    `newo pull` sometimes writes a value such as **Note** unquoted, which no YAML parser accepts.
    Then each attribute block is parsed on its own; a block that still fails keeps its IDN with
    value None and `unreadable` True.
    """
    try:
        data = load_yaml_text(text)
        items = data.get("attributes") if isinstance(data, dict) else data
        if isinstance(items, list):
            return {str(i["idn"]): _attr(i) for i in items if isinstance(i, dict) and i.get("idn")}
    except yaml.YAMLError:
        pass
    out = {}
    starts = list(_ITEM_START.finditer(text))
    for n, m in enumerate(starts):
        end = starts[n + 1].start() if n + 1 < len(starts) else len(text)
        block = text[m.start():end]
        indent = len(m.group(1))
        block = "\n".join(line[indent:] if line[:indent].strip() == "" else line
                          for line in block.splitlines())
        try:
            item = load_yaml_text(block)
            item = item[0] if isinstance(item, list) and item else item
            out[str(item["idn"])] = _attr(item)
        except (yaml.YAMLError, KeyError, TypeError, IndexError):
            out[m.group(2)] = {"value": None, "value_type": "", "title": "", "group": "", "unreadable": True}
    return out


def _attr(item: dict) -> dict:
    return {"value": item.get("value"), "value_type": str(item.get("value_type") or ""),
            "title": str(item.get("title") or ""), "group": str(item.get("group") or "")}


@dataclass
class Project:
    idn: str
    root: Path
    layout: str  # newo-pull | repository | flow-designer-v2 | registry-link
    auto_update: bool | None = None
    version: str | None = None
    scripts: list[Path] = field(default_factory=list)


@dataclass
class Export:
    kind: str  # zip | folder
    name: str
    root: Path
    attributes: dict[str, dict]
    projects: dict[str, Project]
    akb_files: list[Path]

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


SCRIPT_SUFFIXES = {".nsl", ".nslg", ".guidance", ".jinja", ".py"}


def open_export(path: Path, workdir: Path) -> Export:
    """Read a `newo export` ZIP or a `newo pull` folder. A ZIP is unpacked into workdir/export."""
    if path.is_file() and zipfile.is_zipfile(path):
        root, kind = unpack(path, workdir / "export"), "zip"
    elif path.is_dir():
        root, kind = path, "folder"
    else:
        raise ExportError(f"{path} is neither a ZIP archive nor a folder")

    customer_attrs = None
    for candidate in sorted(root.rglob("attributes.yaml"), key=lambda p: len(p.parts)):
        text = candidate.read_text(encoding="utf-8", errors="replace")
        if "project_business_name" in text or "project_business_industry" in text:
            customer_attrs = candidate
            break
    if customer_attrs is None:
        raise ExportError("no customer attributes.yaml (with project_business_* attributes) in the export")
    attributes = parse_attributes(customer_attrs.read_text(encoding="utf-8", errors="replace"))
    base = customer_attrs.parent
    projects = find_projects(base)
    # Project attributes can override customer ones for that project: read them too, unless set.
    for project in projects.values():
        pa = project.root / "attributes.yaml"
        if pa.exists():
            for idn, attr in parse_attributes(pa.read_text(encoding="utf-8", errors="replace")).items():
                attributes.setdefault(idn, attr)
    akb = sorted((base / "akb").glob("*.y*ml")) + sorted((base / "akb").glob("*.json")) \
        if (base / "akb").is_dir() else []
    return Export(kind, path.name, root, attributes, projects, akb)


def find_projects(base: Path) -> dict[str, Project]:
    projects: dict[str, Project] = {}
    pull = base / "projects"
    if pull.is_dir() and any(pull.glob("*/metadata.yaml")):
        for meta in sorted(pull.glob("*/metadata.yaml")):
            projects[meta.parent.name] = Project(meta.parent.name, meta.parent, "newo-pull")
    else:
        for folder in sorted(p for p in base.iterdir() if p.is_dir() and p.name != "akb"):
            generated = folder / "project.generated.yaml"
            own = folder / f"{folder.name}.yaml"
            if generated.exists():
                fields, layout = load_yaml(generated) or {}, "flow-designer-v2"
            elif own.exists():
                fields, layout = load_yaml(own) or {}, "repository"
            elif {p.name for p in folder.iterdir()} <= {"attributes.yaml"}:
                fields, layout = {}, "registry-link"
            else:
                continue
            fields = fields if isinstance(fields, dict) else {}
            auto = fields.get("is_auto_update_enabled")
            projects[folder.name] = Project(
                folder.name, folder, layout,
                auto_update=None if auto is None else str(auto).lower() == "true",
                version=str(fields["version"]) if fields.get("version") else None)
    for project in projects.values():
        project.scripts = sorted(p for p in project.root.rglob("*") if p.suffix in SCRIPT_SUFFIXES)
    return projects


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


def canvas_items(export: Export) -> list[CanvasItem] | None:
    """Items of the Workflow Builder canvas, or None when the agent has no readable canvas."""
    raw = export.value(CANVAS_IDN)
    if not raw.strip():
        return None
    try:
        canvas = json.loads(raw)
    except json.JSONDecodeError:
        return None
    groups = canvas.get("types") or canvas.get("groups") or []
    items = []
    for group in groups:
        for item in group.get("items") or []:
            items.append(CanvasItem(
                kind=str(group.get("idn")), idn=str(item.get("idn")),
                origin_idn=str(item.get("origin_idn") or ""),
                title=str(item.get("title") or ""), from_library=item.get("is_from_library"),
                mentions=list(item.get("mentions") or []), body=str(item.get("body") or "")))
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
