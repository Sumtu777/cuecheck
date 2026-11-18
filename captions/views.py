from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def project_list(request):
    """
    editors's own projects (us-1)
    list arrives with (us-3)
    """

    return render(request, "captions/project_list.html")