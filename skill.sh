#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────
# skill.sh — Iterative Prompt Refinement Engine
# Chain multiple LLMs to collaboratively refine any prompt
#
# Usage:
#   ./skill.sh "your prompt" [OPTIONS]
#
# Options:
#   --iterations N       Number of refinement passes (default: 3)
#   --models LIST        Models: claude,gpt4,gemini,gpt3 (default: claude,gpt4)
#   --output FILE        Save final output to file
#   --verbose            Show all intermediate passes
#   --no-color           Disable colored output
#   --help               Show this help
#
# Environment:
#   ANTHROPIC_API_KEY    Required for claude
#   OPENAI_API_KEY       Required for gpt4, gpt3
#   GEMINI_API_KEY       Required for gemini
#
# Examples:
#   ./skill.sh "build a momentum trading strategy" --iterations 3
#   ./skill.sh "write a REST API" --models claude,gpt4,gemini --verbose
#   ./skill.sh "explain ML" --models claude --iterations 5 --output result.txt
# ─────────────────────────────────────────────────────────

set -euo pipefail

# ── Version ──────────────────────────────────────────────
VERSION="1.0.0"

# ── Colors ───────────────────────────────────────────────
RESET='\033[0m'
BOLD='\033[1m'
DIM='\033[2m'
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'

# ── Defaults ─────────────────────────────────────────────
ITERATIONS=3
MODELS="claude,gpt4"
OUTPUT_FILE=""
VERBOSE=false
USE_COLOR=true
PROMPT=""
SESSION_DIR="sessions"

# ── Refinement System Prompt ──────────────────────────────
REFINE_SYSTEM="You are an expert prompt engineer. Your job is to take a prompt and improve it significantly.
Make it:
- More specific and detailed
- Well-structured with clear sections if needed
- Include edge cases and error handling where relevant
- Add context that will help the LLM produce better output
- Remove ambiguity
- Keep it concise — no fluff, every word earns its place

Output ONLY the improved prompt. No preamble, no explanation, no meta-commentary."

# ── Helpers ───────────────────────────────────────────────
log()   { [[ "$USE_COLOR" == true ]] && echo -e "$*${RESET}" || echo "$*"; }
info()  { log "${CYAN}ℹ${RESET}  $*"; }
ok()    { log "${GREEN}✓${RESET}  $*"; }
warn()  { log "${YELLOW}⚠${RESET}  $*"; }
error() { log "${RED}✗${RESET}  $*" >&2; }
bold()  { log "${BOLD}$*${RESET}"; }
dim()   { log "${DIM}$*${RESET}"; }

hr() {
  local char="${1:-─}"
  local cols="${2:-60}"
  printf '%*s\n' "$cols" '' | tr ' ' "$char"
}

header() {
  echo ""
  log "${PURPLE}$(hr '─' 60)${RESET}"
  log "${PURPLE}  ⚡ skill.sh v${VERSION} — Iterative Prompt Refinement${RESET}"
  log "${PURPLE}$(hr '─' 60)${RESET}"
  echo ""
}

usage() {
  cat <<EOF
${BOLD}skill.sh${RESET} — Iterative Prompt Refinement Engine v${VERSION}

${BOLD}USAGE${RESET}
  ./skill.sh "your prompt" [OPTIONS]

${BOLD}OPTIONS${RESET}
  --iterations N       Number of refinement passes (default: 3)
  --models LIST        Comma-separated: claude,gpt4,gemini,gpt3 (default: claude,gpt4)
  --output FILE        Save final output to file
  --verbose            Show all intermediate pass outputs
  --no-color           Disable colored output
  --help               Show this help message

${BOLD}MODELS${RESET}
  claude               Anthropic Claude (claude-3-5-sonnet-20241022)
  gpt4                 OpenAI GPT-4o
  gpt3                 OpenAI GPT-3.5-turbo (faster/cheaper)
  gemini               Google Gemini Pro

${BOLD}ENVIRONMENT${RESET}
  ANTHROPIC_API_KEY    Required for claude
  OPENAI_API_KEY       Required for gpt4, gpt3
  GEMINI_API_KEY       Required for gemini

${BOLD}EXAMPLES${RESET}
  ./skill.sh "build a momentum trading strategy" --iterations 3
  ./skill.sh "write a REST API" --models claude,gpt4,gemini --verbose
  ./skill.sh "explain quantum computing" --models claude --iterations 5
  ./skill.sh "my rough idea" --output refined.txt

${BOLD}QUICK SETUP${RESET}
  export ANTHROPIC_API_KEY="sk-ant-..."
  export OPENAI_API_KEY="sk-..."
  export GEMINI_API_KEY="..."
  chmod +x skill.sh && ./skill.sh "your prompt here"

EOF
}

