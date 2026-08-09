from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.http import FileResponse, Http404
from django.conf import settings
import os
from jobs.models import Job
from applications.models import JobApplication
from .models import SeekerProfile, EmployerProfile

User = get_user_model()


def home(request):
    """Home page showing recent jobs"""
    jobs = Job.objects.filter(is_active=True)[:6]
    return render(request, 'accounts/home.html', {'jobs': jobs})

def register(request):
    """User registration with user type selection"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        user_type = request.POST.get('user_type')
        
        if password1 != password2:
            messages.error(request, 'Passwords do not match!')
            return redirect('accounts:register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('accounts:register')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered!')
            return redirect('accounts:register')
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
            user_type=user_type
        )
        
        if user_type == 'seeker':
            SeekerProfile.objects.create(user=user)
        else:
            EmployerProfile.objects.create(user=user)
        
        messages.success(request, 'Account created successfully! Please login.')
        return redirect('accounts:login')
    
    return render(request, 'accounts/register.html')

def login_view(request):
    """User login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('accounts:dashboard')
        else:
            messages.error(request, 'Invalid username or password!')
    
    return render(request, 'accounts/login.html')

def logout_view(request):
    """User logout"""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:home')

@login_required
def dashboard(request):
    """User dashboard based on user type"""
    user = request.user
    
    if user.user_type == 'employer':
        posted_jobs = Job.objects.filter(employer=user)
        total_applications = JobApplication.objects.filter(job__employer=user).count()
        pending_applications = JobApplication.objects.filter(
            job__employer=user, 
            status='applied'
        ).count()
        
        context = {
            'posted_jobs': posted_jobs,
            'total_applications': total_applications,
            'pending_applications': pending_applications,
        }
        return render(request, 'accounts/employer_dashboard.html', context)
    else:
        applications = JobApplication.objects.filter(applicant=user)
        context = {
            'applications': applications,
        }
        return render(request, 'accounts/seeker_dashboard.html', context)

@login_required
def profile(request):
    """View user profile"""
    user = request.user
    return render(request, 'accounts/profile.html', {'user': user})

@login_required
def edit_profile(request):
    """Edit user profile with resume upload"""
    user = request.user
    
    if user.user_type == 'seeker':
        try:
            profile = user.seeker_profile
        except SeekerProfile.DoesNotExist:
            profile = SeekerProfile.objects.create(user=user)
    else:
        try:
            profile = user.employer_profile
        except EmployerProfile.DoesNotExist:
            profile = EmployerProfile.objects.create(user=user)
    
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.phone = request.POST.get('phone', '')
        user.save()
        
        if user.user_type == 'seeker':
            profile.skills = request.POST.get('skills', '')
            profile.experience_years = request.POST.get('experience_years', 0)
            profile.education = request.POST.get('education', '')
            profile.linkedin_url = request.POST.get('linkedin_url', '')
            profile.github_url = request.POST.get('github_url', '')
            
            if request.FILES.get('resume'):
                profile.resume = request.FILES.get('resume')
                messages.success(request, 'Resume uploaded successfully!')
            
            profile.save()
        else:
            profile.company_name = request.POST.get('company_name', '')
            profile.company_description = request.POST.get('company_description', '')
            profile.industry = request.POST.get('industry', '')
            profile.location = request.POST.get('location', '')
            if request.FILES.get('company_logo'):
                profile.company_logo = request.FILES.get('company_logo')
            profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('accounts:profile')
    
    context = {
        'user': user,
        'profile': profile,
    }
    return render(request, 'accounts/edit_profile.html', context)

@login_required
def view_resume(request, user_id):
    """View or download a user's resume"""
    # Only allow viewing your own resume or employers viewing applicants' resumes
    if request.user.id != user_id and request.user.user_type != 'employer':
        messages.error(request, 'You do not have permission to view this resume.')
        return redirect('accounts:home')
    
    # Get the user's profile
    try:
        profile = SeekerProfile.objects.get(user_id=user_id)
    except SeekerProfile.DoesNotExist:
        messages.error(request, 'Resume not found.')
        return redirect('accounts:home')
    
    if not profile.resume:
        messages.error(request, 'No resume uploaded.')
        return redirect('accounts:home')
    
    # Get the file path
    file_path = profile.resume.path
    
    # Check if file exists
    if not os.path.exists(file_path):
        messages.error(request, 'Resume file not found.')
        return redirect('accounts:home')
    
    # Return the file as a download
    try:
        return FileResponse(open(file_path, 'rb'), as_attachment=False)
    except:
        messages.error(request, 'Unable to open resume file.')
        return redirect('accounts:home')