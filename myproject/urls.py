from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('jobs.urls')),
]

# Served directly by Django here (not WhiteNoise, which only handles STATIC_URL).
# Fine for a small demo app; swap for S3/a CDN if resume traffic grows or you
# need uploads to survive Render's ephemeral disk across redeploys.
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
