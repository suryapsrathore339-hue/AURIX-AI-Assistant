"""Separate entrypoint for optional native desktop UI."""
import argparse
import json
import sys
from time import perf_counter


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="AURIX native desktop frontend")
    parser.add_argument("--smoke", action="store_true", help="Show window, verify navigation and theme, then close")
    parser.add_argument("--preview", action="store_true", help="Local echo demonstration, no backend or microphone")
    args = parser.parse_args(argv)
    start = perf_counter()
    try:
        from PySide6.QtCore import QTimer, qVersion
        from PySide6.QtWidgets import QApplication
        if not args.preview and not args.smoke:
            from .preferences import apply_preferences
            apply_preferences()
        from .window import DesktopWindow
    except ImportError:
        print("Desktop dependency unavailable. Install requirements-desktop.txt.", file=sys.stderr)
        return 1
    app = QApplication([])
    app.setApplicationName("AURIX")
    app.setOrganizationName("AURIX")
    app.setStyle("Fusion")
    factory = None
    if not args.preview and not args.smoke:
        from .factory import create_assistant
        factory = create_assistant
    window = DesktopWindow(preview=args.preview, factory=factory)
    if factory is not None:
        from .preferences import install_controls
        install_controls(window)
    window.show()
    outcome = []
    if args.smoke:
        def verify():
            try:
                assert window.isVisible()
                for index in range(3):
                    window.nav_buttons[index].click()
                    assert window.stack.currentIndex() == index
                window.theme_selector.setCurrentIndex(1)
                assert window.theme == "light"
                window.apply_theme("dark")
                assert window.theme_selector.currentData() == "dark"
                window.navigate(0)
                print(json.dumps({
                    "status": "passed", "qt": qVersion(),
                    "startup_and_checks_ms": round((perf_counter() - start) * 1000, 2),
                    "pages": window.stack.count(), "backend_connected": False,
                }))
                outcome.append(True)
            except Exception as exc:
                print(f"Desktop smoke failed: {type(exc).__name__}", file=sys.stderr)
                outcome.append(False)
            finally:
                window.close()
                app.quit()
        QTimer.singleShot(0, verify)
    code = app.exec()
    if args.smoke and outcome != [True]:
        return 1
    return code
