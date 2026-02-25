# Research Documentation

This directory contains formal research conducted to improve the ASTROFORGE project.

---

## Active Research

### Visualization Universal System (2026-02-12)

**Location:** `VISUALIZATION-UNIVERSAL-SYSTEM/`

**Research Goal:** Create a truly universal visualization system that handles ALL possible fields and data structures in TEJL agency config files.

**Status:** ✅ Complete (6 stages)

**Key Findings:**
- Current system covers only 19.6% of section types
- 70% of nested field data is lost
- Hardcoded extraction approach doesn't scale
- Universal solution designed: -55% code, +80% coverage

**Entry Point:** Start with `VISUALIZATION-UNIVERSAL-SYSTEM/00-START-HERE.txt`

**Implementation:** See `VISUALIZATION-UNIVERSAL-SYSTEM/STAGE_6_UNIVERSAL_SCHEMA_DESIGN.md`

---

## Research Archive

Future completed research projects will be documented here.

---

## Research Protocol

All research follows the TEJL protocol:

1. **Documentation Location:** `PROJECT-INTERNAL/RESEARCH/`
2. **Work Orders:** Research completion documented via Work Orders
3. **Externalized Memory:** All findings in shared documents
4. **Single Source of Truth:** Research documents are binding

**Never use:**
- `.omc/` directories (internal, not shared)
- `editor/research/` (proprietary location)
- Undocumented findings

**Always use:**
- `PROJECT-INTERNAL/RESEARCH/` (shared, versioned)
- Formal documentation structure
- Cross-referenced findings
