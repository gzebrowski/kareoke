"""
URL configuration for speachtotext project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from stt import views as stt_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', stt_views.index, name='index'),
    path('api/upload_song/', stt_views.upload_song, name='upload_song'),
    path('api/get_song/<int:song_id>/', stt_views.get_song, name='get_song'),
    path('api/list_songs/', stt_views.list_songs, name='list_songs'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
