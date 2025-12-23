from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings

class Studio(models.Model):
    """Студия/зал для занятий"""
    name = models.CharField(max_length=200, verbose_name='Название студии')
    address = models.TextField(verbose_name='Адрес')
    description = models.TextField(blank=True, verbose_name='Описание')
    capacity = models.IntegerField(default=20, verbose_name='Вместимость')
    amenities = models.TextField(blank=True, verbose_name='Оснащение')

    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    email = models.EmailField(blank=True, verbose_name='Email')
    
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    is_active = models.BooleanField(default=True, verbose_name='Активна')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Студия'
        verbose_name_plural = 'Студии'
    
    def __str__(self):
        return self.name

class ClassType(models.Model):
    """Тип занятия (йога, фитнес и т.д.)"""
    LEVEL_CHOICES = [
        ('beginner', 'Начинающий'),
        ('intermediate', 'Средний'),
        ('advanced', 'Продвинутый'),
        ('all', 'Все уровни'),
    ]
    
    name = models.CharField(max_length=100, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    duration = models.IntegerField(default=60, verbose_name='Длительность (минуты)')
    level = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        default='all',
        verbose_name='Уровень сложности'
    )
    color = models.CharField(max_length=7, default='#3498db', verbose_name='Цвет в расписании')
    icon = models.CharField(max_length=50, blank=True, verbose_name='Иконка')
    max_participants = models.IntegerField(default=20, verbose_name='Максимум участников')
    
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    
    class Meta:
        verbose_name = 'Тип занятия'
        verbose_name_plural = 'Типы занятий'
    
    def __str__(self):
        return self.name

class YogaClass(models.Model):
    """Конкретное занятие"""
    class_type = models.ForeignKey(
        ClassType,
        on_delete=models.PROTECT,
        related_name='classes',
        verbose_name='Тип занятия'
    )
    instructor = models.ForeignKey(
    settings.AUTH_USER_MODEL,  
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='classes_taught',
    verbose_name='Инструктор'
)
    studio = models.ForeignKey(
        Studio,
        on_delete=models.PROTECT,
        related_name='classes',
        verbose_name='Студия'
    )
    
    start_time = models.DateTimeField(verbose_name='Время начала')
    end_time = models.DateTimeField(verbose_name='Время окончания')
    
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        verbose_name='Цена'
    )
    is_free = models.BooleanField(default=False, verbose_name='Бесплатное')
    
    # Ограничения
    max_participants = models.IntegerField(default=20, verbose_name='Максимум участников')
    min_participants = models.IntegerField(default=1, verbose_name='Минимум участников')
    
    # Статус
    STATUS_CHOICES = [
        ('scheduled', 'Запланировано'),
        ('ongoing', 'Идет сейчас'),
        ('completed', 'Завершено'),
        ('cancelled', 'Отменено'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='scheduled',
        verbose_name='Статус'
    )
    

    notes = models.TextField(blank=True, verbose_name='Заметки')
    requirements = models.TextField(blank=True, verbose_name='Требования')
    equipment_needed = models.TextField(blank=True, verbose_name='Необходимое оборудование')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Занятие'
        verbose_name_plural = 'Занятия'
        ordering = ['start_time']
    
    def __str__(self):
        return f'{self.class_type.name} - {self.start_time.strftime("%d.%m.%Y %H:%M")}'
    
    def available_spots(self):
        """Количество свободных мест"""
        from apps.bookings.models import Booking
        booked_count = Booking.objects.filter(
            yoga_class=self,
            status__in=['confirmed', 'waiting']
        ).count()
        return max(0, self.max_participants - booked_count)
    
    def is_full(self):
        """Занятие заполнено?"""
        return self.available_spots() == 0
    
    def is_past(self):
        """Прошедшее занятие?"""
        from django.utils import timezone
        return self.end_time < timezone.now()



class ClassReview(models.Model):
    """Отзывы о занятиях"""
    yoga_class = models.ForeignKey(
        YogaClass,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Занятие'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='class_reviews',
        verbose_name='Пользователь'
    )
    
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Рейтинг'
    )
    comment = models.TextField(verbose_name='Комментарий')
    
    # Отдельные оценки
    instructor_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Оценка инструктора'
    )
    studio_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Оценка студии'
    )
    content_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Оценка содержания'
    )
    
    is_approved = models.BooleanField(default=False, verbose_name='Одобрено')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Отзыв о занятии'
        verbose_name_plural = 'Отзывы о занятиях'
        unique_together = ['yoga_class', 'user']
    
    def __str__(self):
        return f'Отзыв от {self.user.email} на {self.yoga_class}'
    
    