"""
views.py - Function-Based Views implementing the REST APIs for all
5 modules: Customer, Driver, Vehicle, Ride Booking, Payment.

Each module exposes 4 endpoints:
    POST   /<resource>/add/
    GET    /<resource>/
    PUT    /<resource>/update/<id>/
    DELETE /<resource>/delete/<id>/
"""
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from taxiapp.db import Customer, Driver, Vehicle, Booking, Payment


def _parse_body(request):
    """Safely parse a JSON request body into a dict."""
    if not request.body:
        return {}
    try:
        return json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None


def _error(message, status=400):
    return JsonResponse({'success': False, 'error': message}, status=status)


# ---------------------------------------------------------------------------
# Module 1: Customer Management
# ---------------------------------------------------------------------------

@csrf_exempt
@require_http_methods(['POST'])
def add_customer(request):
    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    required = ['full_name', 'email', 'phone', 'password']
    missing = [f for f in required if not data.get(f)]
    if missing:
        return _error(f"Missing required field(s): {', '.join(missing)}")

    if Customer.objects.filter(email=data['email']).exists():
        return _error('A customer with this email already exists', status=409)

    customer = Customer.objects.create(
        full_name=data['full_name'],
        email=data['email'],
        phone=data['phone'],
        address=data.get('address', ''),
        password=data['password'],
    )
    return JsonResponse({'success': True, 'data': customer.to_dict()}, status=201)


@csrf_exempt
@require_http_methods(['GET'])
def list_customers(request):
    customers = [c.to_dict() for c in Customer.objects.all().order_by('customer_id')]
    return JsonResponse({'success': True, 'data': customers}, status=200)


@csrf_exempt
@require_http_methods(['PUT'])
def update_customer(request, pk):
    try:
        customer = Customer.objects.get(pk=pk)
    except Customer.DoesNotExist:
        return _error('Customer not found', status=404)

    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    for field in ['full_name', 'email', 'phone', 'address', 'password']:
        if field in data:
            setattr(customer, field, data[field])
    customer.save()
    return JsonResponse({'success': True, 'data': customer.to_dict()}, status=200)


@csrf_exempt
@require_http_methods(['POST'])
def login_customer(request):
    """Simple login check used by the frontend's login form."""
    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return _error('Email and password are required')

    try:
        customer = Customer.objects.get(email=email, password=password)
    except Customer.DoesNotExist:
        return _error('Invalid email or password', status=401)

    return JsonResponse({'success': True, 'data': customer.to_dict()}, status=200)


@csrf_exempt
@require_http_methods(['DELETE'])
def delete_customer(request, pk):
    try:
        customer = Customer.objects.get(pk=pk)
    except Customer.DoesNotExist:
        return _error('Customer not found', status=404)
    customer.delete()
    return JsonResponse({'success': True, 'message': 'Customer deleted'}, status=200)


# ---------------------------------------------------------------------------
# Module 2: Driver Management
# ---------------------------------------------------------------------------

@csrf_exempt
@require_http_methods(['POST'])
def add_driver(request):
    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    required = ['driver_name', 'email', 'phone', 'license_number']
    missing = [f for f in required if not data.get(f)]
    if missing:
        return _error(f"Missing required field(s): {', '.join(missing)}")

    if Driver.objects.filter(email=data['email']).exists():
        return _error('A driver with this email already exists', status=409)

    driver = Driver.objects.create(
        driver_name=data['driver_name'],
        email=data['email'],
        phone=data['phone'],
        license_number=data['license_number'],
        experience=data.get('experience', 0),
        availability=data.get('availability', Driver.AVAILABLE),
    )
    return JsonResponse({'success': True, 'data': driver.to_dict()}, status=201)


@csrf_exempt
@require_http_methods(['GET'])
def list_drivers(request):
    drivers = [d.to_dict() for d in Driver.objects.all().order_by('driver_id')]
    return JsonResponse({'success': True, 'data': drivers}, status=200)


@csrf_exempt
@require_http_methods(['PUT'])
def update_driver(request, pk):
    try:
        driver = Driver.objects.get(pk=pk)
    except Driver.DoesNotExist:
        return _error('Driver not found', status=404)

    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    for field in ['driver_name', 'email', 'phone', 'license_number', 'experience', 'availability']:
        if field in data:
            setattr(driver, field, data[field])
    driver.save()
    return JsonResponse({'success': True, 'data': driver.to_dict()}, status=200)


@csrf_exempt
@require_http_methods(['DELETE'])
def delete_driver(request, pk):
    try:
        driver = Driver.objects.get(pk=pk)
    except Driver.DoesNotExist:
        return _error('Driver not found', status=404)
    driver.delete()
    return JsonResponse({'success': True, 'message': 'Driver deleted'}, status=200)


# ---------------------------------------------------------------------------
# Module 3: Vehicle Management
# ---------------------------------------------------------------------------

@csrf_exempt
@require_http_methods(['POST'])
def add_vehicle(request):
    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    required = ['driver_name', 'vehicle_type', 'vehicle_number', 'model']
    missing = [f for f in required if not data.get(f)]
    if missing:
        return _error(f"Missing required field(s): {', '.join(missing)}")

    if Vehicle.objects.filter(vehicle_number=data['vehicle_number']).exists():
        return _error('A vehicle with this number already exists', status=409)

    vehicle = Vehicle.objects.create(
        driver_name=data['driver_name'],
        vehicle_type=data['vehicle_type'],
        vehicle_number=data['vehicle_number'],
        seating_capacity=data.get('seating_capacity', 4),
        model=data['model'],
    )
    return JsonResponse({'success': True, 'data': vehicle.to_dict()}, status=201)


