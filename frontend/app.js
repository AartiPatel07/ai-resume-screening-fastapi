/**
 * ResumeAI — Frontend App Logic
 * Handles: API calls, drag-drop, file management, result rendering, modal
 */

const API_BASE = window.location.origin;

// ── DOM Refs ────────────────────────────────────────────────────
const form = document.getElementById('screening-form');
const jdInput = document.getElementById('jd-input');
const jdCharCount = document.getElementById('jd-char-count');
const jdSkillPreview = document.getElementById('jd-skill-preview');
const dropZone = document.getElementById('drop-zone');
const resumeInput = document.getElementById('resume-input');
const fileList = document.getElementById('file-list');
const submitBtn = document.getElementById('submit-btn');
const formError = document.getElementById('form-error');

const resultsPlaceholder = document.getElementById('results-placeholder');
const resultsLoading = document.getElementById('results-loading');
const resultsContent = document.getElementById('results-content');
const loadingSub = document.getElementById('loading-sub');

const summaryJobTitle = document.getElementById('summary-job-title');
const summaryText = document.getElementById('summary-text');
const summaryStats = document.getElementById('summary-stats');
const jdSkillsSection = document.getElementById('jd-skills-section');
const jdSkillsChips = document.getElementById('jd-skills-chips');
const cardsList = document.getElementById('cards-list');
const clearBtn = document.getElementById('clear-btn');

const modalOverlay = document.getElementById('modal-overlay');
const modalBody = document.getElementById('modal-body');
const modalClose = document.getElementById('modal-close');

const statusDot = document.getElementById('status-dot');
const statusText = document.getElementById('status-text');

// ── State ───────────────────────────────────────────────────────
let uploadedFiles = [];   // Array of File objects
let lastResponse = null; // Last API response

// ── Health Check ────────────────────────────────────────────────
async function checkHealth() {
  try {
    const res = await fetch(`${API_BASE}/api/health`, { signal: AbortSignal.timeout(5000) });
    if (res.ok) {
      const data = await res.json();
      statusDot.classList.add('online');
      statusText.textContent = data.models_loaded
        ? 'Start'
        : 'Loading models…';
    } else {
      throw new Error('Not OK');
    }
  } catch {
    statusDot.classList.add('error');
    statusText.textContent = 'Server offline';
  }
}

checkHealth();
setInterval(checkHealth, 30000);

// ── JD Input ─────────────────────────────────────────────────────
jdInput.addEventListener('input', () => {
  const len = jdInput.value.length;
  jdCharCount.textContent = `${len.toLocaleString()} chars`;

  // Count approximate skills mentioned (simple heuristic)
  const text = jdInput.value.toLowerCase();
  const sampleSkills = [
    'python', 'java', 'javascript', 'typescript', 'react', 'node', 'django', 'fastapi',
    'docker', 'kubernetes', 'aws', 'gcp', 'azure', 'sql', 'mongodb', 'postgresql',
    'machine learning', 'deep learning', 'nlp', 'pytorch', 'tensorflow', 'spark',
    'redis', 'kafka', 'git', 'linux', 'agile', 'scrum'
  ];
  const found = sampleSkills.filter(s => text.includes(s));

  if (found.length > 0) {
    jdSkillPreview.textContent = `~${found.length} skills detected`;
    jdSkillPreview.classList.add('visible');
  } else {
    jdSkillPreview.classList.remove('visible');
  }

  validateForm();
});

