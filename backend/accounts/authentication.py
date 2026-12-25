from rest_framework.authentication import SessionAuthentication


class CsrfCheckedSessionAuthentication(SessionAuthentication):
    """Also checks requests from signed-out visitors, so another site can't sign someone in or up."""

    def authenticate(self, request):
        self.enforce_csrf(request)
        return super().authenticate(request)
