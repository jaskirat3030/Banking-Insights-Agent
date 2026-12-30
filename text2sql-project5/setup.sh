#!/usr/bin/env bash
# One-step setup: creates venv, installs requirements.txt, copies .env.example to .env if .env is missing.
set -euo pipefail
cd "$(dirname "$0")"

python3 -m venv venv
# shellcheck disable=SC1091
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example. Put your real OpenAI key in .env (and openai_key.txt) before running."
else
  echo ".env already exists; left unchanged."
fi

echo "Setup done. Start the app with:  source venv/bin/activate && python src/main.py"
