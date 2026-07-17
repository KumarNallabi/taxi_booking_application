"""
Django looks for models in <app>/models.py for migrations, admin, etc.
The actual model definitions live in db.py (as required by the project's
folder structure); this file simply re-exports them.
"""
from taxiapp.db import Customer, Driver, Vehicle, Booking, Payment  # noqa: F401
