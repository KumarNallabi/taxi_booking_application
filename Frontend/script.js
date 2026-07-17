/* =========================================================
   script.js - Shared logic for the Taxi Booking Application
   Talks to the Django REST backend via the Fetch API.
   ========================================================= */

const API_BASE_URL = 'http://127.0.0.1:8000';

/* ---------------------------------------------------------
   Generic API helper
   --------------------------------------------------------- */
async function apiRequest(endpoint, method = 'GET', body = null) {
  const options = {
    method,
    headers: { 'Content-Type': 'application/json' },
  };
  if (body) options.body = JSON.stringify(body);

  const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
  let data = null;
  try {
    data = await response.json();
  } catch (e) {
    data = null;
  }

  if (!response.ok) {
    const message = (data && data.error) || `Request failed (${response.status})`;
    throw new Error(message);
  }
  return data;
}

/* ---------------------------------------------------------
   Simple client-side "session" using sessionStorage
   (kept in JS state per page load; NOT localStorage-persisted
   across browser restarts by design for this demo app)
   --------------------------------------------------------- */
function saveCurrentCustomer(customer) {
  sessionStorage.setItem('currentCustomer', JSON.stringify(customer));
}
function getCurrentCustomer() {
  const raw = sessionStorage.getItem('currentCustomer');
  return raw ? JSON.parse(raw) : null;
}
function clearCurrentCustomer() {
  sessionStorage.removeItem('currentCustomer');
}

function showMessage(elementId, message, isError = true) {
  const el = document.getElementById(elementId);
  if (!el) return;
  el.textContent = message;
  el.style.display = 'block';
  el.className = isError ? 'message error' : 'message success';
}

/* ---------------------------------------------------------
   REGISTER PAGE
   --------------------------------------------------------- */
function initRegisterForm() {
  const form = document.getElementById('registerForm');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
      full_name: document.getElementById('full_name').value.trim(),
      email: document.getElementById('email').value.trim(),
      phone: document.getElementById('phone').value.trim(),
      address: document.getElementById('address').value.trim(),
      password: document.getElementById('password').value,
    };
    try {
      await apiRequest('/customers/add/', 'POST', payload);
      showMessage('formMessage', 'Registration successful! Redirecting to login...', false);
      setTimeout(() => (window.location.href = 'login.html'), 1200);
    } catch (err) {
      showMessage('formMessage', err.message);
    }
  });
}

/* ---------------------------------------------------------
   LOGIN PAGE
   --------------------------------------------------------- */
function initLoginForm() {
  const form = document.getElementById('loginForm');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
      email: document.getElementById('email').value.trim(),
      password: document.getElementById('password').value,
    };
    try {
      const res = await apiRequest('/customers/login/', 'POST', payload);
      saveCurrentCustomer(res.data);
      showMessage('formMessage', 'Login successful! Redirecting...', false);
      setTimeout(() => (window.location.href = 'customer_dashboard.html'), 800);
    } catch (err) {
      showMessage('formMessage', err.message);
    }
  });
}

/* ---------------------------------------------------------
   BOOKING PAGE
   --------------------------------------------------------- */
const FARE_PER_KM_BY_TYPE = {
  Sedan: 14,
  Hatchback: 11,
  SUV: 18,
  Auto: 9,
  Bike: 6,
  Luxury: 25,
};
const BASE_FARE = 40;

function estimateFare(vehicleType, distanceKm) {
  const rate = FARE_PER_KM_BY_TYPE[vehicleType] || 12;
  return Math.round(BASE_FARE + rate * distanceKm);
}

