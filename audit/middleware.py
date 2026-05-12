class AuditMiddleware:
    """Attaches request to thread local for use in signals/models."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response
