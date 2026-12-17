from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class BrowserResult:
    status: str
    url: str = ""
    reason: str = ""
