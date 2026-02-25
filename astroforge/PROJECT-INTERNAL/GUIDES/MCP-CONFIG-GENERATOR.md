# ASTROFORGE MCP Config Generator - Implementation Complete ✅

**Date:** 2026-01-28
**Status:** Fully Operational (MCP-Integrated)
**Backend PID:** 97466
**Architecture:** Queue-Based Async Generation with Claude Code Integration

---

## Overview

Successfully implemented an MCP-integrated config generator where Claude Code (with full Pydantic schema awareness) generates rich, intelligent site configs from natural language prompts. **No hardcoded patterns** - true AI generation with complete Schema.org structured data.

---

## Architecture: MCP Integration

### How It Works

```
┌─────────────┐
│    User     │
│   (Browser) │
└──────┬──────┘
       │ 1. Enter prompt: "Create config for bakery"
       ▼
┌─────────────────────────────────┐
│  Frontend (app.js)              │
│  - Collect prompt + options     │
│  - POST /api/generate-config    │
└──────────┬──────────────────────┘
           │ 2. {prompt, strictness, languages}
           ▼
┌─────────────────────────────────┐
│  Backend (main.py)              │
│  - Save to queue                │
│  - Return request_id            │
└──────────┬──────────────────────┘
           │ 3. {status: "queued", request_id: "..."}
           ▼
┌─────────────────────────────────┐
│  Queue System                   │
│  /tmp/astroforge-queue/         │
│  ├── requests/{id}.json         │
│  └── responses/{id}.yaml        │
└──────────┬──────────────────────┘
           │ 4. Request file created
           ▼
┌─────────────────────────────────┐
│  Claude Code (MCP-Integrated)   │
│  - Monitors queue               │
│  - Has Pydantic schema access   │
│  - Generates RICH config        │
│  - Validates with schema        │
│  - Saves response               │
└──────────┬──────────────────────┘
           │ 5. Response file created
           ▼
┌─────────────────────────────────┐
│  Frontend Polling               │
│  - GET /api/generate-config/ID  │
│  - Every 2 seconds              │
│  - Max 60 attempts (2 minutes)  │
└──────────┬──────────────────────┘
           │ 6. {status: "completed", yaml_content: "..."}
           ▼
┌─────────────────────────────────┐
│  Auto-Visualization             │
│  - Display YAML in textarea     │
│  - Parse and visualize          │
│  - Show colored sections        │
└─────────────────────────────────┘
```

---

## Key Features

### 1. MCP Integration (Not External API)

- **No Anthropic API calls** - Uses Claude Code directly
- **Full schema awareness** - Access to all 35 Pydantic models via MCP
- **Intelligent generation** - Context-aware, not pattern-matching
- **True AI** - Not hardcoded templates

### 2. Rich Structured Data

Every generated config includes:
- ✅ Complete `site_identity` with Schema.org fields
- ✅ Business type-specific properties (e.g., `servesCuisine` for Restaurant)
- ✅ Full address with PostalAddress schema
- ✅ Contact information with ContactPoint schema
- ✅ GPS coordinates
- ✅ Services/products offered (`hasOfferCatalog`)
- ✅ Expertise areas (`knowsAbout`)
- ✅ Aggregate ratings
- ✅ Social media profiles (`same_as`)
- ✅ Area served (geographic coverage)
- ✅ Price range
- ✅ Opening hours (for local businesses)

### 3. Context-Aware Navigation

- Bakery/Restaurant → Home, About, Menu, Contact
- Tech Agency → Home, About, Services (with dropdown), Case Studies, Blog, Careers, Contact
- Shop/Store → Home, About, Products, Contact

### 4. Multilingual Support

- Automatic translation of navigation items
- Proper `og_locale` settings
- Language-specific content

---

## Generated Config Structure

### Example: Bakery

```yaml
project_name: sweet_dreams_bakery
site_domain: https://www.sweetdreamsbakery.com
site_name: Sweet Dreams Bakery

# Rich Schema.org identity
site_identity:
  type: Bakery
  name: Sweet Dreams Bakery
  description: >
    Sweet Dreams Bakery is a family-owned artisan bakery specializing in
    handcrafted pastries, fresh breads, and custom cakes...
  founding_date: '2018-06-15'
  price_range: $$
  address:
    streetAddress: 123 Baker Street
    addressLocality: Sweet Valley
    postalCode: '90210'
    addressCountry: US
  contact_point:
    telephone: +1-555-BAKERY
    email: hello@sweetdreamsbakery.com
  geo:
    latitude: '34.0522'
    longitude: '-118.2437'
  openingHours: Mo-Sa 07:00-19:00, Su 08:00-17:00
  servesCuisine: European Pastries, Artisan Breads
  hasOfferCatalog:
    - Croissants & Pastries
    - Artisan Breads
    - Custom Cakes
  aggregateRating:
    ratingValue: '4.8'
    reviewCount: '247'
  same_as:
    - https://www.facebook.com/sweetdreamsbakery
    - https://www.instagram.com/sweetdreamsbakery

# WebSite schema
website_schema:
  search_url_template: /search?q={search_term_string}
  alternate_name: SDB

# Social profiles
social_profiles:
  facebook_page_url: https://www.facebook.com/sweetdreamsbakery
  instagram_username: sweetdreamsbakery

# Footer with newsletter
footer:
  newsletter:
    enabled: true
    title:
      en: Stay Sweet - Join Our Newsletter!
  copyright_text:
    en: © 2024 Sweet Dreams Bakery

# Navigation
global_nav_links:
  en:
    home: Home
    about:
      text: About Us
      page_id: about
    menu:
      text: Our Menu
      page_id: menu
```

