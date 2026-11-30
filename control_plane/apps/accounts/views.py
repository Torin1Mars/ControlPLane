import django.http
from django.http import HttpResponse
from django.shortcuts import render

from apps.accounts.models import User


# Create your views here.
def test(request:django.http.HttpRequest):
    if request.method == "GET":

        User.objects.create_user(
            email="engineer@example.com",
            password="SecurePassword123!",
            name="John Smith"
        )

        return HttpResponse(f"{User.objects.count()}"+" Its working!")
