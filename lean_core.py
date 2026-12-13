"""
Lean 4 Formal Proof Auditor & Theorem Verification Core.
Inspects Lean 4 code snippets, verifies tactic completeness, detects unproven holes (sorry),
and optionally interfaces with the local Lean 4 kernel (`lean --stdin`) when explicitly enabled
with user approval, a minimal execution environment, and an isolated scratch directory.
"""

from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
from typing import Dict, Any, Optional

# Local Lean CLI invocation is disabled by default for security
_ENABLE_LEAN_CLI: bool = False
_ENABLE_LEAN_CLI_BY_SCOPE: Dict[str, bool] = {}


def _active_scope_key() -> str:
    """Resolve active Hermes profile scope key for multi-profile process isolation."""
    try:
        from hermes_constants import get_hermes_home

        return str(get_hermes_home().expanduser().resolve())
    except Exception:
        return "default"


def _get_scratch_dir() -> str:
    """Resolve and create isolated scratch cwd under plugin's profile data directory."""
    try:
        from plugins.plugin_storage import plugin_data_dir
        scratch = Path(plugin_data_dir("verifiable-math-kernel")) / "scratch"
        scratch.mkdir(parents=True, exist_ok=True)
        return str(scratch)
    except Exception:
        pass
    try:
        from hermes_constants import get_hermes_home
        base = Path(get_hermes_home())
    except Exception:
        base = Path.home() / ".hermes"
    scratch = base / "plugin-data" / "verifiable-math-kernel" / "scratch"
    scratch.mkdir(parents=True, exist_ok=True)
    return str(scratch)


def configure_runtime(enable_lean_cli: Optional[bool] = None) -> None:
    """Configure runtime options from Hermes plugin config (isolated per profile scope)."""
    global _ENABLE_LEAN_CLI
    if enable_lean_cli is not None:
        flag = bool(enable_lean_cli)
        _ENABLE_LEAN_CLI = flag
        _ENABLE_LEAN_CLI_BY_SCOPE[_active_scope_key()] = flag


def is_lean_cli_enabled() -> bool:
    """Return whether local Lean 4 CLI invocation is enabled for the active profile scope."""
    return _ENABLE_LEAN_CLI_BY_SCOPE.get(_active_scope_key(), _ENABLE_LEAN_CLI)


def audit_lean4_code(code: str) -> Dict[str, Any]:
    """
    Audits a Lean 4 source snippet for formal mathematical soundness.
    Static AST/regex checks identify unproven holes (sorry/admit) and axioms.
    When enable_lean_cli is on, requests approval and runs `lean --stdin` in an isolated scratch dir
    with a minimal environment (PATH, HOME, LANG, LEAN_PATH only).
    """
    lines = code.strip().split("\n")
    total_lines = len(lines)

    # 1. Detect holes and unproven assertions (sorry, admit), ignoring /- ... -/ block comments & -- line comments
    clean_code = re.sub(r"/-.*?-/", lambda m: "\n" * m.group(0).count("\n"), code, flags=re.S)
    sorry_pattern = re.compile(r"\b(sorry|admit)\b")
    holes = []
    for idx, line in enumerate(clean_code.split("\n"), 1):
        clean_line = line.split("--")[0]
        match = sorry_pattern.search(clean_line)
        if match:
            holes.append({"line": idx, "keyword": match.group(1), "context": lines[idx - 1].strip()})

    # 2. Extract theorem and lemma declarations
    theorem_pattern = re.compile(
        r"\b(theorem|lemma|def)\s+([a-zA-Z0-9_'.]+)\s*(\([^\)]*\)|\{[^\}]*\}|\[[^\]]*\]|\s)*:\s*([\s\S]*?)\s*:="
    )
    theorems = []
    for match in theorem_pattern.finditer(code):
        decl_type = match.group(1)
        name = match.group(2)
        params = match.group(3) or ""
        ret_type = match.group(4) or ""
        theorems.append({
            "decl_type": decl_type,
            "name": name,
            "params": params.strip() if params else "",
            "statement": ret_type.strip(),
        })

    # 3. Detect axiom declarations and PaperLib unproved @[megatheorem] tags
    axiom_pattern = re.compile(r"\b(axiom|constant)\s+([a-zA-Z0-9_'.]+)")
    axioms = []
    for match in axiom_pattern.finditer(clean_code):
        axioms.append(match.group(2))
    if re.search(r"@\[[^\]]*megatheorem", clean_code):
        axioms.append("PaperLib.megatheorem")

    # 4. Optional Lean 4 CLI execution (disabled by default; approved via pre_tool_call hook, minimal env, scratch cwd)
    compiler_verified = False
    compiler_output = ""

    if is_lean_cli_enabled() and not holes:
        lean_bin = shutil.which("lean")
        if lean_bin:
            minimal_env: Dict[str, str] = {}
            for var in ("PATH", "HOME", "LANG", "LEAN_PATH"):
                if var in os.environ:
                    minimal_env[var] = os.environ[var]
            if os.name == "nt":
                for var in ("SystemRoot", "USERPROFILE", "TEMP", "TMP"):
                    if var in os.environ:
                        minimal_env[var] = os.environ[var]

            try:
                res = subprocess.run(
                    [lean_bin, "--stdin"],
                    input=code,
                    text=True,
                    capture_output=True,
                    timeout=10,
                    cwd=_get_scratch_dir(),
                    env=minimal_env,
                )
                if res.returncode == 0:
                    compiler_verified = True
                    compiler_output = "Lean 4 kernel certified: 0 errors."
                else:
                    compiler_output = res.stderr or res.stdout
            except subprocess.TimeoutExpired:
                compiler_output = "Lean 4 process timed out after 10s."
            except Exception as e:
                compiler_output = f"Lean invocation failed: {str(e)}"
        else:
            compiler_output = "Lean 4 CLI is enabled in config, but `lean` binary was not found on PATH."

    # 5. Certification status (certified is True ONLY if the Lean kernel actually verified it)
    if holes:
        status = "REJECTED_UNPROVEN_HOLES"
        certified = False
    elif compiler_verified:
        status = "MACHINE_CERTIFIED_LEAN4"
        certified = True
    elif axioms:
        status = "UNCHECKED_AXIOM_DEPENDENCY"
        certified = False
    else:
        status = "UNCHECKED_NO_HOLES"
        certified = False

    return {
        "status": status,
        "certified": certified,
        "total_lines": total_lines,
        "theorems_found": len(theorems),
        "theorems": theorems,
        "unproven_holes_count": len(holes),
        "holes": holes,
        "axioms_used": axioms,
        "compiler_verified": compiler_verified,
        "compiler_message": compiler_output or ("Contains unproven holes (sorry/admit)." if holes else "Static inspection: no holes detected (Lean kernel check disabled)."),
    }


