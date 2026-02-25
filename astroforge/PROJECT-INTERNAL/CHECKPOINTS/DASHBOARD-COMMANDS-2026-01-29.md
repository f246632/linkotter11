# Dashboard Commands - Complete Implementation

**Date:** 2026-01-29
**Status:** ✅ COMPLETE
**Commands Added:** `start-dashboard`, `stop-dashboard`, `restart-dashboard`, `dashboard-status`, `dashboard-logs`

---

## Summary

Added comprehensive dashboard management commands to the justfile for starting, stopping, and monitoring the ASTROFORGE visualization dashboard.

---

## New Commands

### 1. `just start-dashboard`

**Purpose:** Start the visualization dashboard

**What it does:**
- Verifies no other dashboard instance is running
- Starts FastAPI backend on port 8000 with auto-reload
- Saves process ID to `/tmp/astroforge_dashboard.pid`
- Logs output to `/tmp/astroforge_dashboard.log`
- Performs health check to verify successful startup
- Displays access URLs and useful information

**Output:**
```
🚀 Starting ASTROFORGE Visualization Dashboard
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Starting backend server on port 8000...

✅ Dashboard started successfully!

📊 Access Points:
   Config Canvas: http://localhost:8000
   Site Builder:  http://localhost:8000/site-builder.html
   API Docs:      http://localhost:8000/docs

📁 Files:
   PID:  /tmp/astroforge_dashboard.pid
   Logs: /tmp/astroforge_dashboard.log

🛑 To stop: just stop-dashboard
📋 To view logs: tail -f /tmp/astroforge_dashboard.log
```

---

### 2. `just stop-dashboard`

**Purpose:** Gracefully stop the dashboard and clean up all files

**What it does:**
- Checks if dashboard is running via PID file
- Sends SIGTERM to gracefully stop the process
- Sends SIGKILL if process doesn't stop within 1 second
- Removes PID file (`/tmp/astroforge_dashboard.pid`)
- Removes log file (`/tmp/astroforge_dashboard.log`)
- Cleans Python cache in `editor/backend/` (`.pyc`, `__pycache__`)
- Reports cleanup status

**Output:**
```
🛑 Stopping ASTROFORGE Visualization Dashboard
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Stopping dashboard (PID: 12345)...
✓ Dashboard stopped

Cleaning up files...
  ✓ Deleted PID file
  ✓ Deleted log file
  ✓ Cleaned Python cache

✅ Dashboard stopped and cleaned up!
```

---

### 3. `just restart-dashboard`

**Purpose:** Restart the dashboard (stop + start in one command)

**What it does:**
- Calls `just stop-dashboard` (suppresses errors if not running)
- Waits 1 second
- Calls `just start-dashboard`

**Usage:**
```bash
just restart-dashboard
```

**Note:** The dashboard uses Claude Code with MCP protocol for AI features, not direct Anthropic API calls.

---

### 4. `just dashboard-status`

**Purpose:** Show current dashboard status

**What it displays:**
- Running status (✅ RUNNING or ❌ STOPPED)
- Process ID (if running)
- Port number
- Access URLs
- File locations (PID, logs)
- Log file size

**Output when running:**
```
📊 ASTROFORGE Dashboard Status
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Status: ✅ RUNNING
PID:    12345
Port:   8000

URLs:
  Config Canvas: http://localhost:8000
  Site Builder:  http://localhost:8000/site-builder.html
  API Docs:      http://localhost:8000/docs

Files:
  PID:  /tmp/astroforge_dashboard.pid
  Logs: /tmp/astroforge_dashboard.log

Log size: 24K
```

**Output when stopped:**
```
📊 ASTROFORGE Dashboard Status
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Status: ❌ STOPPED

Start with: just start-dashboard
```

---

### 5. `just dashboard-logs`

**Purpose:** View dashboard logs in real-time

**What it does:**
- Checks if log file exists
- Runs `tail -f` on the log file
- Press Ctrl+C to exit

**Output:**
```
📋 Dashboard Logs (Ctrl+C to exit)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345]
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

---

## Dashboard Architecture

### Backend (FastAPI)
- **Location:** `editor/backend/main.py`
- **Port:** 8000
- **AI Integration:** Claude Code with MCP protocol via `claude_daemon` (no direct Anthropic API)
- **Features:**
  - Config canvas viewer
  - Site builder interface
  - API documentation (auto-generated)
  - Schema.org catalog exposure
  - Config validation endpoints
  - Claude Code daemon for AI-powered config generation

### Frontend (Static HTML/JS)
- **Location:** `editor/frontend/`
- **Files:**
  - `config-canvas.html` - Main config visualization interface
  - `site-builder.html` - Site builder interface
  - `app.js` - Application logic
  - `styles.css` - Styling

### Process Management
- **PID File:** `/tmp/astroforge_dashboard.pid`
- **Log File:** `/tmp/astroforge_dashboard.log`
- **Port:** 8000 (HTTP)

---

## Usage Workflows

### Standard Workflow

```bash
# 1. Start dashboard
just start-dashboard

# 2. Open in browser
# Visit http://localhost:8000

# 3. Check status anytime
just dashboard-status

# 4. View logs if needed
just dashboard-logs

