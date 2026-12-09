from django.urls import path

from . import views

app_name = 'translator'

urlpatterns = [
    path('', views.home, name='home'),
    path('translator/', views.translator_view, name='translator'),
    path('api/translate/', views.translate_api, name='translate_api'),
    path('history/', views.history_view, name='history'),
    path('history/delete/<int:entry_id>/', views.delete_history_entry, name='delete_history_entry'),
    path('history/clear/', views.clear_history, name='clear_history'),
    path('emergency/', views.emergency_view, name='emergency'),
]
