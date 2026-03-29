#!/usr/bin/env python3
"""
skill.py — Iterative Prompt Refinement Engine (Python)
=======================================================

Chain multiple LLMs to collaboratively refine any prompt until it's perfect.
More powerful than skill.sh: side-by-side comparison, session management, markdown export.

Usage:
    python skill.py "your prompt" [OPTIONS]
    python skill.py --load sessions/2024-01-15-09-32.json
    python skill.py "your prompt" --compare
    python skill.py "your prompt" --export output.md

Requires: pip install anthropic openai google-generativeai rich
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional


# ─── Optional rich for beautiful output ──────────────────────────────────────
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
    from rich.syntax import Syntax
    from rich.table import Table
    from rich.text import Text
    RICH = True
    console = Console()
except ImportError:
    RICH = False
    console = None  # type: ignore


VERSION = "1.0.0"
SESSION_DIR = Path("sessions")

REFINE_SYSTEM = """You are an expert prompt engineer. Your job is to take a prompt and improve it significantly.
Make it:
- More specific and detailed
- Well-structured with clear sections if needed
- Include edge cases and error handling where relevant
- Add context that will help the LLM produce better output
- Remove ambiguity
- Keep it concise — no fluff, every word earns its place

Output ONLY the improved prompt. No preamble, no explanation, no meta-commentary."""


# ─── Output helpers ───────────────────────────────────────────────────────────

def print_rich(msg: str, style: str = "") -> None:
    if RICH:
        console.print(msg, style=style)  # type: ignore
    else:
        print(msg)


def print_header() -> None:
    if RICH:
        console.print()  # type: ignore
        console.print(Panel(
            f"[bold purple]⚡ skill.py v{VERSION}[/bold purple]\n"
            "[dim]Iterative Prompt Refinement Engine[/dim]",
            border_style="purple",
            padding=(0, 2),
        ))
        console.print()  # type: ignore
    else:
        print(f"\n{'─'*60}")
        print(f"  ⚡ skill.py v{VERSION} — Iterative Prompt Refinement")
        print(f"{'─'*60}\n")


def ok(msg: str) -> None:
    if RICH:
        console.print(f"[green]✓[/green]  {msg}")  # type: ignore
    else:
        print(f"✓  {msg}")


def info(msg: str) -> None:
    if RICH:
        console.print(f"[cyan]ℹ[/cyan]  {msg}")  # type: ignore
    else:
        print(f"ℹ  {msg}")


def warn(msg: str) -> None:
    if RICH:
        console.print(f"[yellow]⚠[/yellow]  {msg}")  # type: ignore
    else:
        print(f"⚠  {msg}", file=sys.stderr)


def error(msg: str) -> None:
    if RICH:
        console.print(f"[red]✗[/red]  {msg}")  # type: ignore
    else:
        print(f"✗  {msg}", file=sys.stderr)


# ─── Model Clients ────────────────────────────────────────────────────────────

class ModelRouter:
    """Routes prompts to the correct LLM based on model name."""

    def __init__(self) -> None:
        self._anthropic = None
        self._openai    = None
        self._gemini    = None

    def _get_anthropic(self):
        if self._anthropic is None:
            try:
                import anthropic
                self._anthropic = anthropic.Anthropic(
                    api_key=os.environ["ANTHROPIC_API_KEY"]
                )
            except ImportError:
                raise RuntimeError("Install anthropic: pip install anthropic")
            except KeyError:
                raise RuntimeError("Set ANTHROPIC_API_KEY environment variable")
        return self._anthropic

    def _get_openai(self):
        if self._openai is None:
            try:
                from openai import OpenAI
                self._openai = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
            except ImportError:
                raise RuntimeError("Install openai: pip install openai")
            except KeyError:
                raise RuntimeError("Set OPENAI_API_KEY environment variable")
        return self._openai

    def _get_gemini(self):
        if self._gemini is None:
            try:
                import google.generativeai as genai
                genai.configure(api_key=os.environ["GEMINI_API_KEY"])
                self._gemini = genai.GenerativeModel("gemini-pro")
            except ImportError:
                raise RuntimeError("Install google-generativeai: pip install google-generativeai")
            except KeyError:
                raise RuntimeError("Set GEMINI_API_KEY environment variable")
        return self._gemini

    def call(self, model: str, prompt: str) -> str:
        """Call the specified model and return the refined prompt."""
        model = model.strip().lower()

        if model == "claude":
            return self._call_claude(prompt)
        elif model in ("gpt4", "gpt-4"):
            return self._call_openai(prompt, "gpt-4o")
        elif model in ("gpt3", "gpt3.5", "gpt-3.5"):
            return self._call_openai(prompt, "gpt-3.5-turbo")
        elif model == "gemini":
            return self._call_gemini(prompt)
        else:
            raise ValueError(f"Unknown model: {model}. Supported: claude, gpt4, gpt3, gemini")

    def _call_claude(self, prompt: str) -> str:
        client = self._get_anthropic()
        message = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2048,
            system=REFINE_SYSTEM,
            messages=[{"role": "user", "content": f"Refine this prompt:\n\n{prompt}"}],
        )
        return message.content[0].text

    def _call_openai(self, prompt: str, model: str) -> str:
        client = self._get_openai()
        response = client.chat.completions.create(
            model=model,
            max_tokens=2048,
            messages=[
                {"role": "system", "content": REFINE_SYSTEM},
                {"role": "user", "content": f"Refine this prompt:\n\n{prompt}"},
            ],
        )
        return response.choices[0].message.content or ""

    def _call_gemini(self, prompt: str) -> str:
        model = self._get_gemini()
        full_prompt = f"{REFINE_SYSTEM}\n\nRefine this prompt:\n\n{prompt}"
        response = model.generate_content(full_prompt)
        return response.text

    @staticmethod
    def display_name(model: str) -> str:
        mapping = {
            "claude": "Claude 3.5 Sonnet (Anthropic)",
            "gpt4":   "GPT-4o (OpenAI)",
            "gpt3":   "GPT-3.5-turbo (OpenAI)",
            "gemini": "Gemini Pro (Google)",
        }
        return mapping.get(model.lower(), model)

    @staticmethod
    def icon(model: str) -> str:
        icons = {"claude": "⚡", "gpt4": "✦", "gpt3": "◆", "gemini": "◈"}
        return icons.get(model.lower(), "•")


# ─── Session ──────────────────────────────────────────────────────────────────

class Session:
    """Saves and loads refinement sessions as JSON."""

    def __init__(
        self,
        original_prompt: str,
        models: str,
        iterations: int,
    ) -> None:
        self.version         = VERSION
        self.timestamp       = datetime.now().isoformat()
        self.models          = models
        self.iterations      = iterations
        self.original_prompt = original_prompt
        self.passes: list[dict] = []
        self.final_output    = ""

    def add_pass(self, pass_num: int, model: str, output: str, elapsed: float) -> None:
        self.passes.append({
            "pass": pass_num,
            "model": model,
            "output": output,
            "elapsed_sec": round(elapsed, 2),
        })
        self.final_output = output

    def save(self) -> Path:
        SESSION_DIR.mkdir(exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
        file = SESSION_DIR / f"{ts}.json"
        with open(file, "w") as f:
            json.dump(self.__dict__, f, indent=2)
        return file

    @classmethod
    def load(cls, path: str | Path) -> "Session":
        with open(path) as f:
            data = json.load(f)
        session = cls(
            original_prompt=data["original_prompt"],
            models=data["models"],
            iterations=data["iterations"],
        )
        session.timestamp    = data.get("timestamp", "")
        session.passes       = data.get("passes", [])
        session.final_output = data.get("final_output", "")
        return session

    def to_markdown(self) -> str:
        lines = [
            f"# skill.sh Refinement Session",
            f"",
            f"**Date:** {self.timestamp}",
            f"**Models:** {self.models}",
            f"**Iterations:** {self.iterations}",
            f"",
            f"## Original Prompt",
            f"",
            f"```",
            self.original_prompt,
            f"```",
            f"",
        ]
        for p in self.passes:
            lines += [
                f"## Pass {p['pass']} — {ModelRouter.display_name(p['model'])} ({p.get('elapsed_sec', '?')}s)",
                f"",
                p["output"],
                f"",
                f"---",
                f"",
            ]
        lines += [
            f"## ✅ Final Output",
            f"",
            self.final_output,
        ]
        return "\n".join(lines)


# ─── Refiner ──────────────────────────────────────────────────────────────────

class Refiner:
    """Core refinement engine."""

    def __init__(
        self,
        models: str,
        iterations: int,
        verbose: bool = False,
    ) -> None:
        self.models_str = models
        self.iterations = iterations
        self.verbose    = verbose
        self.router     = ModelRouter()
        self.chain      = self._build_chain()

    def _build_chain(self) -> list[str]:
        base = [m.strip() for m in self.models_str.split(",") if m.strip()]
        if not base:
            raise ValueError("No models specified")
        return [base[i % len(base)] for i in range(self.iterations)]

    def run(self, prompt: str) -> Session:
        session = Session(
            original_prompt=prompt,
            models=self.models_str,
            iterations=self.iterations,
        )

        current = prompt
        total   = len(self.chain)

        for i, model in enumerate(self.chain):
            pass_num = i + 1
            display  = ModelRouter.display_name(model)
            icon     = ModelRouter.icon(model)

            # Progress indicator
            if RICH:
                with Progress(
                    SpinnerColumn(),
                    TextColumn(f"[bold blue]Pass {pass_num}/{total}[/bold blue] {icon} {display}"),
                    TimeElapsedColumn(),
                    transient=True,
                ) as progress:
                    task = progress.add_task("", total=None)
                    t0 = time.time()
                    try:
                        refined = self.router.call(model, current)
                    except Exception as exc:
                        warn(f"Pass {pass_num} failed: {exc}. Keeping previous output.")
                        refined = current
                    elapsed = time.time() - t0
            else:
                print(f"Pass {pass_num}/{total} {icon} {display} — refining...")
                t0 = time.time()
                try:
                    refined = self.router.call(model, current)
                except Exception as exc:
                    warn(f"Pass {pass_num} failed: {exc}. Keeping previous output.")
                    refined = current
                elapsed = time.time() - t0

            if not refined.strip():
                warn(f"Pass {pass_num} returned empty. Keeping previous.")
                refined = current

            session.add_pass(pass_num, model, refined, elapsed)
            ok(f"Pass {pass_num}/{total} — {display} ({elapsed:.1f}s)")

            if self.verbose:
                self._print_pass_output(pass_num, refined)

            current = refined

        return session

    def _print_pass_output(self, pass_num: int, output: str) -> None:
        if RICH:
            console.print()  # type: ignore
            console.print(Panel(  # type: ignore
                output,
                title=f"[dim]Pass {pass_num} output[/dim]",
                border_style="dim",
                padding=(1, 2),
            ))
        else:
            print(f"\n{'─'*50}")
            print(f"Pass {pass_num} output:")
            print('─'*50)
            print(output)
            print()


# ─── Side-by-side comparison ─────────────────────────────────────────────────

def compare_outputs(session: Session) -> None:
    """Print all passes in a comparison table."""
    if RICH:
        table = Table(
            title="Refinement Comparison",
            show_header=True,
            header_style="bold purple",
            border_style="dim",
            expand=True,
        )
        table.add_column("Pass", style="cyan", width=8)
        table.add_column("Model", style="blue", width=20)
        table.add_column("Output", style="white")

        for p in session.passes:
            table.add_row(
                str(p["pass"]),
                ModelRouter.display_name(p["model"]),
                p["output"][:400] + ("..." if len(p["output"]) > 400 else ""),
            )

        console.print(table)  # type: ignore
    else:
        for p in session.passes:
            print(f"\n{'='*60}")
            print(f"Pass {p['pass']} — {ModelRouter.display_name(p['model'])}")
            print('='*60)
            print(p["output"])


# ─── Export ───────────────────────────────────────────────────────────────────

def export_markdown(session: Session, path: str) -> None:
    content = session.to_markdown()
    with open(path, "w") as f:
        f.write(content)
    ok(f"Exported to {path}")


# ─── Argument Parsing ─────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="skill.py",
        description="Iterative Prompt Refinement Engine — chain multiple LLMs to perfect any prompt.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python skill.py "build a trading strategy" --iterations 3
  python skill.py "write a REST API" --models claude,gpt4,gemini --verbose
  python skill.py "my prompt" --compare
  python skill.py "my prompt" --export output.md
  python skill.py --load sessions/2024-01-15-09-32.json
        """,
    )

    parser.add_argument(
        "prompt",
        nargs="?",
        default=None,
        help="The prompt to refine",
    )
    parser.add_argument(
        "--iterations", "-i",
        type=int,
        default=3,
        help="Number of refinement passes (default: 3)",
    )
    parser.add_argument(
        "--models", "-m",
        default="claude,gpt4",
        help="Comma-separated models: claude,gpt4,gemini,gpt3 (default: claude,gpt4)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show all intermediate pass outputs",
    )
    parser.add_argument(
        "--compare",
        action="store_true",
        help="Show side-by-side comparison of all passes",
    )
    parser.add_argument(
        "--export",
        metavar="FILE",
        help="Export session to markdown file",
    )
    parser.add_argument(
        "--load",
        metavar="SESSION_FILE",
        help="Load and display a saved session",
    )
    parser.add_argument(
        "--output", "-o",
        metavar="FILE",
        help="Save final output to text file",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"skill.py {VERSION}",
    )

    return parser.parse_args()


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    args = parse_args()

    # Load .env if present
    env_file = Path(".env")
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, _, v = line.partition("=")
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

    # ── Load existing session ──────────────────────────────
    if args.load:
        session = Session.load(args.load)
        print_header()
        info(f"Loaded session from {args.load}")
        info(f"Original: {session.original_prompt[:80]}...")
        info(f"Passes: {len(session.passes)}")
        print()

        if args.compare:
            compare_outputs(session)
        else:
            print_rich("\n[bold green]Final Output:[/bold green]" if RICH else "\nFinal Output:")
            print(session.final_output)

        if args.export:
            export_markdown(session, args.export)

        return

    # ── Require prompt for new refinement ─────────────────
    if not args.prompt:
        error("No prompt provided. Use: python skill.py \"your prompt\"")
        sys.exit(1)

    print_header()
    info(f"Prompt: [bold]{args.prompt}[/bold]" if RICH else f"Prompt: {args.prompt}")
    info(f"Models: [cyan]{args.models}[/cyan]" if RICH else f"Models: {args.models}")
    info(f"Iterations: [cyan]{args.iterations}[/cyan]" if RICH else f"Iterations: {args.iterations}")
    print()

    # ── Build pipeline display ─────────────────────────────
    models_list = [m.strip() for m in args.models.split(",")]
    pipeline = " → ".join(
        f"{ModelRouter.icon(m)} {m}" for m in models_list
    )
    if RICH:
        console.print(f"[dim]Pipeline:[/dim] [purple]{pipeline}[/purple]")  # type: ignore
        console.print()  # type: ignore
    else:
        print(f"Pipeline: {pipeline}\n")

    # ── Run refinement ─────────────────────────────────────
    refiner = Refiner(
        models=args.models,
        iterations=args.iterations,
        verbose=args.verbose,
    )

    try:
        session = refiner.run(args.prompt)
    except KeyboardInterrupt:
        warn("\nInterrupted by user.")
        sys.exit(1)
    except Exception as exc:
        error(f"Refinement failed: {exc}")
        sys.exit(1)

    # ── Output ────────────────────────────────────────────
    print()
    if RICH:
        console.print("─" * 60, style="purple")  # type: ignore
        console.print("[bold green]✓ Refinement complete[/bold green]")  # type: ignore
        console.print("─" * 60, style="purple")  # type: ignore
        console.print()
        console.print(Panel(  # type: ignore
            session.final_output,
            title="[bold]Final Output[/bold]",
            border_style="green",
            padding=(1, 2),
        ))
    else:
        print("=" * 60)
        print("✓ Refinement complete")
        print("=" * 60)
        print()
        print(session.final_output)

    # ── Compare ───────────────────────────────────────────
    if args.compare:
        print()
        compare_outputs(session)

    # ── Save session ──────────────────────────────────────
    session_file = session.save()
    ok(f"Session saved → {session_file}")

    # ── Save output file ──────────────────────────────────
    if args.output:
        with open(args.output, "w") as f:
            f.write(session.final_output)
        ok(f"Output saved → {args.output}")

    # ── Export markdown ───────────────────────────────────
    if args.export:
        export_markdown(session, args.export)

    print()
    if RICH:
        console.print(f"[dim]Load this session: python skill.py --load {session_file}[/dim]")  # type: ignore
        console.print(f"[dim]Compare passes: python skill.py --load {session_file} --compare[/dim]")  # type: ignore
    else:
        print(f"Load session: python skill.py --load {session_file}")
        print(f"Compare:      python skill.py --load {session_file} --compare")


if __name__ == "__main__":
    main()
