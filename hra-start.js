(() => {
  "use strict";

  window.createSalonStart = function (paintPreview, chime) {
    const screen = document.getElementById("loading-screen");
    const card = document.getElementById("intro-card");
    const progress = document.getElementById("intro-progress");
    const button = document.getElementById("start-game");
    const difficulty = document.getElementById("difficulty");
    const ctx = document.getElementById("intro-dog").getContext("2d");
    const levels = ["Easy", "Medium", "Hard"];
    const beginning = performance.now();
    const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let animate = true;
    let level = 0;
    let reactionAt = -Infinity;
    let twinkle = null;

    function draw(now) {
      if (!animate) return;
      ctx.clearRect(0, 0, 48, 48);
      ctx.fillStyle = "#ccb299";
      ctx.fillRect(14, 39, 20, 2);
      ctx.fillRect(18, 41, 12, 1);
      const reacting = now - reactionAt < 530 && !reduced;
      const frame = reacting ? Math.min(3, Math.floor((now - reactionAt) / 130)) : reduced ? 0 : Math.floor(now / 310) % 4;
      paintPreview(ctx, reacting ? "reaction" : "idle", frame);
      if (twinkle && !reduced) {
        const [x, y] = twinkle;
        ctx.fillStyle = "#bc784d";
        ctx.fillRect(x - 2, y, 5, 1);
        ctx.fillRect(x, y - 2, 1, 5);
        ctx.fillStyle = "#fff3d9";
        ctx.fillRect(x, y, 1, 1);
      }
      requestAnimationFrame(draw);
    }

    function react() {
      const now = performance.now();
      if (now - reactionAt < 520) return;
      reactionAt = now;
      chime("hover");
    }

    card.addEventListener("pointermove", (event) => {
      const dog = ctx.canvas.getBoundingClientRect();
      const x = Math.floor((event.clientX - dog.left) * ctx.canvas.width / dog.width);
      const y = Math.floor((event.clientY - dog.top) * ctx.canvas.height / dog.height);
      twinkle = x >= 0 && x < 48 && y >= 0 && y < 48 ? [x, y] : null;
      if (twinkle) react();
    });
    card.addEventListener("pointerleave", () => { twinkle = null; });
    button.addEventListener("pointerenter", react);
    button.addEventListener("focus", react);
    difficulty.addEventListener("click", () => {
      level = (level + 1) % levels.length;
      difficulty.dataset.level = levels[level].toLowerCase();
      difficulty.textContent = `Difficulty: ${levels[level]}`;
      react();
    });
    requestAnimationFrame(draw);

    return {
      update: (value) => { progress.value = value; },
      ready: (start) => {
        window.setTimeout(() => {
          document.getElementById("intro-loading").hidden = true;
          button.hidden = false;
          difficulty.hidden = false;
          button.focus({ preventScroll: true });
          button.addEventListener("click", () => {
            animate = false;
            screen.classList.add("is-leaving");
            start(levels[level].toLowerCase());
            if (reduced) screen.hidden = true;
            else screen.addEventListener("animationend", () => { screen.hidden = true; }, { once: true });
          }, { once: true });
        }, Math.max(0, 760 - (performance.now() - beginning)));
      },
      fail: () => {
        animate = false;
        document.getElementById("intro-loading").hidden = true;
      },
    };
  };
})();
