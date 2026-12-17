#!/usr/bin/env python3
"""CVE Intelligence MCP server.

A dependency-free stdio MCP server with a SQLite index. The first tool call
updates the local mirrors/API cache when the configured TTL has elapsed.
"""
from __future__ import annotations

import gzip
import json
import os
import re
import sqlite3
import subprocess
import sys
import tarfile
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
MIRRORS = ROOT / "mirrors"
SEED = ROOT / "seed"
DB_PATH = DATA / "cve_intelligence.sqlite3"
CONFIG_PATH = ROOT / "config.json"
DEFAULT_TTL = 86400
REPO_SOURCES = {"cveproject", "pocs", "vulnrichment"}
CVE_RE = re.compile(r"CVE-\d{4}-\d{4,}", re.IGNORECASE)

DEFAULT_CONFIG = {
    "sync_ttl_seconds": DEFAULT_TTL,
    "sync_github_on_call": False,
    "auto_seed_on_start": True,
    "store_raw_json": False,
    "max_years_per_sync": 3,
    "nvd_api_key_env": "NVD_API_KEY",
    "github_seed_url": "https://raw.githubusercontent.com/kawpunt/ai-R/main/CVE%20MCP/CVE%20MCP/seed/cve_high_signal.jsonl.gz",
    "sources": {
        "cveproject": "https://github.com/CVEProject/cvelistV5.git",
        "trickest": "https://github.com/trickest/cve.git",
        "nomi_sec": "https://github.com/nomi-sec/PoC-in-GitHub.git",
        "vulnrichment": "https://github.com/cisagov/vulnrichment.git",
    },
}

SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS cves (
  cve_id TEXT PRIMARY KEY,
  title TEXT,
  description TEXT,
  published TEXT,
  updated TEXT,
  state TEXT,
  assigner TEXT,
  cvss REAL,
  severity TEXT,
  cvss_version TEXT,
  cvss_vector TEXT,
  cwes TEXT,
  products TEXT,
  vendors TEXT,
  affected_versions TEXT,
  references_json TEXT,
  cpe_names TEXT,
  exploited_in_wild INTEGER NOT NULL DEFAULT 0,
  public_poc INTEGER NOT NULL DEFAULT 0,
  poc_sources TEXT,
  vulnrichment_json TEXT,
  nvd_json TEXT,
  cveproject_json TEXT,
  kev_json TEXT,
  last_seen TEXT NOT NULL,
  source_updated TEXT
);
CREATE INDEX IF NOT EXISTS idx_cves_cvss ON cves(cvss);
CREATE INDEX IF NOT EXISTS idx_cves_severity ON cves(severity);
CREATE INDEX IF NOT EXISTS idx_cves_exploited ON cves(exploited_in_wild);
CREATE INDEX IF NOT EXISTS idx_cves_public_poc ON cves(public_poc);
CREATE INDEX IF NOT EXISTS idx_cves_published ON cves(published);
CREATE VIRTUAL TABLE IF NOT EXISTS cves_fts USING fts5(
  cve_id UNINDEXED, title, description, products, vendors, cwes,
  content='cves', content_rowid='rowid'
);
CREATE TRIGGER IF NOT EXISTS cves_ai AFTER INSERT ON cves BEGIN
  INSERT INTO cves_fts(rowid,cve_id,title,description,products,vendors,cwes)
  VALUES (new.rowid,new.cve_id,new.title,new.description,new.products,new.vendors,new.cwes);
END;
CREATE TRIGGER IF NOT EXISTS cves_au AFTER UPDATE ON cves BEGIN
  INSERT INTO cves_fts(cves_fts,rowid,cve_id,title,description,products,vendors,cwes)
  VALUES ('delete',old.rowid,old.cve_id,old.title,old.description,old.products,old.vendors,old.cwes);
  INSERT INTO cves_fts(rowid,cve_id,title,description,products,vendors,cwes)
  VALUES (new.rowid,new.cve_id,new.title,new.description,new.products,new.vendors,new.cwes);
END;
CREATE TRIGGER IF NOT EXISTS cves_ad AFTER DELETE ON cves BEGIN
  INSERT INTO cves_fts(cves_fts,rowid,cve_id,title,description,products,vendors,cwes)
  VALUES ('delete',old.rowid,old.cve_id,old.title,old.description,old.products,old.vendors,old.cwes);
