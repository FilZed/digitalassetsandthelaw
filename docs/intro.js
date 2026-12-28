// Opening video on the home page.
// It plays full screen for INTRO_SECONDS, then gives way to the page. A visitor can leave it
// at any time, sees it once per browser session, and never sees it when the system asks for
// reduced motion. Without JavaScript the page simply opens without the video.
const INTRO_SECONDS = 30;

const intro = document.getElementById('intro');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

function alreadySeen() {
  try { return sessionStorage.getItem('introSeen') === '1'; } catch (e) { return false; }
}

function close() {
  try { sessionStorage.setItem('introSeen', '1'); } catch (e) { /* private browsing */ }
  intro.classList.add('leaving');
  document.documentElement.classList.remove('intro-open');
  setTimeout(() => intro.remove(), 900);
}

if (intro && !reducedMotion && !alreadySeen()) {
  const video = intro.querySelector('video');
  intro.hidden = false;
  document.documentElement.classList.add('intro-open');
  // Some browsers refuse to start a video by themselves: the still picture stays, and the
  // video starts at the visitor's first touch or key press.
  const start = () => video.play().catch(() => {});
  start();
  video.addEventListener('canplay', start, { once: true });
  intro.addEventListener('pointerdown', start, { once: true });
  const timer = setTimeout(close, INTRO_SECONDS * 1000);
  const leave = () => { clearTimeout(timer); close(); };
  intro.querySelector('button').addEventListener('click', leave);
  addEventListener('keydown', (e) => { if (e.key === 'Escape') leave(); }, { once: true });
  intro.querySelector('button').focus();
}
