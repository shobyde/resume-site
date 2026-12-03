const form = document.querySelector('#beta-form');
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

if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const cards = document.querySelector('.guide-grid');
  const observer = new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting) {
      cards.classList.add('in-view');
      observer.disconnect();
    }
  }, { threshold: 0.25 });
  observer.observe(cards);
}
