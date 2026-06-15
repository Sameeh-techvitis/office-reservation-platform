// ── MOCK USER ────────────────────────────────────────────
const storedUser = sessionStorage.getItem('user');
const user = storedUser ? JSON.parse(storedUser) : { name: 'User', initials: 'U' };
document.getElementById('userName').textContent  = user.name;
document.getElementById('userAvatar').textContent = user.initials || user.name.charAt(0).toUpperCase();

if (!storedUser) window.location.href = 'login.html';


// ── MOCK RESERVATIONS DATA ───────────────────────────────
// Later from your backend
let reservations = [
  {
    id: 1,
    dateKey:   '2026-06-22',
    dayName:   'Monday',
    day:       '22',
    month:     'Jun',
    year:      '2026',
    fullDate:  'Monday, June 22, 2026',
    type:      'Office Attendance',
    workspace: 'Workspace auto-assigned',
    status:    'reserved'
  },
  {
    id: 2,
    dateKey:   '2026-06-24',
    dayName:   'Wednesday',
    day:       '24',
    month:     'Jun',
    year:      '2026',
    fullDate:  'Wednesday, June 24, 2026',
    type:      'Office Attendance',
    workspace: 'Workspace auto-assigned',
    status:    'reserved'
  },
  {
    id: 3,
    dateKey:   '2026-06-25',
    dayName:   'Thursday',
    day:       '25',
    month:     'Jun',
    year:      '2026',
    fullDate:  'Thursday, June 25, 2026',
    type:      'Office Attendance',
    workspace: 'Workspace auto-assigned',
    status:    'reserved'
  },
  {
    id: 4,
    dateKey:   '2026-06-10',
    dayName:   'Wednesday',
    day:       '10',
    month:     'Jun',
    year:      '2026',
    fullDate:  'Wednesday, June 10, 2026',
    type:      'Office Attendance',
    workspace: 'Workspace auto-assigned',
    status:    'cancelled'
  },
  {
    id: 5,
    dateKey:   '2026-06-09',
    dayName:   'Tuesday',
    day:       '09',
    month:     'Jun',
    year:      '2026',
    fullDate:  'Tuesday, June 9, 2026',
    type:      'Office Attendance',
    workspace: 'Workspace auto-assigned',
    status:    'cancelled'
  }
];

// ── STATE ────────────────────────────────────────────────
let activeFilter  = 'all'; //tracks which tab is selected
let cancelTargetId = null;


// ── DOM REFS ─────────────────────────────────────────────
const reservationsList   = document.getElementById('reservationsList');
const emptyState         = document.getElementById('emptyState');
const cancelModalOverlay = document.getElementById('cancelModalOverlay');
const cancelModalDate    = document.getElementById('cancelModalDate');
const cancelModalClose   = document.getElementById('cancelModalClose');
const btnKeep            = document.getElementById('btnKeep');
const btnCancelConfirm   = document.getElementById('btnCancelConfirm');
const toast              = document.getElementById('toast');

// ── HELPERS ──────────────────────────────────────────────
function isUpcoming(dateKey) { //checks if a date is today or in the future
  return new Date(dateKey) >= new Date(new Date().toDateString());
}


// ── RENDER LIST(filters data,sorts it,builds html cards and injects them into the page) ──────────────────────────────────────────
function renderReservations() {
  let filtered = reservations.filter(r => {
    if (activeFilter === 'all')       return true;
    if (activeFilter === 'reserved')  return r.status === 'reserved';
    if (activeFilter === 'cancelled') return r.status === 'cancelled';
    return true;
  });

  // Sort by date newest first
  filtered.sort((a, b) => new Date(b.dateKey) - new Date(a.dateKey));

  // Always clear the list first
  reservationsList.innerHTML = '';

  // Show empty state ONLY if no cards
  if (filtered.length === 0) {
    emptyState.classList.remove('hidden');
    return;
  }

  // Hide empty state when cards exist
  emptyState.classList.add('hidden');

  filtered.forEach(r => {
    const statusLabel = r.status === 'cancelled' ? 'cancelled' : 'reserved';
    const statusText  = r.status === 'cancelled' ? 'Cancelled' : 'Reserved';

    const card = document.createElement('div');
    card.classList.add('reservation-card');
    if (r.status === 'cancelled') card.classList.add('cancelled');

    card.innerHTML = `
      <div class="card-left">
        <div class="card-date-block">
          <div class="card-date-day">${r.day}</div>
          <div class="card-date-month">${r.month}</div>
        </div>
        <div class="card-info">
          <span class="card-day-name">${r.dayName}, ${r.month} ${r.day}, ${r.year}</span>
          <span class="card-type">${r.type}</span>
          <span class="card-workspace">${r.workspace}</span>
        </div>
      </div>
      <div class="card-right">
        <span class="status-badge ${statusLabel}">${statusText}</span>
        ${r.status === 'reserved' ? `<button class="btn-card-cancel" data-id="${r.id}">Cancel</button>` : ''}
      </div>
    `;

    reservationsList.appendChild(card);
  });

  // Wire cancel buttons
  document.querySelectorAll('.btn-card-cancel').forEach(btn => {
    btn.addEventListener('click', () => {
      const id  = parseInt(btn.dataset.id);
      const res = reservations.find(r => r.id === id);
      openCancelModal(res);
    });
  });
}

// ── FILTER BUTTONS ───────────────────────────────────────
//when user clicks tabs it removes active class from all, adds active to clicked, updates filter state and re-renders list
document.querySelectorAll('.filter-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    activeFilter = btn.dataset.filter;
    renderReservations();
  });
});

// ── CANCEL MODAL ─────────────────────────────────────────
function openCancelModal(reservation) {//opens modal
  cancelTargetId = reservation.id;
  cancelModalDate.textContent = reservation.fullDate;
  cancelModalOverlay.classList.remove('hidden');
}

function closeCancelModal() { //closes modal
  cancelModalOverlay.classList.add('hidden');
  cancelTargetId = null;
}

cancelModalClose.addEventListener('click', closeCancelModal);
btnKeep.addEventListener('click', closeCancelModal);
cancelModalOverlay.addEventListener('click', (e) => {
  if (e.target === cancelModalOverlay) closeCancelModal();
});

btnCancelConfirm.addEventListener('click', () => {
  if (!cancelTargetId) return;
  const res = reservations.find(r => r.id === cancelTargetId);
  if (res) {
    res.status = 'cancelled';
    showToast('Reservation cancelled successfully.', 'error');
  }
  closeCancelModal();
  renderReservations();
  //fake backend update
});


// ── TOAST ────────────────────────────────────────────────
function showToast(msg, type = '') {
  toast.textContent = msg;
  toast.className   = `toast ${type}`;
  setTimeout(() => toast.classList.add('hidden'), 3000);
}


// ── TAB NAVIGATION ────────────────────────────────────────
document.getElementById('tab-dashboard').addEventListener('click', () => {
  window.location.href = 'index.html'; //clicking dashboard redirects us to it
});

// ── INIT ─────────────────────────────────────────────────
renderReservations();