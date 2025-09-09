
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('base.urls')),
    # any url with the prefix 'api/', send them to the base.api.url file
    path('api/', include('base.api.url'))
]
