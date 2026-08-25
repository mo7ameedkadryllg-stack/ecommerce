from django.utils.deprecation import MiddlewareMixin
from django.middleware.csrf import get_token
from django.conf import settings


class EnsureCsrfCookieMiddleware(MiddlewareMixin):
    """Ensure a CSRF cookie is present on all HTML responses.

    This middleware calls ``get_token`` during the request and sets the
    CSRF cookie on the response so that JavaScript (AJAX/fetch) can read it.
    """

    def process_request(self, request):
        try:
            get_token(request)
        except Exception:
            pass

    def process_response(self, request, response):
        try:
            token = get_token(request)
            if hasattr(response, 'set_cookie'):
                response.set_cookie(settings.CSRF_COOKIE_NAME, token)
        except Exception:
            pass
        return response
