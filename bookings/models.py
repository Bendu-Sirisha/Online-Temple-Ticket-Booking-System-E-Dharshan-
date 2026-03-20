from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid

class Temple(models.Model):
    """Temple model to store temple information"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, unique=True)
    location = models.CharField(max_length=300)
    description = models.TextField()
    image = models.ImageField(upload_to='temples/', null=True, blank=True)
    available_slots = models.IntegerField(default=50)
    total_slots = models.IntegerField(default=50)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='temples_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Temple'
        verbose_name_plural = 'Temples'
    
    def __str__(self):
        return self.name


class TimeSlot(models.Model):
    """Time slots for each temple"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    temple = models.ForeignKey(Temple, on_delete=models.CASCADE, related_name='timeslots')
    start_time = models.TimeField()
    end_time = models.TimeField()
    available_slots = models.IntegerField(default=10)
    total_slots = models.IntegerField(default=10)
    day_of_week = models.CharField(max_length=10, choices=[
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
        ('Sunday', 'Sunday'),
    ])
    
    class Meta:
        ordering = ['day_of_week', 'start_time']
        unique_together = ('temple', 'day_of_week', 'start_time', 'end_time')
    
    def __str__(self):
        return f"{self.temple.name} - {self.day_of_week} {self.start_time}-{self.end_time}"


class Booking(models.Model):
    """Booking model to store user bookings"""
    BOOKING_STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('pending', 'Pending'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    booking_id = models.CharField(max_length=50, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    temple = models.ForeignKey(Temple, on_delete=models.CASCADE, related_name='bookings')
    timeslot = models.ForeignKey(TimeSlot, on_delete=models.SET_NULL, null=True, blank=True, related_name='bookings')
    number_of_tickets = models.IntegerField(default=1)
    booking_date = models.DateField()
    status = models.CharField(max_length=20, choices=BOOKING_STATUS_CHOICES, default='confirmed')
    created_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ('user', 'temple', 'booking_date', 'timeslot')
    
    def save(self, *args, **kwargs):
        if not self.booking_id:
            # Generate unique booking ID
            self.booking_id = f"BK-{self.user.id}-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)
    
    def cancel(self, reason=''):
        """Cancel the booking and restore slots"""
        if self.status != 'cancelled':
            self.status = 'cancelled'
            self.cancelled_at = timezone.now()
            self.cancellation_reason = reason
            
            # Restore slots
            if self.timeslot:
                self.timeslot.available_slots += self.number_of_tickets
                self.timeslot.save()
            
            self.temple.available_slots += self.number_of_tickets
            self.temple.save()
            self.save()
    
    def __str__(self):
        return f"{self.booking_id} - {self.user.username} - {self.temple.name}"
