from pathlib import Path

MOCK_FINDINGS = [
    {
        "title": "Reentrancy in withdraw() allows attacker to drain funds",
        "severity": "HIGH",
        "contract": "Vault",
        "function": "withdraw",
        "line_range": "L42-L58",
        "description": (
            "The withdraw() function sends ETH to the caller before updating the internal balance. "
            "An attacker can deploy a malicious contract that re-enters withdraw() during the ETH transfer, "
            "repeatedly draining funds before the balance is set to zero."
        ),
        "impact": (
            "An attacker can drain the entire ETH balance of the contract in a single transaction."
        ),
        "proof_of_concept": (
            "1. Deploy attacker contract with a fallback that calls victim.withdraw()\n"
            "2. Call attacker.attack() which calls victim.withdraw()\n"
            "3. During ETH transfer, fallback re-enters victim.withdraw()\n"
            "4. Repeat until contract is drained"
        ),
        "recommendation": (
            "Apply the Checks-Effects-Interactions pattern: update balances[msg.sender] = 0 "
            "BEFORE the external call. Alternatively, use OpenZeppelin's ReentrancyGuard modifier."
        ),
    },
    {
        "title": "Missing access control on setFee() allows anyone to change protocol fees",
        "severity": "HIGH",
        "contract": "FeeManager",
        "function": "setFee",
        "line_range": "L21-L24",
        "description": (
            "The setFee() function has no access control modifier. Any external address can call it "
            "and set the fee to an arbitrary value, including 100% which would allow the protocol "
            "to steal all user funds."
        ),
        "impact": (
            "Any attacker can set fees to 100% and steal all tokens deposited into the protocol."
        ),
        "proof_of_concept": (
            "1. Call feeManager.setFee(10000)  // 100% in basis points\n"
            "2. Any subsequent user deposit will be fully taken as fee"
        ),
        "recommendation": (
            "Add onlyOwner or an appropriate role check: require(msg.sender == owner, 'Not authorized');"
        ),
    },
    {
        "title": "Integer precision loss in reward calculation causes users to receive zero rewards",
        "severity": "MEDIUM",
        "contract": "StakingRewards",
        "function": "earned",
        "line_range": "L89-L95",
        "description": (
            "The reward calculation divides before multiplying, causing precision loss. "
            "When the staked amount is small relative to the divisor, the result truncates to zero "
            "and users earn nothing despite having staked tokens."
        ),
        "impact": (
            "Small stakers receive zero rewards. The lost rewards accumulate in the contract and cannot be recovered."
        ),
        "proof_of_concept": (
            "1. Stake 1 wei of token\n"
            "2. Wait for rewards to accrue\n"
            "3. Call earned() — returns 0 due to integer division truncation"
        ),
        "recommendation": (
            "Multiply before dividing: return (balance * rewardRate * elapsed) / PRECISION "
            "instead of (balance / PRECISION) * rewardRate * elapsed."
        ),
    },
    {
        "title": "Missing deadline check in swap() exposes users to front-running",
        "severity": "MEDIUM",
        "contract": "Router",
        "function": "swapExactTokensForTokens",
        "line_range": "L110-L130",
        "description": (
            "The swap function does not validate a deadline parameter. Transactions can sit in the "
            "mempool and be executed at a much later time when the price has moved significantly, "
            "or be front-run by MEV bots for sandwich attacks."
        ),
        "impact": (
            "Users can receive significantly worse prices than expected. MEV bots can sandwich attack "
            "every swap transaction."
        ),
        "proof_of_concept": (
            "1. User submits swap with minAmountOut set at current price\n"
            "2. Transaction sits in mempool during congestion\n"
            "3. Price moves 10%, transaction executes at old minAmountOut\n"
            "4. User loses the difference"
        ),
        "recommendation": (
            "Add a deadline parameter and check: require(block.timestamp <= deadline, 'Expired');"
        ),
    },
    {
        "title": "Centralization risk: owner can rug pull all user funds",
        "severity": "LOW",
        "contract": "Treasury",
        "function": "emergencyWithdraw",
        "line_range": "L200-L205",
        "description": (
            "The emergencyWithdraw() function allows the owner to withdraw all tokens from the contract "
            "with no timelock, no multi-sig requirement, and no limit. This is a single point of failure "
            "and a rug pull vector."
        ),
        "impact": (
            "A malicious or compromised owner can steal all user funds instantly."
        ),
        "proof_of_concept": (
            "1. Owner calls emergencyWithdraw(token, owner_address)\n"
            "2. All user funds transferred to owner in one transaction"
        ),
        "recommendation": (
            "Implement a timelock (48-72 hours minimum) for emergency withdrawals, require multi-sig "
            "approval, or limit withdrawals to protocol-owned funds only."
        ),
    },
]


def analyze_contract_mock(contract_path: str) -> list[dict]:
    """Return realistic mock findings for dry-run mode (no API key needed)."""
    code = Path(contract_path).read_text(encoding="utf-8", errors="replace")
    findings = []

    # Only return findings that are plausibly relevant to this file
    if "withdraw" in code.lower() or "transfer" in code.lower() or "call{" in code.lower():
        f = dict(MOCK_FINDINGS[0])
        f["file"] = contract_path
        findings.append(f)

    if "setfee" in code.lower() or "setowner" in code.lower() or "onlyowner" not in code.lower():
        f = dict(MOCK_FINDINGS[1])
        f["file"] = contract_path
        findings.append(f)

    if "reward" in code.lower() or "earn" in code.lower() or "staking" in code.lower():
        f = dict(MOCK_FINDINGS[2])
        f["file"] = contract_path
        findings.append(f)

    if "swap" in code.lower() or "router" in code.lower():
        f = dict(MOCK_FINDINGS[3])
        f["file"] = contract_path
        findings.append(f)

    if "emergency" in code.lower() or "treasury" in code.lower():
        f = dict(MOCK_FINDINGS[4])
        f["file"] = contract_path
        findings.append(f)

    # Always return at least one finding so the report pipeline is fully tested
    if not findings:
        f = dict(MOCK_FINDINGS[1])
        f["file"] = contract_path
        findings.append(f)

    return findings
