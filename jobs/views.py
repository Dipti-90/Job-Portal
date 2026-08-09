from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Job

def job_list(request):
    """List all jobs"""
    jobs = Job.objects.filter(is_active=True)
    return render(request, 'jobs/job_list.html', {'jobs': jobs})

def job_detail(request, pk):
    """View job details"""
    job = get_object_or_404(Job, pk=pk)
    return render(request, 'jobs/job_detail.html', {'job': job})

@login_required
def post_job(request):
    """Post a new job (employers only)"""
    if request.user.user_type != 'employer':
        messages.error(request, 'Only employers can post jobs!')
        return redirect('accounts:home')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        requirements = request.POST.get('requirements')
        location = request.POST.get('location')
        job_type = request.POST.get('job_type')
        
        Job.objects.create(
            employer=request.user,
            title=title,
            description=description,
            requirements=requirements,
            location=location,
            job_type=job_type,
        )
        
        messages.success(request, 'Job posted successfully!')
        return redirect('jobs:job_list')
    
    return render(request, 'jobs/post_job.html')

@login_required
def edit_job(request, pk):
    """Edit a job post"""
    job = get_object_or_404(Job, pk=pk, employer=request.user)
    
    if request.method == 'POST':
        job.title = request.POST.get('title')
        job.description = request.POST.get('description')
        job.requirements = request.POST.get('requirements')
        job.location = request.POST.get('location')
        job.job_type = request.POST.get('job_type')
        job.is_active = request.POST.get('is_active') == 'on'
        job.save()
        
        messages.success(request, 'Job updated successfully!')
        return redirect('jobs:job_detail', pk=job.pk)
    
    return render(request, 'jobs/edit_job.html', {'job': job})

@login_required
def delete_job(request, pk):
    """Delete a job post"""
    job = get_object_or_404(Job, pk=pk, employer=request.user)
    
    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted successfully!')
        return redirect('jobs:job_list')
    
    return render(request, 'jobs/delete_job.html', {'job': job})