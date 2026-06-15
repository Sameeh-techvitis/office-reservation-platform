// ── DOM REFS ──────────────────────────────────────────────
const btnMicrosoftLogin = document.getElementById('btnMicrosoftLogin');
const loadingOverlay    = document.getElementById('loadingOverlay');

// ── MICROSOFT LOGIN ───────────────────────────────────────
// For now this simulates the login flow
// Later we replace this with real authentication

btnMicrosoftLogin.addEventListener('click', () => { //when user clicks login button the function runs
  // Show loading spinner
  loadingOverlay.classList.remove('hidden'); //show loading screen

  // Simulate auth delay (replace with real MS auth later)
  setTimeout(() => {
    // Mock user data (will come from Microsoft account later)
    const mockUser = {
      name: 'John Doe',
      email: 'john.doe@techvitis.com',
      initials: 'JD'
    };

    // Save user to sessionStorage so other pages can access it
    sessionStorage.setItem('user', JSON.stringify(mockUser)); //stores user data in browser memory

    // Redirect to dashboard
    window.location.href = 'index.html'; //redirects user to dashboard after login
  }, 1500);
});

// ── AUTO REDIRECT IF ALREADY LOGGED IN ───────────────────
// If user is already logged in, skip login page
const existingUser = sessionStorage.getItem('user');
if (existingUser) {
  window.location.href = 'index.html';
}