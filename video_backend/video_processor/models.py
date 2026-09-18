# video_backend/app/models.py

from django.db import models

class Video(models.Model):
    video_file = models.FileField(upload_to='uploads/videos/')
    english_subtitles = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.video_file.name
