# Demo Asset Placeholder

The `demo.gif` referenced in README.md should be recorded here.

## How to record the demo

```bash
# Install asciinema
pip install asciinema

# Record a session
asciinema rec demo.cast

# Then run this in the recording:
./skill.sh "build a momentum trading strategy for Bitcoin" \
  --iterations 3 \
  --models claude,gpt4,gemini \
  --verbose

# Convert to GIF
npm install -g svg-term-cli
svg-term --in demo.cast --out demo.svg --window
# Convert SVG to GIF using any online tool or:
# ffmpeg -i demo.svg demo.gif
```

## Alternative: use terminalizer

```bash
npm install -g terminalizer
terminalizer record demo
terminalizer render demo -o demo.gif
```
