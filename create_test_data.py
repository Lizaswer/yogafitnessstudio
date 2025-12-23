# create_test_data.py - ИСПРАВЛЕННЫЙ ВАРИАНТ
import os
import django
from django.utils import timezone
import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()


try:
    
    from apps.users.models import User, InstructorProfile
    from apps.classes.models import Studio, ClassType, YogaClass
    from apps.bookings.models import Booking
except ImportError:
    
    from users.models import User, InstructorProfile
    from classes.models import Studio, ClassType, YogaClass
    from bookings.models import Booking


if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')

print('✅ Данные созданы или уже существуют')