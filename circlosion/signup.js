import arenaLoopUrl from './arena-loop.mp4';

const form = document.querySelector('#beta-form');

// The link that brought someone here is the only way to know which channel
// works. It rides along as a hidden field the signup worker stores.
const sourceField = document.querySelector('#beta-src');
if (sourceField) {
  const from = new URLSearchParams(location.search).get('src') || '';
  sourceField.value = from.replace(/[^a-z0-9_-]/gi, '').slice(0, 40);
}
const button = form.querySelector('button');
const status = document.querySelector('#beta-status');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  button.disabled = true;
  status.textContent = 'Joining the beta list…';

  try {
    const response = await fetch(form.action, {
      method: 'POST',
      body: new URLSearchParams(new FormData(form)),
    });
    const { message } = await response.json();
    status.textContent = message;
    if (response.ok) form.reset();
  } catch {
    status.textContent = 'Signup is temporarily unavailable. Please try again later.';
  } finally {
    button.disabled = false;
  }
});

const trailerButton = document.querySelector('#play-trailer');
const trailer = document.querySelector('#gameplay-video');
trailerButton.hidden = false;
trailerButton.addEventListener('click', () => {
  trailer.focus();
  trailer.play().catch(() => {
    // The native video controls remain available if playback is blocked.
  });
});
trailer.addEventListener('play', () => { trailerButton.hidden = true; });
trailer.addEventListener('pause', () => { trailerButton.hidden = false; });

const arena = document.querySelector('#arena-loop');
const arenaButton = document.querySelector('#arena-motion');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

function playArena() {
  if (!arena.hasAttribute('src')) arena.src = arenaLoopUrl;
  arena.play().catch(() => {
    // The poster remains visible if the browser blocks automatic playback.
  });
}

arenaButton.hidden = false;
arenaButton.addEventListener('click', () => {
  if (arena.paused) playArena();
  else arena.pause();
});
arena.addEventListener('play', () => { arenaButton.textContent = 'Pause arena animation'; });
arena.addEventListener('pause', () => { arenaButton.textContent = 'Play arena animation'; });
reducedMotion.addEventListener('change', (event) => {
  if (event.matches) arena.pause();
});

if (!reducedMotion.matches) {
  playArena();
  const cards = document.querySelector('.guide-grid');
  const observer = new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting) {
      cards.classList.add('in-view');
      observer.disconnect();
    }
  }, { threshold: 0.25 });
  observer.observe(cards);
}