function initBookingForm() {
  const form = document.getElementById('bookingForm');
  if (!form) return;

  const fareOutput = document.getElementById('fareEstimate');
  const distanceInput = document.getElementById('distance');
  const vehicleTypeSelect = document.getElementById('vehicle_type');

  function refreshFare() {
    const distance = parseFloat(distanceInput.value) || 0;
    const vehicleType = vehicleTypeSelect.value;
    if (distance > 0 && vehicleType) {
      fareOutput.textContent = `Estimated Fare: Rs. ${estimateFare(vehicleType, distance)}`;
    } else {
      fareOutput.textContent = 'Estimated Fare: Rs. --';
    }
  }
  distanceInput.addEventListener('input', refreshFare);
  vehicleTypeSelect.addEventListener('change', refreshFare);

  // Populate available drivers
  loadAvailableDriversDropdown();

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const customer = getCurrentCustomer();
    if (!customer) {
      showMessage('formMessage', 'Please login before booking a ride.');
      setTimeout(() => (window.location.href = 'login.html'), 1200);
      return;
    }

    const distance = parseFloat(distanceInput.value) || 0;
    const vehicleType = vehicleTypeSelect.value;
    const fare = estimateFare(vehicleType, distance);

    const payload = {
      customer_name: customer.full_name,
      driver_name: document.getElementById('driver_name').value,
      pickup_location: document.getElementById('pickup_location').value.trim(),
      drop_location: document.getElementById('drop_location').value.trim(),
      booking_date: document.getElementById('booking_date').value,
      fare: fare,
      ride_status: 'Requested',
    };

    try {
      await apiRequest('/bookings/add/', 'POST', payload);
      showMessage('formMessage', `Ride booked successfully! Fare: Rs. ${fare}`, false);
      form.reset();
      fareOutput.textContent = 'Estimated Fare: Rs. --';
    } catch (err) {
      showMessage('formMessage', err.message);
    }
  });
}

async function loadAvailableDriversDropdown() {
  const select = document.getElementById('driver_name');
  if (!select) return;
  try {
    const res = await apiRequest('/drivers/');
    const available = res.data.filter((d) => d.availability === 'Available');
    select.innerHTML = '<option value="">Select a driver</option>';
    available.forEach((d) => {
      const opt = document.createElement('option');
      opt.value = d.driver_name;
      opt.textContent = `${d.driver_name} (${d.experience} yrs exp.)`;
      select.appendChild(opt);
    });
  } catch (err) {
    console.error('Failed to load drivers:', err.message);
  }
}

/* ---------------------------------------------------------
   DRIVERS PAGE
   --------------------------------------------------------- */
async function loadDriversPage() {
  const container = document.getElementById('driversList');
  if (!container) return;
  try {
    const [driversRes, vehiclesRes] = await Promise.all([
      apiRequest('/drivers/'),
      apiRequest('/vehicles/'),
    ]);
    const vehiclesByDriver = {};
    vehiclesRes.data.forEach((v) => {
      vehiclesByDriver[v.driver_name] = v;
    });

    container.innerHTML = '';
    driversRes.data.forEach((driver) => {
      const vehicle = vehiclesByDriver[driver.driver_name];
      const card = document.createElement('div');
      card.className = 'card driver-card';
      card.innerHTML = `
        <h3>${driver.driver_name}</h3>
        <span class="badge badge-${driver.availability.toLowerCase()}">${driver.availability}</span>
        <p>Phone: ${driver.phone}</p>
        <p>License: ${driver.license_number}</p>
        <p>Experience: ${driver.experience} years</p>
        <p>Rating: ${(4 + Math.random()).toFixed(1)} / 5</p>
        ${vehicle ? `<hr><p>Vehicle: ${vehicle.model} (${vehicle.vehicle_type})</p>
        <p>Plate: ${vehicle.vehicle_number}</p>
        <p>Seats: ${vehicle.seating_capacity}</p>` : '<p><em>No vehicle assigned</em></p>'}
      `;
      container.appendChild(card);
    });
  } catch (err) {
    container.innerHTML = `<p class="message error">${err.message}</p>`;
  }
}

/* ---------------------------------------------------------
   PAYMENTS PAGE
   --------------------------------------------------------- */
function initPaymentForm() {
  const form = document.getElementById('paymentForm');
  if (!form) return;

  loadPendingBookingsDropdown();

  const bookingSelect = document.getElementById('booking_id');
  const amountInput = document.getElementById('amount');
  bookingSelect.addEventListener('change', () => {
    const selected = bookingSelect.options[bookingSelect.selectedIndex];
    amountInput.value = selected.dataset.fare || '';
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const customer = getCurrentCustomer();
    const payload = {
      booking_id: parseInt(bookingSelect.value, 10),
      customer_name: customer ? customer.full_name : document.getElementById('customer_name').value.trim(),
      amount: parseFloat(amountInput.value),
      payment_method: document.getElementById('payment_method').value,
      payment_status: 'Success',
      transaction_id: 'TXN' + Date.now(),
      payment_date: new Date().toISOString().slice(0, 10),
    };
    try {
      const res = await apiRequest('/payments/add/', 'POST', payload);
      // Mark booking as completed
      await apiRequest(`/bookings/update/${payload.booking_id}/`, 'PUT', { ride_status: 'Completed' });
      showMessage('formMessage', `Payment successful! Transaction ID: ${res.data.transaction_id}`, false);
      form.reset();
    } catch (err) {
      showMessage('formMessage', err.message);
    }
  });
}

