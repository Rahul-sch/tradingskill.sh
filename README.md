# ⚡ skill.sh — Iterative Prompt Refinement Engine

> **Turn any rough idea into a perfect prompt.** Chain Claude, GPT-4, and Gemini to collaboratively refine your output through multiple passes — like having a team of AI experts who never stop improving.

![Version](https://img.shields.io/badge/version-1.0.0-purple)
![License](https://img.shields.io/badge/license-MIT-green)
![Models](https://img.shields.io/badge/models-Claude%20%7C%20GPT--4%20%7C%20Gemini-blue)

---

## Demo

![skill.sh demo](assets/demo.gif)

```
$ ./skill.sh "build a momentum trading strategy" --iterations 3 --models claude,gpt4,gemini

──────────────────────────────────────────────────────────
  ⚡ skill.sh v1.0.0 — Iterative Prompt Refinement
──────────────────────────────────────────────────────────

ℹ  Prompt: build a momentum trading strategy
ℹ  Models: claude,gpt4,gemini
ℹ  Iterations: 3

Pipeline: ⚡ claude → ✦ gpt4 → ◈ gemini

Pass 1/3 ⚡ Claude (Anthropic) — refining...
✓  Pass 1/3 complete (2.1s)
Pass 2/3 ✦ GPT-4o (OpenAI) — refining...
✓  Pass 2/3 complete (1.8s)
Pass 3/3 ◈ Gemini Pro (Google) — refining...
✓  Pass 3/3 complete (1.7s)

══════════════════════════════════════════════════════════
 ✓ Refinement complete — 3 passes
══════════════════════════════════════════════════════════

Design a systematic momentum trading strategy for [ASSET] with the
following complete specification:

STRATEGY OVERVIEW:
- Type: Trend-following momentum strategy
- Timeframe: 4-hour primary, daily confirmation
...

✓  Session saved → sessions/2024-01-15-09-32-44.json
```

---

## Quick Start

```bash
# 1. Clone
git clone https://github.com/Rahul-sch/tradingskill.sh.git
cd tradingskill.sh

# 2. Set API keys
export ANTHROPIC_API_KEY="sk-ant-..."
export OPENAI_API_KEY="sk-..."

# 3. Run
./skill.sh "your rough prompt here" --iterations 3
```

That's it. Three commands and you're refining prompts with world-class AI.

---

## What It Does

Most people use LLMs like a search engine — one shot, one answer. **skill.sh** treats LLMs like a **collaborative team of experts**:

```
Your rough idea
     │
     ▼
┌─────────┐    ┌─────────┐    ┌─────────┐
│  Pass 1 │───▶│  Pass 2 │───▶│  Pass 3 │
│ Claude  │    │  GPT-4  │    │ Gemini  │
│ adds    │    │ adds    │    │ adds    │
│ context │    │structure│    │ depth   │
└─────────┘    └─────────┘    └─────────┘
     │              │               │
     ▼              ▼               ▼
  v1 saved       v2 saved    ✅ Final output
```

**Each model builds on the last.** Claude's nuanced reasoning → GPT-4's structured output → Gemini's research depth = a prompt that would take a human expert hours to write manually.

---

## Architecture

```
tradingskill.sh/
├── skill.sh          ← Shell script engine (zero dependencies)
├── skill.py          ← Python engine (rich output, sessions, export)
├── requirements.txt  ← Python deps
├── index.html        ← Landing page
├── sessions/         ← Auto-saved JSON sessions
│   └── YYYY-MM-DD-HH-MM-SS.json
└── examples/
    ├── trading-strategy.md
    └── code-generation.md

API Flow:
  skill.sh/skill.py
       │
       ├──[claude]──▶ https://api.anthropic.com/v1/messages
       ├──[gpt4]────▶ https://api.openai.com/v1/chat/completions
       └──[gemini]──▶ https://generativelanguage.googleapis.com/
```

---

## Installation

### Shell script (no dependencies)

```bash
git clone https://github.com/Rahul-sch/tradingskill.sh.git
cd tradingskill.sh
chmod +x skill.sh

# Need: curl + jq
brew install jq  # macOS
apt-get install jq  # Linux
```

### Python engine (recommended)

```bash
git clone https://github.com/Rahul-sch/tradingskill.sh.git
cd tradingskill.sh
pip install -r requirements.txt
```

### Environment setup

```bash
# Option 1: Export directly
export ANTHROPIC_API_KEY="sk-ant-your-key"
export OPENAI_API_KEY="sk-your-key"
export GEMINI_API_KEY="your-gemini-key"

# Option 2: .env file (auto-loaded)
cat > .env << 'EOF'
ANTHROPIC_API_KEY=sk-ant-your-key-here
OPENAI_API_KEY=sk-your-key-here
GEMINI_API_KEY=your-gemini-key-here
DEFAULT_MODELS=claude,gpt4
DEFAULT_ITERATIONS=3
EOF
```

---

## Usage

### skill.sh — Shell Script

```bash
# Basic usage
./skill.sh "your prompt"

# Full options
./skill.sh "your prompt" \
  --iterations 4 \
  --models claude,gpt4,gemini \
  --verbose \
  --output result.txt

# Single model, many passes
./skill.sh "explain quantum entanglement simply" \
  --models claude \
  --iterations 5

# Show all intermediate versions
./skill.sh "write a cover letter" --verbose
```

**Options:**

| Flag | Default | Description |
|------|---------|-------------|
| `--iterations N` | `3` | Number of refinement passes |
| `--models LIST` | `claude,gpt4` | Comma-separated model list |
| `--output FILE` | — | Save final output to file |
| `--verbose` | off | Show all intermediate passes |
| `--no-color` | off | Disable colored output |

### skill.py — Python Engine

```bash
# Basic usage
python skill.py "your prompt"

# Compare all passes side by side
python skill.py "your prompt" --compare

# Export to markdown
python skill.py "your prompt" --export session.md

# Load a saved session
python skill.py --load sessions/2024-01-15-09-32.json

# Load + compare
python skill.py --load sessions/2024-01-15-09-32.json --compare

# Load + re-export
python skill.py --load sessions/2024-01-15-09-32.json --export report.md
```

---

## Models

| Model | Key | Provider | Best for |
|-------|-----|----------|----------|
| `claude` | `ANTHROPIC_API_KEY` | Anthropic | Nuanced reasoning, long context, writing |
| `gpt4` | `OPENAI_API_KEY` | OpenAI | Code, structured output, analysis |
| `gpt3` | `OPENAI_API_KEY` | OpenAI | Fast iterations, budget mode |
| `gemini` | `GEMINI_API_KEY` | Google | Research, factual depth, multimodal |

Mix and match freely:
```bash
./skill.sh "prompt" --models claude,gpt4,claude,gpt4  # alternating
./skill.sh "prompt" --models claude --iterations 5    # single model deep dive
./skill.sh "prompt" --models gpt4,gemini,claude       # custom order
```

---

## Use Cases

### 🚀 Trading Strategies
```bash
./skill.sh "Create a Bitcoin scalping strategy for 5-minute charts" \
  --iterations 4 --models claude,gpt4,gemini,claude
```
*Before:* A vague trading idea
*After:* Complete strategy with entry/exit rules, risk management, backtesting specs, market conditions

### 💻 Software Development
```bash
./skill.sh "Build a real-time chat application" \
  --models gpt4,claude --iterations 3
```
*Before:* Generic request
*After:* Detailed spec with tech stack, WebSocket architecture, auth, scaling considerations

### ✍️ Content Creation
```bash
./skill.sh "Write a blog post about AI replacing jobs" \
  --models claude,gpt4 --iterations 2
```
*Before:* A topic
*After:* Complete brief with hook, structure, key arguments, tone, SEO targets

### 🔬 Research & Analysis
```bash
./skill.sh "Summarize recent advances in protein folding" \
  --models gemini,claude --iterations 3
```
*Before:* Vague research request
*After:* Structured research brief with scope, methodology, key papers to reference

---

## Sessions

Every run is automatically saved:

```bash
sessions/
├── 2024-01-15-09-32-44.json   ← Full session with all passes
├── 2024-01-15-11-05-12.json
└── ...
```

Session format:
```json
{
  "version": "1.0.0",
  "timestamp": "2024-01-15T09:32:44",
  "models": "claude,gpt4,gemini",
  "iterations": 3,
  "original_prompt": "...",
  "final_output": "...",
  "passes": [
    { "pass": 1, "model": "claude", "output": "...", "elapsed_sec": 2.1 },
    { "pass": 2, "model": "gpt4",   "output": "...", "elapsed_sec": 1.8 },
    { "pass": 3, "model": "gemini", "output": "...", "elapsed_sec": 1.7 }
  ]
}
```

---

## Contributing

We love contributions! Here's how to get started:

```bash
# Fork and clone
git clone https://github.com/YOUR_USERNAME/tradingskill.sh.git
cd tradingskill.sh

# Create a branch
git checkout -b feat/your-feature

# Make changes, then test
./skill.sh "test prompt" --models claude  # test shell script
python skill.py "test prompt" --models gpt4  # test Python

# Submit a PR
git push origin feat/your-feature
```

### What we'd love help with:
- 🤖 New model integrations (Llama, Mistral, Cohere, Command R+)
- 🎨 Better refinement prompts for specific domains
- 🖥️ Web UI (Next.js or SvelteKit)
- 📊 Analytics and quality scoring
- 🧪 Test suite
- 📚 More examples and use cases

---

## Roadmap

- [x] Shell script engine (skill.sh)
- [x] Python engine (skill.py)
- [x] Claude, GPT-4, Gemini support
- [x] Session save/load
- [x] Markdown export
- [ ] Web UI
- [ ] `skill.sh serve` — API server mode
- [ ] VS Code extension
- [ ] Team workspaces
- [ ] Prompt marketplace
- [ ] Quality scoring (LLM-as-judge)
- [ ] Streaming output
- [ ] Custom system prompts per model

---

## FAQ

**Q: Do you store my prompts?**
No. Everything runs locally using your own API keys. Sessions are saved only to your local `sessions/` directory.

**Q: How much does it cost?**
skill.sh is free and open source. You pay only for the API calls you make to Anthropic/OpenAI/Google. A typical 3-pass refinement costs ~$0.01–0.05.

**Q: Can I use just one model?**
Yes! `./skill.sh "prompt" --models claude --iterations 5` will do 5 passes through Claude only.

**Q: What's the best model combo?**
For most use cases: `claude,gpt4,gemini` — each brings something different. For code: `gpt4,claude`. For writing: `claude,gpt4`.

---

## License

MIT — build whatever you want, ship it, make money with it.

---

<div align="center">
  <p>
    <strong>skill.sh</strong> — Stop writing prompts by hand.<br>
    <a href="https://skill.sh">skill.sh</a> ·
    <a href="https://github.com/Rahul-sch/tradingskill.sh">GitHub</a> ·
    <a href="https://twitter.com/skillsh">Twitter</a> ·
    <a href="https://discord.gg/skillsh">Discord</a>
  </p>
  <p>
    Made with ☕ and too many API calls.<br>
    If this saved you time, <a href="https://github.com/Rahul-sch/tradingskill.sh">⭐ star the repo</a>.
  </p>
</div>