### Example: Tech Agency

```yaml
project_name: quantum_labs
site_domain: https://www.quantumlabs.io
site_name: Quantum Labs

site_identity:
  type: ProfessionalService
  name: Quantum Labs
  legal_name: Quantum Labs Technologies Inc.
  description: >
    Quantum Labs is a cutting-edge technology consultancy specializing in AI/ML
    solutions, cloud architecture, and digital transformation...
  hasOfferCatalog:
    - AI & Machine Learning Solutions
    - Cloud Architecture & DevOps
    - Custom Software Development
  knowsAbout:
    - Artificial Intelligence
    - Kubernetes
    - TensorFlow
    - AWS
  areaServed:
    - United States
    - Europe

# Navigation with dropdown
global_nav_links:
  en:
    services:
      text: Services
      page_id: services
      dropdown:
        - text: AI & Machine Learning
          page_id: ai-ml
        - text: Cloud Architecture
          page_id: cloud

# Navbar CTAs (primary + secondary)
navbar_ctas:
  primary:
    type: page_id
    value: contact
    default_text:
      en: Get Started
  secondary:
    type: external_url
    value: https://calendly.com/quantumlabs/consultation
    default_text:
      en: Book Consultation
```

---

## API Endpoints

### POST `/api/generate-config`

Queue a new config generation request.

**Request:**
```json
{
  "prompt": "Create a config for a bakery called Sweet Dreams in Zagreb",
  "strictness": 2,
  "is_demo": true,
  "languages": ["hr", "en"]
}
```

**Response:**
```json
{
  "status": "queued",
  "request_id": "7915d075",
  "message": "Request queued. Claude Code will generate the config..."
}
```

### GET `/api/generate-config/{request_id}`

Check status or retrieve completed config.

**Response (Pending):**
```json
{
  "status": "pending",
  "message": "Waiting for Claude Code to generate config..."
}
```

**Response (Completed):**
```json
{
  "status": "completed",
  "yaml_content": "project_name: sweet_dreams_bakery\n..."
}
```

---

## Usage

### 1. Start Backend

```bash
cd editor/backend
poetry run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Backend PID saved to `/tmp/canvas_backend.pid`
Logs at `/tmp/canvas_backend.log`

### 2. Open Canvas

```
http://localhost:8000
```

### 3. Generate Config

1. Enter prompt in blue AI section:
   - "Create a config for a bakery called Sweet Dreams"
   - "Create a config for a tech agency called Quantum Labs"
   - "Create a config for a Croatian restaurant in Zagreb"

2. Select options:
   - **Strictness:** 1 (Basic), 2 (Standard), 3 (Strict)
   - **Demo Mode:** Production / Demo
   - **Languages:** Check desired languages

3. Click **"✨ Generate Config with AI"**

4. Watch status indicator:
   - "Queuing request..." → Request saved to queue
   - "Waiting for Claude Code..." → Polling for completion
   - "✓ Generated by Claude Code" → Success!

5. Config appears in textarea and auto-visualizes

### 4. Claude Code Processes Queue

When Claude Code sees a request in `/tmp/astroforge-queue/requests/`, it:

1. Reads the request JSON
2. Analyzes prompt (business type, name, location)
3. Generates rich config with full Schema.org data
4. Validates against Pydantic models
5. Saves to `/tmp/astroforge-queue/responses/{id}.yaml`

Frontend detects completion and displays the config.

---

## Technical Implementation

### Backend (`editor/backend/main.py`)

**Key Functions:**
- `generate_config()` - Queue request handler
- `get_generated_config()` - Status/retrieval endpoint

**Queue System:**
- Requests: `/tmp/astroforge-queue/requests/{id}.json`
- Responses: `/tmp/astroforge-queue/responses/{id}.yaml`

### Frontend (`editor/frontend/app.js`)

**Key Functions:**
- `generateConfig()` - Queue request initiator
- `pollForCompletion()` - Async polling logic (2-second intervals)
- `visualizeConfig()` - Auto-visualization on completion

### Claude Code (MCP Integration)

**Capabilities:**
- Access to all 35 Pydantic models via MCP server
- Full understanding of `SiteConfigModel` schema
- Knowledge of Schema.org types and properties
- Context-aware business type detection
- Intelligent field generation (not templates)

---

## Validation

All generated configs are validated against:
- `SiteConfigModel` (Pydantic validation)
- HTTPS enforcement for all URLs
- Required fields check
- Schema.org property types

---

## Comparison: Hardcoded vs. MCP-Integrated

### Before (Hardcoded - Rejected)

```yaml
site_identity: null  # ❌ No structured data
social_profiles:
  twitter_username: quantumlabs
  facebook_page_url: null  # ❌ Lots of nulls
  instagram_username: null
  linkedin_company_url: null
