/* ===================================================
   Smart Health Food System - Main JS
   =================================================== */

document.addEventListener('DOMContentLoaded', function () {

  // ===== Sidebar Toggle =====
  const toggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  const body = document.body;

  if (toggle && sidebar) {
    toggle.addEventListener('click', function () {
      if (window.innerWidth <= 768) {
        sidebar.classList.toggle('mobile-open');
      } else {
        body.classList.toggle('sidebar-collapsed');
      }
    });

    // Close sidebar on outside click (mobile)
    document.addEventListener('click', function (e) {
      if (window.innerWidth <= 768 &&
          sidebar.classList.contains('mobile-open') &&
          !sidebar.contains(e.target) &&
          e.target !== toggle) {
        sidebar.classList.remove('mobile-open');
      }
    });
  }

  // ===== Auto-dismiss flash messages =====
  setTimeout(function () {
    document.querySelectorAll('.alert').forEach(function (el) {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
      if (bsAlert) bsAlert.close();
    });
  }, 5000);

  // ===== Relative position for suggestions box =====
  const foodSearchWrapper = document.getElementById('foodSearch');
  if (foodSearchWrapper) {
    const parent = foodSearchWrapper.parentElement;
    parent.style.position = 'relative';
  }

  // ===== Confirm before delete forms =====
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(el.dataset.confirm)) e.preventDefault();
    });
  });

  // ===== Highlight active sidebar link =====
  const currentPath = window.location.pathname;
  document.querySelectorAll('.sidebar-nav a').forEach(function (link) {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });

  // ===== Tooltip init =====
  const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltipEls.forEach(function (el) {
    new bootstrap.Tooltip(el);
  });

  // ===== Form validation feedback =====
  document.querySelectorAll('form.needs-validation').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      if (!form.checkValidity()) {
        e.preventDefault();
        e.stopPropagation();
      }
      form.classList.add('was-validated');
    });
  });

  // ===== Password strength indicator =====
  const pwInputs = document.querySelectorAll('input[name="password"], input[name="new_password"]');
  pwInputs.forEach(function (input) {
    input.addEventListener('input', function () {
      const strength = getPasswordStrength(this.value);
      const indicator = document.getElementById('pwStrength');
      if (indicator) {
        indicator.textContent = ['', 'Weak', 'Fair', 'Good', 'Strong'][strength];
        indicator.className = ['', 'text-danger', 'text-warning', 'text-info', 'text-success'][strength] + ' small';
      }
    });
  });

  function getPasswordStrength(pw) {
    let s = 0;
    if (pw.length >= 8) s++;
    if (/[A-Z]/.test(pw)) s++;
    if (/[0-9]/.test(pw)) s++;
    if (/[^A-Za-z0-9]/.test(pw)) s++;
    return s;
  }

  // ===== Number input: prevent negative =====
  document.querySelectorAll('input[type="number"]').forEach(function (el) {
    el.addEventListener('input', function () {
      if (parseFloat(this.value) < 0) this.value = 0;
    });
  });

  // ===== Print report button =====
  const printBtn = document.getElementById('printReport');
  if (printBtn) {
    printBtn.addEventListener('click', function () { window.print(); });
  }

  // ===== Category tabs (if present) =====
  document.querySelectorAll('.cat-tab').forEach(function (tab) {
    tab.addEventListener('click', function () {
      document.querySelectorAll('.cat-tab').forEach(t => t.classList.remove('active'));
      this.classList.add('active');
    });
  });
});

// ===== Toggle Password Visibility (global) =====
function togglePw(inputId, iconId) {
  const field = document.getElementById(inputId);
  const icon = document.getElementById(iconId);
  if (!field) return;
  if (field.type === 'password') {
    field.type = 'text';
    if (icon) { icon.classList.remove('fa-eye'); icon.classList.add('fa-eye-slash'); }
  } else {
    field.type = 'password';
    if (icon) { icon.classList.remove('fa-eye-slash'); icon.classList.add('fa-eye'); }
  }
}

// ===== Calorie estimator helper (used in tracker) =====
function estimateCalories(grams, calPer100) {
  return Math.round((grams / 100) * calPer100);
}
