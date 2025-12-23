
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator



class User(AbstractUser):
    """Кастомная модель пользователя - ОДИН ЕДИНСТВЕННЫЙ КЛАСС User"""
    
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Номер телефона должен быть в формате: '+79991234567'"
    )
    
    
    email = models.EmailField(unique=True, verbose_name='Email')
    phone_number = models.CharField(
        validators=[phone_regex],
        max_length=17,
        blank=True,
        verbose_name='Номер телефона'
    )
    date_of_birth = models.DateField(null=True, blank=True, verbose_name='Дата рождения')
    avatar = models.ImageField(upload_to='avatars/', blank=True, verbose_name='Аватар')
    is_instructor = models.BooleanField(default=False, verbose_name='Инструктор')
    

    medical_notes = models.TextField(blank=True, verbose_name='Медицинские заметки')
    emergency_contact = models.CharField(max_length=255, blank=True, verbose_name='Контакт для экстренной связи')
    emergency_phone = models.CharField(
        validators=[phone_regex],
        max_length=17,
        blank=True,
        verbose_name='Телефон для экстренной связи'
    )
    

    email_notifications = models.BooleanField(default=True, verbose_name='Email уведомления')
    sms_notifications = models.BooleanField(default=False, verbose_name='SMS уведомления')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    
    class Meta:
        app_label = 'users'  # Важно!
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-date_joined']
    
    def __str__(self):
        return f'{self.get_full_name()} ({self.email})'
    
    def get_full_name(self):
        """Полное имя пользователя"""
        full_name = f'{self.first_name} {self.last_name}'.strip()
        return full_name if full_name else self.username


class InstructorProfile(models.Model):
    """Профиль инструктора"""
    

    user = models.OneToOneField(
        'User', 
        on_delete=models.CASCADE,
        related_name='instructor_profile',
        verbose_name='Пользователь'
    )
    
    SPECIALIZATION_CHOICES = [
        ('yoga', 'Йога'),
        ('pilates', 'Пилатес'),
        ('stretching', 'Стретчинг'),
        ('fitness', 'Фитнес'),
        ('meditation', 'Медитация'),
        ('other', 'Другое'),
    ]
    
    specialization = models.CharField(
        max_length=50,
        choices=SPECIALIZATION_CHOICES,
        verbose_name='Специализация'
    )
    certification = models.TextField(verbose_name='Сертификация')
    experience_years = models.IntegerField(default=0, verbose_name='Опыт работы (лет)')
    biography = models.TextField(blank=True, verbose_name='Биография')
    

    instagram = models.URLField(blank=True, verbose_name='Instagram')
    telegram = models.URLField(blank=True, verbose_name='Telegram')
    website = models.URLField(blank=True, verbose_name='Веб-сайт')
    
    rating = models.FloatField(default=0.0, verbose_name='Рейтинг')
    is_active = models.BooleanField(default=True, verbose_name='Активный')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        app_label = 'users'  # Важно!
        verbose_name = 'Профиль инструктора'
        verbose_name_plural = 'Профили инструкторов'
    
    def __str__(self):
        return f'Инструктор: {self.user.get_full_name()}'


class Membership(models.Model):
    """Абонементы пользователей"""
    
    MEMBERSHIP_TYPES = [
        ('single', 'Разовое посещение'),
        ('5_classes', '5 занятий'),
        ('10_classes', '10 занятий'),
        ('monthly', 'Месячный безлимит'),
        ('quarterly', 'Квартальный безлимит'),
        ('yearly', 'Годовой безлимит'),
    ]
    
    user = models.ForeignKey(
        'User',  
        on_delete=models.CASCADE,
        related_name='memberships',
        verbose_name='Пользователь'
    )
    membership_type = models.CharField(
        max_length=20,
        choices=MEMBERSHIP_TYPES,
        verbose_name='Тип абонемента'
    )
    remaining_classes = models.IntegerField(default=0, verbose_name='Осталось занятий')
    valid_from = models.DateField(verbose_name='Действует с')
    valid_until = models.DateField(verbose_name='Действует до')
    is_active = models.BooleanField(default=True, verbose_name='Активный')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        app_label = 'users' 
        verbose_name = 'Абонемент'
        verbose_name_plural = 'Абонементы'
    
    def __str__(self):
        return f'{self.user.email} - {self.get_membership_type_display()}'