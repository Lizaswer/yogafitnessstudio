from django.urls import path
from . import views

app_name = 'classes'

urlpatterns = [
    path('', views.ClassListView.as_view(), name='list'),
    
    path('<int:pk>/', views.ClassDetailView.as_view(), name='detail'),
    
    path('schedule/', views.ScheduleView.as_view(), name='schedule'),
    path('schedule/<int:year>/<int:month>/<int:day>/', 
         views.ScheduleView.as_view(), name='schedule_date'),
    
    path('<int:class_id>/review/', views.add_review, name='add_review'),
    
    
    path('calendar/', views.ScheduleView.as_view(), name='calendar'),
]