from django import forms
from django.utils import timezone
from .models import Booking, CancellationPolicy


class BookingForm(forms.ModelForm):
    """Форма создания/редактирования записи"""
    class Meta:
        model = Booking
        fields = ('notes', 'special_requests')
        widgets = {
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Дополнительные заметки...'
            }),
            'special_requests': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Особые пожелания (коврик, реквизит и т.д.)...'
            }),
        }


class CancellationForm(forms.Form):
    """Форма отмены записи"""
    reason = forms.ChoiceField(
        choices=[
            ('schedule', 'Изменение в расписании'),
            ('illness', 'Болезнь/недомогание'),
            ('emergency', 'Экстренная ситуация'),
            ('other', 'Другая причина'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    details = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Подробности (необязательно)...'
        })
    )
    request_refund = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Запросить возврат средств'
    )
    
    def __init__(self, *args, booking=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.booking = booking
        
        # Проверяем, возможен ли возврат
        if booking and booking.payment_status == 'paid':
            policy = CancellationPolicy.objects.filter(is_active=True).first()
            if policy:
                time_difference = (booking.yoga_class.start_time - timezone.now()).total_seconds() / 3600
                if time_difference >= policy.hours_before_class:
                    self.fields['request_refund'].initial = True
                    self.fields['request_refund'].help_text = f'Возврат {policy.refund_percentage}% от суммы'
                else:
                    self.fields['request_refund'].initial = False
                    self.fields['request_refund'].disabled = True
                    self.fields['request_refund'].help_text = 'Слишком поздно для возврата'


class WaitingListForm(forms.Form):
    """Форма добавления в лист ожидания"""
    notify_by_email = forms.BooleanField(
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Уведомлять по email о свободных местах'
    )
    notify_by_sms = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Уведомлять по SMS'
    )
    priority = forms.ChoiceField(
        required=False,
        choices=[
            ('high', 'Высокий приоритет (готов прийти в любое время)'),
            ('medium', 'Средний приоритет (только в указанное время)'),
            ('low', 'Низкий приоритет (только если отменят другие)'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        initial='medium'
    )