async function loadPendingBookingsDropdown() {
  const select = document.getElementById('booking_id');
  if (!select) return;
  try {
    const res = await apiRequest('/bookings/');
    select.innerHTML = '<option value="">Select a booking</option>';
    res.data
      .filter((b) => b.ride_status !== 'Completed' && b.ride_status !== 'Cancelled')
      .forEach((b) => {
        const opt = document.createElement('option');
        opt.value = b.booking_id;
        opt.dataset.fare = b.fare;
        opt.textContent = `#${b.booking_id} - ${b.pickup_location} -> ${b.drop_location} (Rs. ${b.fare})`;
        select.appendChild(opt);
      });
  } catch (err) {
    console.error('Failed to load bookings:', err.message);
  }
}

/* ---------------------------------------------------------
   RIDE HISTORY PAGE
   --------------------------------------------------------- */
async function loadRideHistory() {
  const container = document.getElementById('rideHistoryList');
  if (!container) return;

  const customer = getCurrentCustomer();
  try {
    const [bookingsRes, paymentsRes] = await Promise.all([
      apiRequest('/bookings/'),
      apiRequest('/payments/'),
    ]);

    let bookings = bookingsRes.data;
    if (customer) {
      bookings = bookings.filter((b) => b.customer_name === customer.full_name);
    }

    const paymentsByBooking = {};
    paymentsRes.data.forEach((p) => {
      paymentsByBooking[p.booking_id] = p;
    });

    container.innerHTML = '';
    if (bookings.length === 0) {
      container.innerHTML = '<p>No rides found.</p>';
      return;
    }

    bookings.forEach((b) => {
      const payment = paymentsByBooking[b.booking_id];
      const row = document.createElement('div');
      row.className = 'card ride-card';
      row.innerHTML = `
        <h3>Booking #${b.booking_id}</h3>
        <p>${b.pickup_location} &rarr; ${b.drop_location}</p>
        <p>Driver: ${b.driver_name} | Date: ${b.booking_date}</p>
        <p>Fare: Rs. ${b.fare}</p>
        <span class="badge badge-status">${b.ride_status}</span>
        <span class="badge badge-payment">${payment ? payment.payment_status : 'No Payment'}</span>
      `;
      container.appendChild(row);
    });
  } catch (err) {
    container.innerHTML = `<p class="message error">${err.message}</p>`;
  }
}

/* ---------------------------------------------------------
   CUSTOMER DASHBOARD
   --------------------------------------------------------- */
async function loadCustomerDashboard() {
  const summaryEl = document.getElementById('dashboardSummary');
  if (!summaryEl) return;

  const customer = getCurrentCustomer();
  if (!customer) {
    window.location.href = 'login.html';
    return;
  }
  document.getElementById('welcomeName').textContent = customer.full_name;

  try {
    const [bookingsRes, paymentsRes] = await Promise.all([
      apiRequest('/bookings/'),
      apiRequest('/payments/'),
    ]);
    const myBookings = bookingsRes.data.filter((b) => b.customer_name === customer.full_name);
    const completed = myBookings.filter((b) => b.ride_status === 'Completed');
    const upcoming = myBookings.filter((b) =>
      ['Requested', 'Accepted', 'In Progress'].includes(b.ride_status)
    );
    const myPayments = paymentsRes.data.filter((p) => p.customer_name === customer.full_name);

    document.getElementById('totalRides').textContent = myBookings.length;
    document.getElementById('completedRides').textContent = completed.length;
    document.getElementById('upcomingRides').textContent = upcoming.length;

    const paymentHistoryEl = document.getElementById('paymentHistory');
    paymentHistoryEl.innerHTML = myPayments.length
      ? ''
      : '<p>No payments yet.</p>';
    myPayments.forEach((p) => {
      const row = document.createElement('div');
      row.className = 'card';
      row.innerHTML = `<p>Rs. ${p.amount} via ${p.payment_method} - ${p.payment_status} (${p.payment_date})</p>`;
      paymentHistoryEl.appendChild(row);
    });
  } catch (err) {
    summaryEl.innerHTML = `<p class="message error">${err.message}</p>`;
  }
}

function initLogoutButton() {
  const btn = document.getElementById('logoutBtn');
  if (!btn) return;
  btn.addEventListener('click', () => {
    clearCurrentCustomer();
    window.location.href = 'index.html';
  });
}

