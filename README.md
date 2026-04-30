# bajaga-audit-tool

AI-powered smart contract security auditor for competitive audits and bug bounty programs.

Analyzes Solidity repositories, searches past findings from [Solodit.xyz](https://solodit.xyz), and generates submission-ready reports for **Code4rena**, **Sherlock**, **Immunefi**, and **Cantina**.

---

## What it does

1. **Scans** your repository and finds all Solidity contracts
2. **Searches Solodit** for past real-world findings related to patterns in your code
3. **Sends each contract to Claude AI** with the Solodit context for deep security analysis
4. **Generates a formatted report** ready to submit to your target platform

### Vulnerability classes it detects

- Reentrancy (cross-function, cross-contract, read-only)
- Access control gaps
- Integer overflow / underflow / precision loss
- Flash loan and price oracle manipulation
- Signature replay attacks
- Checks-Effects-Interactions violations
- Front-running / MEV exposure
- Denial of service (unbounded loops, forced reverts)
- Missing slippage / deadline protection
- Reward and accounting logic errors
- Centralization risks

---

## Requirements

- Python 3.11+
- An Anthropic API key → [console.anthropic.com](https://console.anthropic.com)

---

## Installation

```bash
git clone https://github.com/BajagaSec/bajaga-audit-tool.git
cd bajaga-audit-tool

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

---

## Setup

Copy the example env file and add your API key:

```bash
cp .env.example .env
```

Open `.env` and replace the placeholder with your key:

```
ANTHROPIC_API_KEY=sk-ant-api03-your-real-key-here
```

Get your key from [console.anthropic.com](https://console.anthropic.com) → API Keys → Create Key.

---

## Usage

```bash
source venv/bin/activate
python main.py audit <path-to-repo> --platform <platform>
```

### Examples

Audit a repo and print a Sherlock-formatted report:
```bash
python main.py audit ./my-contest-repo --platform sherlock
```

Save a Code4rena report to a file:
```bash
python main.py audit ./contracts --platform code4rena --output report.md
```

Audit with a custom project name for Immunefi:
```bash
python main.py audit ./src --platform immunefi --project "MyProtocol" --output bug-report.md
```

Include test files in the analysis (skipped by default):
```bash
python main.py audit ./contracts --platform sherlock --include-tests
```

### Supported platforms

| Platform | Flag |
|----------|------|
| Code4rena | `--platform code4rena` |
| Sherlock | `--platform sherlock` |
| Immunefi | `--platform immunefi` |
| Cantina | `--platform cantina` |
| Generic markdown | `--platform generic` |

List all platforms:
```bash
python main.py platforms
```

---

## Testing without an API key

Use `--dry-run` to run the full pipeline with mock findings (no API key needed).
This lets you verify the tool works before you add your key.

```bash
python main.py audit ./contracts --platform sherlock --dry-run
python main.py audit ./contracts --platform code4rena --dry-run --output test-report.md
```

---

## Options

```
python main.py audit --help

Arguments:
  path                  Path to the Solidity repo or file

Options:
  -p, --platform TEXT   Report format: code4rena, sherlock, immunefi, cantina, generic
  -o, --output TEXT     Save report to this file (e.g. report.md)
  --project TEXT        Project name shown in the report
  --include-tests       Include test/mock files in the analysis
  --dry-run             Run with mock findings, no API key required
```

---

## Project structure

```
bajaga-audit-tool/
├── main.py                      # CLI entry point
├── config.py                    # Settings and API key loader
├── .env.example                 # API key template
├── requirements.txt
│
├── ai/
│   ├── analyzer.py              # Claude AI analysis engine
│   └── mock_analyzer.py        # Mock findings for dry-run mode
│
├── core/
│   ├── loader.py                # Solidity file discovery
│   └── runner.py                # Analysis pipeline orchestrator
│
├── integrations/
│   └── solodit.py               # Solodit.xyz past findings search
│
└── output/
    ├── report.py                # Terminal summary output
    └── formatters/
        ├── code4rena.py         # Code4rena submission format
        ├── sherlock.py          # Sherlock Watson format
        ├── immunefi.py          # Immunefi bug bounty format
        ├── cantina.py           # Cantina review format
        └── generic.py           # Plain markdown
```

---

## Cost

Each contract analyzed costs approximately **$0.10–$0.50** in Claude API credits depending on contract size.
A typical contest repo with 10 contracts costs under **$3 total**.

Set a spending limit on [console.anthropic.com](https://console.anthropic.com) to avoid surprises.

---

## License

MIT
