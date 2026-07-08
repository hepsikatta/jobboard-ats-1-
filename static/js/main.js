document.addEventListener('DOMContentLoaded', function () {

  /* ------------------------------------------------------------------
   * 1. Real-time keyword & skill filtering on the job board
   *    (pure client-side — no page reload)
   * ------------------------------------------------------------------ */
  const searchInput = document.getElementById('jobSearch');
  const locationInput = document.getElementById('locationFilter');
  const typeSelect = document.getElementById('typeFilter');
  const chips = document.querySelectorAll('.pl-chip');
  const cards = document.querySelectorAll('.pl-card[data-title]');
  const emptyState = document.getElementById('emptyState');
  const resultCount = document.getElementById('resultCount');
  const activeSkills = new Set();

  function applyFilters() {
    const q = (searchInput?.value || '').trim().toLowerCase();
    const loc = (locationInput?.value || '').trim().toLowerCase();
    const type = typeSelect?.value || '';
    let visible = 0;

    cards.forEach((card) => {
      const title = card.dataset.title.toLowerCase();
      const location = card.dataset.location.toLowerCase();
      const jobType = card.dataset.type;
      const skills = card.dataset.skills.toLowerCase();

      const matchesQ = !q || title.includes(q) || skills.includes(q);
      const matchesLoc = !loc || location.includes(loc);
      const matchesType = !type || jobType === type;
      const matchesSkills = activeSkills.size === 0 ||
        Array.from(activeSkills).some((s) => skills.includes(s.toLowerCase()));

      const show = matchesQ && matchesLoc && matchesType && matchesSkills;
      card.hidden = !show;
      if (show) visible += 1;
    });

    if (resultCount) resultCount.textContent = visible;
    if (emptyState) emptyState.hidden = visible !== 0;
  }

  searchInput?.addEventListener('input', applyFilters);
  locationInput?.addEventListener('input', applyFilters);
  typeSelect?.addEventListener('change', applyFilters);

  chips.forEach((chip) => {
    chip.addEventListener('click', () => {
      const skill = chip.dataset.skill;
      if (activeSkills.has(skill)) {
        activeSkills.delete(skill);
        chip.classList.remove('is-active');
      } else {
        activeSkills.add(skill);
        chip.classList.add('is-active');
      }
      applyFilters();
    });
  });

  /* ------------------------------------------------------------------
   * 2. Application modal — client-side validation
   * ------------------------------------------------------------------ */
  const appForm = document.getElementById('applicationForm');
  if (appForm) {
    const emailField = appForm.querySelector('[name="email"]');
    const phoneField = appForm.querySelector('[name="phone"]');
    const nameField = appForm.querySelector('[name="full_name"]');
    const skillsField = appForm.querySelector('[name="skills"]');
    const resumeField = appForm.querySelector('[name="resume"]');

    const emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const phoneRe = /^[\d\s()+-]{7,20}$/;
    const allowedResumeExt = ['pdf', 'doc', 'docx'];
    const maxResumeBytes = 5 * 1024 * 1024;

    function setValidity(field, ok, message) {
      if (!field) return;
      field.classList.toggle('is-invalid', !ok);
      field.classList.toggle('is-valid', ok);
      let feedback = field.parentElement.querySelector('.invalid-feedback');
      if (!feedback) {
        feedback = document.createElement('div');
        feedback.className = 'invalid-feedback';
        field.parentElement.appendChild(feedback);
      }
      feedback.textContent = message || '';
    }

    function validateField(field) {
      if (field === nameField) {
        const ok = nameField.value.trim().length >= 2;
        setValidity(nameField, ok, 'Enter your full name.');
        return ok;
      }
      if (field === emailField) {
        const ok = emailRe.test(emailField.value.trim());
        setValidity(emailField, ok, 'Enter a valid email address.');
        return ok;
      }
      if (field === phoneField) {
        const ok = phoneRe.test(phoneField.value.trim());
        setValidity(phoneField, ok, 'Enter a valid phone number (7-20 digits).');
        return ok;
      }
      if (field === skillsField) {
        const ok = skillsField.value.length <= 200;
        setValidity(skillsField, ok, 'Keep skills under 200 characters.');
        return ok;
      }
      if (field === resumeField) {
        const file = resumeField.files[0];
        if (!file) { setValidity(resumeField, true, ''); return true; } // optional field
        const ext = file.name.split('.').pop().toLowerCase();
        if (!allowedResumeExt.includes(ext)) {
          setValidity(resumeField, false, 'Upload a PDF or Word document (.pdf, .doc, .docx).');
          return false;
        }
        if (file.size > maxResumeBytes) {
          setValidity(resumeField, false, 'Resume must be under 5MB.');
          return false;
        }
        setValidity(resumeField, true, '');
        return true;
      }
      return true;
    }

    [nameField, emailField, phoneField, skillsField, resumeField].forEach((field) => {
      field?.addEventListener('input', () => validateField(field));
    });

    appForm.addEventListener('submit', (e) => {
      const results = [nameField, emailField, phoneField, skillsField, resumeField].map(validateField);
      if (results.includes(false)) {
        e.preventDefault();
        e.stopPropagation();
      }
    });
  }

  /* ------------------------------------------------------------------
   * 3. Recruiter dashboard — quick-action AJAX status updates
   * ------------------------------------------------------------------ */
  function getCookie(name) {
    const match = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
    return match ? match.pop() : '';
  }

  document.querySelectorAll('.pl-kbtn').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const card = btn.closest('.pl-kcard');
      const url = btn.dataset.url;
      const status = btn.dataset.status;
      const targetColumnBody = document.querySelector(`.pl-kcol__body[data-status="${status}"]`);
      btn.classList.add('is-updating');

      try {
        const res = await fetch(url, {
          method: 'POST',
          headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'X-Requested-With': 'XMLHttpRequest',
            'Content-Type': 'application/x-www-form-urlencoded',
          },
          body: `status=${encodeURIComponent(status)}`,
        });
        const data = await res.json();
        if (data.ok && targetColumnBody) {
          targetColumnBody.querySelector('.pl-kcol__empty')?.remove();
          targetColumnBody.appendChild(card);
          updateColumnCounts();
        }
      } catch (err) {
        console.error('Status update failed', err);
      } finally {
        btn.classList.remove('is-updating');
      }
    });
  });

  function updateColumnCounts() {
    document.querySelectorAll('.pl-kcol').forEach((col) => {
      const count = col.querySelectorAll('.pl-kcard').length;
      const badge = col.querySelector('.pl-kcol__count');
      if (badge) badge.textContent = count;
      const body = col.querySelector('.pl-kcol__body');
      if (body && count === 0 && !body.querySelector('.pl-kcol__empty')) {
        const empty = document.createElement('div');
        empty.className = 'pl-kcol__empty';
        empty.textContent = 'No candidates in this stage.';
        body.appendChild(empty);
      }
    });
  }
});
