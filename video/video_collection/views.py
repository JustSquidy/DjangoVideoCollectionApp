from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import VideoForm, SearchForm
from .models import Video
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models.functions import Lower

# Create your views here.
def home(request):
    app_name = 'Random Video Collection '
    return render(request, 'video_collection/home.html', {'app_name': app_name})

def add(request):
    # Displays the video form and processes submissions with validation and error handling.
    if request.method == 'POST':
        new_video_form = VideoForm(request.POST)
        if new_video_form.is_valid():
            try:
                new_video_form.save()
                return redirect('video_list')
                # messages.info(request, 'Video added successfully!')

            except ValidationError:
                messages.error(request, 'Invalid YouTube URL.')

            except IntegrityError:
                messages.error(request, 'Video already exists in the collection.')
        else:
            messages.warning(request, 'Please check the data entered.')
            return render(request, 'video_collection/add.html', {'new_video_form': new_video_form})


    new_video_form = VideoForm()
    return render(request, 'video_collection/add.html', {'new_video_form': new_video_form})

def video_list(request):
    # Retrieves all videos and filters by search term, returning results in alphabetical order (and sorts videos that have similar names together).
    search_form = SearchForm(request.GET) 

    if search_form.is_valid():
        search_term = search_form.cleaned_data['search_term']
        videos = Video.objects.filter(name__icontains=search_term).order_by(Lower('name'))

    else: 
        search_form = SearchForm()
        videos = Video.objects.all().order_by(Lower('name'))

    return render(request, 'video_collection/video_list.html', {'videos': videos, 'search_form': search_form})

def video_detail(request, video_id):
    # Retrieves a specific video by ID and displays its information, or shows a 404 page if the video is not found.
    video = get_object_or_404(Video, pk=video_id)
    return render(request, 'video_collection/video_detail.html', {'video': video})