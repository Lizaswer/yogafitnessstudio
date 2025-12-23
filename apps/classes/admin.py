from django.contrib import admin
from django.utils.html import format_html
from .models import Studio, ClassType, YogaClass, ClassReview


@admin.register(Studio)
class StudioAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'capacity', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'address', 'description')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'address', 'description', 'capacity')
        }),
        ('Контакты', {
            'fields': ('phone', 'email'),
            'classes': ('collapse',)
        }),
        ('Координаты', {
            'fields': ('latitude', 'longitude'),
            'classes': ('collapse',)
        }),
        ('Оснащение', {
            'fields': ('amenities',),
            'classes': ('collapse',)
        }),
        ('Статус', {'fields': ('is_active',)}),
        ('Метаданные', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ClassType)
class ClassTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration', 'level', 'max_participants', 'is_active')
    list_filter = ('level', 'is_active')
    search_fields = ('name', 'description')
    readonly_fields = ('color_preview',)
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'description', 'duration', 'level')
        }),
        ('Внешний вид', {
            'fields': ('color', 'color_preview', 'icon')
        }),
        ('Лимиты', {
            'fields': ('max_participants',)
        }),
        ('Статус', {'fields': ('is_active',)}),
    )
    
    def color_preview(self, obj):
        if obj.color:
            return format_html(
                '<div style="width: 30px; height: 20px; background-color: {}; border: 1px solid #ccc;"></div>',
                obj.color
            )
        return "-"
    color_preview.short_description = "Предпросмотр цвета"


@admin.register(YogaClass)
class YogaClassAdmin(admin.ModelAdmin):
    list_display = ('class_type', 'instructor', 'studio', 'start_time', 'price', 'status', 'available_spots_display')
    list_filter = ('status', 'class_type', 'studio', 'start_time')
    search_fields = ('class_type__name', 'instructor__username', 'studio__name')
    readonly_fields = ('available_spots', 'created_at', 'updated_at')
    date_hierarchy = 'start_time'
    fieldsets = (
        ('Основная информация', {
            'fields': ('class_type', 'instructor', 'studio')
        }),
        ('Время проведения', {
            'fields': ('start_time', 'end_time')
        }),
        ('Цена и оплата', {
            'fields': ('price', 'is_free')
        }),
        ('Лимиты участников', {
            'fields': ('max_participants', 'min_participants', 'available_spots')
        }),
        ('Дополнительная информация', {
            'fields': ('notes', 'requirements', 'equipment_needed'),
            'classes': ('collapse',)
        }),
        ('Статус', {'fields': ('status',)}),
        ('Метаданные', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def available_spots_display(self, obj):
        spots = obj.available_spots()
        if spots == 0:
            return format_html('<span style="color: red;">Мест нет</span>')
        elif spots < 5:
            return format_html('<span style="color: orange;">{} мест</span>', spots)
        else:
            return format_html('<span style="color: green;">{} мест</span>', spots)
    available_spots_display.short_description = 'Свободные места'


class ClassReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'class_item', 'get_instructor_rating', 'get_is_approved', 'get_created_at')
    
    def get_instructor_rating(self, obj):
        return obj.instructor_rating if hasattr(obj, 'instructor_rating') else 'Н/Д'
    get_instructor_rating.short_description = 'Оценка инструктора'
    
    def get_is_approved(self, obj):
        return obj.is_approved if hasattr(obj, 'is_approved') else 'Нет'
    get_is_approved.short_description = 'Одобрено'
    
    def get_created_at(self, obj):
        return obj.created_at if hasattr(obj, 'created_at') else 'Н/Д'
    get_created_at.short_description = 'Дата создания'