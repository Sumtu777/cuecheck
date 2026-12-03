from django.conf import settings
from django.db import models


class Project(models.Model):
    """
    A video and its caption file, owned by one editor (US-03).
    
    """

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    video = models.FileField(upload_to="videos/")
    captions = models.FileField(upload_to="captions/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # newest first

    def __str__(self):
        return self.name

    
    def caption_text(self):
        """The caption file as text. The upload form already checked it is UTF-8 (US-04)."""
        with self.captions.open("rb") as file:
            return file.read().decode("utf-8")