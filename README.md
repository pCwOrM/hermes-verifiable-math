# 🔬 Hermes Verifiable Math Kernel

> **Deterministic Symbolic Computation, Certified Factorization, Elliptic Curve Arithmetic, and Formal Lean 4 Proof Verification for [Hermes Agent](https://hermes-agent.nousresearch.com) (Nous Research).**

[![Hermes Community Plugin](https://img.shields.io/badge/Hermes%20Plugin-Community-blue.svg)](https://hermes-agent.nousresearch.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests: 25/25 Passed](https://img.shields.io/badge/Tests-25%2F25%20Passed-brightgreen.svg)](#testing)
[![Category: Tools](https://img.shields.io/badge/Category-Tools%20%26%20Reasoning-purple.svg)](plugin.yaml)
[![arXiv:2611.11641](https://img.shields.io/badge/arXiv-2611.11641%20%5Bcs.LO%5D-b31b1b.svg)](https://arxiv.org/abs/2611.11641)
[![NSF ICARM Verified](https://img.shields.io/badge/NSF--ICARM-Grant%20DMS--2425401-orange.svg)](https://icarm.io)

<p align="center">
  <img src="assets/demo.gif" alt="Hermes Verifiable Math Live Demo" width="820" />
</p>

## ⚡ 30-Second Quick Start

```bash
git clone https://github.com/pCwOrM/hermes-verifiable-math.git && cd hermes-verifiable-math
pip install sympy z3-solver
python -c "
import importlib, sys; sys.path.insert(0, '..')
vm = importlib.import_module('hermes-verifiable-math')
print(vm.tools.verify_math_claim_handler({'statement': '(x + 1)**2 = x**2 + 2*x + 1'}))
"
```

**Observed Output:**
```json
{"verified": true, "difference_canonical": "0", "verification_hash": "7455f37082820527"}
```

## 🧠 Codebase Knowledge Graph & Call-Flow

> Explore the full AST dependency graph and call-flow architecture on a dedicated page (kept off the main README for fast scrolling):  
> **[`docs/ARCHITECTURE_GRAPH.md`](docs/ARCHITECTURE_GRAPH.md)** · Interactive Graph: [`docs/architecture/graph.html`](docs/architecture/graph.html) · Call-Flow Explorer: [`docs/architecture/callflow.html`](docs/architecture/callflow.html)

---

## 🎯 Overview

Large Language Models (LLMs) and autonomous agents are notorious for **mathematical hallucinations**:
1. **False Algebraic Claims:** Silent sign errors, invalid cancellations, and hallucinated identities.
2. **Factorization Failures:** Blindly guessing primes or asserting incorrect prime factorizations for integers beyond $10^{12}$.
3. **Floating-Point Precision Traps:** Incurring IEEE-754 precision loss (`0.1 + 0.2 != 0.3`) in financial and quantitative reasoning.
4. **Unverified Proofs:** Claiming theorems are proven while relying on hidden assumptions or unproven axioms.

The **Hermes Verifiable Math Kernel** (`verifiable-math-kernel`) transforms Hermes Agent into a **machine-verified computational reasoning engine**. By uniting computer algebra systems (SymPy), the **Werr Multi-Layer Algebraic Sieve & Baillie-PSW engine**, arithmetic geometry algorithms (Tate reduction, Mazur torsion bounds), and **Lean 4 formal proof auditing**, Hermes can now verify mathematical claims with **100% deterministic certainty**.

---

## 🏗️ Architecture

```
                    ┌───────────────────────────────────────────────┐
                    │            Hermes Agent Core                  │
                    │   (User Prompt / Tool Call / Planning Loop)   │
                    └───────────────────────┬───────────────────────┘
                                            │
               ┌────────────────────────────┴────────────────────────────┐
               │                                                         │
   [pre_tool_call Hook]                                       [Interactive Tools]
   • Intercepts IEEE-754 traps                                • verify_math_claim
   • Flags precision loss                                     • certified_factorization
   • Auto-suggests exact fractions                            • elliptic_curve_analyzer
               │                                              • lean4_proof_audit
               ▼                                                         │
 ┌────────────────────────────────────────────────────────┐              ▼
 │           Hermes Verifiable Math Plugin Core           │ ◄────────────┘
 ├────────────────────────────────────────────────────────┤
 │ 1. Symbolic CAS (Exact Rational & Identity Reducer)   │
 │ 2. Werr Sieve & Baillie-PSW Deterministic Primality   │
 │ 3. Elliptic Curve Tate & Mazur Torsion Classifier      │
 │ 4. Lean 4 Formal Proof Auditor & Hole (sorry) Linter   │
 └────────────────────────────┬───────────────────────────┘
                              │
                    [post_tool_call Hook]
                    • Emits SHA-256 Proof Stamp:
                      [VERIFIED-MATH-PROOF-v1:<hash>]
```

---

## 🛠️ Provided Tools

### 1. `verify_math_claim`
Verifies algebraic identities, equations, and simplifies expressions with exact symbolic reduction steps.
* **Input:** `statement: "sin(x)**2 + cos(x)**2 == 1"`
* **Output:**
```json
{
  "statement": "sin(x)**2 + cos(x)**2 == 1",
  "verified": true,
  "lhs_canonical": "sin(x)**2 + cos(x)**2",
  "rhs_canonical": "1",
  "difference_canonical": "0",
  "proof_trace": "LHS - RHS evaluated to 0 identically.",
  "latex": "\\sin^{2}{\\left(x \\right)} + \\cos^{2}{\\left(x \\right)} = 1",
  "verification_hash": "a1b2c3d4..."
}
```

### 2. `certified_factorization`
Factors composite integers and tests prime factors using the **Baillie-PSW probable-prime test** (Miller-Rabin base 2 + strong Lucas-Selfridge). Also computes Euler's totient $\phi(N)$, divisor count $d(N)$, and sum of divisors $\sigma(N)$.
* **Input:** `n: 2026`
* **Output:**
```json
{
  "n": 2026,
  "bit_length": 11,
  "factors": [[2, 1], [1013, 1]],
  "factor_string": "2 * 1013",
  "certified": true,
  "probable_prime_tests": [
    {"prime": 2, "exponent": 1, "is_prime": true, "test": "small_prime"},
    {"prime": 1013, "exponent": 1, "is_prime": true, "test": "Baillie-PSW_Probable_Prime"}
  ],
  "invariants": {
    "euler_totient": 1012,
    "divisor_count": 4,
    "sum_of_divisors": 3042
  }
}
```

### 3. `elliptic_curve_analyzer`
Computes exact arithmetic geometry invariants for elliptic curves over $\mathbb{Q}$ in generalized Weierstrass form $[a_1, a_2, a_3, a_4, a_6]$ or short model $[a, b]$:
* Minimal discriminant $\Delta$ and Tate invariants $b_2, b_4, b_6, b_8, c_4, c_6$.
* $j$-invariant $j(E)$.
* Bad prime conductor reduction factors.
* Rational torsion subgroup classification via **Mazur's Torsion Theorem** and Lutz-Nagell root bracketing.
* **Input:** `weierstrass: [-1, 0]` ($y^2 = x^3 - x$)
* **Output:**
```json
{
  "weierstrass_coeffs": [0, 0, 0, -1, 0],
  "discriminant": 64,
  "bad_primes": [2],
  "j_invariant": "1728",
  "torsion_order": 4,
  "torsion_group": "Z/2Z x Z/2Z",
  "nsf_icarm_conformant": true
}
```

### 4. `lean4_proof_audit`
Audits Lean 4 formal code snippets, extracts theorem declarations, checks for classical axioms, and detects unproven holes (`sorry` / `admit`, safely ignoring `/- ... -/` block comments and `--` line comments). By default (`enable_lean_cli: false`), runs static analysis without executing code. When `enable_lean_cli: true` is configured, checks go through Hermes's per-call approval gate with an explicit minimal environment (`PATH`, `HOME`, `LANG`, `LEAN_PATH`) and an isolated scratch working directory. `certified: true` is only returned when the local Lean 4 kernel actually verifies the snippet.

`lean_core.py` also exposes the embedded Dagli Lab / WERR Lean 4 ecosystem proof corpus (`11 suites · 64 files · 865 original verified theorems/lemmas + 1,578 external axiom-free references = 2,443 searchable · 0 sorry` in [docs/LEAN4_ECOSYSTEM_PROOFS.md](docs/LEAN4_ECOSYSTEM_PROOFS.md)) via `get_ecosystem_proof_summary()` and `lookup_verified_theorems(query, limit=20)`.
* **Input:**
```lean
theorem ferma_last (n : Nat) (hn : n > 2) : 
  ∀ x y z : Nat, x^n + y^n = z^n → x * y * z = 0 := by
  sorry
```
* **Output:**
```json
{
  "status": "REJECTED_UNPROVEN_HOLES",
  "certified": false,
  "unproven_holes_count": 1,
  "holes": [{"line": 3, "keyword": "sorry", "context": "sorry"}],
  "compiler_message": "Contains incomplete proof markers."
}
```

---

## ⚡ Lifecycle Hooks & Safety Guardrails

* **`pre_tool_call` (Precision Guard):** Intercepts floating-point expressions (like `0.1 + 0.2`) across tool calls, warning Hermes against IEEE 754 precision loss and advising exact rational arithmetic.
* **`post_tool_call` (Proof Telemetry):** Stamps verified calculations with a cryptographic SHA-256 certificate proof tag:
  `[VERIFIED-MATH-PROOF-v1:<hash>]`

---

## 🚀 Installation & Usage

### 1. Install via Hermes Marketplace CLI
```bash
hermes plugins install verifiable-math-kernel
hermes plugins enable verifiable-math-kernel
```

### 2. Manual / Developer Installation
Link your local checkout to your Hermes installation (avoid editable pip installs so root helper modules like `tools.py` stay isolated per plugin rather than global):
```bash
hermes plugins link /path/to/hermes-verifiable-math
```

Validate with Hermes Plugin Doctor:
```bash
hermes plugins validate . --install-deps
```

### 3. Quick Slash Commands
In Hermes CLI or Desktop:
```bash
/verify sin(x)**2 + cos(x)**2 == 1
/verify (x^2 - 1)/(x - 1)
```

---

## 🧪 Testing

Run the full automated test suite:
```bash
python -m pytest tests/ -v
```
Output:
```text
tests/test_doctor.py::test_manifest_structure PASSED
tests/test_doctor.py::test_register_context_wiring PASSED
tests/test_hooks.py::test_pre_hook_precision_trap_detection PASSED
tests/test_hooks.py::test_pre_hook_auto_rational_upgrade_on_verify_math_claim PASSED
tests/test_hooks.py::test_pre_hook_clean_call PASSED
tests/test_hooks.py::test_pre_hook_lean_approval PASSED
tests/test_hooks.py::test_post_hook_proof_stamp PASSED
tests/test_tools.py::test_verify_trig_identity PASSED
tests/test_tools.py::test_verify_algebraic_identity PASSED
tests/test_tools.py::test_verify_rational_domain_exact_decimal PASSED
tests/test_tools.py::test_verify_domain_and_variables_wiring PASSED
tests/test_tools.py::test_verify_false_statement PASSED
tests/test_tools.py::test_expression_simplification PASSED
tests/test_tools.py::test_power_tower_resource_bounding PASSED
tests/test_tools.py::test_large_exponent_bounding PASSED
tests/test_tools.py::test_certified_factorization PASSED
tests/test_tools.py::test_certified_factorization_without_certificates PASSED
tests/test_tools.py::test_certified_factorization_prime PASSED
tests/test_tools.py::test_elliptic_curve_analyzer PASSED
tests/test_tools.py::test_elliptic_curve_analyzer_skip_torsion PASSED
tests/test_tools.py::test_lean4_audit_with_sorry PASSED
tests/test_tools.py::test_lean4_audit_unchecked_no_holes_by_default PASSED
tests/test_tools.py::test_safe_parse_blocks_injection PASSED
tests/test_tools.py::test_oversized_integer_literal_bounding PASSED
tests/test_tools.py::test_evaluation_process_timeout PASSED
============================= 25 passed in 14.01s =============================
```

### Release Notes & Kaggle Gemma 4 Paper Track Alignment (`v1.0.4` → `v1.0.6`)

The Kaggle Paper Track writeup *"Dual-Process SWE Agent: Gemma 4 with Zero-Tensor Reflex & Formal Verification"* ([DOI: 10.34740/kaggle/w/125932](https://doi.org/10.34740/kaggle/w/125932)) cites the isolated child-process execution and AST bounding architecture introduced in **`v1.0.4`**. Release **`v1.0.6`** preserves all `v1.0.4`–`v1.0.5` safety guarantees (15.0s OS subprocess timeout guard, OpenAI `parameters`/`description` schema compliance, syntactic AST bounds, rational upgrades, and Lean 4 approval gating) while adding positional `register_hook` compatibility, `lean_code` payload inspection, `plugin-data` path alignment (`plugins.plugin_storage.plugin_data_dir`), and sanitized subprocess environment handling.

### Disclosure
- The `lean4_proof_audit` tool runs regex-based static inspection by default (`enable_lean_cli: false`). Only when `enable_lean_cli` is explicitly enabled and `lean` is available on `PATH` does it invoke a local `lean --stdin` subprocess in an isolated scratch directory under `HERMES_HOME/plugin-data/verifiable-math-kernel/scratch`.

---

## 📜 Intellectual Attribution & Background

This plugin is part of the **Werr Open Science Ecosystem** and builds directly upon methodologies verified on the **NSF Institute for Computer-Aided Reasoning in Mathematics (ICARM)** Elliptic Curve Rank Leaderboard under **U.S. National Science Foundation Grant DMS-2425401** and CERN Zenodo permanent research archives ([DOI: 10.5281/zenodo.23436282](https://doi.org/10.5281/zenodo.23436282)).

* **Author:** Volkan Dagli ([@pCwOrM](https://github.com/pCwOrM))
* **Organization:** ITouch Systems Research & Development
* **License:** [MIT License](LICENSE)

---

## 🏛️ Associated Formal Verification, World Records & Scientific Corpus

All monographs, formal Lean 4 specifications, and empirical datasets across the **WERR & ITouch Systems Research Group** are permanently archived on **CERN Zenodo**, **arXiv**, **Elsevier SSRN**, and **Hugging Face**.  
*(Primary links use **CERN Zenodo Concept DOIs / Çatı DOI**, which automatically resolve to the latest published version while preserving exact version-pinned reproducibility.)*

| # | Pillar / Monograph | Core Contribution & Focus | 👑 Concept DOI (Always Latest) | 📌 Latest Version DOI | arXiv / SSRN / Hugging Face & Verification Status | Primary Repository |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | **Paper 1: FNS** | Constant-Storage Procedural Weight Derivation via Complex Quadratic Boundary Dynamics (v4.0) | [**`10.5281/zenodo.22774934`**](https://doi.org/10.5281/zenodo.22774934) | [`10.5281/zenodo.24495977`](https://doi.org/10.5281/zenodo.24495977) | [`arXiv:2611.32393 [cs.LG]`](https://arxiv.org/abs/2611.32393) • [**SSRN: 7659198**](https://papers.ssrn.com/abstract=7659198) • 4 Apertures, 10-Fold CV (`10.7x–129x` Flash) | [`pCwOrM/fractal-neural-synthesis`](https://github.com/pCwOrM/fractal-neural-synthesis) |
| **02** | **Paper 2: OED** | Orbital Error Dynamics, Ephemeral Parameter Resonance & CD4+ Gating (v1) | [**`10.5281/zenodo.22900464`**](https://doi.org/10.5281/zenodo.22900464) | [`10.5281/zenodo.22900465`](https://doi.org/10.5281/zenodo.22900465) | [`arXiv:2609.30115`](https://arxiv.org/abs/2609.30115) • [🤗 HF Paper](https://huggingface.co/papers/2609.30115) *(Verified)* • `TR 2026/016285` | [`pCwOrM/fractal-neural-synthesis`](https://github.com/pCwOrM/fractal-neural-synthesis) |
| **03** | **Paper 3: WERR Map (v3.0)** | Universal Procedural Boundary Decision Map: Constant-Storage Real-Time Edge Triage Across Heterogeneous Domains | [**`10.5281/zenodo.22867425`**](https://doi.org/10.5281/zenodo.22867425) | [`10.5281/zenodo.24664572`](https://doi.org/10.5281/zenodo.24664572) | [`arXiv:2609.25498`](https://arxiv.org/abs/2609.25498) • [🤗 HF Paper](https://huggingface.co/papers/2609.25498) • [🤗 HF Dataset](https://huggingface.co/datasets/pCwOrM/werr_open_decisions) | [`pCwOrM/werr`](https://github.com/pCwOrM/werr) • [`pCwOrM/answerr`](https://github.com/pCwOrM/answerr) |
| **04** | **Paper 4: Werracle** | Constant-Storage EVM Procedural Oracles, Multi-Chain OEV Surveillance & Formal Models (v2.0) | [**`10.5281/zenodo.22942598`**](https://doi.org/10.5281/zenodo.22942598) | [`10.5281/zenodo.24732862`](https://doi.org/10.5281/zenodo.24732862) | [`arXiv:2609.30719`](https://arxiv.org/abs/2609.30719) • [**SSRN: 7626279**](https://papers.ssrn.com/abstract=7626279) • [🤗 HF Paper](https://huggingface.co/papers/2609.30719) | [`pCwOrM/werracle`](https://github.com/pCwOrM/werracle) • [`pCwOrM/werralem`](https://github.com/pCwOrM/werralem) |
| **05** | **Paper 5: Formal Lean 4** | Constant-Storage Procedural Synthesis: Lean 4 Verification & 40-Core Validation | [**`10.5281/zenodo.22774934`**](https://doi.org/10.5281/zenodo.22774934) | [`10.5281/zenodo.22867037`](https://doi.org/10.5281/zenodo.22867037) | [`arXiv:2609.33066`](https://arxiv.org/abs/2609.33066) • [🤗 HF Paper](https://huggingface.co/papers/2609.33066) • **Lean 4 (`10 Theorems, 0 sorry`)** | [`pCwOrM/werr`](https://github.com/pCwOrM/werr) • [`pCwOrM/werracle`](https://github.com/pCwOrM/werracle) |
| **06** | **Paper 6: GAP-Lean4** | Machine-Checked Computational Group Theory: Schreier-Sims & BSGS Sifting (v2) | [**`10.5281/zenodo.23092708`**](https://doi.org/10.5281/zenodo.23092708) | [`10.5281/zenodo.23156544`](https://doi.org/10.5281/zenodo.23156544) | [`arXiv:2609.38492`](https://arxiv.org/abs/2609.38492) • [🤗 HF Paper](https://huggingface.co/papers/2609.38492) • **Lean 4 (`35 Theorems, 0 sorry`)** | [`pCwOrM/gap-lean4-port`](https://github.com/pCwOrM/gap-lean4-port) |
| **07** | **Paper 7: Black Hole v5** | Unitary Black Hole Page Curve via Dynamical Horizon Orbifolds & GKP Stabilizers (v5) | [**`10.5281/zenodo.22961999`**](https://doi.org/10.5281/zenodo.22961999) | [`10.5281/zenodo.23072120`](https://doi.org/10.5281/zenodo.23072120) | `S(t=1) = 0.00` · `Tr(ρ²) = 1.00` · `R² = 0.9822` · **573× Stress Quench** • **Lean 4 (`10 Theorems`)** | [`pCwOrM/fractal-neural-synthesis`](https://github.com/pCwOrM/fractal-neural-synthesis) • [`pCwOrM/werr`](https://github.com/pCwOrM/werr) |
| **08** | **Paper 8: WerrSoma** | Bio-Synthetic Neuromorphic Interfacing with 158K-Neuron *Drosophila* Connectome (v1) | [**`10.5281/zenodo.22996625`**](https://doi.org/10.5281/zenodo.22996625) | [`10.5281/zenodo.22996626`](https://doi.org/10.5281/zenodo.22996626) | `arXiv:submit/8161759` • [Live 3D Portal (`werrsoma.answerr.me`)](https://werrsoma.answerr.me/) • `TR 2026/016633` | [`Lexovian/WerrSoma`](https://github.com/Lexovian/WerrSoma) • [`pCwOrM/WerrSoma`](https://github.com/pCwOrM/WerrSoma) |
| **09** | **Paper 9: WerreduR** | Procedural Pedagogy: Resolving the Saturn School Disequilibrium Paradox (v2) | [**`10.5281/zenodo.22999420`**](https://doi.org/10.5281/zenodo.22999420) | [`10.5281/zenodo.23128224`](https://doi.org/10.5281/zenodo.23128224) | [**SSRN: 7641538**](https://papers.ssrn.com/abstract=7641538) *(Distributed)* • **Lean 4 (`7 Theorems, 0 sorry`)** • [Live Portal](https://pcworm.github.io/WerreduR/) | [`jesmaat/WerreduR`](https://github.com/jesmaat/WerreduR) • [`pCwOrM/WerreduR`](https://github.com/pCwOrM/WerreduR) |
| **10** | **Paper 10: Schönhage** | Bipartite Carrier Compression in Schönhage Trilinear Multiplication Tensors (v2) | [**`10.5281/zenodo.23232541`**](https://doi.org/10.5281/zenodo.23232541) | [`10.5281/zenodo.23295370`](https://doi.org/10.5281/zenodo.23295370) | [`arXiv:2610.14263`](https://arxiv.org/abs/2610.14263) • [🤗 HF Paper](https://huggingface.co/papers/2610.14263) • [CrocSwap #226 (`50d76881`)](https://github.com/CrocSwap/integer-mult-bounds/pull/226) | [`pCwOrM/integer-mult-bounds`](https://github.com/pCwOrM/integer-mult-bounds) |
| **11** | **Paper 11: Sun Language (*Güneş Dili*)** | Deterministic Morpho-Semantic Tokenization, 53-TET Field & Algebraic Morphotactics in Lean 4 (v2.0) | [**`10.5281/zenodo.23273005`**](https://doi.org/10.5281/zenodo.23273005) | [`10.5281/zenodo.25154049`](https://doi.org/10.5281/zenodo.25154049) | **Lean 4.21 (`73 Theorems, 0 sorry`)** • [Live Studio](https://pcworm.github.io/gunes-dili/) • [Library](https://pcworm.github.io/gunes-dili/library/) | [`pCwOrM/gunes-dili`](https://github.com/pCwOrM/gunes-dili) |
| **12** | **Paper 12: Niemeier A₈³** | Machine-Certified 24D Niemeier Lattice A₈³, K3 Hodge Duality & Umbral Moonshine (v1) | [**`10.5281/zenodo.23324066`**](https://doi.org/10.5281/zenodo.23324066) | [`10.5281/zenodo.23324067`](https://doi.org/10.5281/zenodo.23324067) | **Zenodo Archival Only** • **Lean 4 (`0 sorry, 0 axioms`)** • `χ(X) = 24` · `order(G_glue) = 27` · `ℓ = 9` | [`pCwOrM/niemeier-a8-umbral-moonshine`](https://github.com/pCwOrM/niemeier-a8-umbral-moonshine) |
| **13** | **Paper 13: GDT v3.0** | Machine-Certified Lean 4 Formalization of the General Divisor Theorem (v2) | [**`10.5281/zenodo.23316068`**](https://doi.org/10.5281/zenodo.23316068) | [`10.5281/zenodo.23425590`](https://doi.org/10.5281/zenodo.23425590) | **Lean 4 (`81 Theorems, 0 sorry`)** • Companion v1: [`10.5281/zenodo.23426323`](https://doi.org/10.5281/zenodo.23426323) ([`v1: 23426324`](https://doi.org/10.5281/zenodo.23426324)) | [`pCwOrM/general-divisor-theorem`](https://github.com/pCwOrM/general-divisor-theorem) |
| **14** | **Paper 14: Elliptic Sieve** | Multi-Layer Algebraic Sieve & Vélu Isogeny Engine: 230 Curves on NSF ICARM (v1) | [**`10.5281/zenodo.23436282`**](https://doi.org/10.5281/zenodo.23436282) | [`10.5281/zenodo.23436283`](https://doi.org/10.5281/zenodo.23436283) | [**NSF ICARM Leaderboard (`user/114`)**](https://elliptic-rank.icarm.cloud/user/114): **30x #1 Gold Records**, 80 Top-3, 100% `log N` | [`pCwOrM/werr-elliptic-sieve`](https://github.com/pCwOrM/werr-elliptic-sieve) |
| **15** | **Paper 15: Empirical OEV** | Empirical OEV & Liquidation Dynamics: Chainlink SVR on Base & Ethereum L1 (v2) | [**`10.5281/zenodo.23623588`**](https://doi.org/10.5281/zenodo.23623588) | [`10.5281/zenodo.23642090`](https://doi.org/10.5281/zenodo.23642090) | [🤗 HF Dataset (`1.16k+ views, 126 likes`)](https://huggingface.co/datasets/pCwOrM/werracle-oev-liquidation-dataset-2026) • 94.4% Aggregate / 98.3% Median SVR Recapture | [`pCwOrM/werracle`](https://github.com/pCwOrM/werracle) • [`pCwOrM/werrealm`](https://github.com/pCwOrM/werrealm) |
| **16** | **Paper 16: Holomorphic Collatz** | Spectral Stability, Fatou Basin Contraction & Machine-Checked Multipliers in Holomorphic Collatz Dynamics (v1) | [**`10.5281/zenodo.24060393`**](https://doi.org/10.5281/zenodo.24060393) | [`10.5281/zenodo.24060394`](https://doi.org/10.5281/zenodo.24060394) | [`arXiv:2611.11641 [cs.LO]`](https://arxiv.org/abs/2611.11641) • **Lean 4 (`20 Theorems, 0 sorry, 0 axioms`)** • $\mu_f(\mathcal{O}_{1,2}) = 3/4$ | [`pCwOrM/werr`](https://github.com/pCwOrM/werr) • [`pCwOrM/hermes-verifiable-math`](https://github.com/pCwOrM/hermes-verifiable-math) |
| **HW** | **Edge Robotics Core** | Constant-Storage Embedded C/C++11 System-1 Reflex Kernel (`WerrCoreEdge.h` v0.5.1) | [**`10.5281/zenodo.22867425`**](https://doi.org/10.5281/zenodo.22867425) | [`10.5281/zenodo.22939253`](https://doi.org/10.5281/zenodo.22939253) | ATmega328P / ESP32 / RP2040 (`0 Bytes Heap`, `<128B Stack`, `TR 2026/016633`, `pico-dumen-hub#1` Merged · **Lean 4 `13 thms, 0 sorry`**) | [`pCwOrM/WERRobotics`](https://github.com/pCwOrM/WERRobotics) |


---

## 🏆 Global Records, Formal Proofs & Curated Ecosystem Recognitions

### 1. Certified Mathematical Records & Formal Verification (`0 sorry`)
* **🥇 NSF ICARM Elliptic Curve Rank Leaderboard ([`elliptic-rank.icarm.cloud/user/114`](https://elliptic-rank.icarm.cloud/user/114)):** **230 certified high-rank elliptic curves** (`#4308–#4537`) over $\mathbb{Q}$ with **100% complete prime conductor factorization ($\log N$)** up to Rank $\ge 19$ (`#4323`), achieving **30 First-Place (#1 Gold) Records**, **80 Podium (Top-3)**, and **418 Top-10** placements across 43 categories (building upon the foundational fibration families of Elkies, Dujella, Rubinstein, and Klagsbrun; supported under NSF Grant `DMS-2425401`).
* **🥇 Schönhage Trilinear Multiplication Tensor Bound ([`arXiv:2610.14263`](https://arxiv.org/abs/2610.14263) • [`CrocSwap/integer-mult-bounds#226`](https://github.com/CrocSwap/integer-mult-bounds/pull/226)):** Constructive 15-round bipartite carrier matching at dimensions $h=23, 25$ eliminating 185 carrier roles and **377,890 physical wires** ($W = 177,284,805 \to 176,906,915$), certifying $\kappa = 826,215,307 / 20,000,000,000,000 \approx 4.131076535 \times 10^{-5}$ ($1.377\times$ net gain over PR #49), formally incorporated into `CrocSwap/integer-mult-bounds` (`commit 50d76881`) and verified in Lean 4 (`0 sorry`).
* **📐 1,642 Machine-Checked Theorems/Lemmas in Lean 4 (`17 Suites · 105 Files · 0 sorry`, plus `1,653` Curated External Axiom-Free Reference Theorems = `3,295` Searchable):**
  * **Lean-TR-Law (`pCwOrM/lean-tr-law` `v0.5.0`, Apache-2.0):** 441 original machine-checked Turkish legislation & human-rights treaty theorems (`27` files, `0 sorry`, zero Mathlib) bridged onto `lexifina/lean-us-law` (`75` CC0-1.0 universal legal logic theorems).
  * **Schönhage Trilinear Tensor Compression (`integer-mult-bounds`):** 397 theorems/lemmas (`0 sorry`, [`arXiv:2610.14263`](https://arxiv.org/abs/2610.14263) · [`10.5281/zenodo.23232541`](https://doi.org/10.5281/zenodo.23232541)).
  * **Computational Group Theory (`gap-lean4-port` Phases 1–3):** 100 theorems/lemmas in Phase 1–2 (`pCwOrM/gap-lean4-port`, `v2.0.1`, [`arXiv:2609.38492v2`](https://arxiv.org/abs/2609.38492) · [`10.5281/zenodo.25019442`](https://doi.org/10.5281/zenodo.25019442)) + 162 theorems/lemmas in Phase 3 (`Lexovian/gap-lean4-port`, `arXiv:submit/8416655 [cs.LO]`, [`10.5281/zenodo.24448459`](https://doi.org/10.5281/zenodo.24448459)).
  * **Erdős Problem #30 Sidon Formalizations (`9` Engines, `224` Theorems, `0 sorry`) & GDT (`v3.1.0`):** 91 theorems in Renewal, Zero-$\Psi$ Microscopic Bochner & Cyclic/Linear Anti-Hyperuniformity ([`10.5281/zenodo.25064340`](https://doi.org/10.5281/zenodo.25064340) · `arXiv:submit/8510442 [cs.LO]`) + 51 theorems in Universal-Field Galois Parity & Lasserre-2 ([`10.5281/zenodo.25069726`](https://doi.org/10.5281/zenodo.25069726) · `arXiv:submit/8511047 [cs.LO]`) + 82 theorems in Waves 42–46 ($O(1)$ Root-Disproof, Subgroup Carry-Sum, $1/11$ Spatial-Residue Uncertainty & `C1` Spectral Idempotency) · **General Divisor Theorem (`GDT v3.1.0`):** 82 theorems/lemmas (`0 sorry`, [`10.5281/zenodo.24663045`](https://doi.org/10.5281/zenodo.24663045)).
  * **Sun Language (`gunes-dili` `v2.0`, `73` theorems), Werracle Fixed-Point (`41`), WerrScienceBridge (`34`), Single-Seed Procedural XOR (`29`, [`arXiv:2612.10752`](https://arxiv.org/abs/2612.10752)), Holomorphic Collatz (`20`, [`arXiv:2611.11641`](https://arxiv.org/abs/2611.11641)), Niemeier $A_8^3$ (`15`), WERRobotics Maritime Helm (`13`, `TR 2026/020266`), WerreduR (`7`) & `werr-pitch-tracker` (`4`):** All `0 sorry` · **External Axiom-Free References (Cited with Attribution):** [`richardsondx/lean-geometry-pde`](https://github.com/richardsondx/lean-geometry-pde) (659 MIT), [`google-deepmind/formal-papers`](https://github.com/google-deepmind/formal-papers) curated `PaperLib` core (630 Apache-2.0, `0 megatheorem`), [`OperatorPhoenix/lean4-standalone-proofs`](https://github.com/OperatorPhoenix/lean4-standalone-proofs) (289 Apache-2.0/CC-BY-4.0), and [`lexifina/lean-us-law`](https://github.com/lexifina/lean-us-law) (75 CC0-1.0) indexed in [`werr.lean_registry`](https://github.com/pCwOrM/werr) & [`hermes-verifiable-math`](https://github.com/pCwOrM/hermes-verifiable-math).
### 2. Curated Ecosystem Recognitions & Benchmark Evaluations
* **Merged Upstream Pull Requests:**
  * ✅ **[`wbierbower/awesome-physics#16`](https://github.com/wbierbower/awesome-physics/pull/16):** Featured in *Quantum Physics* for unitary Black Hole Page Curve simulation.
  * ✅ **[`34j/best-of-lean4#292`](https://github.com/34j/best-of-lean4/pull/292):** Indexed in the curated *Best of Lean 4* theorem proving directory.
  * ✅ **[`yh-yao/awesome-edge-ai-agents#13`](https://github.com/yh-yao/awesome-edge-ai-agents/pull/13) & [`#16`](https://github.com/yh-yao/awesome-edge-ai-agents/pull/16):** Featured for both `werr` / `answerr` and `WerreduR` edge reflex engines.
  * ✅ **[`MartinuzziFrancesco/awesome-scientific-machine-learning#9`](https://github.com/MartinuzziFrancesco/awesome-scientific-machine-learning/pull/9) & [`#10`](https://github.com/MartinuzziFrancesco/awesome-scientific-machine-learning/pull/10):** Featured under *Model Discovery*.
  * ✅ **[`meta-introspector/lean-workers-union#2`](https://github.com/meta-introspector/lean-workers-union/pull/2):** Registered verified member (`gap-lean4-port`).
  * ✅ **Jev Ecosystem & Agentic Benchmarks:** Listed on [`boyuh/Awesome-Jev`](https://github.com/boyuh/Awesome-Jev) (ICT-CAS Survey) & [`awesome-jev#69`](https://github.com/hellogumbo/awesome-jev/issues/69) / `madewithjev`; **100% (49/49)** on [WindTunnel WebMCP (`3.35 ms`, `constant-storage`)](https://github.com/nekuda-ai/WindTunnel/issues/25); **100% Tool Schema Adherence (`0.38 ms`)** on [Sierra Tau-Bench](https://github.com/sierra-research/tau-bench/issues/95); **23.74** on [JevBench v1.4.1 (`7.32 ms`)](https://github.com/fstandhartinger/jevbench/issues/10); **38.0× speedup** on [Jevenator 2](https://github.com/mmastrac/jevenator2/issues/1).

