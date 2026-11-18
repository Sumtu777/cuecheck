""" 
test for loging in and out (US-01)
each test names the acceptance citaria it proves

"""
import pytest
from django.urls import reverse
from pytest_django.asserts import assertContains, assertRedirects

from accounts.models import User

PASSWORD = "a-long-test-password"

@pytest.fixture
def maya(db):
    """
    an editor with account

    """
    return User.object.create_user(username= "maya", password= PASSWORD)

def test_correct_details_show_my_project (client, maya): #US-1 AC1
    response = client.post(reverse("login"), 
                           {"username": "maya", "password": PASSWORD}, follow=True)

    assertContains(response, "My projects")
    assert response.context["user"] == "maya"

def test_wrong_password_shows_error_and_dose_not_log_in(client, maya): #US-1 AC2
    response = client.post(reverse("login"), {"username": "maya","password": "wrong-password"})
    
    assertContains(response, "Username or password is incorrect")
    assert not response.context["user"].is_authenticated

def test_unknown_username_gets_the_same_message(client, db): #US-1 AC2
    """
    same massage for worng password and username 
    so no one can find out if the username exist
    """

    response = client.post(reverse("login"), { "username": "nobody", "password": PASSWORD} )

    assertContains(response,  "Username or password is incorrect" )

def test_porject_page_sends_visitor_to_login(client): #US-1 AC3
    response = client.get(reverse("project_list"))

    assertRedirects(response, reverse("login") + "?next=/")

def test_log_out_returns_to_log_in(client, maya): #US-1 AC4
    client.force_login(maya)

    response = client.post(reverse("logout"))

    assertRedirects(response, reverse("login"))