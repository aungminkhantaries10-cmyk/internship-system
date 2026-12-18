from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CustomUserCreationForm, InternshipRequestForm
from .models import CustomUser
from internships.models import InternshipRequest


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('login')


# Challenge B: Registration Page
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


# Challenge A: Profile Page
@login_required
def profile(request):
    if request.user.is_superuser or request.user.groups.filter(name='Admin').exists():
        role = 'Admin'
    elif request.user.groups.exists():
        role = ', '.join(group.name for group in request.user.groups.all())
    else:
        role = 'Unassigned'

    return render(request, 'accounts/profile.html', {
        'username': request.user.username,
        'email': request.user.email,
        'student_id': request.user.student_id,
        'faculty': request.user.faculty,
        'role': role,
    })


# Challenge C & D: Dynamic Dashboard + Student Request Creation
@login_required
def dashboard(request):
    is_admin = request.user.is_superuser or request.user.groups.filter(name='Admin').exists()
    is_lecturer = request.user.groups.filter(name='Lecturer').exists()
    is_student = request.user.groups.filter(name='Student').exists()

    if request.method == 'POST':
        if not is_student:
            raise PermissionDenied

        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            internship_req = form.save(commit=False)
            internship_req.student = request.user
            internship_req.save()
            messages.success(request, 'Internship request submitted.')
            return redirect('dashboard')
    else:
        form = InternshipRequestForm()

    context = {
        'is_admin': is_admin,
        'is_lecturer': is_lecturer,
        'is_student': is_student,
        'form': form,
        'my_requests': InternshipRequest.objects.filter(
            student=request.user
        ).order_by('-created_at') if is_student else [],
        'review_queue': InternshipRequest.objects.select_related(
            'student'
        ).order_by('-created_at') if (is_lecturer or is_admin) else [],
        'all_users': CustomUser.objects.prefetch_related(
            'groups'
        ).all() if is_admin else [],
    }
    return render(request, 'accounts/dashboard.html', context)


# Challenge D: Lecturer/Admin Approve or Reject Request
@login_required
@require_POST
def update_request_status(request, pk, status):
    if not (
        request.user.groups.filter(name__in=['Lecturer', 'Admin']).exists()
        or request.user.is_superuser
    ):
        raise PermissionDenied

    internship_req = get_object_or_404(InternshipRequest, pk=pk)
    if status not in dict(InternshipRequest.STATUS_CHOICES):
        return HttpResponseBadRequest('Invalid request status.')

    internship_req.status = status
    internship_req.save(update_fields=['status'])

    return redirect('dashboard')


@login_required
def lecturer_dashboard(request):
    if not (
        request.user.groups.filter(name='Lecturer').exists()
        or request.user.is_superuser
    ):
        raise PermissionDenied

    return render(request, 'accounts/lecturer_dashboard.html')