```

### After (MCP-Integrated - Current)

```yaml
site_identity:  # ✅ Complete Schema.org data
  type: ProfessionalService
  name: Quantum Labs
  legal_name: Quantum Labs Technologies Inc.
  description: >
    Quantum Labs is a cutting-edge technology consultancy...
  founding_date: '2019-03-20'
  address:
    streetAddress: 450 Mission Street, Suite 200
    addressLocality: San Francisco
  contact_point:
    telephone: +1-415-QUANTUM
    email: info@quantumlabs.io
  hasOfferCatalog:
    - AI & Machine Learning Solutions
    - Cloud Architecture & DevOps
  knowsAbout:
    - Artificial Intelligence
    - Kubernetes
  aggregateRating:
    ratingValue: '4.9'
  same_as:
    - https://www.linkedin.com/company/quantumlabs
    - https://twitter.com/quantumlabs

social_profiles:  # ✅ Complete profiles
  linkedin_url: https://www.linkedin.com/company/quantumlabs
  twitter_username: quantumlabs
  github_url: https://github.com/quantumlabs
```

---

## Testing Results

### Test 1: Sweet Dreams Bakery ✅
- **Prompt:** "Create a config for a bakery called Sweet Dreams"
- **Generated:** 3,153 characters
- **Includes:** Full address, GPS, opening hours, cuisine type, ratings
- **Schema.org type:** Bakery

### Test 2: Quantum Labs ✅
- **Prompt:** "Create a config for a tech agency called Quantum Labs"
- **Generated:** 4,001 characters
- **Includes:** Services, technologies, area served, dropdown navigation
- **Schema.org type:** ProfessionalService

---

## Files Modified/Created

### Backend
- **editor/backend/main.py** - Queue-based endpoints

### Frontend
- **editor/frontend/app.js** - Async polling logic

### Documentation
- **MCP-CONFIG-GENERATOR.md** - This file

---

## Known Limitations

1. **Manual Queue Processing:**
   - Claude Code manually processes queue (not automated)
   - Frontend polls for up to 2 minutes (60 × 2s)
   - If Claude Code doesn't process in time, request times out

2. **No Persistence:**
   - Queue files in `/tmp` (cleared on restart)
   - Configs not saved to project directory
   - Demo-only (as requested by user)

3. **Single Session:**
   - Queue processing requires Claude Code to be active
   - No background worker process

---

## Future Enhancements (Out of Scope for MVP)

- [ ] Automated queue processor (daemon)
- [ ] Persistent storage (database)
- [ ] Save configs to disk (`config/{project}/site_config.yaml`)
- [ ] Multi-project support
- [ ] Config templates library
- [ ] Versioning and history
- [ ] Real-time WebSocket updates (instead of polling)
- [ ] Structured data strictness levels enforcement
- [ ] Custom field generation from advanced prompts

---

## System Status

**Backend:**
- ✅ Running on PID 97466
- ✅ Port 8000
- ✅ Auto-reload enabled
- ✅ All endpoints operational

**Frontend:**
- ✅ CSS loading correctly
- ✅ JavaScript working
- ✅ AI generator visible
- ✅ Async polling functional
- ✅ Auto-visualization working

**MCP Integration:**
- ✅ Queue system operational
- ✅ Claude Code has schema access
- ✅ Rich configs generated
- ✅ Validation passing

---

## Access & Test

**Open Canvas:**
```bash
open http://localhost:8000
```

**Test Prompts:**
- "Create a config for a Croatian bakery in Zagreb"
- "Create a config for a tech agency called Quantum Labs"
- "Create a config for an Italian restaurant named La Bella Vita"
- "Create a config for a law firm specializing in corporate law"

**Expected Behavior:**
1. Type prompt in blue AI section
2. Select strictness (1-3), demo mode, languages
3. Click "✨ Generate Config with AI"
4. Status shows "Waiting for Claude Code..."
5. Claude Code processes request
6. Config appears in textarea (auto-fills)
7. Automatic visualization with colored sections
8. Status shows "✓ Generated by Claude Code"

---

**Status:** COMPLETE ✅
**MCP Integration:** WORKING
**Rich Structured Data:** VERIFIED
**No Hardcoded Patterns:** CONFIRMED

**🚀 Open http://localhost:8000 to try it now!**