// ── File Management ──────────────────────────────────────────────
function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes}B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)}KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)}MB`;
}

function getFileIcon(name) {
  const ext = name.split('.').pop().toLowerCase();
  if (ext === 'pdf') return '📄';
  if (ext === 'docx') return '📝';
  return '📃';
}

function renderFileList() {
  fileList.innerHTML = '';
  uploadedFiles.forEach((file, idx) => {
    const li = document.createElement('li');
    li.className = 'file-item';
    li.innerHTML = `
      <span class="file-icon" aria-hidden="true">${getFileIcon(file.name)}</span>
      <span class="file-name" title="${file.name}">${file.name}</span>
      <span class="file-size">${formatBytes(file.size)}</span>
      <button class="file-remove" data-idx="${idx}" aria-label="Remove ${file.name}">✕</button>
    `;
    fileList.appendChild(li);
  });

  // Remove button handlers
  fileList.querySelectorAll('.file-remove').forEach(btn => {
    btn.addEventListener('click', () => {
      const i = parseInt(btn.dataset.idx);
      uploadedFiles.splice(i, 1);
      renderFileList();
      validateForm();
    });
  });
}

function addFiles(files) {
  const allowed = ['pdf', 'docx', 'txt'];
  let added = 0;

  for (const file of files) {
    const ext = file.name.split('.').pop().toLowerCase();
    if (!allowed.includes(ext)) {
      showError(`Unsupported file: ${file.name}. Only PDF, DOCX, TXT are allowed.`);
      continue;
    }
    if (file.size > 5 * 1024 * 1024) {
      showError(`${file.name} is too large (max 5MB).`);
      continue;
    }
    // Avoid duplicates
    if (!uploadedFiles.find(f => f.name === file.name && f.size === file.size)) {
      uploadedFiles.push(file);
      added++;
    }
  }

  if (uploadedFiles.length > 20) {
    uploadedFiles = uploadedFiles.slice(0, 20);
    showError('Maximum 20 resumes allowed. Extra files were removed.');
  }

  if (added > 0) clearError();
  renderFileList();
  validateForm();
}

// ── Drop Zone ────────────────────────────────────────────────────
dropZone.addEventListener('click', () => resumeInput.click());
dropZone.addEventListener('keydown', e => {
  if (e.key === 'Enter' || e.key === ' ') resumeInput.click();
});

resumeInput.addEventListener('change', () => {
  addFiles(Array.from(resumeInput.files));
  resumeInput.value = ''; // Reset so same file can be re-added
});

dropZone.addEventListener('dragover', e => {
  e.preventDefault();
  dropZone.classList.add('dragging');
});
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragging'));
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('dragging');
  addFiles(Array.from(e.dataTransfer.files));
});

// ── Form Validation ──────────────────────────────────────────────
function validateForm() {
  const jdOk = jdInput.value.trim().length >= 50;
  const filesOk = uploadedFiles.length > 0;
  submitBtn.disabled = !(jdOk && filesOk);

  if (jdInput.value.trim().length > 0 && jdInput.value.trim().length < 50) {
    showError('Job description is too short — please paste the full JD (min 50 characters).');
  } else {
    clearError();
  }
}

function showError(msg) { formError.textContent = msg; }
function clearError() { formError.textContent = ''; }

// ── Form Submit ──────────────────────────────────────────────────
form.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (submitBtn.disabled) return;

  const jd = jdInput.value.trim();
  if (!jd || uploadedFiles.length === 0) return;

  // Show loading state
  submitBtn.classList.add('loading');
  submitBtn.disabled = true;
  showPanel('loading');
  clearError();

  // Animate loading sub-text
  const loadingMessages = [
    'Loading semantic model…',
    'Parsing resumes…',
    'Extracting skills…',
    'Computing semantic similarity…',
    'Calculating match scores…',
    'Applying anti-inflation rules…',
    'Generating explanations…',
    'Ranking candidates…',
  ];
  let msgIdx = 0;
  const msgInterval = setInterval(() => {
    msgIdx = (msgIdx + 1) % loadingMessages.length;
    loadingSub.textContent = loadingMessages[msgIdx];
  }, 1800);

  try {
    const formData = new FormData();
    formData.append('job_description', jd);
    uploadedFiles.forEach(f => formData.append('resumes', f));

    const response = await fetch(`${API_BASE}/api/screen`, {
      method: 'POST',
      body: formData,
    });

    clearInterval(msgInterval);

    if (!response.ok) {
      const err = await response.json().catch(() => ({ detail: 'Server error' }));
      throw new Error(err.detail || `HTTP ${response.status}`);
    }

    const data = await response.json();
    lastResponse = data;
    renderResults(data);

  } catch (err) {
    clearInterval(msgInterval);
    showPanel('placeholder');
    showError(`❌ Error: ${err.message}`);
  } finally {
    submitBtn.classList.remove('loading');
    submitBtn.disabled = false;
    validateForm();
  }
});

// ── Panel Switcher ───────────────────────────────────────────────
function showPanel(name) {
  resultsPlaceholder.hidden = name !== 'placeholder';
  resultsLoading.hidden = name !== 'loading';
  resultsContent.hidden = name !== 'results';
}

// ── Render Results ───────────────────────────────────────────────
function renderResults(data) {
  showPanel('results');

  // Summary
  summaryJobTitle.textContent = data.job_title || 'Screening Results';
  summaryText.textContent = data.screening_summary || '';

  // Stats chips
  const grades = { excellent: 0, good: 0, average: 0, poor: 0 };
  data.results.forEach(r => {
    const g = gradeKey(r.grade);
    if (g in grades) grades[g]++;
  });

  summaryStats.innerHTML = '';
  const statLabels = [
    { key: 'excellent', label: '🟢 Excellent' },
    { key: 'good', label: '🟡 Good' },
    { key: 'average', label: '🟠 Average' },
    { key: 'poor', label: '🔴 Poor / Not Suitable' },
  ];
  statLabels.forEach(({ key, label }) => {
    const chip = document.createElement('span');
    chip.className = `stat-chip ${key}`;
    chip.textContent = `${label}: ${grades[key]}`;
    summaryStats.appendChild(chip);
  });

  // JD Skills
  if (data.key_skills_from_jd && data.key_skills_from_jd.length > 0) {
    jdSkillsChips.innerHTML = '';
    data.key_skills_from_jd.slice(0, 25).forEach(skill => {
      const chip = document.createElement('span');
      chip.className = 'skill-chip';
      chip.textContent = skill;
      jdSkillsChips.appendChild(chip);
    });
    jdSkillsSection.hidden = false;
  } else {
    jdSkillsSection.hidden = true;
  }

  // Candidate cards
  cardsList.innerHTML = '';
  data.results.forEach((result, idx) => {
    cardsList.appendChild(createCandidateCard(result, idx + 1));
  });

  // Animate score bars after render
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      document.querySelectorAll('.score-bar-fill').forEach(bar => {
        bar.style.width = bar.dataset.width + '%';
      });
    });
  });
}

// ── Create Candidate Card ────────────────────────────────────────
function createCandidateCard(result, rank) {
  const card = document.createElement('div');
  card.className = 'candidate-card';
  card.setAttribute('role', 'button');
  card.setAttribute('tabindex', '0');
  card.setAttribute('aria-label', `View details for ${result.candidate_name}`);

  const rankClass = rank <= 3 ? `rank-${rank}` : '';
  const rankLabel = rank === 1 ? '🥇 #1' : rank === 2 ? '🥈 #2' : rank === 3 ? '🥉 #3' : `#${rank}`;
  const gradeClass = `grade-${gradeKey(result.grade)}`;
  const initials = getInitials(result.candidate_name);

  // Score bars data
  const dims = [
    { label: 'Semantic', value: result.semantic_score },
    { label: 'Skills', value: result.skill_score },
    { label: 'Exp.', value: result.experience_score },
    { label: 'Edu.', value: result.education_score },
  ];

  const barsHTML = dims.map(d => `
    <div class="score-bar-row">
      <span class="score-bar-label">${d.label}</span>
      <div class="score-bar-track">
        <div class="score-bar-fill" data-width="${d.value.toFixed(1)}" style="width:0%"></div>
      </div>
      <span class="score-bar-val">${d.value.toFixed(0)}%</span>
    </div>
  `).join('');

  // Skills preview (top 4 matched + top 2 missing)
  const matchedPreview = result.matched_skills.slice(0, 4);
  const missingPreview = result.missing_skills.slice(0, 2);
  const totalSkills = result.matched_skills.length + result.missing_skills.length;
  const shownCount = matchedPreview.length + missingPreview.length;
  const remaining = totalSkills - shownCount;

  const skillsHTML = [
    ...matchedPreview.map(s => `<span class="card-skill-tag matched">✓ ${s}</span>`),
    ...missingPreview.map(s => `<span class="card-skill-tag missing">✗ ${s}</span>`),
    remaining > 0 ? `<span class="card-skill-tag more">+${remaining} more</span>` : '',
  ].join('');

  const expTag = result.experience_years != null
    ? `<span class="card-info-tag">📅 ${result.experience_years}y exp</span>` : '';
  const eduTag = result.education
    ? `<span class="card-info-tag">🎓 ${result.education}</span>` : '';
  const penaltyBadge = result.penalty_applied
    ? `<span class="penalty-badge">⚠ Penalty applied</span>` : '';

  card.innerHTML = `
    <span class="card-rank ${rankClass}">${rankLabel}</span>
    <div class="card-top">
      <div class="card-avatar" aria-hidden="true">${initials}</div>
      <div class="card-meta">
        <div class="card-name">${escapeHtml(result.candidate_name)}</div>
        <div class="card-filename">${escapeHtml(result.filename)}</div>
        <div class="card-info-row">${expTag}${eduTag}</div>
      </div>
      <div class="card-score-block">
        <div class="card-score-number">${result.overall_score.toFixed(0)}</div>
        <div class="card-score-grade ${gradeClass}">${result.grade}</div>
      </div>
    </div>
    <div class="score-bars">${barsHTML}</div>
    <div class="card-skills-row">${skillsHTML}</div>
    ${penaltyBadge}
  `;

  // Open modal on click / enter
  const openModal = () => showModal(result, rank);
  card.addEventListener('click', openModal);
  card.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') openModal();
  });

  return card;
}

