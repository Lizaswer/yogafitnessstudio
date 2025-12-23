from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Booking, WaitingList, CancellationPolicy
from apps.classes.models import YogaClass
from apps.users.models import Membership

@login_required
def book_class(request, class_id):
    """Запись на занятие"""
    yoga_class = get_object_or_404(YogaClass, id=class_id)
    

    if yoga_class.is_past():
        messages.error(request, 'Это занятие уже прошло.')
        return redirect('classes:detail', pk=class_id)
    
    if yoga_class.status == 'cancelled':
        messages.error(request, 'Это занятие отменено.')
        return redirect('classes:detail', pk=class_id)
    

    existing_booking = Booking.objects.filter(
        user=request.user,
        yoga_class=yoga_class
    ).exists()
    
    if existing_booking:
        messages.warning(request, 'Вы уже записаны на это занятие.')
        return redirect('classes:detail', pk=class_id)
    

    available_spots = yoga_class.available_spots()
    
    if available_spots > 0:
    
        booking = Booking.objects.create(
            user=request.user,
            yoga_class=yoga_class,
            status='confirmed',
            payment_status='paid' if yoga_class.is_free else 'pending'
        )
        
    
        if not yoga_class.is_free:
            membership = Membership.objects.filter(
                user=request.user,
                is_active=True,
                remaining_classes__gt=0
            ).first()
            
            if membership:
                membership.remaining_classes -= 1
                if membership.remaining_classes == 0:
                    membership.is_active = False
                membership.save()
                booking.payment_status = 'paid'
                booking.save()
        
        messages.success(request, 'Вы успешно записались на занятие!')
        
    else:
        
        position = WaitingList.objects.filter(yoga_class=yoga_class).count() + 1
        WaitingList.objects.create(
            yoga_class=yoga_class,
            user=request.user,
            position=position
        )
        
        booking = Booking.objects.create(
            user=request.user,
            yoga_class=yoga_class,
            status='waiting',
            payment_status='pending'
        )
        
        messages.info(request, f'Занятие заполнено. Вы добавлены в лист ожидания (позиция {position}).')
    
    return redirect('bookings:list')

@login_required
def cancel_booking(request, booking_id):
    """Отмена записи"""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.status == 'cancelled':
        messages.warning(request, 'Эта запись уже отменена.')
        return redirect('bookings:list')
    

    time_difference = (booking.yoga_class.start_time - timezone.now()).total_seconds() / 3600
    policy = CancellationPolicy.objects.filter(is_active=True).first()
    
    can_cancel_free = False
    if policy and time_difference >= policy.hours_before_class:
        can_cancel_free = True
    
    if request.method == 'POST':
        booking.status = 'cancelled'
        booking.save()
    
        if booking.payment_status == 'paid' and can_cancel_free:
            booking.payment_status = 'refunded'
            booking.save()
            
            
            if booking.yoga_class.price == 0: 
                membership = Membership.objects.filter(
                    user=request.user,
                    membership_type__in=['5_classes', '10_classes']
                ).first()
                if membership:
                    membership.remaining_classes += 1
                    membership.is_active = True
                    membership.save()
        
        messages.success(request, 'Запись успешно отменена.')
        
        # Проверить лист ожидания
        check_waiting_list(booking.yoga_class)
        
        return redirect('bookings:list')
    
    context = {
        'booking': booking,
        'can_cancel_free': can_cancel_free,
        'time_difference': time_difference,
    }
    return render(request, 'bookings/cancel.html', context)

@login_required
def booking_list(request):
    """Список записей пользователя"""
    bookings = Booking.objects.filter(user=request.user).select_related(
        'yoga_class', 'yoga_class__class_type', 'yoga_class__instructor'
    ).order_by('-yoga_class__start_time')
    
    context = {
        'bookings': bookings,
        'active_tab': 'bookings',
    }
    return render(request, 'bookings/list.html', context)

@login_required
def booking_detail(request, booking_id):
    """Детали записи"""
    booking = get_object_or_404(
        Booking.objects.select_related(
            'yoga_class',
            'yoga_class__class_type',
            'yoga_class__instructor',
            'yoga_class__studio'
        ),
        id=booking_id,
        user=request.user
    )
    
    context = {
        'booking': booking,
    }
    return render(request, 'bookings/detail.html', context)

@require_POST
@login_required
def check_in(request, booking_id):
    """Отметить посещение (для администраторов/инструкторов)"""
    booking = get_object_or_404(Booking, id=booking_id)
    
    if not request.user.is_staff and not request.user.is_instructor:
        return JsonResponse({'error': 'Недостаточно прав'}, status=403)
    
    if booking.yoga_class.instructor != request.user and not request.user.is_staff:
        return JsonResponse({'error': 'Вы не ведете это занятие'}, status=403)
    
    booking.status = 'attended'
    booking.save()
    
    return JsonResponse({'success': True, 'status': 'attended'})

def check_waiting_list(yoga_class):
    """Проверить лист ожидания при отмене записи"""
    waiting_entry = WaitingList.objects.filter(
        yoga_class=yoga_class
    ).order_by('position').first()
    
    if waiting_entry and yoga_class.available_spots() > 0:
    
        booking = Booking.objects.get(
            user=waiting_entry.user,
            yoga_class=yoga_class,
            status='waiting'
        )
        booking.status = 'confirmed'
        booking.save()
        
    
        waiting_entry.delete()
        
        
        update_waiting_list_positions(yoga_class)
        
        return True
    
    return False

def update_waiting_list_positions(yoga_class):
    """Обновить позиции в листе ожидания"""
    entries = WaitingList.objects.filter(yoga_class=yoga_class).order_by('position')
    
    for index, entry in enumerate(entries, start=1):
        if entry.position != index:
            entry.position = index
            entry.save()