class CorsMiddleware:
    """
    Minimal CORS middleware so the standalone HTML/CSS/JS frontend
    (opened via file:// or a separate dev server/port) can call the
    Django REST APIs using the Fetch API.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == 'OPTIONS':
            response = self._build_preflight_response()
        else:
            response = self.get_response(request)

        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        return response

    def _build_preflight_response(self):
        from django.http import HttpResponse
        return HttpResponse(status=200)
