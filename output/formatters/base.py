from abc import ABC, abstractmethod
from datetime import date


class BaseFormatter(ABC):
    @abstractmethod
    def format(self, findings: list[dict], project_name: str) -> str:
        pass

    def severity_emoji(self, severity: str) -> str:
        return {
            "CRITICAL": "🔴",
            "HIGH": "🟠",
            "MEDIUM": "🟡",
            "LOW": "🔵",
            "INFORMATIONAL": "⚪",
        }.get(severity.upper(), "⚪")

    def today(self) -> str:
        return date.today().strftime("%Y-%m-%d")

    def finding_id(self, index: int, severity: str) -> str:
        prefix = severity[0].upper() if severity else "I"
        return f"{prefix}-{index:02d}"
