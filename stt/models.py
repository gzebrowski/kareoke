from django.db import models


class Transcription(models.Model):
    transcription = models.TextField()
    audio_file = models.FileField(upload_to='audio_files/')
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.transcription[:30]


class KaraokeSong(models.Model):
    title = models.CharField(max_length=255, blank=True, null=True)
    original_audio = models.FileField(upload_to='karaoke/originals/')
    instrumental_audio = models.FileField(upload_to='karaoke/instrumentals/', blank=True, null=True)
    vocal_audio = models.FileField(upload_to='karaoke/vocals/', blank=True, null=True)
    lyrics_json = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title or f"Karaoke {self.id}"
