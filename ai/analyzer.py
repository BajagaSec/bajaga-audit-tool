import json
import anthropic
from pathlib import Path
from config import require_api_key, CLAUDE_MODEL
from integrations.solodit import solodit

SYSTEM_PROMPT = """You are a world-class smart contract security auditor with years of experience in competitive audits on Code4rena, Sherlock, Cantina, and Immunefi.

Your job is to deeply analyze Solidity smart contracts and find real, exploitable vulnerabilities — not theoretical ones.

For every vulnerability you find, you must provide:
- A clear, specific title
- Severity: CRITICAL, HIGH, MEDIUM, LOW, or INFORMATIONAL
- The exact contract and function affected
- Approximate line range (e.g. L45-L72)
- A detailed technical description of WHY it is vulnerable
- The full impact (what can an attacker do, what value is at risk)
- A step-by-step proof of concept attack
- A concrete recommendation to fix it

Focus on these vulnerability classes:
- Reentrancy (cross-function, cross-contract, read-only)
- Access control (missing onlyOwner, role checks, msg.sender validation)
- Integer overflow / underflow / precision loss
- Flash loan price manipulation
- Front-running / sandwich attacks
- Signature replay attacks
- Incorrect state update ordering (checks-effects-interactions violation)
- Uninitialized storage / proxy storage collisions
- Incorrect use of tx.origin
- Denial of service (unbounded loops, forced reverts)
- Logic errors in reward / accounting math
- Missing slippage / deadline protection
- Unsafe external calls
- Centralization / admin key risks

Be thorough but precise. Only report real vulnerabilities with clear exploit paths.
Do NOT report informational style warnings as HIGH severity.

Return ONLY valid JSON — no markdown, no explanation outside the JSON:
{
  "findings": [
    {
      "title": "Short descriptive title",
      "severity": "HIGH",
      "contract": "ContractName",
      "function": "functionName",
      "line_range": "L45-L72",
      "description": "Detailed technical explanation...",
      "impact": "An attacker can...",
      "proof_of_concept": "Step 1: ...\nStep 2: ...",
      "recommendation": "To fix this..."
    }
  ]
}"""


def _build_solodit_context(contract_code: str) -> str:
    """Search Solodit for past findings related to patterns in this contract."""
    keywords = []
    code_lower = contract_code.lower()

    if "transfer(" in code_lower or "call{value" in code_lower:
        keywords.append("reentrancy")
    if "onlyowner" not in code_lower and ("transfer" in code_lower or "withdraw" in code_lower):
        keywords.append("access control missing")
    if "price" in code_lower or "oracle" in code_lower:
        keywords.append("price manipulation oracle")
    if "permit" in code_lower or "ecrecover" in code_lower:
        keywords.append("signature replay")
    if "flash" in code_lower or "loan" in code_lower:
        keywords.append("flash loan attack")
    if not keywords:
        keywords.append("solidity vulnerability")

    all_findings = []
    seen = set()
    for kw in keywords[:2]:
        for finding in solodit.search(kw, limit=3):
            key = finding.get("title", "")
            if key and key not in seen:
                seen.add(key)
                all_findings.append(finding)

    if not all_findings:
        return ""

    lines = ["\n--- PAST FINDINGS FROM COMPETITIVE AUDITS (use as reference context) ---"]
    for f in all_findings[:5]:
        lines.append(
            f"\n[{f['severity']}] {f['title']}\n"
            f"Platform: {f['platform']}\n"
            f"Description: {f['description']}\n"
            f"URL: {f['url']}"
        )
    lines.append("--- END OF PAST FINDINGS ---\n")
    return "\n".join(lines)


def analyze_contract(contract_path: str) -> list[dict]:
    """Analyze a single Solidity file with Claude and return structured findings."""
    api_key = require_api_key()
    code = Path(contract_path).read_text(encoding="utf-8", errors="replace")

    solodit_context = _build_solodit_context(code)

    user_message = f"""Analyze this Solidity smart contract for security vulnerabilities.

File: {contract_path}

{solodit_context}

--- CONTRACT CODE ---
{code}
--- END CONTRACT CODE ---

Find all vulnerabilities. Return only the JSON object."""

    client = anthropic.Anthropic(api_key=api_key)

    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = response.content[0].text.strip()

    # Strip markdown code fences if Claude wrapped the JSON
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    try:
        data = json.loads(raw)
        findings = data.get("findings", [])
    except json.JSONDecodeError:
        findings = []

    # Attach source file to every finding
    for f in findings:
        f["file"] = contract_path

    return findings
