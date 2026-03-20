from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse, HttpResponseForbidden
from django.db import IntegrityError, transaction
from django.utils import timezone
from datetime import datetime, date
import json
from django.db.models import Q

from .models import Temple, TimeSlot, Booking

# ==================== AUTHENTICATION VIEWS ====================

def home(request):
    """Home page view with all temples"""
    temples = Temple.objects.filter(is_active=True)
    context = {
        'temples': temples,
    }
    return render(request, 'home.html', context)

@require_http_methods(["GET", "POST"])
def user_register(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        
        # Validation
        if not username or not email or not password:
            messages.error(request, 'All fields are required.')
            return redirect('user_register')
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('user_register')
        
        if len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters long.')
            return redirect('user_register')
        
        try:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists.')
                return redirect('user_register')
            
            if User.objects.filter(email=email).exists():
                messages.error(request, 'Email already registered.')
                return redirect('user_register')
            
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            messages.success(request, 'Registration successful! Please log in.')
            return redirect('user_login')
        
        except IntegrityError:
            messages.error(request, 'An error occurred during registration.')
            return redirect('user_register')
    
    return render(request, 'auth/user_register.html')

@require_http_methods(["GET", "POST"])
def user_login(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        
        if not username or not password:
            messages.error(request, 'Please enter username and password.')
            return redirect('user_login')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
            return redirect('user_login')
    
    return render(request, 'auth/user_login.html')

@login_required(login_url='user_login')
def user_logout(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

@login_required(login_url='user_login')
def dashboard(request):
    """User dashboard with bookings"""
    user_bookings = Booking.objects.filter(user=request.user).select_related('temple', 'timeslot').order_by('-created_at')
    temples = Temple.objects.filter(is_active=True)
    
    context = {
        'bookings': user_bookings,
        'temples': temples,
    }
    return render(request, 'user/dashboard.html', context)

@require_http_methods(["GET", "POST"])
def admin_login(request):
    """Admin login view"""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        
        if not username or not password:
            messages.error(request, 'Please enter username and password.')
            return redirect('admin_login')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_staff:
                login(request, user)
                messages.success(request, f'Welcome, {user.username}!')
                return redirect('admin_dashboard')
            else:
                messages.error(request, 'You do not have admin access.')
                return redirect('admin_login')
        else:
            messages.error(request, 'Invalid username or password.')
            return redirect('admin_login')
    
    return render(request, 'auth/admin_login.html')


@require_http_methods(["GET", "POST"])
def admin_register(request):
    """Admin registration view - creates staff users."""
    if request.user.is_authenticated:
        # If already logged in, redirect appropriately
        if request.user.is_staff:
            return redirect('admin_dashboard')
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        # Basic validation
        if not username or not email or not password:
            messages.error(request, 'All fields are required.')
            return redirect('admin_register')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('admin_register')

        if len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters long.')
            return redirect('admin_register')

        try:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists.')
                return redirect('admin_register')

            if User.objects.filter(email=email).exists():
                messages.error(request, 'Email already registered.')
                return redirect('admin_register')

            # Create user and mark as staff.
            user = User.objects.create_user(username=username, email=email, password=password)
            user.is_staff = True
            user.last_name = phone or ''
            user.save()

            messages.success(request, 'Admin account created. Please log in.')
            return redirect('admin_login')

        except IntegrityError:
            messages.error(request, 'An error occurred during registration.')
            return redirect('admin_register')

    return render(request, 'auth/admin_register.html')

@login_required(login_url='admin_login')
def admin_logout(request):
    """Admin logout view"""
    if not request.user.is_staff:
        return redirect('home')
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

@login_required(login_url='admin_login')
def admin_dashboard(request):
    """Admin dashboard"""
    if not request.user.is_staff:
        return redirect('home')
    
    # Search query (GET)
    q = request.GET.get('q', '').strip()

    # Get admin's temples (filter by search if provided)
    temples = Temple.objects.filter(created_by=request.user)
    if q:
        temples = temples.filter(Q(name__icontains=q) | Q(location__icontains=q) | Q(description__icontains=q))

    # Get all bookings for admin's temples
    bookings = Booking.objects.filter(temple__in=temples).select_related('user', 'temple', 'timeslot').order_by('-created_at')
    
    # Get stats
    total_temples = temples.count()
    total_bookings = bookings.count()
    confirmed_bookings = bookings.filter(status='confirmed').count()
    total_revenue = sum(b.number_of_tickets for b in bookings.filter(status='confirmed'))
    
    context = {
        'temples': temples,
        'bookings': bookings,
        'total_temples': total_temples,
        'total_bookings': total_bookings,
        'confirmed_bookings': confirmed_bookings,
        'total_revenue': total_revenue,
        'q': q,
    }
    return render(request, 'admin/dashboard.html', context)


# ==================== TEMPLE MANAGEMENT VIEWS ====================

@login_required(login_url='admin_login')
@require_http_methods(["GET", "POST"])
def add_temple(request):
    """Add new temple view"""
    if not request.user.is_staff:
        return redirect('home')
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        location = request.POST.get('location', '').strip()
        description = request.POST.get('description', '').strip()
        total_slots = request.POST.get('total_slots', 50)
        image = request.FILES.get('image')
        
        # Validation
        if not name or not location or not description:
            messages.error(request, 'Name, location, and description are required.')
            return redirect('add_temple')
        
        if Temple.objects.filter(name=name).exists():
            messages.error(request, 'Temple with this name already exists.')
            return redirect('add_temple')
        
        try:
            total_slots = int(total_slots) if total_slots else 50
            if total_slots <= 0:
                total_slots = 50
        except (ValueError, TypeError):
            total_slots = 50
        
        try:
            temple = Temple.objects.create(
                name=name,
                location=location,
                description=description,
                total_slots=total_slots,
                available_slots=total_slots,
                image=image,
                created_by=request.user,
            )
            messages.success(request, f'Temple "{name}" added successfully!')
            return redirect('admin_dashboard')
        except IntegrityError:
            messages.error(request, 'An error occurred while creating the temple.')
            return redirect('add_temple')
    
    return render(request, 'admin/add_temple.html')


@login_required(login_url='admin_login')
@require_http_methods(["GET", "POST"])
def edit_temple(request, temple_id):
    """Edit temple view"""
    if not request.user.is_staff:
        return redirect('home')
    
    temple = get_object_or_404(Temple, id=temple_id)
    
    # Check if user is the creator
    if temple.created_by != request.user:
        messages.error(request, 'You do not have permission to edit this temple.')
        return redirect('admin_dashboard')
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        location = request.POST.get('location', '').strip()
        description = request.POST.get('description', '').strip()
        total_slots = request.POST.get('total_slots', temple.total_slots)
        image = request.FILES.get('image')
        
        if not name or not location or not description:
            messages.error(request, 'Name, location, and description are required.')
            return redirect('edit_temple', temple_id=temple_id)
        
        try:
            total_slots = int(total_slots) if total_slots else temple.total_slots
            if total_slots <= 0:
                total_slots = temple.total_slots
        except (ValueError, TypeError):
            total_slots = temple.total_slots
        
        # Check if slot count is reduced
        slot_difference = total_slots - temple.total_slots
        available_difference = total_slots - temple.available_slots
        
        temple.name = name
        temple.location = location
        temple.description = description
        temple.total_slots = total_slots
        temple.available_slots = available_difference
        
        if image:
            temple.image = image
        
        temple.save()
        messages.success(request, 'Temple updated successfully!')
        return redirect('admin_dashboard')
    
    context = {
        'temple': temple,
    }
    return render(request, 'admin/edit_temple.html', context)


@login_required(login_url='admin_login')
@require_http_methods(["POST"])
def delete_temple(request, temple_id):
    """Delete temple view"""
    if not request.user.is_staff:
        return redirect('home')
    
    temple = get_object_or_404(Temple, id=temple_id)
    
    # Check if user is the creator
    if temple.created_by != request.user:
        messages.error(request, 'You do not have permission to delete this temple.')
        return redirect('admin_dashboard')
    
    # Check if there are active bookings
    active_bookings = Booking.objects.filter(temple=temple, status__in=['confirmed', 'pending']).count()
    if active_bookings > 0:
        messages.error(request, 'Cannot delete temple with active bookings.')
        return redirect('admin_dashboard')
    
    temple_name = temple.name
    temple.delete()
    messages.success(request, f'Temple "{temple_name}" deleted successfully!')
    return redirect('admin_dashboard')


@login_required(login_url='admin_login')
@require_http_methods(["GET", "POST"])
def add_timeslot(request, temple_id):
    """Add time slot to temple"""
    if not request.user.is_staff:
        return redirect('home')
    
    temple = get_object_or_404(Temple, id=temple_id)
    
    if temple.created_by != request.user:
        messages.error(request, 'You do not have permission.')
        return redirect('admin_dashboard')
    
    if request.method == 'POST':
        day_of_week = request.POST.get('day_of_week')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        slots = request.POST.get('slots', 10)
        
        if not day_of_week or not start_time or not end_time:
            messages.error(request, 'All fields are required.')
            return redirect('add_timeslot', temple_id=temple_id)
        
        try:
            slots = int(slots) if slots else 10
            if slots <= 0:
                slots = 10
        except (ValueError, TypeError):
            slots = 10
        
        try:
            timeslot = TimeSlot.objects.create(
                temple=temple,
                day_of_week=day_of_week,
                start_time=start_time,
                end_time=end_time,
                total_slots=slots,
                available_slots=slots,
            )
            messages.success(request, 'Time slot added successfully!')
            return redirect('admin_dashboard')
        except IntegrityError:
            messages.error(request, 'This time slot already exists.')
            return redirect('add_timeslot', temple_id=temple_id)
    
    context = {
        'temple': temple,
        'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
    }
    return render(request, 'admin/add_timeslot.html', context)


# ==================== BOOKING VIEWS ====================

@login_required(login_url='user_login')
@require_http_methods(["GET", "POST"])
def book_temple(request, temple_id):
    """Book a temple"""
    temple = get_object_or_404(Temple, id=temple_id)
    
    if not temple.is_active:
        messages.error(request, 'This temple is not available for booking.')
        return redirect('home')
    
    if request.method == 'POST':
        try:
            number_of_tickets = int(request.POST.get('number_of_tickets', 1))
            booking_date = request.POST.get('booking_date')
            timeslot_id = request.POST.get('timeslot_id')
            
            if number_of_tickets <= 0:
                number_of_tickets = 1
            
            if not booking_date:
                messages.error(request, 'Please select a booking date.')
                return redirect('book_temple', temple_id=temple_id)
            
            # Parse and validate booking date
            booking_date_obj = datetime.strptime(booking_date, '%Y-%m-%d').date()
            if booking_date_obj < date.today():
                messages.error(request, 'Cannot book for past dates.')
                return redirect('book_temple', temple_id=temple_id)
            
            timeslot = None
            if timeslot_id:
                try:
                    timeslot = TimeSlot.objects.get(id=timeslot_id, temple=temple)
                except TimeSlot.DoesNotExist:
                    messages.error(request, 'Invalid time slot selected.')
                    return redirect('book_temple', temple_id=temple_id)
            
            # Check available slots
            if timeslot:
                if timeslot.available_slots < number_of_tickets:
                    messages.error(request, f'Only {timeslot.available_slots} slots available in this time slot.')
                    return redirect('book_temple', temple_id=temple_id)
            elif temple.available_slots < number_of_tickets:
                messages.error(request, f'Only {temple.available_slots} slots available.')
                return redirect('book_temple', temple_id=temple_id)
            
            # Check for existing booking on same date/timeslot
            existing_booking = Booking.objects.filter(
                user=request.user,
                temple=temple,
                booking_date=booking_date_obj,
                timeslot=timeslot,
                status__in=['confirmed', 'pending']
            ).first()
            
            if existing_booking:
                messages.error(request, 'You already have a booking for this temple on this date and time.')
                return redirect('book_temple', temple_id=temple_id)
            
            # Create booking with transaction
            with transaction.atomic():
                booking = Booking.objects.create(
                    user=request.user,
                    temple=temple,
                    timeslot=timeslot,
                    number_of_tickets=number_of_tickets,
                    booking_date=booking_date_obj,
                    status='confirmed',
                )
                
                # Deduct slots
                if timeslot:
                    timeslot.available_slots -= number_of_tickets
                    timeslot.save()
                
                temple.available_slots -= number_of_tickets
                temple.save()
            
            messages.success(request, f'Booking confirmed! Your booking ID is {booking.booking_id}')
            return redirect('dashboard')
        
        except (ValueError, TypeError) as e:
            messages.error(request, 'Invalid input. Please check your entries.')
            return redirect('book_temple', temple_id=temple_id)
        except Exception as e:
            messages.error(request, 'An error occurred while processing your booking.')
            return redirect('book_temple', temple_id=temple_id)
    
    # Get available timeslots
    timeslots = temple.timeslots.all()
    context = {
        'temple': temple,
        'timeslots': timeslots,
        'days': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
    }
    return render(request, 'bookings/book_temple.html', context)


@login_required(login_url='user_login')
@require_http_methods(["POST"])
def cancel_booking(request, booking_id):
    """Cancel a booking"""
    booking = get_object_or_404(Booking, id=booking_id)
    
    # Check ownership
    if booking.user != request.user:
        messages.error(request, 'You do not have permission to cancel this booking.')
        return redirect('dashboard')
    
    if booking.status == 'cancelled':
        messages.warning(request, 'This booking is already cancelled.')
        return redirect('dashboard')
    
    reason = request.POST.get('reason', 'User requested cancellation')
    
    # Cancel booking with transaction
    with transaction.atomic():
        booking.cancel(reason=reason)
    
    messages.success(request, f'Booking {booking.booking_id} has been cancelled successfully.')
    return redirect('dashboard')


@login_required(login_url='admin_login')
@require_http_methods(["GET"])
def view_booking_details(request, booking_id):
    """View booking details (admin)"""
    if not request.user.is_staff:
        return redirect('home')
    
    booking = get_object_or_404(Booking, id=booking_id)
    
    # Check if booking is for admin's temple
    if booking.temple.created_by != request.user:
        messages.error(request, 'You do not have permission to view this booking.')
        return redirect('admin_dashboard')
    
    context = {
        'booking': booking,
    }
    return render(request, 'admin/booking_details.html', context)
