from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.conf import settings

from .forms import CustomUserCreationForm, CustomAuthenticationForm


def login_view(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            # explicitly pass the backend to avoid "Multiple authentication backends" issues
            auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            if not request.POST.get('remember_me'):
                request.session.set_expiry(0)
            return redirect('products:product_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomAuthenticationForm(request)

    return render(request, 'accounts/login.html', {'form': form})


def signup_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
        
            # use the default ModelBackend explicitly to avoid ambiguity when multiple
            # authentication backends are configured
            auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('products:product_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def dashboard_home(request):
    shortcuts = [
        {'name': 'Microsoft Edge', 'slug': 'edge', 'desc': 'Browse the web with Edge'},
        {'name': 'Google Chrome', 'slug': 'chrome', 'desc': 'Browse the web with Chrome'},
        {'name': 'Media Player Classic', 'slug': 'mpc', 'desc': 'Lightweight media player'},
        {'name': 'TikTok', 'slug': 'tiktok', 'desc': 'Short-form video platform'},
    ]
    return render(request, 'accounts/dashboard.html', {'shortcuts': shortcuts})


@login_required
def app_launcher(request, app_slug):
    app_data = {
        'edge': {'name': 'Microsoft Edge', 'desc': 'Web browser from Microsoft.'},
        'chrome': {'name': 'Google Chrome', 'desc': 'Web browser from Google.'},
        'mpc': {'name': 'Media Player Classic', 'desc': 'A lightweight media player.'},
        'tiktok': {'name': 'TikTok', 'desc': 'Short-form mobile video app.'},
    }
    app = app_data.get(app_slug)
    if not app:
        return render(request, 'accounts/app_page.html', {'app': {'name': 'Unknown', 'desc': 'No information available.'}})

    return render(request, 'accounts/app_page.html', {'app': app})


@login_required
def profile(request):
    # simple profile page showing user details
    return render(request, 'accounts/profile.html', {'user': request.user})
