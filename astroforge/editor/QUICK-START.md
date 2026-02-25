# AI Config Generator - Quick Start

## Setup (One-Time)

### 1. Get Your Anthropic API Key

Visit: https://console.anthropic.com/settings/keys

Create or copy your API key.

### 2. Set Environment Variable

```bash
export ANTHROPIC_API_KEY='sk-ant-api03-...'
```

**To make it permanent**, add to your `~/.zshrc` or `~/.bashrc`:
```bash
echo 'export ANTHROPIC_API_KEY="sk-ant-api03-..."' >> ~/.zshrc
source ~/.zshrc
```

### 3. Start the Backend

```bash
./editor/start-backend.sh
```

## Usage

1. **Open:** http://localhost:7420

2. **Enter prompt** in the blue AI section:
   - "Create a config for a bakery called Sweet Dreams in Zagreb"
   - "Create a config for a tech agency called Quantum Labs"
   - "Create a config for an Italian restaurant"

3. **Select options:**
   - Strictness: 1-3
   - Demo mode: Production/Demo
   - Languages: Check boxes (en, de, hr, es, fr)

4. **Click:** "✨ Generate Config with AI"

5. **Wait 3-5 seconds** → Config appears and auto-visualizes

## What You Get

- ✅ Complete site_config.yaml with Schema.org data
- ✅ Rich business information (address, contact, GPS)
- ✅ Services/products listing
- ✅ Social media profiles
- ✅ Context-aware navigation
- ✅ Newsletter configuration
- ✅ Navbar CTAs
- ✅ Multilingual support

## Speed

- **First generation:** ~5-10 seconds (API warm-up)
- **Subsequent:** ~3-5 seconds
- **No polling, no queue** → Instant response

## Troubleshooting

### API Key Not Set

```
❌ ANTHROPIC_API_KEY environment variable not set
```

**Fix:** Run `export ANTHROPIC_API_KEY='your-key'` and restart backend

### Backend Not Starting

**Check logs:**
```bash
tail -20 /tmp/canvas_backend.log
```

### Generation Takes Too Long

- Normal: 3-10 seconds
- If > 30 seconds: Check API status at status.anthropic.com

## Architecture

```
Frontend (browser)
    ↓ POST /api/generate-config
Backend (FastAPI)
    ↓ Call Anthropic API
Claude Sonnet 4
    ↓ Generate YAML with Schema awareness
Backend validates with Pydantic
    ↓ Return YAML
Frontend displays + visualizes
```

**Fast, reliable, no complexity.**