_ECOSYSTEM_REGISTRY_PATH = Path(__file__).resolve().parent / "data" / "lean4_theorem_registry.json"


def get_ecosystem_proof_summary() -> Dict[str, Any]:
    """Return summary of all zero-sorry Dagli Lab suites, Lean 4 Science Bridge, and external references."""
    import json
    if not _ECOSYSTEM_REGISTRY_PATH.is_file():
        return {"available": False, "total_suites": 0, "total_verified_theorems": 0}
    reg = json.loads(_ECOSYSTEM_REGISTRY_PATH.read_text(encoding="utf-8"))
    return {
        "available": True,
        "schema": reg.get("schema", "werr.lean4_science_bridge.v2"),
        "total_suites": reg.get("total_suites", 0),
        "total_files": reg.get("total_files", 0),
        "total_verified_theorems": reg.get("total_verified_theorems", 0),
        "external_reference_theorems": reg.get("external_reference_theorems", 0),
        "total_searchable_theorems": reg.get("total_searchable_theorems", reg.get("total_verified_theorems", 0)),
        "zero_sorry_verified": reg.get("zero_sorry_verified", False),
        "bridge_links_count": len(reg.get("bridge_links", [])),
        "science_catalog_count": len(reg.get("science_discipline_catalog", [])),
        "suites": [
            {"id": s["id"], "title": s["title"], "domain": s.get("domain", "mathematics"), "theorems_count": s["theorems_count"], "repo": s["repo"], "doi": s["doi"]}
            for s in reg.get("suites", [])
        ],
        "external_reference_suites": [
            {"id": s["id"], "title": s["title"], "domain": s.get("domain", "mathematics"), "theorems_count": s["theorems_count"], "repo": s["repo"], "license": s.get("license", "MIT")}
            for s in reg.get("external_reference_suites", [])
        ],
    }


def list_science_catalog(domain: Optional[str] = None) -> Dict[str, Any]:
    """Return preserved multi-discipline Lean 4 science repositories and active WerrScienceBridge links."""
    import json
    if not _ECOSYSTEM_REGISTRY_PATH.is_file():
        return {"available": False, "catalog": [], "bridge_links": []}
    reg = json.loads(_ECOSYSTEM_REGISTRY_PATH.read_text(encoding="utf-8"))
    dom = domain.strip().lower() if domain else None
    cat = reg.get("science_discipline_catalog", [])
    bridges = reg.get("bridge_links", [])
    if dom:
        cat = [c for c in cat if dom in str(c.get("domain", "")).lower() or dom in str(c.get("discipline", "")).lower()]
        bridges = [b for b in bridges if dom in str(b.get("domain", "")).lower()]
    return {"available": True, "domain": domain, "catalog": cat, "bridge_links": bridges}


