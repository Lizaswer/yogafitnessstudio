from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.generic import ListView, DetailView
from django.db.models import Q
from datetime import datetime, timedelta

from .models import YogaClass, ClassType, Studio, ClassReview


class ClassListView(ListView):
    """Список всех доступных занятий"""
    model = YogaClass
    template_name = 'classes/list.html'
    context_object_name = 'classes'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = YogaClass.objects.filter(
            status='scheduled',
            start_time__gte=timezone.now()
        ).select_related('class_type', 'instructor', 'studio')
        

        class_type = self.request.GET.get('type')
        if class_type:
            queryset = queryset.filter(class_type__id=class_type)
        

        level = self.request.GET.get('level')
        if level:
            queryset = queryset.filter(class_type__level=level)
        

        studio = self.request.GET.get('studio')
        if studio:
            queryset = queryset.filter(studio__id=studio)
        
    
        date = self.request.GET.get('date')
        if date:
            try:
                date_obj = datetime.strptime(date, '%Y-%m-%d').date()
                queryset = queryset.filter(start_time__date=date_obj)
            except ValueError:
                pass
        
    
        sort = self.request.GET.get('sort', 'start_time')
        if sort == 'price':
            queryset = queryset.order_by('price')
        elif sort == 'popular':
            
            queryset = queryset.order_by('-max_participants')
        else:
            queryset = queryset.order_by('start_time')
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['class_types'] = ClassType.objects.filter(is_active=True)
        context['studios'] = Studio.objects.filter(is_active=True)
        context['today'] = timezone.now().date()
        context['tomorrow'] = (timezone.now() + timedelta(days=1)).date()
        context['weekend'] = self.get_next_weekend()
        

        context['filter_params'] = self.request.GET.dict()
        
        return context
    
    def get_next_weekend(self):
        """Получить дату ближайших выходных"""
        today = timezone.now().date()
    
        days_ahead = 5 - today.weekday()  
        if days_ahead <= 0: 
            days_ahead += 7
        return today + timedelta(days=days_ahead)


class ClassDetailView(DetailView):
    """Детальная информация о занятии"""
    model = YogaClass
    template_name = 'classes/detail.html'
    context_object_name = 'yoga_class'
    
    def get_queryset(self):
        return YogaClass.objects.select_related(
            'class_type', 'instructor', 'studio'
        ).prefetch_related('reviews')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
    
        if self.request.user.is_authenticated:
            user_booking = self.object.bookings.filter(
                user=self.request.user,
                status__in=['confirmed', 'waiting']
            ).first()
            context['user_booking'] = user_booking
        
    
        context['reviews'] = self.object.reviews.filter(is_approved=True)[:5]
        
    
        recommended = YogaClass.objects.filter(
            class_type=self.object.class_type,
            status='scheduled',
            start_time__gte=timezone.now()
        ).exclude(id=self.object.id).select_related('instructor', 'studio')[:3]
        context['recommended_classes'] = recommended
        
    
        context['available_spots'] = self.object.available_spots()
        context['is_full'] = self.object.is_full()
        context['is_past'] = self.object.is_past()
        
        return context


class ScheduleView(ListView):
    """Расписание занятий в календарном виде"""
    model = YogaClass
    template_name = 'classes/schedule.html'
    context_object_name = 'classes'
    
    def get_queryset(self):
        year = self.kwargs.get('year')
        month = self.kwargs.get('month')
        day = self.kwargs.get('day')
        
        if year and month and day:
            target_date = datetime(int(year), int(month), int(day)).date()
        else:
            target_date = timezone.now().date()
        
        start_of_week = target_date - timedelta(days=target_date.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        
        queryset = YogaClass.objects.filter(
            status='scheduled',
            start_time__date__gte=start_of_week,
            start_time__date__lte=end_of_week
        ).select_related('class_type', 'instructor', 'studio').order_by('start_time')
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        year = self.kwargs.get('year')
        month = self.kwargs.get('month')
        day = self.kwargs.get('day')
        
        if year and month and day:
            current_date = datetime(int(year), int(month), int(day)).date()
        else:
            current_date = timezone.now().date()
        
    
        start_of_week = current_date - timedelta(days=current_date.weekday())
        week_dates = [start_of_week + timedelta(days=i) for i in range(7)]
        
        
        classes_by_day = {}
        for class_obj in context['classes']:
            day_key = class_obj.start_time.date()
            if day_key not in classes_by_day:
                classes_by_day[day_key] = []
            classes_by_day[day_key].append(class_obj)
        
        context.update({
            'current_date': current_date,
            'week_dates': week_dates,
            'classes_by_day': classes_by_day,
            'prev_week': start_of_week - timedelta(days=7),
            'next_week': start_of_week + timedelta(days=7),
        })
        
        return context


@login_required
def add_review(request, class_id):
    """Добавление отзыва о занятии"""
    yoga_class = get_object_or_404(YogaClass, id=class_id)
    

    attended = yoga_class.bookings.filter(
        user=request.user,
        status='attended'
    ).exists()
    
    if not attended:
        messages.error(request, 'Вы можете оставить отзыв только после посещения занятия.')
        return redirect('classes:detail', pk=class_id)
    

    existing_review = ClassReview.objects.filter(
        yoga_class=yoga_class,
        user=request.user
    ).exists()
    
    if existing_review:
        messages.warning(request, 'Вы уже оставляли отзыв на это занятие.')
        return redirect('classes:detail', pk=class_id)
    
    if request.method == 'POST':
        pass
    
    return render(request, 'classes/add_review.html', {'yoga_class': yoga_class})