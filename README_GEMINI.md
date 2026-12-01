# 🇮🇳 Indian Property and Conveyancing Drafting — Gemini CLI Port

> The same `indian-property-drafting` pipeline you know, now invokable from Gemini CLI. **Same 6-agent pipeline. Same canonical agent specs. Same filing-grade output. Different LLM brain.**

**Version:** Gemini port 2026-05-24 · **License:** MIT · **Publisher:** wolfgang_rush

---

## What this port adds

```
indian-property-drafting/
├── .claude-plugin/                  ← Claude plugin manifest (unchanged)
├── agents/                          ← Canonical 6-agent specs (unchanged · single source of truth)
├── skills/                          ← conveyancing instrument templates (unchanged)
├── .gemini/                         ← NEW
│   └── commands/
│       ├── reader.toml · format.toml · drafter.toml
│       ├── verifier.toml · refiner.toml · overseer.toml
│       └── pipeline.toml             ← runs all 6 sequentially
├── GEMINI.md                        ← NEW · auto-loaded context
└── README_GEMINI.md                 ← NEW · this file
```

Each Gemini command reads its canonical spec from `agents/<name>/<name>.md` via shell injection at call time — `.md` files remain the single source of truth.

---

## Install — 4 steps

### Step 1 — Install Gemini CLI

Requires Node.js 20+ ([download](https://nodejs.org/)).

```bash
npm install -g @google/gemini-cli
gemini --version
```

### Step 2 — Set your API key

Get one from [Google AI Studio](https://aistudio.google.com/apikey).

**For client work → enable PAID billing first** (free tier sends prompts into training).

```bash
echo 'export GEMINI_API_KEY="paste-your-key-here"' >> ~/.zshrc
source ~/.zshrc
```

### Step 3 — Prepare your deal folder

```
<deal-folder>/
├── deed-config.md                   ← advocate-supplied (required)
├── laws/                            ← put required statute PDFs here
└── <documents>.pdf                  ← deal documents
```

### Step 4 — Launch Gemini CLI from the plugin folder

```bash
cd "indian-property-drafting"
gemini
```

Gemini auto-loads `GEMINI.md` + all 7 slash commands.

---

## Use — the 7 commands

| Command | Stage | Output |
|---|---|---|
| `/reader <folder>` | 1 | `deed-facts.md` (+ `.docx`) |
| `/format <folder>` | 2 | `format-shell.md` (+ `.docx`) |
| `/drafter <folder>` | 3 | `draft-v1.md` + `draft-v1.docx` |
| `/verifier <folder>` | 4 | `verification-report.md` (+ `.docx`) |
| `/refiner <folder>` | 5 | `draft-v2.md` + `draft-v2.docx` |
| `/overseer <folder>` | 6 | `opposing-notes.md` + `final-draft.md` (+ `.docx`) |
| `/pipeline <folder>` | all | runs 6 sequentially |

---

## Privacy

- The case documents you load are sent to the AI model you use (Gemini or Claude), and the model sees real names, numbers, and figures.
- `[Placeholder]` labels in `deed-facts.md` are a drafting aid, **NOT** a privacy control.
- If confidentiality requires it, remove or mask client identifiers before loading documents — you can use the separate [pseudonymisation-gateway](https://github.com/Wolfgangrush/pseudonymisation-gateway) repository by hand as an optional manual step.
- ✅ **Gemini paid tier** → templates, study, public-record / consented / pre-masked matters
- ❌ **Gemini free tier** → never for client work
- ❌ **Any cloud LLM** for unmasked client data without consent + DPA → breach of BCI Rule 17 + Advocates Act §35

---

## Instrument support

**Scope:** Transactional / conveyancing — Stamp Act schedule and Registration State parametrised via `deed-config.md` and `state-config/exemplars/`.

**Instrument types covered:** Gift Deed (`gift-deed-draft`) · Exchange Deed (`exchange-deed-draft`) · Release Deed (`release-deed-draft`) · Private Trust Deed (`private-trust-deed-draft`) · Wakf Deed (`wakf-deed-draft`) · Easement Deed (`easement-deed-draft`) · Partition Deed (`partition-deed-draft`) · Family Settlement Deed (`settlement-deed-draft`) · Mortgage Deed (`mortgage-deed-draft`) · Title Investigation Report (`title-investigation-report-draft`)

---

## What this port does NOT do

- Does **NOT** modify any existing file in the plugin
- Does **NOT** replace the Claude port
- Does **NOT** invent its own agent specs (reads canonical `.md` at call time)
- Does **NOT** route around BCI Rule 17 / DPDP Act 2023

---

## ⚖️ Compliance

Same Supreme Court e-Committee alignment as the Claude port: *"AI and digital tools must be used as supportive instruments and should not be allowed to override judicial reasoning."* — Justice Rajesh Bindal, April 2026.

Every draft must be advocate-owned and human-verified before filing.

---

## ⚠️ Third-party CLI tools — user assumes all risk

The publisher does NOT recommend Gemini CLI specifically, receives no compensation from Google, and verifies no claims about Gemini's privacy posture. Use of this Gemini port is at your own risk under MIT license + Google's Gemini API terms.

---

`चलिए शुरू करें · Let's begin.` 🙏
