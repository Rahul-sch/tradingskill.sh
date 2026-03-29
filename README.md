# skill.sh — Iterative Prompt Refinement Engine

> Turn any rough idea into a perfect prompt. Chain multiple LLMs to collaboratively refine your output until it's flawless.

![skill.sh demo](assets/demo.gif)

---

## What is skill.sh?

Most people use LLMs like a search engine — one shot, one answer. **skill.sh** treats LLMs like a team of experts. Your prompt passes through multiple AI models in sequence, each one refining, sharpening, and improving the last output. The result? Prompts so good they feel like they were written by someone who's been doing this for years.

```
You → [Claude] → [GPT-4] → [Gemini] → ✨ Perfect Prompt
```

---

## Quick Start

```bash
# 1. Clone & install
git clone https://github.com/Rahul-sch/tradingskill.sh.git && cd tradingskill.sh

# 2. Set your API keys
export ANTHROPIC_API_KEY="sk-ant-..."
export OPENAI_API_KEY="sk-..."
export GEMINI_API_KEY="..."

# 3. Run it
./skill.sh "write a trading bot that buys low and sells high" --iterations 3 --models claude,gpt4,gemini
```

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    skill.sh / skill.py               │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Input Prompt                                       │
│       │                                             │
│       ▼                                             │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐         │
│  │ Pass 1  │───▶│ Pass 2  │───▶│ Pass 3  │         │
│  │ Claude  │    │  GPT-4  │    │ Gemini  │         │
│  └─────────┘    └─────────┘    └─────────┘         │
│       │              │               │              │
│       ▼              ▼               ▼              │
│  [version 1]    [version 2]    [final output]       │
│                                                     │
│  Session saved → sessions/YYYY-MM-DD-HH-MM.json    │
└─────────────────────────────────────────────────────┘
```

---

## Usage

### Shell Script (skill.sh)

```bash
./skill.sh "your prompt" [OPTIONS]

Options:
  --iterations N       Number of refinement passes (default: 3)
  --models LIST        Comma-separated models: claude,gpt4,gemini (default: claude,gpt4)
  --output FILE        Save final output to file
  --verbose            Show all intermediate passes
  --help               Show this help message
```

### Python Engine (skill.py)

```bash
python skill.py "your prompt" --iterations 3 --models claude,gpt4,gemini

# Load a saved session
python skill.py --load sessions/2024-01-01-12-00.json

# Compare outputs side by side
python skill.py "your prompt" --compare

# Export to markdown
python skill.py "your prompt" --export output.md
```

---

## Use Cases

| Domain | Example Prompt | What skill.sh Does |
|--------|---------------|-------------------|
| 🚀 **Trading** | "Build a momentum trading strategy" | Adds risk parameters, backtesting specs, edge cases |
| 💻 **Coding** | "Write a REST API in Python" | Adds error handling, auth, tests, documentation |
| ✍️ **Writing** | "Write a blog post about AI" | Refines structure, tone, SEO, hooks, CTAs |
| 🔬 **Research** | "Summarize machine learning papers" | Adds methodology, citations, analysis depth |
| 🎨 **Design** | "Create a landing page" | Adds UX considerations, accessibility, conversion |

---

## Models Supported

| Model | Provider | Best For |
|-------|----------|----------|
| `claude` | Anthropic | Nuanced reasoning, long context |
| `gpt4` | OpenAI | Code, structured output |
| `gemini` | Google | Research, multimodal |
| `gpt3.5` | OpenAI | Fast iterations, budget mode |

---

## Environment Setup

```bash
# Create a .env file
cat > .env << EOF
ANTHROPIC_API_KEY=sk-ant-your-key-here
OPENAI_API_KEY=sk-your-key-here
GEMINI_API_KEY=your-gemini-key-here
DEFAULT_MODELS=claude,gpt4
DEFAULT_ITERATIONS=3
EOF
```

---

## Examples

### Trading Strategy Refinement

```bash
./skill.sh "Create a trading strategy for Bitcoin" \
  --iterations 4 \
  --models claude,gpt4,gemini,claude \
  --verbose
```

**Pass 1 (Claude):** Adds risk management framework
**Pass 2 (GPT-4):** Adds technical indicators and entry/exit rules  
**Pass 3 (Gemini):** Adds backtesting methodology and edge cases
**Pass 4 (Claude):** Final polish, coherence check, formatting

### Code Generation

```bash
./skill.sh "Write a Python web scraper" \
  --iterations 2 \
  --models gpt4,claude
```

---

## Contributing

We welcome contributions! Here's how:

1. Fork the repo
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Make your changes
4. Add tests if applicable
5. Submit a PR with a clear description

### What we're looking for:
- New model integrations (Llama, Mistral, Cohere)
- Better refinement prompts
- UI improvements
- Performance optimizations
- Bug fixes

---

## Roadmap

- [ ] Web UI (Next.js)
- [ ] API server mode (`skill.sh serve`)
- [ ] Team collaboration features
- [ ] Prompt marketplace
- [ ] Fine-tuning integration
- [ ] VS Code extension

---

## License

MIT — build whatever you want.

---

<p align="center">
  Made with ☕ and too many API calls<br>
  <a href="https://skill.sh">skill.sh</a> · <a href="https://twitter.com/skillsh">Twitter</a> · <a href="https://discord.gg/skillsh">Discord</a>
</p>
