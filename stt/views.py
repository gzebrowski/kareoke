from django.shortcuts import render
from django.http import JsonResponse
from django.core.files.storage import FileSystemStorage
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import KaraokeSong

from .logic import process_karaoke_song


def index(request):
    """Serve the Vue 3 Frontend"""
    return render(request, "index.html")


@csrf_exempt
def upload_song(request):
    """Endpoint to upload mp3 and trigger processing"""
    if request.method == 'POST' and request.FILES.get('audio_file'):
        audio_file = request.FILES['audio_file']
        fs = FileSystemStorage(location=settings.MEDIA_ROOT)

        # Save original file
        filename = fs.save(f"karaoke/originals/{audio_file.name}", audio_file)
        file_path = fs.path(filename)

        # Create db record
        song = KaraokeSong.objects.create(
            title=audio_file.name,
            original_audio=filename
        )

        try:
            # Synchronous processing for now (in real app, use Celery)
            process_karaoke_song(song, file_path)

            return JsonResponse({
                'status': 'success',
                'song_id': song.id,
                'message': 'Song processed successfully.',
            })
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)


def get_song(request, song_id):
    try:
        from django.conf import settings
        song = KaraokeSong.objects.get(id=song_id)

        inst_url = None
        if song.instrumental_audio:
            # Manually build URL based on MEDIA_URL and name
            inst_url = f"{settings.MEDIA_URL}{song.instrumental_audio.name}"

        voc_url = None
        if song.vocal_audio:
            voc_url = f"{settings.MEDIA_URL}{song.vocal_audio.name}"

        return JsonResponse({
            'status': 'success',
            'id': song.id,
            'title': song.title,
            'instrumental_url': inst_url,
            'vocal_url': voc_url,
            'lyrics': song.lyrics_json
        })
    except KaraokeSong.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Song not found'}, status=404)


def list_songs(request):
    songs = KaraokeSong.objects.all().order_by('-created_at')
    data = []
    for s in songs:
        data.append({
            'id': s.id,
            'title': s.title,
            'created_at': s.created_at
        })
    return JsonResponse({'songs': data})
