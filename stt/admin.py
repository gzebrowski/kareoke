from django.contrib import admin
from stt.models import Transcription, KaraokeSong


@admin.register(Transcription)
class TranscriptionAdmin(admin.ModelAdmin):
    list_display = ['id', 'created', 'text']
    search_fields = ['transcription']

    def text(self, obj):
        return obj.transcription[:50]


@admin.register(KaraokeSong)
class KaraokeSongAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'created_at']
    search_fields = ['title']
