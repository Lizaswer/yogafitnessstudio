from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.views.generic import CreateView, UpdateView, DetailView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin

from .forms import UserRegistrationForm, UserProfileForm
from .models import User, Membership


def register_view(request):
    """Регистрация нового пользователя"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация успешна! Добро пожаловать в YogaFlow Studio.')
            return redirect('home')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    """Вход в систему"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.get_full_name()}!')
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Неверное имя пользователя или пароль.')
    
    return render(request, 'users/login.html')


@login_required
def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.info(request, 'Вы успешно вышли из системы.')
    return redirect('home')


@login_required
def profile_view(request):
    """Профиль пользователя"""
    user = request.user
    memberships = Membership.objects.filter(user=user, is_active=True)
    upcoming_bookings = user.bookings.filter(
        yoga_class__status='scheduled',
        status='confirmed'
    ).select_related('yoga_class', 'yoga_class__class_type')[:5]
    
    context = {
        'user': user,
        'memberships': memberships,
        'upcoming_bookings': upcoming_bookings,
    }
    
    return render(request, 'users/profile.html', context)


@login_required
def edit_profile_view(request):
    """Редактирование профиля"""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль успешно обновлен.')
            return redirect('users:profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'users/edit_profile.html', {'form': form})


class UserDashboardView(LoginRequiredMixin, DetailView):
    """Личный кабинет пользователя"""
    model = User
    template_name = 'users/dashboard.html'
    context_object_name = 'profile_user'
    
    def get_object(self):
        return self.request.user
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        context['active_memberships'] = Membership.objects.filter(
            user=user, is_active=True
        )
        context['upcoming_bookings'] = user.bookings.filter(
            yoga_class__status='scheduled',
            status='confirmed'
        ).select_related('yoga_class', 'yoga_class__class_type', 'yoga_class__instructor')[:10]
        

        context['attended_bookings'] = user.bookings.filter(
            status='attended'
        ).select_related('yoga_class', 'yoga_class__class_type')[:10]
        
        total_bookings = user.bookings.count()
        attended = user.bookings.filter(status='attended').count()
        cancelled = user.bookings.filter(status='cancelled').count()
        
        context['stats'] = {
            'total_bookings': total_bookings,
            'attended': attended,
            'attendance_rate': (attended / total_bookings * 100) if total_bookings > 0 else 0,
            'cancelled': cancelled,
        }
        
        return context