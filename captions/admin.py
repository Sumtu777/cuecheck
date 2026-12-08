from django.contrib import admin

from .models import CaptionRevision, Project, ReviewDecision

admin.site.register(Project)
admin.site.register(ReviewDecision)
admin.site.register(CaptionRevision)