// ── Modal ────────────────────────────────────────────────────────
function showModal(result, rank) {
  const gradeClass = `grade-${gradeKey(result.grade)}`;
  const initials = getInitials(result.candidate_name);

  const dims = [
    { label: 'Semantic Similarity', key: 'semantic_score' },
    { label: 'Skill Match', key: 'skill_score' },
    { label: 'Experience', key: 'experience_score' },
    { label: 'Education', key: 'education_score' },
  ];

  const dimsHTML = dims.map(d => `
    <div class="dim-card">
      <div class="dim-label">${d.label}</div>
      <div class="dim-value" style="color:${scoreColor(result[d.key])}">${result[d.key].toFixed(1)}%</div>
      <div class="dim-bar">
        <div class="dim-bar-fill" data-width="${result[d.key].toFixed(1)}" style="width:0%"></div>
      </div>
    </div>
  `).join('');

  const matchedHTML = result.matched_skills.length > 0
    ? `<div class="modal-skills-group">
        <div class="modal-skills-group-label matched-label">✓ Matched Skills (${result.matched_skills.length})</div>
        <div class="modal-chips">
          ${result.matched_skills.map(s => `<span class="modal-chip matched">${s}</span>`).join('')}
        </div>
       </div>` : '';

  const missingHTML = result.missing_skills.length > 0
    ? `<div class="modal-skills-group">
        <div class="modal-skills-group-label missing-label">✗ Missing Skills (${result.missing_skills.length})</div>
        <div class="modal-chips">
          ${result.missing_skills.map(s => `<span class="modal-chip missing">${s}</span>`).join('')}
        </div>
       </div>` : '';

  const extraHTML = result.extra_skills && result.extra_skills.length > 0
    ? `<div class="modal-skills-group">
        <div class="modal-skills-group-label extra-label">+ Extra Skills (${result.extra_skills.length})</div>
        <div class="modal-chips">
          ${result.extra_skills.map(s => `<span class="modal-chip extra">${s}</span>`).join('')}
        </div>
       </div>` : '';

  const penaltyHTML = result.penalty_applied && result.penalty_reason
    ? `<div class="modal-section">
        <div class="modal-section-title">⚠ Penalty Notice</div>
        <div class="modal-penalty">${escapeHtml(result.penalty_reason)}</div>
       </div>` : '';

  const expInfo = result.experience_years != null
    ? `${result.experience_years} years detected` : 'Not detected';
  const eduInfo = result.education || 'Not detected';

  modalBody.innerHTML = `
    <div class="modal-header">
      <div style="display:flex;align-items:center;gap:16px;margin-bottom:12px">
        <div class="card-avatar" style="width:56px;height:56px;font-size:1.5rem;border-radius:14px">${initials}</div>
        <div>
          <div class="modal-name" id="modal-title">${escapeHtml(result.candidate_name)}</div>
          <div class="modal-file">${escapeHtml(result.filename)} · Rank #${rank}</div>
        </div>
      </div>
    </div>

    <div class="modal-score-hero">
      <div>
        <div class="modal-score-big">${result.overall_score.toFixed(1)}</div>
        <div class="modal-score-label">Overall Match Score</div>
      </div>
      <div style="text-align:right">
        <div class="card-score-grade ${gradeClass}" style="font-size:0.9rem;padding:6px 16px">${result.grade}</div>
        <div style="font-size:0.78rem;color:var(--text-muted);margin-top:8px">
          Exp: ${expInfo} &nbsp;|&nbsp; Edu: ${eduInfo}
        </div>
      </div>
    </div>

    <div class="modal-section">
      <div class="modal-section-title">AI Analysis</div>
      <div class="modal-explanation">${escapeHtml(result.explanation)}</div>
    </div>

    <div class="modal-section">
      <div class="modal-section-title">Score Breakdown</div>
      <div class="modal-dims">${dimsHTML}</div>
    </div>

    <div class="modal-section">
      <div class="modal-section-title">Skill Analysis</div>
      <div class="modal-skills-grid">
        ${matchedHTML}${missingHTML}${extraHTML}
        ${!matchedHTML && !missingHTML ? '<p style="color:var(--text-muted);font-size:0.85rem">No skill data available — resume may not contain structured skill sections.</p>' : ''}
      </div>
    </div>

    ${penaltyHTML}
  `;

  modalOverlay.hidden = false;
  document.body.style.overflow = 'hidden';

  // Animate dim bars
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      modalBody.querySelectorAll('.dim-bar-fill').forEach(bar => {
        bar.style.width = bar.dataset.width + '%';
      });
    });
  });
}

