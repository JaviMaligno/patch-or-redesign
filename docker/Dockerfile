# Agent and evaluation image. CLI versions pinned to the host's (2026-12-13);
# keep in step with harness.config.CLAUDE_CLI / CODEX_CLI.
FROM node:24.18.1-bookworm
RUN apt-get update \
 && apt-get install -y --no-install-recommends git python3 python3-pytest ripgrep \
 && rm -rf /var/lib/apt/lists/*
RUN npm i -g @anthropic-ai/claude-code@2.1.346 @openai/codex@0.177.1
LABEL por.claude-code=2.1.346 por.codex=0.177.1
USER node
RUN git config --global user.email agent@local && git config --global user.name agent
WORKDIR /work/ws