END;
CREATE TABLE IF NOT EXISTS sync_state (
  source TEXT PRIMARY KEY, last_sync REAL NOT NULL DEFAULT 0,
  status TEXT, detail TEXT
);
"""


def log(msg: str) -> None:
    print(f"[cve-mcp] {msg}", file=sys.stderr, flush=True)


def load_config() -> dict[str, Any]:
    if not CONFIG_PATH.exists():
        CONFIG_PATH.write_text(json.dumps(DEFAULT_CONFIG, indent=2), encoding="utf-8")
    try:
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        cfg = {}
    merged = json.loads(json.dumps(DEFAULT_CONFIG))
    merged.update({k: v for k, v in cfg.items() if k != "sources"})
    merged["sources"].update(cfg.get("sources", {}))
    return merged


def db() -> sqlite3.Connection:
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    columns = {row[1] for row in conn.execute("PRAGMA table_info(cves)")}
    if "kev_json" not in columns:
        conn.execute("ALTER TABLE cves ADD COLUMN kev_json TEXT")
    conn.commit()
    return conn


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def text_value(obj: Any) -> str:
    if isinstance(obj, str):
        return obj
    if obj is None:
        return ""
    return str(obj)


def first_lang(items: Any, lang: str = "en") -> str:
    if not isinstance(items, list):
        return ""
    for item in items:
        if isinstance(item, dict) and item.get("lang") == lang and item.get("value"):
            return text_value(item["value"])
    for item in items:
        if isinstance(item, dict) and item.get("value"):
            return text_value(item["value"])
    return ""


def walk(obj: Any):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk(v)


def unique(values: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for value in values:
        value = value.strip()
        if value and value not in seen:
            seen.add(value)
            out.append(value)
    return out


def extract_cve_id(obj: Any, fallback: str = "") -> str:
    metadata = obj.get("cveMetadata", {}) if isinstance(obj, dict) else {}
    candidate = metadata.get("cveId") or obj.get("id") if isinstance(obj, dict) else ""
    candidate = text_value(candidate or fallback).upper()
    match = CVE_RE.search(candidate)
    return match.group(0).upper() if match else ""


def parse_cveproject(obj: dict[str, Any], source_name: str = "cveproject") -> dict[str, Any] | None:
    cve_id = extract_cve_id(obj)
    if not cve_id:
        return None
    containers = obj.get("containers", {})
    cna = containers.get("cna", {}) if isinstance(containers, dict) else {}
    metadata = obj.get("cveMetadata", {})
    descriptions = cna.get("descriptions", [])
    description = first_lang(descriptions)
    title = text_value(cna.get("title"))
    affected = cna.get("affected", []) if isinstance(cna, dict) else []
    products, vendors, versions, cpes = [], [], [], []
    for item in affected if isinstance(affected, list) else []:
        if not isinstance(item, dict):
            continue
        products.append(text_value(item.get("product")))
        vendors.append(text_value(item.get("vendor")))
        for version in item.get("versions", []) or []:
            if isinstance(version, dict):
                versions.append(json.dumps(version, separators=(",", ":")))
        cpes.extend(text_value(v) for v in item.get("cpes", []) or [])
    cwes, scores = [], []
    for item in cna.get("problemTypes", []) if isinstance(cna, dict) else []:
        for d in item.get("descriptions", []) if isinstance(item, dict) else []:
            if isinstance(d, dict):
                cwes.append(text_value(d.get("cweId") or d.get("description")))
    for metric in cna.get("metrics", []) if isinstance(cna, dict) else []:
        if not isinstance(metric, dict):
            continue
        for key, value in metric.items():
            if key.lower().startswith("cvss") and isinstance(value, dict):
                if value.get("baseScore") is not None:
                    scores.append((float(value["baseScore"]), key, value))
    score, cvss_version, cvss = (max(scores, key=lambda x: x[0]) if scores else (None, "", {}))
    refs = [r.get("url") for r in cna.get("references", []) if isinstance(r, dict) and r.get("url")]
    return {
        "cve_id": cve_id,
        "title": title,
        "description": description,
        "published": metadata.get("datePublished"),
        "updated": metadata.get("dateUpdated"),
        "state": metadata.get("state"),
        "assigner": metadata.get("assignerShortName") or cna.get("providerMetadata", {}).get("shortName"),
        "cvss": score,
        "severity": text_value(cvss.get("baseSeverity")) or severity_for_score(score),
        "cvss_version": text_value(cvss.get("version")) or cvss_version.replace("cvss", ""),
        "cvss_vector": text_value(cvss.get("vectorString")),
        "cwes": unique(cwes), "products": unique(products), "vendors": unique(vendors),
        "affected_versions": unique(versions), "references": unique(refs), "cpe_names": unique(cpes),
        "cveproject_json": obj if source_name == "cveproject" else None,
    }


def severity_for_score(score: float | None) -> str:
    if score is None: return ""
    if score >= 9.0: return "CRITICAL"
    if score >= 7.0: return "HIGH"
    if score >= 4.0: return "MEDIUM"
    if score > 0: return "LOW"
    return "NONE"


def parse_nvd(obj: dict[str, Any]) -> dict[str, Any] | None:
    cve = obj.get("cve", obj)
    cve_id = extract_cve_id(cve)
    if not cve_id: return None
    descriptions = cve.get("descriptions", [])
    metrics = cve.get("metrics", {})
    candidates = []
    for key, entries in metrics.items():
        if not isinstance(entries, list): continue
        for item in entries:
            cvss = item.get("cvssData", {}) if isinstance(item, dict) else {}
            if cvss.get("baseScore") is not None:
                candidates.append((float(cvss["baseScore"]), key, cvss))
    score, version_key, cvss = (max(candidates, key=lambda x: x[0]) if candidates else (None, "", {}))
    products, vendors, cpes = [], [], []
    for node in walk(cve.get("configurations", [])):
        match = node.get("cpeMatch") if isinstance(node, dict) else None
        if not isinstance(match, list): continue
        for m in match:
            crit = text_value(m.get("criteria"))
            cpes.append(crit)
            parts = crit.split(":")
            if len(parts) > 4: vendors.append(parts[3].replace("_", " "))
            if len(parts) > 5: products.append(parts[4].replace("_", " "))
    cwes = []
    for weakness in cve.get("weaknesses", []) or []:
        cwes.extend(text_value(d.get("value")) for d in weakness.get("description", []) if isinstance(d, dict))
    refs = [r.get("url") for r in cve.get("references", []) or [] if isinstance(r, dict) and r.get("url")]
    return {"cve_id": cve_id, "title": "", "description": first_lang(descriptions),
            "published": cve.get("published"), "updated": cve.get("lastModified"),
            "state": cve.get("vulnStatus"), "assigner": cve.get("sourceIdentifier"),
            "cvss": score, "severity": text_value(cvss.get("baseSeverity")) or severity_for_score(score),
            "cvss_version": text_value(cvss.get("version")) or version_key.replace("cvssMetricV", ""),
            "cvss_vector": text_value(cvss.get("vectorString")), "cwes": unique(cwes),
            "products": unique(products), "vendors": unique(vendors), "affected_versions": [],
            "references": unique(refs), "cpe_names": unique(cpes), "nvd_json": obj}


def parse_poc_file(obj: Any, source: str, fallback: str = "") -> tuple[str, list[str]] | None:
    cve_id = extract_cve_id(obj, fallback)
    if not cve_id: return None
    urls: list[str] = []
    if isinstance(obj, dict):
        for item in walk(obj):
            for key, value in item.items():
                if key.lower() in {"url", "html_url", "html_url", "poc", "link"} and isinstance(value, str) and value.startswith("http"):
                    urls.append(value)
        raw = json.dumps(obj)
        urls.extend(re.findall(r"https?://[^\"\s]+", raw))
    elif isinstance(obj, str):
        urls.extend(re.findall(r"https?://[^\s]+", obj))
    urls = unique(urls)
    return cve_id, urls or [f"github:{source}"]


def merge_record(base: dict[str, Any], extra: dict[str, Any]) -> dict[str, Any]:
    list_fields = {"cwes", "products", "vendors", "affected_versions", "references", "cpe_names"}
    for key, value in extra.items():
        if value is None or value == "" or value == []:
            continue
        if key in list_fields:
            old = base.get(key, [])
            if isinstance(old, str):
                try:
                    old = json.loads(old)
                except json.JSONDecodeError:
                    old = [old]
            if not isinstance(old, list):
                old = [old]
            new = value if isinstance(value, list) else [value]
            base[key] = unique([text_value(item) for item in old + new])
        else:
            base[key] = value
    return base


def upsert(conn: sqlite3.Connection, rec: dict[str, Any], *, poc: list[str] | None = None, exploited: bool | None = None, vulnrichment: Any = None, store_raw: bool = False) -> None:
    cve_id = rec.get("cve_id")
    if not cve_id: return
    old = conn.execute("SELECT * FROM cves WHERE cve_id=?", (cve_id,)).fetchone()
    merged = dict(old) if old else {}
    merge_record(merged, rec)
    if poc:
        merged["public_poc"] = 1
        merged["poc_sources"] = unique(json.loads(merged.get("poc_sources") or "[]") + poc)
    if exploited is not None: merged["exploited_in_wild"] = int(exploited)
    if vulnrichment is not None and store_raw: merged["vulnrichment_json"] = vulnrichment
    if not store_raw:
        for raw_col in ("vulnrichment_json", "nvd_json", "cveproject_json"):
            merged.pop(raw_col, None)
            merged.pop(raw_col.replace("_json", ""), None)
    merged.setdefault("public_poc", 0); merged.setdefault("exploited_in_wild", 0)
    merged["last_seen"] = now_iso()
    fields = ["cve_id","title","description","published","updated","state","assigner","cvss","severity","cvss_version","cvss_vector","cwes","products","vendors","affected_versions","references_json","cpe_names","exploited_in_wild","public_poc","poc_sources","vulnrichment_json","nvd_json","cveproject_json","kev_json","last_seen","source_updated"]
    values = []
    for field in fields:
        key = field.replace("_json", "") if field in {"references_json", "poc_sources", "vulnrichment_json", "nvd_json", "cveproject_json", "kev_json"} else field
        value = merged.get(key, merged.get(field))
        if field in {"cwes","products","vendors","affected_versions","cpe_names"}: value = json.dumps(value or [], ensure_ascii=False)
        elif field in {"references_json","poc_sources","vulnrichment_json","nvd_json","cveproject_json","kev_json"}:
            if field == "references_json": value = json.dumps(merged.get("references", []), ensure_ascii=False)
            elif field == "poc_sources": value = json.dumps(merged.get("poc_sources", []), ensure_ascii=False)
            elif value is not None and not isinstance(value, str): value = json.dumps(value, ensure_ascii=False)
        values.append(value)
    conn.execute(f"INSERT OR REPLACE INTO cves ({','.join(fields)}) VALUES ({','.join('?' for _ in fields)})", values)


def repo_update(name: str, url: str) -> tuple[Path, bool]:
    target = MIRRORS / name
    MIRRORS.mkdir(parents=True, exist_ok=True)
    before = ""
    if (target / ".git").exists():
        before = subprocess.run(
            ["git", "-C", str(target), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        remote = subprocess.run(
            ["git", "ls-remote", url, "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.split()[0]
        if remote == before:
            return target, False
        subprocess.run(
            ["git", "-C", str(target), "fetch", "--depth", "1", "origin", "HEAD"],
            check=True, capture_output=True, text=True,
        )
        subprocess.run(
            ["git", "-C", str(target), "reset", "--hard", "FETCH_HEAD"],
            check=True, capture_output=True, text=True,
        )
    else:
        subprocess.run(
            ["git", "clone", "--filter=blob:none", "--no-checkout", "--depth", "1", url, str(target)],
            check=True, capture_output=True, text=True,
        )
    after = subprocess.run(
        ["git", "-C", str(target), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    return target, before != after


def git_files(repo: Path, pattern: str) -> list[str]:
    result = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", "HEAD"], check=True, capture_output=True, text=True)
    return [line for line in result.stdout.splitlines() if re.search(pattern, line, re.I)]


def git_show(repo: Path, path: str) -> bytes:
    result = subprocess.run(["git", "-C", str(repo), "show", f"HEAD:{path}"], check=True, capture_output=True)
    return result.stdout


def git_archive_json(repo: Path, prefixes: list[str]):
    """Yield (path, decoded JSON) from one streaming git-archive process."""
    command = ["git", "-C", str(repo), "archive", "--format=tar", "HEAD", *prefixes]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdout is not None
    try:
        with tarfile.open(fileobj=process.stdout, mode="r|") as archive:
            for member in archive:
                if not member.isfile() or not member.name.lower().endswith(".json"):
                    continue
                handle = archive.extractfile(member)
                if handle is None:
                    continue
                try:
                    yield member.name, json.loads(handle.read())
                except (UnicodeDecodeError, json.JSONDecodeError):
                    continue
    finally:
        process.stdout.close()
        stderr = process.stderr.read().decode("utf-8", "replace") if process.stderr else ""
        code = process.wait()
        if code:
            raise RuntimeError(f"git archive failed ({code}): {stderr[-500:]}")


def git_archive_text(repo: Path, prefixes: list[str]):
    """Yield (path, decoded text) from one streaming git-archive process."""
    command = ["git", "-C", str(repo), "archive", "--format=tar", "HEAD", *prefixes]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdout is not None
    try:
        with tarfile.open(fileobj=process.stdout, mode="r|") as archive:
            for member in archive:
                if not member.isfile() or not member.name.lower().endswith((".md", ".json")):
                    continue
                handle = archive.extractfile(member)
                if handle is None:
                    continue
                yield member.name, handle.read().decode("utf-8", "replace")
    finally:
        process.stdout.close()
        stderr = process.stderr.read().decode("utf-8", "replace") if process.stderr else ""
        code = process.wait()
        if code:
            raise RuntimeError(f"git archive failed ({code}): {stderr[-500:]}")


def sync_kev(conn: sqlite3.Connection) -> int:
    url = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
    request = urllib.request.Request(url, headers={"User-Agent": "cve-intelligence-mcp/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        feed = json.loads(response.read())
    count = 0
    conn.execute("UPDATE cves SET exploited_in_wild=0, kev_json=NULL")
    for item in feed.get("vulnerabilities", []):
        cve_id = text_value(item.get("cveID")).upper()
        if not CVE_RE.fullmatch(cve_id):
            continue
        exists = conn.execute("SELECT cve_id FROM cves WHERE cve_id=?", (cve_id,)).fetchone()
        if exists:
            upsert(conn, {"cve_id": cve_id}, exploited=True, vulnrichment=None)
        else:
            upsert(conn, {
                "cve_id": cve_id,
                "title": text_value(item.get("vulnerabilityName")),
                "description": text_value(item.get("shortDescription")),
                "published": text_value(item.get("dateAdded")),
                "updated": text_value(item.get("dueDate")),
                "products": [text_value(item.get("product"))],
                "vendors": [text_value(item.get("vendorProject"))],
            }, exploited=True, vulnrichment=None)
        conn.execute("UPDATE cves SET kev_json=? WHERE cve_id=?", (json.dumps(item, ensure_ascii=False), cve_id))
        count += 1
    return count


def bootstrap_seed(conn: sqlite3.Connection, cfg: dict[str, Any]) -> int:
    if not cfg.get("auto_seed_on_start", True):
        return 0
    if conn.execute("SELECT COUNT(*) FROM cves").fetchone()[0] > 0:
        return 0
    SEED.mkdir(parents=True, exist_ok=True)
    seed_files = sorted(SEED.glob("*.jsonl.gz"))
    if not seed_files and cfg.get("github_seed_url"):
        url = text_value(cfg["github_seed_url"])
        dest = SEED / "cve_high_signal.jsonl.gz"
        try:
            log(f"downloading seed from {url}")
            req = urllib.request.Request(url, headers={"User-Agent": "cve-intelligence-mcp/1.0"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                dest.write_bytes(resp.read())
            seed_files = [dest]
        except Exception as exc:
            log(f"seed download failed: {exc}")
            return 0
    if not seed_files:
        return 0
    cols = (
        "cve_id", "title", "description", "published", "updated", "state", "assigner",
        "cvss", "severity", "cvss_version", "cvss_vector", "cwes", "products",
        "vendors", "affected_versions", "references_json", "cpe_names",
        "exploited_in_wild", "public_poc", "poc_sources", "last_seen", "source_updated",
    )
    sql = f"INSERT OR IGNORE INTO cves ({','.join(cols)}) VALUES ({','.join('?' for _ in cols)})"
    count = 0
    batch: list[tuple[Any, ...]] = []
    for path in seed_files:
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                batch.append(tuple(obj.get(c) for c in cols))
                if len(batch) >= 2000:
                    conn.executemany(sql, batch)
                    count += len(batch)
                    batch.clear()
    if batch:
        conn.executemany(sql, batch)
        count += len(batch)
    conn.execute(
        "INSERT OR REPLACE INTO sync_state(source,last_sync,status,detail) VALUES(?,?,?,?)",
        ("seed", time.time(), "ok", f"seeded {count} records"),
    )
    conn.commit()
    log(f"seeded {count} records from {len(seed_files)} file(s)")
    return count


def sync_sources(force: bool = False) -> dict[str, Any]:
    cfg = load_config(); conn = db(); started = time.time(); summary: dict[str, Any] = {}
    seeded = bootstrap_seed(conn, cfg)
    if seeded:
        summary["seed"] = seeded
    if not force and not cfg.get("sync_github_on_call", False):
        conn.close()
        summary["elapsed_seconds"] = round(time.time() - started, 2)
        return summary
    ttl = int(cfg.get("sync_ttl_seconds", DEFAULT_TTL))
    def due(name: str) -> bool:
        row = conn.execute("SELECT last_sync FROM sync_state WHERE source=?", (name,)).fetchone()
        if force or not row:
            return True
        if name in REPO_SOURCES and cfg.get("sync_github_on_call", True):
            return True
        return time.time() - float(row[0]) >= ttl
    def mark(name: str, status: str, detail: str = ""):
        conn.execute("INSERT OR REPLACE INTO sync_state(source,last_sync,status,detail) VALUES(?,?,?,?)", (name,time.time(),status,detail)); conn.commit()
    try:
        if due("cveproject"):
            repo, changed = repo_update("cveproject", cfg["sources"]["cveproject"])
            if not changed and force:
                changed = True
            if not changed:
                mark("cveproject", "unchanged", "GitHub HEAD unchanged")
                summary["cveproject"] = "unchanged"
            max_years = int(cfg.get("max_years_per_sync") or 0)
            years = set(range(time.gmtime().tm_year - max_years + 1, time.gmtime().tm_year + 1)) if max_years else set()
            prefixes = [f"cves/{year}" for year in years] or ["cves"]
            count = 0
            if changed:
                for path, obj in git_archive_json(repo, prefixes):
                    if years:
                        parts = path.split("/")
                        if len(parts) < 2 or not parts[1].isdigit() or int(parts[1]) not in years:
                            continue
                    try:
                        rec = parse_cveproject(obj)
                        if rec:
                            upsert(conn, rec)
                            count += 1
                    except Exception:
                        continue
                conn.commit()
                mark("cveproject", "ok", f"indexed {count} records")
                summary["cveproject"] = count
        if due("pocs"):
            counts = {}
            for name in ("trickest", "nomi_sec"):
                repo, changed = repo_update(name, cfg["sources"][name])
                if force:
                    changed = True
                count = 0
                if changed:
                    for path, raw in git_archive_text(repo, [str(year) for year in range(max(1999, time.gmtime().tm_year - int(cfg.get("max_years_per_sync") or 1) + 1), time.gmtime().tm_year + 1)]):
                        try:
                            obj = json.loads(raw) if path.lower().endswith(".json") else raw
                            parsed = parse_poc_file(obj, name, Path(path).stem)
                            if parsed:
                                cve_id, urls = parsed
                                upsert(conn, {"cve_id": cve_id}, poc=urls)
                                count += 1
                        except Exception:
                            continue
                counts[name] = count if changed else "unchanged"
            conn.commit()
            mark("pocs", "ok", json.dumps(counts))
            summary["pocs"] = counts
        if due("vulnrichment"):
            repo, changed = repo_update("vulnrichment", cfg["sources"]["vulnrichment"])
            if force:
                changed = True
            count = 0
            if changed:
                for path, obj in git_archive_json(repo, [str(year) for year in range(max(1999, time.gmtime().tm_year - int(cfg.get("max_years_per_sync") or 1) + 1), time.gmtime().tm_year + 1)]):
                    cve_id = extract_cve_id(obj, Path(path).stem)
                    if cve_id:
                        upsert(conn, {"cve_id": cve_id}, vulnrichment=obj)
                        count += 1
            mark("vulnrichment", "ok" if changed else "unchanged", f"attached {count} records")
            summary["vulnrichment"] = count if changed else "unchanged"
        if due("nvd"):
            count = sync_nvd(conn, cfg); mark("nvd", "ok", f"indexed {count} records"); summary["nvd"] = count
        if due("kev"):
            count = sync_kev(conn); mark("kev", "ok", f"matched {count} exploited records"); summary["kev"] = count
    except Exception as exc:
        log(f"sync error: {exc}"); summary["error"] = str(exc)
    finally:
        conn.commit(); conn.close()
    summary["elapsed_seconds"] = round(time.time() - started, 2)
    return summary


def sync_nvd(conn: sqlite3.Connection, cfg: dict[str, Any]) -> int:
    # NVD bulk feeds are preferred: one request per year, no API key required.
    count = 0; current = time.gmtime().tm_year
    max_years = int(cfg.get("max_years_per_sync") or 0)
    years = range(current - max_years + 1, current + 1) if max_years else [current]
    for year in years:
        url = f"https://nvd.nist.gov/feeds/json/cve/2.0/nvdcve-2.0-{year}.json.gz"
        try:
            import gzip
            with urllib.request.urlopen(url, timeout=60) as response:
                raw = gzip.decompress(response.read())
            obj = json.loads(raw)
            for item in obj.get("vulnerabilities", []):
                rec = parse_nvd(item)
                if rec: upsert(conn, rec); count += 1
        except Exception as exc:
            log(f"NVD bulk {year} skipped: {exc}")
    return count


def row_json(row: sqlite3.Row, include_raw: bool = True) -> dict[str, Any]:
    out = dict(row)
    for field in ("cwes","products","vendors","affected_versions","cpe_names","references_json","poc_sources"):
        try: out[field.replace("_json", "")] = json.loads(out[field] or "[]")
        except Exception: pass
        out.pop(field, None)
    for field in ("vulnrichment_json","nvd_json","cveproject_json","kev_json"):
        if not include_raw:
            out.pop(field, None)
        elif out.get(field):
            try: out[field] = json.loads(out[field])
            except Exception: pass
        else:
            out.pop(field, None)
    return out


def search_cves(args: dict[str, Any]) -> dict[str, Any]:
    conn = db(); where, params = ["1=1"], []
    query = text_value(args.get("query") or args.get("product"))
    if query:
        exact_cve = CVE_RE.fullmatch(query.strip())
        if exact_cve:
            where.append("UPPER(cve_id)=?")
            params.append(query.strip().upper())
        else:
            terms = [t for t in re.split(r"\s+", query.strip()) if t]
            match = " AND ".join('"' + t.replace('"', '""') + '"*' for t in terms)
            where.append("cve_id IN (SELECT cve_id FROM cves_fts WHERE cves_fts MATCH ?)")
            params.append(match)
    if args.get("severity"):
        sev = args["severity"].upper(); where.append("UPPER(severity)=?"); params.append(sev)
    if args.get("min_cvss") is not None: where.append("cvss>=?"); params.append(float(args["min_cvss"]))
    if args.get("max_cvss") is not None: where.append("cvss<=?"); params.append(float(args["max_cvss"]))
    if args.get("cwe"):
        where.append("LOWER(cwes) LIKE ?"); params.append("%" + text_value(args["cwe"]).lower() + "%")
    if args.get("public_poc") is not None: where.append("public_poc=?"); params.append(int(bool(args["public_poc"])))
    if args.get("exploited_in_wild") is not None: where.append("exploited_in_wild=?"); params.append(int(bool(args["exploited_in_wild"])))
    if args.get("since"):
        where.append("published>=?"); params.append(args["since"])
    limit = max(1, min(int(args.get("limit", 25)), 200))
    rows = conn.execute(f"SELECT * FROM cves WHERE {' AND '.join(where)} ORDER BY exploited_in_wild DESC, public_poc DESC, cvss DESC NULLS LAST, published DESC LIMIT ?", params + [limit]).fetchall()
    total = conn.execute(f"SELECT COUNT(*) FROM cves WHERE {' AND '.join(where)}", params).fetchone()[0]
    conn.close(); return {"total": total, "count": len(rows), "results": [row_json(row, include_raw=False) for row in rows]}


def get_cve(cve_id: str) -> dict[str, Any] | None:
    conn = db(); row = conn.execute("SELECT * FROM cves WHERE UPPER(cve_id)=?", (cve_id.upper(),)).fetchone(); conn.close()
    return row_json(row) if row else None


def stats() -> dict[str, Any]:
    conn = db(); result = {"database": str(DB_PATH), "total": conn.execute("SELECT COUNT(*) FROM cves").fetchone()[0],
        "public_poc": conn.execute("SELECT COUNT(*) FROM cves WHERE public_poc=1").fetchone()[0],
        "exploited_in_wild": conn.execute("SELECT COUNT(*) FROM cves WHERE exploited_in_wild=1").fetchone()[0],
        "severity": {r[0] or "UNKNOWN": r[1] for r in conn.execute("SELECT severity,COUNT(*) FROM cves GROUP BY severity")},
        "sync": [dict(r) for r in conn.execute("SELECT * FROM sync_state ORDER BY source").fetchall()]}; conn.close(); return result


def tool_result(value: Any, is_error: bool = False) -> dict[str, Any]:
    text = json.dumps(value, ensure_ascii=False, indent=2, default=str)
    return {"content": [{"type": "text", "text": text}], "isError": is_error}

TOOLS = [
    {"name": "cve_search", "description": "Search the local CVE intelligence index. Product/vendor/keyword, severity, CVSS range, CWE, public PoC and exploited-in-the-wild filters are supported. Auto-sync runs when the TTL expires.", "inputSchema": {"type":"object","properties":{"query":{"type":"string"},"product":{"type":"string"},"severity":{"type":"string","enum":["LOW","MEDIUM","HIGH","CRITICAL"]},"min_cvss":{"type":"number"},"max_cvss":{"type":"number"},"cwe":{"type":"string"},"public_poc":{"type":"boolean"},"exploited_in_wild":{"type":"boolean"},"since":{"type":"string"},"limit":{"type":"integer","minimum":1,"maximum":200}},"additionalProperties":False}},
    {"name": "cve_get", "description": "Get one complete normalized CVE record with source provenance and enrichment fields.", "inputSchema": {"type":"object","properties":{"cve_id":{"type":"string"}},"required":["cve_id"],"additionalProperties":False}},
    {"name": "cve_sync", "description": "Force a full source sync from CVEProject, Trickest, Nomi-sec, CISA Vulnrichment and NVD.", "inputSchema": {"type":"object","properties":{},"additionalProperties":False}},
    {"name": "cve_stats", "description": "Show index counts, severity distribution and source sync status.", "inputSchema": {"type":"object","properties":{},"additionalProperties":False}},
]


def handle(req: dict[str, Any]) -> dict[str, Any]:
    method, params = req.get("method"), req.get("params") or {}
    if method == "initialize":
        return {"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"cve-intelligence","version":"1.0.0"}}
    if method == "notifications/initialized": return {}
    if method == "tools/list": return {"tools": TOOLS}
    if method == "tools/call":
        name = params.get("name"); args = params.get("arguments") or {}
        try:
            if name == "cve_sync": return tool_result(sync_sources(force=True))
            sync_sources(force=False)
            if name == "cve_search": return tool_result(search_cves(args))
            if name == "cve_get": return tool_result(get_cve(text_value(args.get("cve_id"))))
            if name == "cve_stats": return tool_result(stats())
            return tool_result({"error": f"Unknown tool: {name}"}, True)
        except Exception as exc:
            log(f"tool {name} failed: {exc}"); return tool_result({"error": str(exc)}, True)
    if method == "ping": return {}
    return {"error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    db().close()
    for line in sys.stdin:
        try:
            req = json.loads(line); response = handle(req)
            if req.get("id") is not None:
                print(json.dumps({"jsonrpc":"2.0","id":req["id"],"result":response}, ensure_ascii=False), flush=True)
        except Exception as exc:
            log(f"request failed: {exc}")
            print(json.dumps({"jsonrpc":"2.0","id":None,"error":{"code":-32603,"message":str(exc)}}, ensure_ascii=False), flush=True)

if __name__ == "__main__": main()
