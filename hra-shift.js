(() => {
  "use strict";

  const DAY_MS = 150_000;
  const INTRO_MS = 1_450;

  window.createSalonShift = function ({ onStart, onFinish }) {
    const screen = document.getElementById("day-screen");
    const title = document.getElementById("day-title");
    const replay = document.getElementById("restart-day");
    const hud = document.getElementById("shift-hud");
    const dayLabel = document.getElementById("shift-day");
    const timer = document.getElementById("shift-time");
    const quota = document.getElementById("shift-quota");
    const summary = document.getElementById("day-summary");
    let day = 0;
    let goal = 0;
    let deadline = 0;
    let lastSeconds = -1;
    let lastCompleted = -1;

    replay.addEventListener("click", () => window.location.reload());

    function begin() {
      day += 1;
      goal = 3 + Math.floor((day - 1) / 2);
      title.textContent = `Day ${day}`;
      summary.textContent = `Quota: ${goal} orders`;
      screen.hidden = false;
      title.focus({ preventScroll: true });
      window.setTimeout(() => {
        const now = performance.now();
        lastSeconds = lastCompleted = -1;
        deadline = now + Math.max(110_000, DAY_MS - (day - 1) * 4_000);
        dayLabel.textContent = `Day ${day}`;
        update(now, 0);
        screen.hidden = true;
        hud.hidden = false;
        onStart(now, day);
      }, INTRO_MS);
    }

    function update(now, completed) {
      if (!deadline) return false;
      if (completed >= goal || now >= deadline) {
        deadline = 0;
        hud.hidden = true;
        onFinish();
        if (completed >= goal) {
          begin();
        } else {
          title.textContent = "Game Over";
          summary.textContent = `Day ${day} · Quota: ${completed}/${goal}`;
          replay.hidden = false;
          screen.hidden = false;
          replay.focus({ preventScroll: true });
        }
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
        quota.textContent = `Quota: ${completed}/${goal}`;
      }
      return true;
    }

    return { begin, update };
  };
})();