function closeModal() {
  modalOverlay.hidden = true;
  document.body.style.overflow = '';
}

modalClose.addEventListener('click', closeModal);
modalOverlay.addEventListener('click', e => {
  if (e.target === modalOverlay) closeModal();
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && !modalOverlay.hidden) closeModal();
});

// ── Clear Results ────────────────────────────────────────────────
clearBtn.addEventListener('click', () => {
  showPanel('placeholder');
  lastResponse = null;
  cardsList.innerHTML = '';
});

// ── Utilities ────────────────────────────────────────────────────
function gradeKey(grade) {
  const map = {
    'Excellent Match': 'excellent',
    'Good Match': 'good',
    'Average Match': 'average',
    'Weak Match': 'weak',
    'Not Suitable': 'poor',
  };
  return map[grade] || 'poor';
}

function getInitials(name) {
  if (!name || name === 'Unknown Candidate') return '?';
  return name.split(' ')
    .slice(0, 2)
    .map(w => w[0])
    .join('')
    .toUpperCase();
}

function scoreColor(score) {
  if (score >= 75) return 'var(--grade-excellent)';
  if (score >= 55) return 'var(--grade-good)';
  if (score >= 35) return 'var(--grade-average)';
  return 'var(--grade-poor)';
}

function escapeHtml(str) {
  if (!str) return '';
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// ── Init ─────────────────────────────────────────────────────────
validateForm();
showPanel('placeholder');
