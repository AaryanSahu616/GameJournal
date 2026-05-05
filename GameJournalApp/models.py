from django.db import models
from django.contrib.auth.models import User

class Publishers(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    website = models.URLField()
    Games = models.ManyToManyField('Games', related_name='publishers')
    
    def __str__(self):
        return self.name
    
class Developers(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    website = models.URLField()
    Games = models.ManyToManyField('Games', related_name='developers')

    def __str__(self):
        return self.name

class Genres(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    def __str__(self):
        return self.name

class Tags(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return self.name
    
class Games(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    release_date = models.DateField()
    genre = models.ManyToManyField(Genres, related_name='games')
    tags = models.ManyToManyField(Tags, related_name='games')
    rating = models.DecimalField(max_digits=3, decimal_places=1)
    publisher = models.ForeignKey(Publishers, on_delete=models.SET_NULL, null=True, blank=True)
    developer = models.ForeignKey(Developers, on_delete=models.SET_NULL, null=True, blank=True)
    platforms = models.ManyToManyField('Platforms', related_name='games')
    cover_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.title
    
class GameSeries(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    games = models.ManyToManyField(Games, related_name='series')

    def __str__(self):
        return self.name
    
class Platforms(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    
    def __str__(self):
        return self.name

class JournalEntry(models.Model):
    STATUS_CHOICES = [
        ('playing', 'Playing'),
        ('completed', 'Completed'),
        ('on_hold', 'On Hold'),
        ('dropped', 'Dropped'),
        ('plan_to_play', 'Plan to Play'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='journal_entries')
    game = models.ForeignKey(Games, on_delete=models.CASCADE, related_name='journal_entries')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='plan_to_play')
    personal_rating = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)
    review = models.TextField(blank=True)
    date_added = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'game')

    def __str__(self):
        return f"{self.user.username}'s journal for {self.game.title}"