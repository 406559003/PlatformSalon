# PROJECT_FIN/myproject/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('salon_beauty.urls')), # รวม URL ของแอปของคุณ
]