# ── Argument Parsing ──────────────────────────────────────
parse_args() {
  if [[ $# -eq 0 ]]; then
    usage
    exit 0
  fi

  while [[ $# -gt 0 ]]; do
    case "$1" in
      --help|-h)
        usage; exit 0 ;;
      --verbose|-v)
        VERBOSE=true; shift ;;
      --no-color)
        USE_COLOR=false
        RESET=''; BOLD=''; DIM=''; RED=''; GREEN=''
        YELLOW=''; BLUE=''; PURPLE=''; CYAN=''; WHITE=''
        shift ;;
      --iterations|-i)
        ITERATIONS="${2:?--iterations requires a value}"
        shift 2 ;;
      --models|-m)
        MODELS="${2:?--models requires a value}"
        shift 2 ;;
      --output|-o)
        OUTPUT_FILE="${2:?--output requires a filename}"
        shift 2 ;;
      --*)
        error "Unknown option: $1"
        echo "Run ./skill.sh --help for usage."
        exit 1 ;;
      *)
        if [[ -z "$PROMPT" ]]; then
          PROMPT="$1"
        else
          PROMPT="$PROMPT $1"
        fi
        shift ;;
    esac
  done

  if [[ -z "$PROMPT" ]]; then
    error "No prompt provided."
    echo "Usage: ./skill.sh \"your prompt\" [OPTIONS]"
    exit 1
  fi
}

# ── Validate Dependencies ──────────────────────────────────
check_deps() {
  local missing=()
  command -v curl  &>/dev/null || missing+=("curl")
  command -v jq    &>/dev/null || missing+=("jq")
  if [[ ${#missing[@]} -gt 0 ]]; then
    error "Missing required tools: ${missing[*]}"
    echo "Install with:"
    echo "  macOS:  brew install ${missing[*]}"
    echo "  Linux:  apt-get install ${missing[*]}"
    exit 1
  fi
}

# ── Validate API Keys ──────────────────────────────────────
check_api_keys() {
  local models_array
  IFS=',' read -ra models_array <<< "$MODELS"

  # Deduplicate
  local needed_keys=()
  for model in "${models_array[@]}"; do
    model=$(echo "$model" | tr -d '[:space:]')
    case "$model" in
      claude)
        [[ -z "${ANTHROPIC_API_KEY:-}" ]] && needed_keys+=("ANTHROPIC_API_KEY (for claude)") ;;
      gpt4|gpt3|gpt3.5)
        [[ -z "${OPENAI_API_KEY:-}" ]] && needed_keys+=("OPENAI_API_KEY (for gpt4/gpt3)") ;;
      gemini)
        [[ -z "${GEMINI_API_KEY:-}" ]] && needed_keys+=("GEMINI_API_KEY (for gemini)") ;;
      *)
        warn "Unknown model '$model', skipping"
        ;;
    esac
  done

  # Deduplicate
  local unique_keys
  unique_keys=$(printf '%s\n' "${needed_keys[@]:-}" | sort -u)

  if [[ -n "${unique_keys}" ]]; then
    error "Missing API keys:"
    echo "$unique_keys" | while read -r key; do
      echo "  → export $key"
    done
    echo ""
    echo "Set them in your shell or create a .env file."
    exit 1
  fi
}

