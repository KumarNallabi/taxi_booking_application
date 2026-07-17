"""
db.py - Database models for the Taxi Booking Application.

Contains the 5 core modules:
  1. Customer
  2. Driver
  3. Vehicle
  4. Ride Booking
  5. Payment

NOTE: Django requires model classes to be discoverable via <app>/models.py
for migrations to work automatically, so models.py simply re-exports
everything defined here (see models.py).
"""
from django.db import models


class Customer(models.Model):
    customer_id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    address = models.CharField(max_length=255, blank=True, default='')
    password = models.CharField(max_length=128)

    class Meta:
        db_table = 'customers'

    def __str__(self):
        return self.full_name

    def to_dict(self):
        return {
            'customer_id': self.customer_id,
            'full_name': self.full_name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
        }


class Driver(models.Model):
    AVAILABLE = 'Available'
    BUSY = 'Busy'
    OFFLINE = 'Offline'
    AVAILABILITY_CHOICES = [
        (AVAILABLE, 'Available'),
        (BUSY, 'Busy'),
        (OFFLINE, 'Offline'),
    ]

    driver_id = models.AutoField(primary_key=True)
    driver_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    license_number = models.CharField(max_length=50, unique=True)
    experience = models.IntegerField(default=0)
    availability = models.CharField(
        max_length=20, choices=AVAILABILITY_CHOICES, default=AVAILABLE
    )

    class Meta:
        db_table = 'drivers'

    def __str__(self):
        return self.driver_name

    def to_dict(self):
        return {
            'driver_id': self.driver_id,
            'driver_name': self.driver_name,
            'email': self.email,
            'phone': self.phone,
            'license_number': self.license_number,
            'experience': self.experience,
            'availability': self.availability,
        }


class Vehicle(models.Model):
    SEDAN = 'Sedan'
    HATCHBACK = 'Hatchback'
    SUV = 'SUV'
    AUTO = 'Auto'
    BIKE = 'Bike'
    LUXURY = 'Luxury'
    VEHICLE_TYPE_CHOICES = [
        (SEDAN, 'Sedan'),
        (HATCHBACK, 'Hatchback'),
        (SUV, 'SUV'),
        (AUTO, 'Auto'),
        (BIKE, 'Bike'),
        (LUXURY, 'Luxury'),
    ]

    vehicle_id = models.AutoField(primary_key=True)
    driver_name = models.CharField(max_length=150)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPE_CHOICES)
    vehicle_number = models.CharField(max_length=20, unique=True)
    seating_capacity = models.IntegerField(default=4)
    model = models.CharField(max_length=100)

    class Meta:
        db_table = 'vehicles'

    def __str__(self):
        return f"{self.vehicle_number} ({self.model})"

    def to_dict(self):
        return {
            'vehicle_id': self.vehicle_id,
            'driver_name': self.driver_name,
            'vehicle_type': self.vehicle_type,
            'vehicle_number': self.vehicle_number,
            'seating_capacity': self.seating_capacity,
            'model': self.model,
        }


class Booking(models.Model):
    REQUESTED = 'Requested'
    ACCEPTED = 'Accepted'
    IN_PROGRESS = 'In Progress'
    COMPLETED = 'Completed'
    CANCELLED = 'Cancelled'
    RIDE_STATUS_CHOICES = [
        (REQUESTED, 'Requested'),
        (ACCEPTED, 'Accepted'),
        (IN_PROGRESS, 'In Progress'),
        (COMPLETED, 'Completed'),
        (CANCELLED, 'Cancelled'),
    ]

    booking_id = models.AutoField(primary_key=True)
    customer_name = models.CharField(max_length=150)
    driver_name = models.CharField(max_length=150)
    pickup_location = models.CharField(max_length=255)
    drop_location = models.CharField(max_length=255)
    booking_date = models.DateField()
    fare = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    ride_status = models.CharField(
        max_length=20, choices=RIDE_STATUS_CHOICES, default=REQUESTED
    )

    class Meta:
        db_table = 'bookings'

    def __str__(self):
        return f"Booking #{self.booking_id} - {self.customer_name}"

    def to_dict(self):
        return {
            'booking_id': self.booking_id,
            'customer_name': self.customer_name,
            'driver_name': self.driver_name,
            'pickup_location': self.pickup_location,
            'drop_location': self.drop_location,
            'booking_date': str(self.booking_date),
            'fare': float(self.fare),
            'ride_status': self.ride_status,
        }


class Payment(models.Model):
    UPI = 'UPI'
    CREDIT_CARD = 'Credit Card'
    DEBIT_CARD = 'Debit Card'
    WALLET = 'Wallet'
    CASH = 'Cash'
    PAYMENT_METHOD_CHOICES = [
        (UPI, 'UPI'),
        (CREDIT_CARD, 'Credit Card'),
        (DEBIT_CARD, 'Debit Card'),
        (WALLET, 'Wallet'),
        (CASH, 'Cash'),
    ]

    SUCCESS = 'Success'
    PENDING = 'Pending'
    FAILED = 'Failed'
    PAYMENT_STATUS_CHOICES = [
        (SUCCESS, 'Success'),
        (PENDING, 'Pending'),
        (FAILED, 'Failed'),
    ]

    payment_id = models.AutoField(primary_key=True)
    booking_id = models.IntegerField()
    customer_name = models.CharField(max_length=150)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    payment_status = models.CharField(
        max_length=20, choices=PAYMENT_STATUS_CHOICES, default=PENDING
    )
    transaction_id = models.CharField(max_length=100, unique=True)
    payment_date = models.DateField()

    class Meta:
        db_table = 'payments'

    def __str__(self):
        return f"Payment #{self.payment_id} - {self.transaction_id}"

    def to_dict(self):
        return {
            'payment_id': self.payment_id,
            'booking_id': self.booking_id,
            'customer_name': self.customer_name,
            'amount': float(self.amount),
            'payment_method': self.payment_method,
            'payment_status': self.payment_status,
            'transaction_id': self.transaction_id,
            'payment_date': str(self.payment_date),
        }
