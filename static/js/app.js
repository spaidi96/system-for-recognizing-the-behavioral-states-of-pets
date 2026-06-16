// Оновлення стану кожні 500мс
setInterval(fetchDecision, 500);

async function fetchDecision() {
  try {
    const res  = await fetch('/decision');
    const data = await res.json();

    const stateEl   = document.getElementById('state-value');
    const confEl    = document.getElementById('confidence-value');
    const commandEl = document.getElementById('command-value');
    const descEl    = document.getElementById('command-desc');
    const cardEl    = document.getElementById('state-card');

    if (data.state) {
      stateEl.textContent   = data.state.toUpperCase();
      stateEl.style.color   = data.color || '#ffffff';
      cardEl.style.borderColor = data.color || '#2a2d3a';
      confEl.textContent    = `Впевненість: ${(data.confidence * 100).toFixed(1)}%`;
      commandEl.textContent = data.command || '—';
      descEl.textContent    = data.description || '';
    } else {
      stateEl.textContent      = '—';
      stateEl.style.color      = '#ffffff';
      cardEl.style.borderColor = '#2a2d3a';
      confEl.textContent       = '';
      commandEl.textContent    = '—';
      descEl.textContent       = '';
    }
  } catch (e) {
    console.error('Помилка отримання стану:', e);
  }
}

async function startCamera() {
  setStatus('Підключення камери...');
  const res  = await fetch('/camera');
  const data = await res.json();
  setStatus(data.status === 'ok' ? '✅ Камера підключена' : '❌ Помилка підключення');
  reloadFeed();
}

async function stopVideo() {
  await fetch('/stop');
  setStatus('⏹ Зупинено');
}

async function uploadVideo(input) {
  const file = input.files[0];
  if (!file) return;

  setStatus(`⏳ Завантаження: ${file.name}...`);

  const form = new FormData();
  form.append('file', file);

  const res  = await fetch('/upload', { method: 'POST', body: form });
  const data = await res.json();

  setStatus(data.status === 'ok'
    ? `✅ Файл завантажено: ${data.filename}`
    : '❌ Помилка завантаження');

  reloadFeed();
}

function reloadFeed() {
  const img = document.getElementById('video-feed');
  img.src = '/video_feed?' + Date.now();
}

function setStatus(msg) {
  document.getElementById('upload-status').textContent = msg;
}