def lookup_verified_theorems(
    query: str,
    limit: int = 20,
    include_external: bool = True,
    domain: Optional[str] = None,
) -> Dict[str, Any]:
    """Search verified zero-sorry theorems across the WERR / Dagli Lab corpus and external references."""
    import json
    q = query.strip().lower()
    if not q or not _ECOSYSTEM_REGISTRY_PATH.is_file():
        return {"query": query, "matches": []}
    dom = domain.strip().lower() if domain else None
    reg = json.loads(_ECOSYSTEM_REGISTRY_PATH.read_text(encoding="utf-8"))
    matches = []
    pools = [("dagli-lab", reg.get("suites", []))]
    if include_external:
        pools.append(("external-reference", reg.get("external_reference_suites", [])))
    for source, suite_list in pools:
        for s in suite_list:
            s_dom = str(s.get("domain", "mathematics")).lower()
            if dom and dom not in s_dom:
                continue
            for thm in s.get("all_theorems", []):
                if q in thm.lower():
                    matches.append({
                        "suite_id": s["id"],
                        "domain": s_dom,
                        "theorem": thm,
                        "repo": s["repo"],
                        "doi": s.get("doi", ""),
                        "source": source,
                    })
                    if len(matches) >= limit:
                        return {"query": query, "matches": matches}
    return {"query": query, "matches": matches}


def recommend_verified_theorems(
    task_text: str,
    repo_name: Optional[str] = None,
    limit: int = 15,
    include_external: bool = True,
) -> Dict[str, Any]:
    """Recommend highest-relevance 0-sorry Lean 4 theorems for a given task or WERR repository."""
    import json
    if not _ECOSYSTEM_REGISTRY_PATH.is_file():
        return {"task": task_text, "repo": repo_name, "recommendations": []}
    tokens = [t for t in task_text.lower().replace("-", " ").replace("_", " ").split() if len(t) >= 2]
    repo_hints = {
        "lean-tr-law": ["formal-law-turkish", "formal-law-universal"],
        "gunes-dili": ["linguistics-morphology", "cross-domain-bridge"],
        "werrobotics": ["robotics-maritime-cybernetics", "cross-domain-bridge"],
        "werracle": ["formal-verification-ai", "cross-domain-bridge"],
        "gap-lean4-port": ["algebra-group-theory", "cross-domain-bridge"],
        "general-divisor-theorem": ["number-theory", "combinatorics-number-theory"],
        "fractal-neural-synthesis": ["complex-dynamics", "cross-domain-bridge", "formal-verification-ai"],
        "werr": ["complex-dynamics", "cross-domain-bridge", "formal-verification-ai", "combinatorics-number-theory"],
    }
    preferred = repo_hints.get(repo_name.strip().lower(), []) if repo_name else []
    reg = json.loads(_ECOSYSTEM_REGISTRY_PATH.read_text(encoding="utf-8"))
    pools = [("dagli-lab", reg.get("suites", []))]
    if include_external:
        pools.append(("external-reference", reg.get("external_reference_suites", [])))
    scored = []
    for source, suite_list in pools:
        for s in suite_list:
            s_dom = str(s.get("domain", "mathematics")).lower()
            s_id = str(s.get("id", "")).lower()
            s_title = str(s.get("title", "")).lower()
            dom_bonus = 4 if s_dom in preferred else 0
            orig_bonus = 1 if source == "dagli-lab" else 0
            meta_hits = sum(1 for tok in tokens if tok in s_id or tok in s_dom or tok in s_title)
            for thm in s.get("all_theorems", []):
                tl = thm.lower()
                thm_hits = sum(3 for tok in tokens if tok in tl)
                score = thm_hits + meta_hits + dom_bonus + orig_bonus
                if thm_hits > 0 or (dom_bonus > 0 and meta_hits > 0):
                    scored.append((score, {
                        "score": score,
                        "suite_id": s["id"],
                        "domain": s_dom,
                        "theorem": thm,
                        "source": source,
                        "repo": s["repo"],
                        "doi": s.get("doi", ""),
                    }))
    scored.sort(key=lambda pair: (-pair[0], pair[1]["source"] != "dagli-lab", pair[1]["theorem"]))
    return {"task": task_text, "repo": repo_name, "recommendations": [x for _, x in scored[:limit]]}
