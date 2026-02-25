# Claude Code Daemon Mode - ACTIVE! 🤖

## ✅ How It Works

**Persistent AI:** Claude Code loads once when the server starts and stays online.

```
Server Start
    ↓
Claude Code Daemon Loads (5 seconds)
    ↓
🤖 AI ONLINE (shown in UI)
    ↓
User clicks "Generate"
    ↓
Prompt sent to persistent Claude instance
    ↓
Fast response (no startup overhead!)
    ↓
Config displayed
```

---

## 🚀 Usage

### 1. Start the Backend

```bash
cd /Users/kovachevich/DEV-25/ASTROFORGE-V2/editor/backend
poetry run uvicorn main:app --host 0.0.0.0 --port 7420
```

**What happens:**
- Backend starts
- **"🚀 Starting Claude Code daemon..."** (logged)
- Claude loads with MCP access (takes ~5 seconds)
- **"✅ Claude Code daemon is ONLINE!"** (logged)

### 2. Open the UI

```
http://localhost:7420
```

**What you see:**
- Top right badge: **"⏳ Loading AI..."** (orange)
- After 5 seconds: **"🤖 AI Online"** (green)
- Generate button becomes enabled

### 3. Generate Configs

1. Enter prompt: "Create a config for a bakery called Sweet Dreams"
2. Select options (strictness, languages)
3. Click "✨ Generate Config with AI"
4. **Fast response!** Claude is already loaded, no startup time
5. Config appears and auto-visualizes

---

## ⚡ Speed Comparison

| Method | Time |
|--------|------|
| Anthropic API | 3-5s |
| Claude CLI (spawn each time) | 30-60s ❌ |
| **Daemon Mode (persistent)** | **5-10s ✅** |

---

## 🔍 Technical Details

### Backend (`claude_daemon.py`)

**ClaudeDaemon class:**
- Starts Claude as subprocess with `Popen`
- Keeps stdin/stdout pipes open
- Request queue for prompts
- Response queue for outputs
- Background threads for I/O

### Lifecycle

**On Server Start:**
```python
@app.on_event("startup")
async def startup_event():
    claude_daemon.start()  # Starts persistent Claude process
```

**On Server Stop:**
```python
@app.on_event("shutdown")
async def shutdown_event():
    claude_daemon.stop()  # Terminates Claude process gracefully
```

### API Endpoints

**GET `/ai-status`:**
```json
{
  "ready": true,
  "status": "online"
}
```

**POST `/api/generate-config`:**
- Checks if daemon is ready
- Submits prompt to daemon's request queue
- Waits for response from response queue
- Returns generated YAML

---

## 🎯 Benefits

✅ **Fast** - No startup overhead after initial load
✅ **Uses your Claude subscription** - No API costs
✅ **MCP access** - Full schema awareness
✅ **Rich configs** - Complete Schema.org data
✅ **Reliable** - Persistent process, no timeouts
✅ **Simple** - Just start the server and go

---

## 📊 Status Check

**Backend running:**
```bash
ps aux | grep uvicorn | grep -v grep
```

**Daemon status:**
```bash
curl http://localhost:7420/ai-status
```

**Logs:**
```bash
tail -f /tmp/canvas_backend.log
```

---

## 🐛 Troubleshooting

### "⏳ Loading AI..." stays orange

**Cause:** Daemon taking longer than 5s to load

**Fix:** Wait 10-15 seconds, should turn green

**Check logs:**
```bash
tail -20 /tmp/canvas_backend.log
```

### "❌ AI Offline"

**Cause:** Daemon failed to start or crashed

**Check logs:**
```bash
tail -30 /tmp/canvas_backend.log
```

**Restart backend:**
```bash
kill $(cat /tmp/canvas_backend.pid)
cd editor/backend && poetry run uvicorn main:app --host 0.0.0.0 --port 7420
```

### Daemon process hanging

**Check if Claude is running:**
```bash
ps aux | grep claude | grep -v grep
```

**Kill and restart:**
```bash
pkill -f "claude --dangerously"
# Then restart backend
```

---

## ✨ Current Status

- **Backend:** Running on PID 19355
- **Claude Daemon:** ✅ ONLINE
- **AI Status:** 🤖 Ready for requests
- **URL:** http://localhost:7420

---

**Open http://localhost:7420 and look for the "🤖 AI Online" badge in the top right!**
