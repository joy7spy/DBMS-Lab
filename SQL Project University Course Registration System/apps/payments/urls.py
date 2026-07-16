from django.urls import path
from . import views

urlpatterns = [
    path('', views.payment_dashboard, name='payment_dashboard'),
    path('pay/', views.make_payment, name='make_payment'),
    path('history/', views.payment_history, name='payment_history'),
    path('receipt/<int:payment_id>/', views.payment_receipt, name='payment_receipt'),
]
