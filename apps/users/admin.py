from django.contrib import admin
from django.contrib.auth.models import Group

# Отменяем стандартную регистрацию
admin.site.unregister(Group)

# Регистрируем с русскими названиями
@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    
    class Meta:
        verbose_name = 'Группа'
        verbose_name_plural = 'Группы'
