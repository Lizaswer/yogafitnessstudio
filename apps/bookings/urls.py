from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    
    path('', views.booking_list, name='list'),
    

    path('<int:booking_id>/', views.booking_detail, name='detail'),
    
    
    path('book/<int:class_id>/', views.book_class, name='book'),
    

    path('<int:booking_id>/cancel/', views.cancel_booking, name='cancel'),
    
    
    path('<int:booking_id>/check-in/', views.check_in, name='check_in'),
]