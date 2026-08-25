from django.contrib.auth import get_user_model

User = get_user_model()


class EmailBackend:
    """Authenticate using email address."""

    def authenticate(self, request, username=None, email=None, password=None, **kwargs):
        lookup_email = email or username
        if lookup_email is None or password is None:
            return None
        try:
            user = User.objects.get(email__iexact=lookup_email)
        except User.DoesNotExist:
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def user_can_authenticate(self, user):
        return getattr(user, 'is_active', False)

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
