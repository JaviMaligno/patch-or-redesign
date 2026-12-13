from pathlib import Path

IMAGE = "por-cli"
CLAUDE_CLI, CODEX_CLI = "2.1.346", "0.177.1"
# Same agents and effort as the agent-abstractions studies, for comparability.
MODELS = {"claude": "claude-sonnet-5-5", "codex": "gpt-6-luna"}
EFFORT = "medium"
WALL_LIMIT_S = 15 * 60
TURN_LIMIT = 40
import os
RUNS = Path(os.environ.get("POR_RUNS", Path.home() / "Documents" / "experiment-data" / "patch-or-redesign" / "runs"))
CLAUDE_TOKEN_FILE = Path.home() / ".aa-claude-token"
CODEX_AUTH = Path.home() / ".codex" / "auth.json"
ARMS = ("patch", "stepback", "fresh", "continue", "clean", "allatonce")
MAX_INFRA_ATTEMPTS = 3
