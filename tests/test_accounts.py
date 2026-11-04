import pytest

from accounts.models import User


@pytest.mark.django_db
def test_new_user_gets_least_privileged_role():
    """Secure default (Lecture 5): a new account is an editor, never a reviewer or admin."""
    user = User.objects.create_user(username="maya", password="a-long-test-password")
    assert user.role == User.Role.EDITOR