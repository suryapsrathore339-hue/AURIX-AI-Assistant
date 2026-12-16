class PowerController:
    """Development-only power requests. No native side effects."""
    def execute(self, operation, *, typed=False, confirm=None):
        if not isinstance(operation, str) or operation not in ('lock','sleep','restart','shutdown') or typed is not True:
            return 'rejected'
        try:
            if confirm is None or confirm(operation) is not True:
                return 'cancelled'
        except Exception:
            return 'cancelled'
        return 'simulated'