@csrf_exempt
@require_http_methods(['GET'])
def list_vehicles(request):
    vehicles = [v.to_dict() for v in Vehicle.objects.all().order_by('vehicle_id')]
    return JsonResponse({'success': True, 'data': vehicles}, status=200)


@csrf_exempt
@require_http_methods(['PUT'])
def update_vehicle(request, pk):
    try:
        vehicle = Vehicle.objects.get(pk=pk)
    except Vehicle.DoesNotExist:
        return _error('Vehicle not found', status=404)

    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    for field in ['driver_name', 'vehicle_type', 'vehicle_number', 'seating_capacity', 'model']:
        if field in data:
            setattr(vehicle, field, data[field])
    vehicle.save()
    return JsonResponse({'success': True, 'data': vehicle.to_dict()}, status=200)


@csrf_exempt
@require_http_methods(['DELETE'])
def delete_vehicle(request, pk):
    try:
        vehicle = Vehicle.objects.get(pk=pk)
    except Vehicle.DoesNotExist:
        return _error('Vehicle not found', status=404)
    vehicle.delete()
    return JsonResponse({'success': True, 'message': 'Vehicle deleted'}, status=200)


# ---------------------------------------------------------------------------
# Module 4: Ride Booking Management
# ---------------------------------------------------------------------------

@csrf_exempt
@require_http_methods(['POST'])
def add_booking(request):
    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    required = ['customer_name', 'driver_name', 'pickup_location', 'drop_location', 'booking_date', 'fare']
    missing = [f for f in required if not data.get(f)]
    if missing:
        return _error(f"Missing required field(s): {', '.join(missing)}")

    booking = Booking.objects.create(
        customer_name=data['customer_name'],
        driver_name=data['driver_name'],
        pickup_location=data['pickup_location'],
        drop_location=data['drop_location'],
        booking_date=data['booking_date'],
        fare=data['fare'],
        ride_status=data.get('ride_status', Booking.REQUESTED),
    )
    return JsonResponse({'success': True, 'data': booking.to_dict()}, status=201)


@csrf_exempt
@require_http_methods(['GET'])
def list_bookings(request):
    bookings = [b.to_dict() for b in Booking.objects.all().order_by('-booking_id')]
    return JsonResponse({'success': True, 'data': bookings}, status=200)


@csrf_exempt
@require_http_methods(['PUT'])
def update_booking(request, pk):
    try:
        booking = Booking.objects.get(pk=pk)
    except Booking.DoesNotExist:
        return _error('Booking not found', status=404)

    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    for field in ['customer_name', 'driver_name', 'pickup_location', 'drop_location',
                  'booking_date', 'fare', 'ride_status']:
        if field in data:
            setattr(booking, field, data[field])
    booking.save()
    return JsonResponse({'success': True, 'data': booking.to_dict()}, status=200)


@csrf_exempt
@require_http_methods(['DELETE'])
def delete_booking(request, pk):
    try:
        booking = Booking.objects.get(pk=pk)
    except Booking.DoesNotExist:
        return _error('Booking not found', status=404)
    booking.delete()
    return JsonResponse({'success': True, 'message': 'Booking deleted'}, status=200)


# ---------------------------------------------------------------------------
# Module 5: Payment Management
# ---------------------------------------------------------------------------

@csrf_exempt
@require_http_methods(['POST'])
def add_payment(request):
    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    required = ['booking_id', 'customer_name', 'amount', 'payment_method', 'transaction_id', 'payment_date']
    missing = [f for f in required if not data.get(f)]
    if missing:
        return _error(f"Missing required field(s): {', '.join(missing)}")

    if Payment.objects.filter(transaction_id=data['transaction_id']).exists():
        return _error('A payment with this transaction ID already exists', status=409)

    payment = Payment.objects.create(
        booking_id=data['booking_id'],
        customer_name=data['customer_name'],
        amount=data['amount'],
        payment_method=data['payment_method'],
        payment_status=data.get('payment_status', Payment.PENDING),
        transaction_id=data['transaction_id'],
        payment_date=data['payment_date'],
    )
    return JsonResponse({'success': True, 'data': payment.to_dict()}, status=201)


@csrf_exempt
@require_http_methods(['GET'])
def list_payments(request):
    payments = [p.to_dict() for p in Payment.objects.all().order_by('-payment_id')]
    return JsonResponse({'success': True, 'data': payments}, status=200)


@csrf_exempt
@require_http_methods(['PUT'])
def update_payment(request, pk):
    try:
        payment = Payment.objects.get(pk=pk)
    except Payment.DoesNotExist:
        return _error('Payment not found', status=404)

    data = _parse_body(request)
    if data is None:
        return _error('Invalid JSON body')

    for field in ['booking_id', 'customer_name', 'amount', 'payment_method',
                  'payment_status', 'transaction_id', 'payment_date']:
        if field in data:
            setattr(payment, field, data[field])
    payment.save()
    return JsonResponse({'success': True, 'data': payment.to_dict()}, status=200)


@csrf_exempt
@require_http_methods(['DELETE'])
def delete_payment(request, pk):
    try:
        payment = Payment.objects.get(pk=pk)
    except Payment.DoesNotExist:
        return _error('Payment not found', status=404)
    payment.delete()
    return JsonResponse({'success': True, 'message': 'Payment deleted'}, status=200)
