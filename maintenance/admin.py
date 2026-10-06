from django.contrib import admin
from .models import VisitRequest, Elevator, MaintenanceContract, ServiceRecord, MaintenanceService


@admin.register(VisitRequest)
class VisitRequestAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'mobile', 'request_type', 'status', 'created_at')
    list_filter = ('request_type', 'status', 'created_at')
    search_fields = ('full_name', 'mobile')


@admin.register(Elevator)
class ElevatorAdmin(admin.ModelAdmin):
    list_display = ('name', 'client', 'project', 'elevator_type', 'is_active')
    list_filter = ('elevator_type', 'is_active')
    search_fields = ('name', 'client__Cname', 'client__tel', 'address')


@admin.register(MaintenanceContract)
class MaintenanceContractAdmin(admin.ModelAdmin):
    list_display = (
        'contract_number', 'client', 'elevator',
        'start_date', 'end_date', 'status', 'amount',
    )
    list_filter = ('status', 'start_date', 'end_date')
    search_fields = (
        'contract_number', 'client__Cname',
        'client__tel', 'elevator__name',
    )


@admin.register(ServiceRecord)
class ServiceRecordAdmin(admin.ModelAdmin):
    list_display = (
        'elevator', 'contract', 'service_date',
        'next_service_date', 'status', 'technician_name',
    )
    list_filter = ('status', 'service_date')
    search_fields = (
        'elevator__name', 'contract__contract_number',
        'technician_name',
    )

@admin.register(MaintenanceService)
class MaintenanceServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_featured', 'is_active', 'sort_order', 'updated_at')
    list_filter = ('is_featured', 'is_active')
    search_fields = ('title', 'short_description', 'description')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('is_featured', 'is_active', 'sort_order')
