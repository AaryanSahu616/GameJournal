from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Games, JournalEntry
from .forms import JournalEntryForm

def home(request):
    games = Games.objects.all()
    return render(request, 'home.html', {'games': games})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('gamejournal:home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def user_journal(request):
    entries = JournalEntry.objects.filter(user=request.user).select_related('game').order_by('-date_updated')
    return render(request, 'journal.html', {'entries': entries})

@login_required
def add_journal_entry(request):
    game_id = request.GET.get('game')
    game = get_object_or_404(Games, id=game_id) if game_id else None
    
    if game and JournalEntry.objects.filter(user=request.user, game=game).exists():
        messages.info(request, "This game is already in your journal.")
        return redirect('gamejournal:journal')

    if request.method == 'POST':
        form = JournalEntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.user = request.user
            if game:
                entry.game = game
            else:
                # If no game in URL, we'd need a game select field. For now, we assume game is passed.
                # If we want users to pick a game, we'd need to add `game` to the JournalEntryForm.
                pass
            entry.save()
            messages.success(request, "Successfully added to your journal.")
            return redirect('gamejournal:journal')
    else:
        form = JournalEntryForm()

    return render(request, 'add_entry.html', {'form': form, 'game': game})

@login_required
def edit_journal_entry(request, entry_id):
    entry = get_object_or_404(JournalEntry, id=entry_id, user=request.user)
    if request.method == 'POST':
        form = JournalEntryForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            messages.success(request, "Journal entry updated.")
            return redirect('gamejournal:journal')
    else:
        form = JournalEntryForm(instance=entry)
    
    return render(request, 'add_entry.html', {'form': form, 'game': entry.game, 'edit_mode': True})

@login_required
def delete_journal_entry(request, entry_id):
    entry = get_object_or_404(JournalEntry, id=entry_id, user=request.user)
    if request.method == 'POST':
        entry.delete()
        messages.success(request, "Entry removed from journal.")
        return redirect('gamejournal:journal')
    return render(request, 'add_entry.html', {'entry': entry, 'delete_mode': True})

