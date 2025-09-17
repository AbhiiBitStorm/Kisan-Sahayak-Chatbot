from django.urls import path
from . import views

urlpatterns = [
    # User authentication URLs
    path('register/', views.register_view, name='register_page'),
    path('login/', views.login_view, name='login_page'),
    path('logout/', views.logout_view, name='logout_page'),
    
    # Chatbot URLs
    path('chat/', views.chat_view, name='chat_page'),
    # YAHAN BADLAV KIYA GAYA HAI (name='get_bot_response' add kiya gaya)
    path('get-response/', views.get_bot_response, name='get_bot_response'),
    
    # Profile and Password Change URLs
    path('profile/', views.profile_view, name='profile_page'),
    path('change-password/', views.change_password_view, name='change_password_page'),
]