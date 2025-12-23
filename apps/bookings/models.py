from django.db import models 
from django.conf import settings

class Booking(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    yoga_class = models.ForeignKey('classes.YogaClass', on_delete=models.CASCADE)
    booking_date = models.DateTimeField(auto_now_add=True, verbose_name='Дата бронирования')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed', verbose_name='Статус')
    notes = models.TextField(blank=True, verbose_name='Примечания')
    
    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-booking_date']

    def __str__(self):
        return f"Бронирование {self.id} - {self.user.username}"

class WaitingList(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='waiting_lists'
    )
    yoga_class = models.ForeignKey('classes.YogaClass', on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления в лист ожидания')
    
    class Meta:
        verbose_name = 'Лист ожидания'
        verbose_name_plural = 'Листы ожидания'
        ordering = ['joined_at']
        unique_together = ['user', 'yoga_class'] 
    def __str__(self):
        return f"Лист ожидания: {self.user.username} для {self.yoga_class.name}"

