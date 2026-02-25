"""Claude Code Headless - Proper headless execution using -p flag."""

import logging
import shutil
import subprocess  # nosec B404 # Subprocess is required for headless Claude execution; path validated via shutil.which()

logger = logging.getLogger("uvicorn")


class ClaudeDaemon:
    """Claude Code headless executor using -p flag for non-interactive execution."""

    def __init__(self):
        self.ready = False

    def start(self):
        """Initialize the daemon (mark as ready)."""
        logger.info("🚀 Claude Code headless executor ready")
        self.ready = True
        logger.info("✅ Claude Code is ONLINE!")
        return True

    def generate_config(self, prompt: str, timeout: int = 180) -> str:
        """Execute Claude Code in headless mode with -p flag.

        Args:
            prompt: The generation prompt
            timeout: Max seconds to wait for response

        Returns:
            Generated YAML config
        """
        if not self.ready:
            raise RuntimeError("Claude executor is not ready")

        try:
            logger.info("📤 Executing Claude Code headlessly with -p flag...")

            # Get project root (two levels up from this file)
            from pathlib import Path

            project_root = Path(__file__).parent.parent.parent

            # Find claude executable with full path for security
            claude_path = shutil.which("claude")
            if not claude_path:
                raise FileNotFoundError("claude executable not found in PATH")

            # Execute Claude in headless mode with -p flag
            # CRITICAL: Run from project root so it picks up MCP server config
            # Use --output-format text for plain output
            result = subprocess.run(  # nosec B603 # Path validated via shutil.which(); prompt is user-controlled input for AI generation
                [claude_path, "-p", prompt, "--output-format", "text", "--allowedTools", "all"],
                capture_output=True,
                timeout=timeout,
                text=True,
                cwd=str(project_root),  # Run from project root to use MCP config
                check=False,  # Explicitly handle errors
            )

            if result.returncode != 0:
                logger.error(f"Claude failed with code {result.returncode}: {result.stderr}")
                raise RuntimeError(f"Claude failed: {result.stderr[:200]}")

            response = result.stdout.strip()
            logger.info(f"📥 Got response ({len(response)} chars)")

            if not response or len(response) < 50:
                raise RuntimeError(
                    f"Claude returned empty or too short output ({len(response)} chars)"
                )

            return response

        except subprocess.TimeoutExpired:
            raise TimeoutError(f"Claude execution timed out after {timeout}s")
        except Exception as e:
            logger.error(f"Claude execution error: {e}")
            raise RuntimeError(f"Claude execution failed: {e}")

    def stop(self):
        """Stop the daemon (cleanup)."""
        logger.info("🛑 Stopping Claude Code executor...")
        self.ready = False
        logger.info("✅ Claude Code executor stopped")

    def is_ready(self) -> bool:
        """Check if daemon is ready to accept requests."""
        return self.ready


# Global daemon instance
claude_daemon = ClaudeDaemon()