/* ---------------------------------------------------------
   DRIVER DASHBOARD (demo: driver selects their name)
   --------------------------------------------------------- */
async function loadDriverDashboard() {
  const select = document.getElementById('driverSelect');
  if (!select) return;

  try {
    const res = await apiRequest('/drivers/');
    select.innerHTML = '<option value="">-- Select Driver --</option>';
    res.data.forEach((d) => {
      const opt = document.createElement('option');
      opt.value = d.driver_name;
      opt.textContent = d.driver_name;
      select.appendChild(opt);
    });
    select.addEventListener('change', () => refreshDriverStats(select.value));
  } catch (err) {
    console.error(err.message);
  }
}

async function refreshDriverStats(driverName) {
  const statsEl = document.getElementById('driverStats');
  if (!driverName) {
    statsEl.innerHTML = '';
    return;
  }
  try {
    const [bookingsRes, driversRes] = await Promise.all([
      apiRequest('/bookings/'),
      apiRequest('/drivers/'),
    ]);
    const myRides = bookingsRes.data.filter((b) => b.driver_name === driverName);
    const assigned = myRides.filter((b) => ['Accepted', 'In Progress'].includes(b.ride_status));
    const completed = myRides.filter((b) => b.ride_status === 'Completed');
    const earnings = completed.reduce((sum, b) => sum + Number(b.fare), 0);
    const driver = driversRes.data.find((d) => d.driver_name === driverName);

    statsEl.innerHTML = `
      <div class="stats-grid">
        <div class="stat-card"><h3>${assigned.length}</h3><p>Assigned Rides</p></div>
        <div class="stat-card"><h3>${completed.length}</h3><p>Completed Trips</p></div>
        <div class="stat-card"><h3>Rs. ${earnings}</h3><p>Earnings</p></div>
        <div class="stat-card"><h3>${driver ? driver.availability : '-'}</h3><p>Availability</p></div>
      </div>
    `;
  } catch (err) {
    statsEl.innerHTML = `<p class="message error">${err.message}</p>`;
  }
}

/* ---------------------------------------------------------
   ADMIN DASHBOARD
   --------------------------------------------------------- */
const ADMIN_TABS = ['customers', 'drivers', 'vehicles', 'bookings', 'payments'];

function initAdminDashboard() {
  const tabContainer = document.getElementById('adminTabs');
  if (!tabContainer) return;

  ADMIN_TABS.forEach((tab) => {
    const btn = document.querySelector(`[data-tab="${tab}"]`);
    if (btn) btn.addEventListener('click', () => switchAdminTab(tab));
  });

  switchAdminTab('customers');
}

async function switchAdminTab(tab) {
  document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
  document.querySelector(`[data-tab="${tab}"]`).classList.add('active');

  const content = document.getElementById('adminContent');
  content.innerHTML = '<p>Loading...</p>';

  try {
    const res = await apiRequest(`/${tab}/`);
    renderAdminTable(tab, res.data, content);
  } catch (err) {
    content.innerHTML = `<p class="message error">${err.message}</p>`;
  }
}

function renderAdminTable(tab, rows, container) {
  if (!rows.length) {
    container.innerHTML = '<p>No records found.</p>';
    return;
  }
  const columns = Object.keys(rows[0]);
  const idField = columns[0];

  let html = '<table class="admin-table"><thead><tr>';
  columns.forEach((c) => (html += `<th>${c}</th>`));
  html += '<th>Actions</th></tr></thead><tbody>';

  rows.forEach((row) => {
    html += '<tr>';
    columns.forEach((c) => (html += `<td>${row[c]}</td>`));
    html += `<td><button class="btn-small btn-danger" onclick="deleteAdminRecord('${tab}', ${row[idField]})">Delete</button></td>`;
    html += '</tr>';
  });
  html += '</tbody></table>';
  container.innerHTML = html;
}

async function deleteAdminRecord(tab, id) {
  if (!confirm('Delete this record?')) return;
  try {
    await apiRequest(`/${tab}/delete/${id}/`, 'DELETE');
    switchAdminTab(tab);
  } catch (err) {
    alert(err.message);
  }
}

/* ---------------------------------------------------------
   Page bootstrap
   --------------------------------------------------------- */
document.addEventListener('DOMContentLoaded', () => {
  initRegisterForm();
  initLoginForm();
  initBookingForm();
  loadDriversPage();
  initPaymentForm();
  loadRideHistory();
  loadCustomerDashboard();
  loadDriverDashboard();
  initAdminDashboard();
  initLogoutButton();
});
