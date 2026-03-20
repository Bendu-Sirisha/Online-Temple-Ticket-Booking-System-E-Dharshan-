from django.contrib import admin
from .models import Temple, TimeSlot, Booking

@admin.register(Temple)
class TempleAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'available_slots', 'total_slots', 'created_by', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'location', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at', 'created_by')
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'location', 'description', 'image')
        }),
        ('Slots', {
            'fields': ('available_slots', 'total_slots')
        }),
        ('Status & Metadata', {
            'fields': ('is_active', 'created_by', 'id', 'created_at', 'updated_at')
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # New object
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ('temple', 'day_of_week', 'start_time', 'end_time', 'available_slots', 'total_slots')
    list_filter = ('temple', 'day_of_week')
    search_fields = ('temple__name',)
    readonly_fields = ('id',)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_id', 'user', 'temple', 'number_of_tickets', 'status', 'created_at')
    list_filter = ('status', 'created_at', 'temple')
    search_fields = ('booking_id', 'user__username', 'temple__name')
    readonly_fields = ('id', 'booking_id', 'created_at', 'cancelled_at')
    fieldsets = (
        ('Booking Information', {
            'fields': ('id', 'booking_id', 'user', 'temple', 'timeslot', 'booking_date')
        }),
        ('Ticket Details', {
            'fields': ('number_of_tickets',)
        }),
        ('Status', {
            'fields': ('status', 'created_at', 'cancelled_at', 'cancellation_reason')
        }),
    )
