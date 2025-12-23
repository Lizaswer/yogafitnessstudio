from django import forms
from django.utils import timezone
from .models import YogaClass, ClassReview


class ClassFilterForm(forms.Form):
    """Форма фильтрации занятий"""
    class_type = forms.ChoiceField(
        required=False,
        widget=forms.Select(attrs={'class': 'form-control form-control-sm'})
    )
    
    level = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'Любой уровень'),
            ('beginner', 'Начинающий'),
            ('intermediate', 'Средний'),
            ('advanced', 'Продвинутый'),
            ('all', 'Все уровни'),
        ],
        widget=forms.Select(attrs={'class': 'form-control form-control-sm'})
    )
    
    studio = forms.ChoiceField(
        required=False,
        widget=forms.Select(attrs={'class': 'form-control form-control-sm'})
    )
    
    date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control form-control-sm'
        })
    )
    
    sort = forms.ChoiceField(
        required=False,
        choices=[
            ('start_time', 'По дате'),
            ('price', 'По цене'),
            ('popular', 'По популярности'),
        ],
        widget=forms.Select(attrs={'class': 'form-control form-control-sm'})
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import ClassType, Studio
        
        class_types = ClassType.objects.filter(is_active=True)
        self.fields['class_type'].choices = [('', 'Все типы')] + [
            (ct.id, ct.name) for ct in class_types
        ]
        
        studios = Studio.objects.filter(is_active=True)
        self.fields['studio'].choices = [('', 'Все студии')] + [
            (s.id, s.name) for s in studios
        ]


class ClassReviewForm(forms.ModelForm):
    """Форма отзыва о занятии"""
    class Meta:
        model = ClassReview
        fields = ('rating', 'instructor_rating', 'studio_rating', 'content_rating', 'comment')
        widgets = {
            'rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '5',
                'step': '1'
            }),
            'instructor_rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '5',
                'step': '1'
            }),
            'studio_rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '5',
                'step': '1'
            }),
            'content_rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '5',
                'step': '1'
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Поделитесь вашими впечатлениями от занятия...'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})
    
    def clean(self):
        cleaned_data = super().clean()
        rating = cleaned_data.get('rating')
        
        if rating and (rating < 1 or rating > 5):
            raise forms.ValidationError('Рейтинг должен быть от 1 до 5')
        
        return cleaned_data


class ClassBookingForm(forms.Form):
    """Форма записи на занятие"""
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Особые пожелания или медицинские ограничения'
        })
    )
    use_membership = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    def __init__(self, *args, user=None, yoga_class=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.yoga_class = yoga_class