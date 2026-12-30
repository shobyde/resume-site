import arenaLoopUrl from './arena-loop.mp4';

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
    // The poster remains visible if the browser blocks playback.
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

if (!reducedMotion.matches && 'IntersectionObserver' in window) {
  const cards = document.querySelector('.guide-grid');
  const observer = new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting) {
      cards.classList.add('in-view');
      observer.disconnect();
    }
  }, { threshold: 0.25 });
  observer.observe(cards);
}
