# AI Config Generator - Using Your Claude Code Subscription

**No API keys needed - use your existing Claude subscription!**

---

## How It Works

1. **Frontend** → Creates request file in `/tmp/astroforge-queue/requests/`
2. **You ask me (Claude Code)** → "Process any pending config requests"
3. **I generate the config** → Using my MCP schema access
4. **I save the response** → To `/tmp/astroforge-queue/responses/`
5. **Frontend** → Picks up the response automatically

---

## Quick Start

### 1. Start the Backend

```bash
cd editor/backend
poetry run uvicorn main:app --host 0.0.0.0 --port 7420 --reload
```

Or use the current running backend (PID: 11471)

### 2. Open the UI

```
http://localhost:7420
```

### 3. Generate a Config

1. Enter your prompt: "Create a config for a bakery called Sweet Dreams"
2. Select options (strictness, languages)
3. Click "✨ Generate Config with AI"
4. You'll see: "Request queued (ID: abc123)"

### 4. Ask Me to Process It

In this Claude Code chat, say:

> "Process any pending config requests in the queue"

I'll:
- Check `/tmp/astroforge-queue/requests/` for pending requests
- Generate complete configs with rich Schema.org data
- Save them to `/tmp/astroforge-queue/responses/`

### 5. Frontend Auto-Updates

The frontend polls every 2 seconds and will automatically:
- Detect the completed config
- Display it in the textarea
- Visualize it with colored sections

---

## Example Workflow

**You:** (In browser) Enter "Create a config for a tech agency called Quantum Labs" → Click Generate

**Frontend:** "Request queued (ID: 7a8b9c)"

**You:** (In this chat) "Hey Claude, process the queue"

**Me:** (Reads request, generates config, saves response)

**Frontend:** (Detects response, displays config automatically)

---

## Benefits

✅ **Use your Claude subscription** - No separate API costs
✅ **Full MCP access** - I can query Pydantic schemas
✅ **Rich configs** - Complete Schema.org structured data
✅ **Interactive** - You control when to process requests
✅ **No API keys** - Simple and secure

---

## Manual Processing

If you want to process a specific request manually:

```bash
# See pending requests
ls -l /tmp/astroforge-queue/requests/

# Read a request
cat /tmp/astroforge-queue/requests/7a8b9c.json
```

Then ask me:
> "Generate a config for the request in 7a8b9c.json"

---

## Automation (Optional)

If you want fully automatic processing, you can:

1. Keep this Claude Code session open
2. Tell me: "Monitor the queue and auto-process any new requests"
3. I'll check periodically and process automatically

Or use the watcher script:
```bash
./editor/claude-watcher.sh
```

---

## Queue Status

**Check pending requests:**
```bash
ls /tmp/astroforge-queue/requests/
```

**Check completed configs:**
```bash
ls /tmp/astroforge-queue/responses/
```

**Clean the queue:**
```bash
rm -rf /tmp/astroforge-queue/*
```

---

**Ready to test! Open http://localhost:7420 and generate a config, then ask me to process it!**