# 5. Stop when done
just stop-dashboard
```

**Note:** The dashboard uses Claude Code with MCP protocol for AI features via the `claude_daemon`.

### Development Workflow

```bash
# Start dashboard
just start-dashboard

# Make changes to code...

# Restart to apply changes (backend has auto-reload)
just restart-dashboard

# Or just let it auto-reload
# FastAPI --reload flag automatically detects changes
```

### Troubleshooting Workflow

```bash
# Check if running
just dashboard-status

# View recent logs
tail -20 /tmp/astroforge_dashboard.log

# View live logs
just dashboard-logs

# Force restart
just stop-dashboard
just start-dashboard
```

---

## File Locations

| Purpose | Path | Created By | Cleaned By |
|---------|------|------------|------------|
| Process ID | `/tmp/astroforge_dashboard.pid` | `start-dashboard` | `stop-dashboard` |
| Logs | `/tmp/astroforge_dashboard.log` | `start-dashboard` | `stop-dashboard` |
| Python cache | `editor/backend/__pycache__/` | Python runtime | `stop-dashboard` |

---

## Error Handling

### Dashboard Already Running

**Error:**
```
⚠️  Dashboard is already running (PID: 12345)
   URL: http://localhost:8000

To stop it first, run: just stop-dashboard
```

**Solution:**
```bash
# Option 1: Stop existing instance
just stop-dashboard
just start-dashboard

# Option 2: Use restart
just restart-dashboard
```

---

### Port 8000 Already in Use

**Error:**
```
❌ Dashboard failed to start!

Check logs for errors:
  tail -20 /tmp/astroforge_dashboard.log
```

**In logs:**
```
ERROR: [Errno 48] Address already in use
```

**Solution:**
```bash
# Find process using port 8000
lsof -ti :8000

# Kill it
kill $(lsof -ti :8000)

# Then start dashboard
just start-dashboard
```

---

## Integration with Strategic Pivot

These dashboard commands directly support the strategic pivot to **Website Model Creation & Management**:

1. **Visualization First:** Dashboard is now the primary interface (not HTML output)
2. **AI Integration:** Uses Claude Code daemon for AI-powered config creation
3. **Real-time Feedback:** Auto-reload enables rapid iteration
4. **Zero Configuration:** Simple start/stop commands with automatic setup

See: `ADR-009-STRATEGIC-PIVOT-CONFIG-MODELS-FIRST.md`

---

## Technical Details

### Startup Process

```
1. Check for existing instance
   ├─ PID file exists?
   │  ├─ Process alive? → Error: Already running
   │  └─ Process dead → Clean up stale PID file
   └─ No PID file → Continue

2. Start FastAPI backend
   ├─ Command: poetry run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ├─ Run in background (nohup)
   ├─ Redirect output to /tmp/astroforge_dashboard.log
   └─ Save PID to /tmp/astroforge_dashboard.pid
   ├─ Backend starts claude_daemon for AI features (MCP protocol)
   └─ No API keys needed - uses Claude Code integration

3. Wait 2 seconds for startup

4. Health check
   ├─ curl http://localhost:8000/health
   ├─ Success → Display URLs and instructions
   └─ Failure → Display error and cleanup
```

### Shutdown Process

```
1. Check PID file exists
   └─ If not → Display warning and run cleanup

2. Read PID from file

3. Check if process is running
   └─ If not → Display warning

4. Send SIGTERM (graceful shutdown)

5. Wait 1 second

6. Check if process still running
   ├─ Yes → Send SIGKILL (force stop)
   └─ No → Continue

7. Run cleanup
   ├─ Delete PID file
   ├─ Delete log file
   └─ Clean Python cache (__pycache__, .pyc)

8. Display success message
```

---

## Related Documentation

- **Strategic Pivot:** `ADR-009-STRATEGIC-PIVOT-CONFIG-MODELS-FIRST.md`
- **Visualization Requirements:** `VISUALIZATION-REQUIREMENTS.md`
- **MCP Automation:** `MCP-AUTOMATION-COMPLETE-2026-01-29.md`

---

## Next Steps

### Immediate (Ready to Use)
- ✅ Dashboard commands implemented
- ✅ Process management (start/stop/restart)
- ✅ Status monitoring
- ✅ Log viewing
- ✅ Cleanup automation

### Short-term (Enhancements)
- [ ] Add `just dashboard-open` to open browser automatically
- [ ] Add `just dashboard-health` for detailed health check
- [ ] Add `just dashboard-metrics` to show usage statistics
- [ ] Add environment variable validation for other required vars

### Medium-term (Future)
- [ ] Support multiple dashboard instances on different ports
- [ ] Add dashboard configuration file (.dashboardrc)
- [ ] Integrate with systemd for production deployment
- [ ] Add dashboard update/upgrade commands

---

**Implementation Status:** ✅ COMPLETE
**Commands Added:** 5 (start, stop, restart, status, logs)
**Files Managed:** 2 (PID, logs) + Python cache
**Error Handling:** Comprehensive (API key, port conflicts, stale PIDs)

---

*Last updated: 2026-01-29*
*Implementation time: Single session*
*Lines of code added: ~200 (justfile dashboard section)*
