# GoRide - Taxi Booking Application

A full-stack Taxi Booking Application (Uber/Ola-style) built with:
- **Frontend:** HTML5, CSS3, JavaScript (ES6), Fetch API
- **Backend:** Django (Function-Based Views), REST APIs
- **Database:** SQLite

## Folder Structure
```
TaxiBookingApplication/
├── Backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── taxi_project/          # Django project (settings, urls, wsgi)
│   └── taxiapp/
│       ├── db.py              # Models: Customer, Driver, Vehicle, Booking, Payment
│       ├── models.py          # Re-exports models from db.py (Django convention)
│       ├── views.py           # 20+ function-based REST API views
│       ├── urls.py            # API route definitions
│       ├── middleware.py      # CORS middleware for frontend <-> backend calls
│       └── admin.py
└── Frontend/
    ├── index.html
    ├── login.html
    ├── register.html
    ├── booking.html
    ├── drivers.html
    ├── payments.html
    ├── ride_history.html
    ├── customer_dashboard.html
    ├── driver_dashboard.html
    ├── admin_dashboard.html
    ├── style.css
    └── script.js
```

## 1. Backend Setup (Django + SQLite)

```bash
cd TaxiBookingApplication/Backend

# Create & activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create the database tables
python manage.py makemigrations taxiapp
python manage.py migrate

# (Optional) create an admin superuser for /admin/
python manage.py createsuperuser

# Run the development server
python manage.py runserver
```
The API will be available at **http://127.0.0.1:8000/**.

## 2. Frontend Setup

The frontend is plain HTML/CSS/JS — no build step required.

**Option A — Open directly:** double-click `Frontend/index.html` (or any page) to open it in your browser. Since the Django backend has CORS enabled for all origins, Fetch calls will work even from a `file://` URL.

**Option B — Serve via a local server (recommended):**
```bash
cd TaxiBookingApplication/Frontend
python -m http.server 5500
```
Then visit **http://127.0.0.1:5500/index.html**.

> The API base URL is configured in `script.js` as `API_BASE_URL = 'http://127.0.0.1:8000'`. Update it there if your backend runs on a different host/port.

## 3. API Reference (20 CRUD APIs + Login)

| Module | Method | Endpoint |
|---|---|---|
| Customer | POST | `/customers/add/` |
| Customer | GET | `/customers/` |
| Customer | PUT | `/customers/update/<id>/` |
| Customer | DELETE | `/customers/delete/<id>/` |
| Customer | POST | `/customers/login/` |
| Driver | POST | `/drivers/add/` |
| Driver | GET | `/drivers/` |
| Driver | PUT | `/drivers/update/<id>/` |
| Driver | DELETE | `/drivers/delete/<id>/` |
| Vehicle | POST | `/vehicles/add/` |
| Vehicle | GET | `/vehicles/` |
| Vehicle | PUT | `/vehicles/update/<id>/` |
| Vehicle | DELETE | `/vehicles/delete/<id>/` |
| Booking | POST | `/bookings/add/` |
| Booking | GET | `/bookings/` |
| Booking | PUT | `/bookings/update/<id>/` |
| Booking | DELETE | `/bookings/delete/<id>/` |
| Payment | POST | `/payments/add/` |
| Payment | GET | `/payments/` |
| Payment | PUT | `/payments/update/<id>/` |
| Payment | DELETE | `/payments/delete/<id>/` |

All responses are JSON in the form `{"success": true/false, "data": ..., "error": "..."}`.

## 4. Sample Test Flow

1. Register a customer on `register.html` (or `POST /customers/add/`).
2. Add a driver via Postman: `POST /drivers/add/` with the sample driver JSON from the spec.
3. Add a vehicle for that driver: `POST /vehicles/add/`.
4. Log in as the customer on `login.html`.
5. Book a ride on `booking.html` — the driver dropdown pulls from `/drivers/` (only `Available` drivers shown).
6. Pay for the ride on `payments.html` — this also marks the booking `Completed`.
7. View `ride_history.html` and `customer_dashboard.html` to see the updated stats.
8. Use `admin_dashboard.html` to view/delete records across all 5 modules.
9. Use `driver_dashboard.html` to see a driver's assigned rides, completed trips, and earnings.

## 5. Notes on Design Decisions

- **`db.py`**: model definitions live here per the required folder structure; `models.py` re-exports them so Django's migration/admin tooling works normally.
- **CORS**: a small custom middleware (`taxiapp/middleware.py`) adds `Access-Control-Allow-Origin: *` so the static frontend can call the API from a different origin/port without needing `django-cors-headers`.
- **Function-Based Views**: all 21 endpoints (20 CRUD + login) are implemented as plain Django function-based views returning `JsonResponse`, per the assignment's requirement — no Django REST Framework dependency needed.
- **Fare estimate**: computed client-side in `script.js` from distance × per-km rate by vehicle type (demo logic — adjust as needed).
- Client-side "session" (who's logged in) is kept in `sessionStorage` for the browser tab only, not persisted long-term — reasonable for a coursework demo.



## 6. Postman / Screenshot Checklist (for submission)
outputs:
##admin page
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/ba5b1653-6872-496d-b80d-3106f2c925be" />
lANDING PAGE
<img width="1917" height="962" alt="image" src="https://github.com/user-attachments/assets/3779d440-9a22-4f4a-bd9e-8e298628aadf" />

register page
<img width="1912" height="878" alt="image" src="https://github.com/user-attachments/assets/949b9401-4170-4985-a957-ac9b7d883795" />

login page
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/024f8e88-2f65-48b2-8f26-2dfd6dd21fb7" />
book a ride page
<img width="1917" height="902" alt="image" src="https://github.com/user-attachments/assets/b458f15e-b6ae-4cf7-a1fd-45b2354b5780" />
drivers page
<img width="1917" height="652" alt="image" src="https://github.com/user-attachments/assets/1ff789cc-8bad-43af-b208-8ce2b9a3ffad" />
user dashbord page
<img width="1917" height="617" alt="image" src="https://github.com/user-attachments/assets/802d19ff-52b4-4ce9-996c-f8a385961cf6" />


- SQLite DB screenshot: open `Backend/db.sqlite3` with DB Browser for SQLite after adding a few records.
- Postman: test each of the 21 endpoints above and screenshot the responses.
- Frontend: screenshot each of the 10 pages with data loaded.
