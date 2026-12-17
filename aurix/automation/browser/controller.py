import webbrowser
from .models import BrowserResult
from .registry import WEBSITES
from .search import search_url
from .validator import validate_url

class BrowserController:
    def __init__(self, *, launch=None, confirm=None):
        self.launch = launch if launch is not None else webbrowser.open
        self.confirm = confirm

    def execute(self, operation, value, *, typed=False, spoken=False):
        if typed is not True or spoken is not False:
            return BrowserResult("rejected", reason="Typed authorization required")
        try:
            if not isinstance(value, str) or not isinstance(operation, str):
                raise ValueError("Invalid input")
            if operation == "registered":
                url = WEBSITES.get(value.strip().lower())
                if url is None:
                    raise ValueError("Unknown website")
            elif operation == "website":
                url = value
            elif operation in ("web", "youtube"):
                url = search_url(operation, value)
            else:
                raise ValueError("Unknown operation")
            url = validate_url(url)
        except (ValueError, UnicodeError):
            return BrowserResult("rejected", reason="Invalid navigation request")
        try:
            if operation != "registered" and (self.confirm is None or self.confirm(url) is not True):
                return BrowserResult("cancelled", reason="Confirmation required")
            if self.launch(url) is True:
                return BrowserResult("requested", url)
            return BrowserResult("failed", reason="Browser launch not accepted")
        except Exception:
            return BrowserResult("failed", reason="Browser or confirmation unavailable")
