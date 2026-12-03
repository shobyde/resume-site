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