# ── Model: Claude ─────────────────────────────────────────
call_claude() {
  local prompt="$1"
  local response

  response=$(curl -s -X POST "https://api.anthropic.com/v1/messages" \
    -H "Content-Type: application/json" \
    -H "x-api-key: ${ANTHROPIC_API_KEY}" \
    -H "anthropic-version: 2023-06-01" \
    --data-binary @- <<EOF
{
  "model": "claude-3-5-sonnet-20241022",
  "max_tokens": 2048,
  "system": $(echo "$REFINE_SYSTEM" | jq -Rs .),
  "messages": [
    {
      "role": "user",
      "content": "Refine this prompt:\n\n$prompt"
    }
  ]
}
EOF
  )

  local error_msg
  error_msg=$(echo "$response" | jq -r '.error.message // empty' 2>/dev/null)
  if [[ -n "$error_msg" ]]; then
    error "Claude API error: $error_msg"
    return 1
  fi

  echo "$response" | jq -r '.content[0].text // empty'
}

# ── Model: GPT-4 ──────────────────────────────────────────
call_openai() {
  local prompt="$1"
  local model="${2:-gpt-4o}"
  local response

  response=$(curl -s -X POST "https://api.openai.com/v1/chat/completions" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${OPENAI_API_KEY}" \
    --data-binary @- <<EOF
{
  "model": "$model",
  "max_tokens": 2048,
  "messages": [
    {
      "role": "system",
      "content": $(echo "$REFINE_SYSTEM" | jq -Rs .)
    },
    {
      "role": "user",
      "content": "Refine this prompt:\n\n$prompt"
    }
  ]
}
EOF
  )

  local error_msg
  error_msg=$(echo "$response" | jq -r '.error.message // empty' 2>/dev/null)
  if [[ -n "$error_msg" ]]; then
    error "OpenAI API error: $error_msg"
    return 1
  fi

  echo "$response" | jq -r '.choices[0].message.content // empty'
}

# ── Model: Gemini ─────────────────────────────────────────
call_gemini() {
  local prompt="$1"
  local response
  local full_prompt="$REFINE_SYSTEM

Refine this prompt:

$prompt"

  response=$(curl -s -X POST \
    "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key=${GEMINI_API_KEY}" \
    -H "Content-Type: application/json" \
    --data-binary @- <<EOF
{
  "contents": [
    {
      "parts": [
        { "text": $(echo "$full_prompt" | jq -Rs .) }
      ]
    }
  ],
  "generationConfig": {
    "maxOutputTokens": 2048,
    "temperature": 0.7
  }
}
EOF
  )

  local error_msg
  error_msg=$(echo "$response" | jq -r '.error.message // empty' 2>/dev/null)
  if [[ -n "$error_msg" ]]; then
    error "Gemini API error: $error_msg"
    return 1
  fi

  echo "$response" | jq -r '.candidates[0].content.parts[0].text // empty'
}

# ── Route to correct model ────────────────────────────────
call_model() {
  local model="$1"
  local prompt="$2"

  case "$model" in
    claude)       call_claude "$prompt" ;;
    gpt4)         call_openai "$prompt" "gpt-4o" ;;
    gpt3|gpt3.5)  call_openai "$prompt" "gpt-3.5-turbo" ;;
    gemini)       call_gemini "$prompt" ;;
    *)
      warn "Unknown model '$model', falling back to echo"
      echo "$prompt" ;;
  esac
}

# ── Model display name ────────────────────────────────────
model_display() {
  case "$1" in
    claude)  echo "Claude (Anthropic)" ;;
    gpt4)    echo "GPT-4o (OpenAI)" ;;
    gpt3)    echo "GPT-3.5 (OpenAI)" ;;
    gemini)  echo "Gemini Pro (Google)" ;;
    *)       echo "$1" ;;
  esac
}

model_icon() {
  case "$1" in
    claude)  echo "⚡" ;;
    gpt4)    echo "✦" ;;
    gpt3)    echo "◆" ;;
    gemini)  echo "◈" ;;
    *)       echo "•" ;;
  esac
}

