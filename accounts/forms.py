from django.contrib.auth.forms import AuthenticationForm


class LoginForm(AuthenticationForm):
    """
    django's login form with our wording (US_01 AC2)

    """
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Username or password is incorrect",

    }
