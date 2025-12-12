from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import HttpResponseForbidden, HttpResponseNotAllowed
from .forms import VideoUploadForm
from .models import Video
from .utils import compute_sha256_of_uploaded_file


def home(request):
    """
    Show all uploaded videos.
    """
    videos = Video.objects.all().order_by('-uploaded_at')
    return render(request, 'videos/home.html', {'videos': videos})


@login_required
def upload_video(request):
    """
    Upload a new video.
    Prevent duplicate uploads using SHA256 hash.
    """
    if request.method == "POST":
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES['file']
            file_hash = compute_sha256_of_uploaded_file(uploaded_file)

            try:
                video = Video.objects.create(
                    title=form.cleaned_data['title'],
                    file=uploaded_file,
                    uploaded_by=request.user,
                    file_hash=file_hash,
                )
                messages.success(request, "Video uploaded successfully!")
                return redirect('videos:detail', pk=video.pk)

            except IntegrityError:
                messages.error(request, "This video has already been uploaded!")
                return redirect('videos:home')

    else:
        form = VideoUploadForm()

    return render(request, 'videos/upload.html', {'form': form})


def video_detail(request, pk):
    """
    Show details of a single video.
    """
    video = get_object_or_404(Video, pk=pk)
    return render(request, 'videos/detail.html', {'video': video})


@login_required
def delete_video(request, pk):
    """
    Delete a video — only via POST and only owner/staff can delete.
    """
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    video = get_object_or_404(Video, pk=pk)

    if request.user != video.uploaded_by and not request.user.is_staff:
        return HttpResponseForbidden("You don't have permission to delete this video.")

    try:
        if video.file:
            video.file.delete(save=False)
        video.delete()

    except Exception:
        messages.error(request, "An error occurred while deleting the video.")
        return redirect('videos:detail', pk=pk)

    messages.success(request, "Video deleted successfully.")
    return redirect('videos:home')
