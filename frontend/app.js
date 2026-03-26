/**
 * FTO Scheduling Engine — Frontend Application Logic
 * Connects to the FastAPI backend to generate and display flight schedules.
 */

// ===================== CONFIG =====================
const DEFAULT_API_URL = 'http://127.0.0.1:8000';
let API_BASE = localStorage.getItem('fto_api_url') || DEFAULT_API_URL;

// ===================== DOM REFS =====================
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

const navLinks = $$('.nav-link');
const sections = $$('.section');
const apiStatusDot = $('.status-dot');
const apiStatusText = $('.status-text');

// ===================== NAVIGATION =====================
function switchSection(sectionId) {
  sections.forEach((s) => s.classList.remove('active'));
  navLinks.forEach((l) => l.classList.remove('active'));

  const target = $(`#section-${sectionId}`);
  const link = $(`.nav-link[data-section="${sectionId}"]`);

  if (target) target.classList.add('active');
  if (link) link.classList.add('active');
}

navLinks.forEach((link) => {
  link.addEventListener('click', (e) => {
    e.preventDefault();
    const section = link.dataset.section;
    switchSection(section);
    history.pushState(null, '', `#${section}`);
  });
});

// Handle hash on load
const initialHash = location.hash.replace('#', '') || 'dashboard';
switchSection(initialHash);

// "Custom Schedule" button on hero
$('#goToScheduleBtn')?.addEventListener('click', () => {
  switchSection('schedule');
  // Switch to custom tab
  activateTab('custom');
  history.pushState(null, '', '#schedule');
});

// ===================== TABS =====================
function activateTab(tabName) {
  $$('.tab-btn').forEach((b) => b.classList.remove('active'));
  $$('.tab-content').forEach((c) => c.classList.remove('active'));
  $(`.tab-btn[data-tab="${tabName}"]`)?.classList.add('active');
  $(`#tab-${tabName}`)?.classList.add('active');
}

$$('.tab-btn').forEach((btn) => {
  btn.addEventListener('click', () => activateTab(btn.dataset.tab));
});

// ===================== VIEW TOGGLE =====================
$$('.view-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    $$('.view-btn').forEach((b) => b.classList.remove('active'));
    $$('.result-view').forEach((v) => v.classList.remove('active'));
    btn.classList.add('active');
    $(`#result-${btn.dataset.view}`)?.classList.add('active');
  });
});

// ===================== SETTINGS MODAL =====================
$('#settingsBtn')?.addEventListener('click', () => {
  $('#settingsModal').classList.add('open');
  $('#apiUrl').value = API_BASE;
});

$('#closeSettings')?.addEventListener('click', () => {
  $('#settingsModal').classList.remove('open');
});

$('#settingsModal')?.addEventListener('click', (e) => {
  if (e.target === $('#settingsModal')) {
    $('#settingsModal').classList.remove('open');
  }
});

$('#saveSettings')?.addEventListener('click', () => {
  const url = $('#apiUrl').value.replace(/\/+$/, '');
  API_BASE = url;
  localStorage.setItem('fto_api_url', url);
  $('#settingsModal').classList.remove('open');
  checkApiHealth();
  showToast('Settings saved', 'success');
});

// ===================== API HEALTH CHECK =====================
async function checkApiHealth() {
  try {
    apiStatusDot.className = 'status-dot offline';
    apiStatusText.textContent = 'Checking…';
    const res = await fetch(`${API_BASE}/health`, { signal: AbortSignal.timeout(5000) });
    if (res.ok) {
      apiStatusDot.className = 'status-dot online';
      apiStatusText.textContent = 'API Online';
    } else {
      throw new Error('Not ok');
    }
  } catch {
    apiStatusDot.className = 'status-dot offline';
    apiStatusText.textContent = 'API Offline';
  }
}

// Check on load
checkApiHealth();
// Re-check every 30s
setInterval(checkApiHealth, 30000);

