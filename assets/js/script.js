// Mobile navigation toggle
const navToggleButton = document.querySelector('.nav-toggle');
const nav = document.querySelector('.site-nav');
if (navToggleButton && nav) {
  navToggleButton.addEventListener('click', () => {
    const isOpen = nav.classList.toggle('open');
    navToggleButton.setAttribute('aria-expanded', String(isOpen));
  });
}

// Smooth scroll for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
  anchor.addEventListener('click', e => {
    const href = anchor.getAttribute('href');
    if (!href || href === '#') return;
    const target = document.querySelector(href);
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      nav?.classList.remove('open');
      navToggleButton?.setAttribute('aria-expanded', 'false');
    }
  });
});

// WhatsApp integration for the booking form
const form = document.getElementById('booking-form');
if (form) {
  form.addEventListener('submit', event => {
    event.preventDefault();
    const name = form.querySelector('#name').value.trim();
    const phone = form.querySelector('#phone').value.trim();
    const service = form.querySelector('#service').value;
    const date = form.querySelector('#date').value;
    const message = form.querySelector('#message').value.trim();

    if (!name || !phone || !service) {
      alert('Preencha nome, WhatsApp e serviço.');
      return;
    }

    const studioPhoneE164 = '5599999999999'; // Substituir pelo número real com DDI e DDD
    const text = `Olá, sou ${name}. Gostaria de agendar: ${service}` + (date ? `, para ${new Date(date).toLocaleDateString('pt-BR')}` : '') + (message ? `. Observações: ${message}` : '') + `. Meu WhatsApp: ${phone}`;
    const url = `https://wa.me/${studioPhoneE164}?text=${encodeURIComponent(text)}`;
    window.open(url, '_blank');
  });
}

// Footer year
const yearEl = document.getElementById('year');
if (yearEl) yearEl.textContent = String(new Date().getFullYear());

