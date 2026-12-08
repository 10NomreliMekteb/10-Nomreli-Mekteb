(() => {
  const preloader = document.getElementById('preloader');
  const shell = document.getElementById('siteShell');
  const menuButton = document.getElementById('mobileMenu');
  const nav = document.querySelector('.main-nav');
  const form = document.getElementById('chatForm');
  const input = document.getElementById('messageInput');
  const messages = document.getElementById('chatMessages');
  const sendButton = document.getElementById('sendButton');
  const clearButton = document.getElementById('clearChat');
  const toast = document.getElementById('toast');
  const galleryButtons = [...document.querySelectorAll('.gallery-photo')];
  const lightbox = document.getElementById('lightbox');
  const lightboxImage = document.getElementById('lightboxImage');
  const lightboxCount = document.getElementById('lightboxCount');
  const history = [];
  let sending = false;
  let toastTimer;
  let activePhoto = 0;

  window.addEventListener('load', () => {
    window.setTimeout(() => {
      preloader?.classList.add('hide');
      shell?.classList.add('ready');
      document.querySelectorAll('.reveal').forEach((el, index) => {
        if (index < 4) window.setTimeout(() => el.classList.add('visible'), 80 + index * 100);
      });
    }, 650);
  });

  const revealObserver = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        revealObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -35px 0px' });
  document.querySelectorAll('.reveal').forEach(el => revealObserver.observe(el));

  menuButton?.addEventListener('click', () => {
    const opened = menuButton.getAttribute('aria-expanded') === 'true';
    menuButton.setAttribute('aria-expanded', String(!opened));
    nav?.classList.toggle('open', !opened);
  });
  nav?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
    nav.classList.remove('open');
    menuButton?.setAttribute('aria-expanded', 'false');
  }));

  const sections = [...document.querySelectorAll('main section[id]')];
  const navObserver = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        nav?.querySelectorAll('.nav-link').forEach(link => {
          link.classList.toggle('active', link.getAttribute('href') === `#${entry.target.id}`);
        });
      }
    });
  }, { rootMargin: '-35% 0px -55% 0px' });
  sections.forEach(section => navObserver.observe(section));

  function showToast(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('show'), 2400);
  }

  function scrollToBottom() {
    if (messages) messages.scrollTo({ top: messages.scrollHeight, behavior: 'smooth' });
  }

  function addMessage(role, text, typing = false) {
    const row = document.createElement('div');
    row.className = `message-row ${role === 'user' ? 'user' : 'assistant'}`;
    const meta = document.createElement('div');
    meta.className = 'message-meta';
    const dot = document.createElement('i');
    dot.className = 'message-dot';
    const name = document.createElement('span');
    name.textContent = role === 'user' ? 'SİZ' : 'M.HADI AI';
    meta.append(dot, name);
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    if (typing) {
      bubble.classList.add('typing-bubble');
      bubble.setAttribute('aria-label', 'AI cavab hazırlayır');
      for (let i = 0; i < 3; i++) bubble.appendChild(document.createElement('i'));
    } else {
      bubble.textContent = text;
    }
    row.append(meta, bubble);
    messages.appendChild(row);
    scrollToBottom();
    return row;
  }

  async function sendMessage(text) {
    const clean = text.trim();
    if (!clean || sending || !messages) return;
    sending = true;
    input.value = '';
    sendButton.disabled = true;
    document.getElementById('welcomeBlock')?.remove();
    addMessage('user', clean);
    const typingRow = addMessage('assistant', '', true);

    try {
      const response = await fetch('https://one0-nomreli-mekteb.onrender.com/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: clean, history })
      });
      const data = await response.json();
      typingRow.remove();
      if (!response.ok || data.error) throw new Error(data.error || 'Cavab almaq mümkün olmadı.');
      addMessage('assistant', data.reply);
      history.push({ role: 'user', content: clean }, { role: 'assistant', content: data.reply });
      if (history.length > 12) history.splice(0, history.length - 12);
    } catch (error) {
      typingRow.remove();
      addMessage('assistant', error.message || 'Xəta baş verdi. Bir az sonra yenidən yoxla.');
    } finally {
      sending = false;
      sendButton.disabled = false;
      input.focus();
    }
  }

  form?.addEventListener('submit', event => {
    event.preventDefault();
    sendMessage(input.value);
  });
  document.querySelectorAll('.suggestion').forEach(button => {
    button.addEventListener('click', () => sendMessage(button.dataset.prompt || button.textContent.trim()));
  });

  function renderWelcome() {
    messages.innerHTML = `
      <div class="welcome-block" id="welcomeBlock">
        <div class="welcome-bubble"><b>Salam!</b><p>Mən M.Hadi AI. Məktəbimiz haqqında nə bilmək istəyirsən?</p></div>
        <div class="suggestion-label">SÜRƏTLİ SUALLAR</div>
        <div class="suggestion-list">
          <button class="suggestion" data-prompt="Məktəbin müavinləri kimdir?">Məktəbin müavinləri kimdir? <span>↗</span></button>
          <button class="suggestion" data-prompt="Məktəbin ünvanı haradadır?">Məktəbin ünvanı haradadır? <span>↗</span></button>
          <button class="suggestion" data-prompt="Məktəbdə neçə laboratoriya var?">Neçə laboratoriya var? <span>↗</span></button>
        </div>
      </div>`;
    messages.querySelectorAll('.suggestion').forEach(button => button.addEventListener('click', () => sendMessage(button.dataset.prompt)));
  }

  clearButton?.addEventListener('click', () => {
    if (sending) return;
    history.length = 0;
    renderWelcome();
    showToast('Söhbət təmizləndi');
  });

  function showPhoto(index) {
    if (!galleryButtons.length) return;
    activePhoto = (index + galleryButtons.length) % galleryButtons.length;
    const button = galleryButtons[activePhoto];
    const img = button.querySelector('img');
    lightboxImage.src = button.dataset.full || img.src;
    lightboxImage.alt = img.alt;
    lightboxCount.textContent = `${String(activePhoto + 1).padStart(2, '0')} / ${String(galleryButtons.length).padStart(2, '0')}`;
  }
  function openLightbox(index) {
    showPhoto(index);
    lightbox.classList.add('open');
    lightbox.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  }
  function closeLightbox() {
    lightbox.classList.remove('open');
    lightbox.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }
  galleryButtons.forEach((button, index) => button.addEventListener('click', () => openLightbox(index)));
  document.getElementById('lightboxClose')?.addEventListener('click', closeLightbox);
  document.getElementById('lightboxPrev')?.addEventListener('click', () => showPhoto(activePhoto - 1));
  document.getElementById('lightboxNext')?.addEventListener('click', () => showPhoto(activePhoto + 1));
  lightbox?.addEventListener('click', event => { if (event.target === lightbox) closeLightbox(); });
  document.addEventListener('keydown', event => {
    if (!lightbox?.classList.contains('open')) return;
    if (event.key === 'Escape') closeLightbox();
    if (event.key === 'ArrowLeft') showPhoto(activePhoto - 1);
    if (event.key === 'ArrowRight') showPhoto(activePhoto + 1);
  });
})();
