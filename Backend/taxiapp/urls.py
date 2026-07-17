from django.urls import path
from taxiapp import views

urlpatterns = [
    # Module 1: Customer Management
    path('customers/add/', views.add_customer, name='add_customer'),
    path('customers/', views.list_customers, name='list_customers'),
    path('customers/update/<int:pk>/', views.update_customer, name='update_customer'),
    path('customers/delete/<int:pk>/', views.delete_customer, name='delete_customer'),
    path('customers/login/', views.login_customer, name='login_customer'),

    # Module 2: Driver Management
    path('drivers/add/', views.add_driver, name='add_driver'),
    path('drivers/', views.list_drivers, name='list_drivers'),
    path('drivers/update/<int:pk>/', views.update_driver, name='update_driver'),
    path('drivers/delete/<int:pk>/', views.delete_driver, name='delete_driver'),

    # Module 3: Vehicle Management
    path('vehicles/add/', views.add_vehicle, name='add_vehicle'),
    path('vehicles/', views.list_vehicles, name='list_vehicles'),
    path('vehicles/update/<int:pk>/', views.update_vehicle, name='update_vehicle'),
    path('vehicles/delete/<int:pk>/', views.delete_vehicle, name='delete_vehicle'),

    # Module 4: Ride Booking Management
    path('bookings/add/', views.add_booking, name='add_booking'),
    path('bookings/', views.list_bookings, name='list_bookings'),
    path('bookings/update/<int:pk>/', views.update_booking, name='update_booking'),
    path('bookings/delete/<int:pk>/', views.delete_booking, name='delete_booking'),

    # Module 5: Payment Management
    path('payments/add/', views.add_payment, name='add_payment'),
    path('payments/', views.list_payments, name='list_payments'),
    path('payments/update/<int:pk>/', views.update_payment, name='update_payment'),
    path('payments/delete/<int:pk>/', views.delete_payment, name='delete_payment'),
]
