from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['receipt_number', 'student', 'amount', 'method', 'status', 'paid_at']
    list_filter = ['status', 'method', 'semester']
    search_fields = ['receipt_number', 'transaction_id', 'student__student_id']
    readonly_fields = ['receipt_number', 'paid_at', 'updated_at']
