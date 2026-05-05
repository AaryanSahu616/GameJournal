from django.urls import path
from . import views

app_name = 'gamejournal'

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('journal/', views.user_journal, name='journal'),
    path('journal/add/', views.add_journal_entry, name='add_entry'),
    path('journal/edit/<int:entry_id>/', views.edit_journal_entry, name='edit_entry'),
    path('journal/delete/<int:entry_id>/', views.delete_journal_entry, name='delete_entry'),
]
