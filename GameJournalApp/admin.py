from django.contrib import admin
from .models import * 
# Register your models here.

@admin.register(Publishers)
class PublishersAdmin(admin.ModelAdmin):
    list_display = ('name', 'website')
    search_fields = ('name',)

@admin.register(Developers)
class DevelopersAdmin(admin.ModelAdmin):
    list_display = ('name', 'website')
    search_fields = ('name',)

@admin.register(Genres)
class GenresAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Tags)
class TagsAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Games)
class GamesAdmin(admin.ModelAdmin):
    list_display = ('title', 'release_date', 'rating', 'publisher', 'developer')
    list_filter = ('release_date', 'publisher', 'developer')
    search_fields = ('title',)
    filter_horizontal = ('genre', 'tags', 'platforms')

@admin.register(GameSeries)
class GameSeriesAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    filter_horizontal = ('games',)

@admin.register(Platforms)
class PlatformsAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ('user', 'game', 'status', 'personal_rating', 'date_added')
    list_filter = ('status', 'date_added')
    search_fields = ('user__username', 'game__title')