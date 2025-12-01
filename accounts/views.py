from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required

from .forms import UserRegisterForm, UserLoginForm
from .models import User

def register_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('role_redirect')
    else:
        form = UserRegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = UserLoginForm

    def get_success_url(self):
        return reverse('role_redirect')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def role_redirect_view(request):
    user = request.user
    if user.is_admin():
        return redirect('admin_dashboard')
    elif user.is_instructor():
        return redirect('instructor_dashboard')
    else:
        return redirect('student_dashboard')
