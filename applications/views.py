from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from jobs.models import Job
from .models import JobApplication

@login_required
def apply_job(request, job_id):
    """Apply for a job"""
    if request.user.user_type != 'seeker':
        messages.error(request, 'Only job seekers can apply!')
        return redirect('accounts:home')
    
    job = get_object_or_404(Job, pk=job_id, is_active=True)
    
    if JobApplication.objects.filter(job=job, applicant=request.user).exists():
        messages.warning(request, 'You have already applied for this job!')
        return redirect('jobs:job_detail', pk=job.pk)
    
    if request.method == 'POST':
        cover_letter = request.POST.get('cover_letter')
        JobApplication.objects.create(
            job=job,
            applicant=request.user,
            cover_letter=cover_letter,
        )
        messages.success(request, 'Application submitted successfully!')
        return redirect('applications:my_applications')
    
    return render(request, 'applications/apply_job.html', {'job': job})

@login_required
def my_applications(request):
    """View all applications"""
    applications = JobApplication.objects.filter(applicant=request.user)
    return render(request, 'applications/my_applications.html', {'applications': applications})

@login_required
def delete_application(request, pk):
    """Delete an application (job seekers only)"""
    application = get_object_or_404(JobApplication, pk=pk, applicant=request.user)
    
    if request.method == 'POST':
        job_title = application.job.title
        application.delete()
        messages.success(request, f'Your application for "{job_title}" has been withdrawn.')
        return redirect('applications:my_applications')
    
    return render(request, 'applications/delete_application.html', {'application': application})

@login_required
def update_status(request, pk):
    """Update application status (employers only)"""
    if request.user.user_type != 'employer':
        messages.error(request, 'Only employers can update status!')
        return redirect('accounts:home')
    
    application = get_object_or_404(JobApplication, pk=pk, job__employer=request.user)
    
    if request.method == 'POST':
        status = request.POST.get('status')
        employer_notes = request.POST.get('employer_notes')
        
        application.status = status
        application.employer_notes = employer_notes
        application.save()
        
        messages.success(request, 'Application status updated!')
        return redirect('accounts:dashboard')
    
    context = {
        'application': application,
        'status_choices': JobApplication.STATUS_CHOICES,
    }
    return render(request, 'applications/update_status.html', context)