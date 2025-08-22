from rest_framework.permissions import BasePermission
from django.conf import settings

class HasAgentAPIKey(BasePermission):
    message = "Invalid or missing API key."   # custom error message

    def has_permission(self, request, view):
        # Header: X-API-KEY: <key>
        key = request.headers.get('X-API-KEY')
        expected_key = getattr(settings, 'AGENT_API_KEY', None)

        # If no key is configured in settings -> deny all
        if not expected_key:
            return False  

        return bool(key and key == expected_key)