# ── Build model chain from --models + --iterations ────────
build_model_chain() {
  local models_array=()
  IFS=',' read -ra base_models <<< "$MODELS"

  # Clean up whitespace
  local cleaned=()
  for m in "${base_models[@]}"; do
    cleaned+=("$(echo "$m" | tr -d '[:space:]')")
  done

  local n=${#cleaned[@]}

  # Fill up to ITERATIONS by cycling through the model list
  for (( i=0; i<ITERATIONS; i++ )); do
    models_array+=("${cleaned[$((i % n))]}")
  done

  echo "${models_array[@]}"
}

# ── Save session ──────────────────────────────────────────
save_session() {
  local original="$1"
  local final="$2"
  local chain_json="$3"

  mkdir -p "$SESSION_DIR"
  local ts
  ts=$(date +%Y-%m-%d-%H-%M-%S)
  local file="${SESSION_DIR}/${ts}.json"

  cat > "$file" <<EOF
{
  "version": "$VERSION",
  "timestamp": "$ts",
  "models": "$MODELS",
  "iterations": $ITERATIONS,
  "original_prompt": $(echo "$original" | jq -Rs .),
  "final_output": $(echo "$final" | jq -Rs .),
  "passes": $chain_json
}
EOF

  echo "$file"
}

# ── Main ──────────────────────────────────────────────────
main() {
  parse_args "$@"
  check_deps

  [[ "$USE_COLOR" == true ]] && header

  info "Prompt: ${BOLD}${PROMPT}${RESET}"
  info "Models: ${CYAN}${MODELS}${RESET}"
  info "Iterations: ${CYAN}${ITERATIONS}${RESET}"
  echo ""

  # Load .env if present
  if [[ -f ".env" ]]; then
    set -a
    # shellcheck disable=SC1091
    source .env
    set +a
    dim "Loaded .env"
  fi

  check_api_keys

  # Build model chain
  read -ra chain <<< "$(build_model_chain)"

  # Show pipeline
  log "${DIM}Pipeline:${RESET}"
  pipeline_str=""
  for i in "${!chain[@]}"; do
    icon=$(model_icon "${chain[$i]}")
    if [[ $i -lt $((${#chain[@]} - 1)) ]]; then
      pipeline_str+="${icon} ${chain[$i]} → "
    else
      pipeline_str+="${icon} ${chain[$i]}"
    fi
  done
  log "  ${PURPLE}${pipeline_str}${RESET}"
  echo ""

  # ── Refinement loop ──
  current_prompt="$PROMPT"
  all_passes=()
  passes_json="["

  for (( i=0; i<${#chain[@]}; i++ )); do
    model="${chain[$i]}"
    pass_num=$((i + 1))
    display=$(model_display "$model")
    icon=$(model_icon "$model")

    log "${BOLD}Pass ${pass_num}/${#chain[@]}${RESET} ${icon} ${BLUE}${display}${RESET} — refining..."

    start_time=$SECONDS
    refined=$(call_model "$model" "$current_prompt") || {
      error "Pass $pass_num failed. Using previous output."
      refined="$current_prompt"
    }
    elapsed=$((SECONDS - start_time))

    if [[ -z "$refined" ]]; then
      warn "Pass $pass_num returned empty output. Keeping previous."
      refined="$current_prompt"
    fi

    all_passes+=("$refined")

    ok "Pass ${pass_num} complete (${elapsed}s)"

    if [[ "$VERBOSE" == true ]]; then
      echo ""
      log "${DIM}$(hr '─' 50)${RESET}"
      log "${DIM}Pass ${pass_num} output:${RESET}"
      log "${DIM}$(hr '─' 50)${RESET}"
      echo "$refined"
      echo ""
    fi

    # Build JSON for session
    if [[ $i -gt 0 ]]; then passes_json+=","; fi
    passes_json+="{\"pass\":$pass_num,\"model\":\"$model\",\"output\":$(echo "$refined" | jq -Rs .)}"

    current_prompt="$refined"
  done

  passes_json+="]"

  # ── Output ──
  echo ""
  log "${PURPLE}$(hr '═' 60)${RESET}"
  log "${BOLD}${GREEN} ✓ Refinement complete — ${#chain[@]} passes${RESET}"
  log "${PURPLE}$(hr '═' 60)${RESET}"
  echo ""
  echo "$current_prompt"
  echo ""

  # ── Save session ──
  session_file=$(save_session "$PROMPT" "$current_prompt" "$passes_json")
  ok "Session saved → ${session_file}"

  # ── Save output file ──
  if [[ -n "$OUTPUT_FILE" ]]; then
    echo "$current_prompt" > "$OUTPUT_FILE"
    ok "Output saved → ${OUTPUT_FILE}"
  fi

  echo ""
  log "${DIM}Run with --verbose to see all intermediate passes${RESET}"
  log "${DIM}Load session: python skill.py --load ${session_file}${RESET}"
}

main "$@"
