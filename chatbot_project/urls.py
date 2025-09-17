# File Location: chatbot_project/urls.py

from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect  # <-- Is line ko import karo

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Yeh aapke app ke sabhi URLs (jaise /login/, /chat/) ko handle karega
    path('', include('user_chat.urls')),
    
    # NAYI LINE: Yeh root URL (homepage) ko login page par redirect karega
    path('', lambda request: redirect('login_page', permanent=False)),
]