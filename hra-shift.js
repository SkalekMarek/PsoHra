(() => {
  "use strict";

  const DAY_MS = 150_000;
  const QUOTA = 3;
  const INTRO_MS = 1_450;

  window.createSalonShift = function ({ onStart, onFinish }) {
    const screen = document.getElementById("day-screen");
    const title = document.getElementById("day-title");
    const replay = document.getElementById("restart-day");
    const hud = document.getElementById("shift-hud");
    const timer = document.getElementById("shift-time");
    const quota = document.getElementById("shift-quota");
    let deadline = 0;
    let lastSeconds = -1;
    let lastCompleted = -1;

    replay.addEventListener("click", () => window.location.reload());

    function begin() {
      title.textContent = `Quota: ${QUOTA} orders`;
      screen.hidden = false;
      title.focus({ preventScroll: true });
      window.setTimeout(() => {
        const now = performance.now();
        deadline = now + DAY_MS;
        update(now, 0);
        screen.hidden = true;
        hud.hidden = false;
        onStart(now);
      }, INTRO_MS);
    }

    function update(now, completed) {
      if (!deadline) return false;
      if (now >= deadline) {
        deadline = 0;
        hud.hidden = true;
        onFinish();
        title.textContent = completed >= QUOTA ? "Quota reached" : "Game Over";
        replay.hidden = false;
        screen.hidden = false;
        replay.focus({ preventScroll: true });
        return false;
      }

      const seconds = Math.ceil((deadline - now) / 1000);
      if (seconds !== lastSeconds) {
        lastSeconds = seconds;
        const minutes = String(Math.floor(seconds / 60)).padStart(2, "0");
        const remainder = String(seconds % 60).padStart(2, "0");
        timer.textContent = `${minutes}:${remainder}`;
        timer.dateTime = `PT${seconds}S`;
        timer.classList.toggle("is-urgent", seconds <= 25);
      }
      if (completed !== lastCompleted) {
        lastCompleted = completed;
        quota.textContent = `Quota: ${Math.min(completed, QUOTA)}/${QUOTA}`;
        quota.classList.toggle("is-met", completed >= QUOTA);
      }
      return true;
    }

    return { begin, update };
  };
})();