// ===================== TOAST NOTIFICATIONS =====================
function showToast(message, type = 'info') {
  let container = $('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.animation = 'toastOut 0.3s ease forwards';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// ===================== BACKGROUND PARTICLES =====================
function spawnParticles() {
  const container = $('#bgParticles');
  if (!container) return;

  const colors = ['#60A5FA', '#A78BFA', '#F472B6', '#22D3EE', '#34D399'];

  for (let i = 0; i < 25; i++) {
    const p = document.createElement('div');
    p.className = 'particle';
    p.style.left = `${Math.random() * 100}%`;
    p.style.animationDelay = `${Math.random() * 8}s`;
    p.style.animationDuration = `${6 + Math.random() * 6}s`;
    p.style.background = colors[Math.floor(Math.random() * colors.length)];
    p.style.width = `${2 + Math.random() * 3}px`;
    p.style.height = p.style.width;
    container.appendChild(p);
  }
}

spawnParticles();

// ===================== NAVBAR SCROLL =====================
window.addEventListener('scroll', () => {
  const navbar = $('#navbar');
  if (window.scrollY > 10) {
    navbar.classList.add('scrolled');
  } else {
    navbar.classList.remove('scrolled');
  }
});

// ===================== SAMPLE JSON DATA =====================
const SAMPLE_REQUEST = {
  students: [
    {
      id: 'STU-001',
      name: 'Alice Nguyen',
      training_stage: 'PPL',
      total_hours: 12.0,
      required_next_lesson: 'Stalls and slow flight',
      availability: [
        { start_time: '07:00', end_time: '08:00' },
        { start_time: '08:00', end_time: '09:00' },
        { start_time: '09:00', end_time: '10:00' },
        { start_time: '10:00', end_time: '11:00' },
      ],
    },
    {
      id: 'STU-002',
      name: 'Bob Kapoor',
      training_stage: 'PPL',
      total_hours: 35.0,
      required_next_lesson: 'Solo cross-country prep',
      availability: [
        { start_time: '07:00', end_time: '08:00' },
        { start_time: '08:00', end_time: '09:00' },
        { start_time: '09:00', end_time: '10:00' },
        { start_time: '10:00', end_time: '11:00' },
        { start_time: '11:00', end_time: '12:00' },
        { start_time: '13:00', end_time: '14:00' },
      ],
    },
    {
      id: 'STU-003',
      name: 'Clara Osei',
      training_stage: 'CPL',
      total_hours: 120.0,
      required_next_lesson: 'Asymmetric flight',
      availability: [
        { start_time: '09:00', end_time: '10:00' },
        { start_time: '10:00', end_time: '11:00' },
        { start_time: '11:00', end_time: '12:00' },
        { start_time: '13:00', end_time: '14:00' },
      ],
    },
    {
      id: 'STU-004',
      name: 'David Chen',
      training_stage: 'IR',
      total_hours: 180.0,
      required_next_lesson: 'ILS approach',
      availability: [
        { start_time: '07:00', end_time: '08:00' },
        { start_time: '08:00', end_time: '09:00' },
        { start_time: '09:00', end_time: '10:00' },
        { start_time: '10:00', end_time: '11:00' },
        { start_time: '11:00', end_time: '12:00' },
      ],
    },
    {
      id: 'STU-005',
      name: 'Eva Rossi',
      training_stage: 'CPL',
      total_hours: 95.0,
      required_next_lesson: 'Navigation exercise',
      availability: [
        { start_time: '07:00', end_time: '08:00' },
        { start_time: '08:00', end_time: '09:00' },
        { start_time: '11:00', end_time: '12:00' },
        { start_time: '13:00', end_time: '14:00' },
      ],
    },
  ],
  instructors: [
    {
      id: 'INS-001',
      name: 'Capt. James Wright',
      certifications: ['PPL', 'CPL', 'IR'],
      availability: [
        { start_time: '07:00', end_time: '08:00' },
        { start_time: '08:00', end_time: '09:00' },
        { start_time: '09:00', end_time: '10:00' },
        { start_time: '10:00', end_time: '11:00' },
        { start_time: '11:00', end_time: '12:00' },
        { start_time: '13:00', end_time: '14:00' },
      ],
      max_daily_hours: 6.0,
    },
    {
      id: 'INS-002',
      name: 'FO Sarah Blake',
      certifications: ['PPL', 'CPL'],
      availability: [
        { start_time: '07:00', end_time: '08:00' },
        { start_time: '08:00', end_time: '09:00' },
        { start_time: '09:00', end_time: '10:00' },
        { start_time: '10:00', end_time: '11:00' },
        { start_time: '11:00', end_time: '12:00' },
      ],
      max_daily_hours: 5.0,
    },
    {
      id: 'INS-003',
      name: 'Capt. Amir Patel',
      certifications: ['CPL', 'IR'],
      availability: [
        { start_time: '09:00', end_time: '10:00' },
        { start_time: '10:00', end_time: '11:00' },
        { start_time: '11:00', end_time: '12:00' },
        { start_time: '13:00', end_time: '14:00' },
      ],
      max_daily_hours: 4.0,
    },
  ],
  aircraft: [
    {
      id: 'AC-001',
      type: 'C172',
      availability: [
        { start_time: '07:00', end_time: '08:00' },
        { start_time: '08:00', end_time: '09:00' },
        { start_time: '09:00', end_time: '10:00' },
        { start_time: '10:00', end_time: '11:00' },
        { start_time: '11:00', end_time: '12:00' },
        { start_time: '13:00', end_time: '14:00' },
      ],
      maintenance_slots: [{ start_time: '10:00', end_time: '11:00' }],
    },
    {
      id: 'AC-002',
      type: 'DA40',
      availability: [
        { start_time: '07:00', end_time: '08:00' },
        { start_time: '08:00', end_time: '09:00' },
        { start_time: '09:00', end_time: '10:00' },
        { start_time: '10:00', end_time: '11:00' },
        { start_time: '11:00', end_time: '12:00' },
        { start_time: '13:00', end_time: '14:00' },
      ],
      maintenance_slots: [],
    },
  ],
  timeslots: [
    { start_time: '07:00', end_time: '08:00' },
    { start_time: '08:00', end_time: '09:00' },
    { start_time: '09:00', end_time: '10:00' },
    { start_time: '10:00', end_time: '11:00' },
    { start_time: '11:00', end_time: '12:00' },
    { start_time: '13:00', end_time: '14:00' },
  ],
  weather: [
    { timeslot: { start_time: '07:00', end_time: '08:00' }, condition: 'VFR' },
    { timeslot: { start_time: '08:00', end_time: '09:00' }, condition: 'VFR' },
    { timeslot: { start_time: '09:00', end_time: '10:00' }, condition: 'IFR' },
    { timeslot: { start_time: '10:00', end_time: '11:00' }, condition: 'MVFR' },
    { timeslot: { start_time: '11:00', end_time: '12:00' }, condition: 'VFR' },
    { timeslot: { start_time: '13:00', end_time: '14:00' }, condition: 'VFR' },
  ],
};

// ===================== JSON EDITOR =====================
$('#loadSampleBtn')?.addEventListener('click', () => {
  $('#jsonEditor').value = JSON.stringify(SAMPLE_REQUEST, null, 2);
  showToast('Sample data loaded', 'info');
});

$('#prettifyBtn')?.addEventListener('click', () => {
  try {
    const parsed = JSON.parse($('#jsonEditor').value);
    $('#jsonEditor').value = JSON.stringify(parsed, null, 2);
    hideJsonError();
  } catch (err) {
    showJsonError(err.message);
  }
});

function showJsonError(msg) {
  const el = $('#jsonError');
  el.textContent = `⚠ JSON Error: ${msg}`;
  el.classList.add('visible');
}

function hideJsonError() {
  $('#jsonError').classList.remove('visible');
}

// ===================== GENERATE SCHEDULE =====================
async function generateDemoSchedule() {
  const includeWeather = $('#includeWeather')?.checked ?? true;
  const url = `${API_BASE}/generate-schedule/demo?include_weather=${includeWeather}`;

  await runSchedule(url, { method: 'POST' });
}

async function generateCustomSchedule() {
  const raw = $('#jsonEditor').value.trim();
  if (!raw) {
    showJsonError('Please enter a JSON request body.');
    return;
  }
  try {
    JSON.parse(raw);
  } catch (err) {
    showJsonError(err.message);
    return;
  }
  hideJsonError();

  const url = `${API_BASE}/generate-schedule`;
  await runSchedule(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: raw,
  });
}

async function runSchedule(url, fetchOptions) {
  // Switch to schedule section
  switchSection('schedule');
  history.pushState(null, '', '#schedule');

  // Show loading
  $('#loadingOverlay').classList.add('visible');
  $('#resultsSection').style.display = 'none';

  try {
    const res = await fetch(url, {
      ...fetchOptions,
      signal: AbortSignal.timeout(60000),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || `HTTP ${res.status}`);
    }

    const data = await res.json();
    renderResults(data);
    showToast(`Schedule generated — ${data.total_assignments} assignments`, 'success');
  } catch (err) {
    showToast(`Error: ${err.message}`, 'error');
  } finally {
    $('#loadingOverlay').classList.remove('visible');
  }
}

// ===================== RENDER RESULTS =====================
function renderResults(data) {
  const { assignments, total_assignments, solver_status } = data;

  // Show results section
  $('#resultsSection').style.display = 'block';

  // Stats
  $('#resultTotal').textContent = total_assignments;
  $('#resultStatus').textContent = solver_status;
  const uniqueSlots = new Set(assignments.map((a) => `${a.timeslot.start_time}-${a.timeslot.end_time}`));
  $('#resultSlots').textContent = uniqueSlots.size;

  // Timeline View
  renderTimeline(assignments);

  // Table View
  renderTable(assignments);

  // JSON View
  $('#resultJson').textContent = JSON.stringify(data, null, 2);

  // Scroll to results
  setTimeout(() => {
    $('#resultsSection').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, 200);
}

function renderTimeline(assignments) {
  const container = $('#timelineContainer');
  container.innerHTML = '';

  if (assignments.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <circle cx="12" cy="12" r="10" />
          <path d="M8 15h8M9 9h.01M15 9h.01" />
        </svg>
        <p>No assignments were generated. Try adjusting your constraints.</p>
      </div>`;
    return;
  }

  // Group by timeslot
  const grouped = {};
  assignments.forEach((a) => {
    const key = `${a.timeslot.start_time} — ${a.timeslot.end_time}`;
    if (!grouped[key]) grouped[key] = [];
    grouped[key].push(a);
  });

  Object.entries(grouped).forEach(([time, items], idx) => {
    const slot = document.createElement('div');
    slot.className = 'timeline-slot';
    slot.style.animationDelay = `${idx * 0.1}s`;
    slot.style.animation = 'fadeIn 0.5s ease both';
    slot.style.animationDelay = `${idx * 0.08}s`;

    const timeLabel = document.createElement('div');
    timeLabel.className = 'timeline-time';
    timeLabel.textContent = time;

    const assignmentsDiv = document.createElement('div');
    assignmentsDiv.className = 'timeline-assignments';

    items.forEach((a) => {
      const card = document.createElement('div');
      card.className = 'assignment-card';
      card.innerHTML = `
        <div>
          <div class="assignment-field-label">Student</div>
          <div class="assignment-field-value student">${a.student_id}</div>
        </div>
        <div>
          <div class="assignment-field-label">Instructor</div>
          <div class="assignment-field-value instructor">${a.instructor_id}</div>
        </div>
        <div>
          <div class="assignment-field-label">Aircraft</div>
          <div class="assignment-field-value aircraft">${a.aircraft_id}</div>
        </div>`;
      assignmentsDiv.appendChild(card);
    });

    slot.appendChild(timeLabel);
    slot.appendChild(assignmentsDiv);
    container.appendChild(slot);
  });
}

function renderTable(assignments) {
  const tbody = $('#resultTableBody');
  tbody.innerHTML = '';

  if (assignments.length === 0) {
    tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;color:var(--text-muted)">No assignments</td></tr>';
    return;
  }

  assignments.forEach((a) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td><span style="font-family:'JetBrains Mono',monospace;font-size:0.85rem;color:var(--accent-cyan)">${a.timeslot.start_time} — ${a.timeslot.end_time}</span></td>
      <td><span style="color:var(--accent-blue);font-weight:600">${a.student_id}</span></td>
      <td><span style="color:var(--accent-purple);font-weight:600">${a.instructor_id}</span></td>
      <td><span style="color:var(--accent-pink);font-weight:600">${a.aircraft_id}</span></td>`;
    tbody.appendChild(tr);
  });
}

// ===================== EVENT BINDINGS =====================
$('#runDemoBtn')?.addEventListener('click', generateDemoSchedule);
$('#runDemoBtnSchedule')?.addEventListener('click', generateDemoSchedule);
$('#runCustomBtn')?.addEventListener('click', generateCustomSchedule);

// ===================== COUNTER ANIMATION =====================
function animateCounters() {
  $$('.stat-value').forEach((el) => {
    const target = parseInt(el.textContent, 10);
    if (isNaN(target)) return;

    el.textContent = '0';
    let current = 0;
    const step = Math.ceil(target / 30);
    const interval = setInterval(() => {
      current += step;
      if (current >= target) {
        current = target;
        clearInterval(interval);
      }
      el.textContent = current;
    }, 40);
  });
}

// Run counter animation on load
setTimeout(animateCounters, 500);

// ===================== CORS HELPER =====================
// Update the main.py to add CORS if not present
// This is done via the backend, but we handle fetch errors gracefully.
