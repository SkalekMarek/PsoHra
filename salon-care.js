(() => {
  "use strict";

  const KEYS = [
    { symbol: "←", name: "Vlevo" },
    { symbol: "↑", name: "Nahoru" },
    { symbol: "↓", name: "Dolů" },
    { symbol: "→", name: "Vpravo" },
  ];
  const TYPED_KEYS = {
    arrowleft: 0, a: 0, arrowup: 1, w: 1, arrowdown: 2, s: 2, arrowright: 3, d: 3,
  };
  const OPPOSITE_LANES = [[0, 3], [1, 2]];
  const RHYTHM_HELP = "Až barevná šipka překryje šedou, stiskni její směr. U dvojice stiskni oba směry. Šipky nebo WASD.";
  const SERVICES = {
    wash: {
      title: "Mytí", help: "Klikni na označená místa na srsti a smyj pěnu.",
      closeupHelp: "Podrž tlačítko myši a sprchou opláchni hnědé skvrny.",
      actions: 4, tool: "sprayer", look: "normal", dwell: 0.28, confirm: "Srst je umytá",
    },
    dry: {
      title: "Fénování", help: "Veď fén přes modré kapky. Nad každým místem chvíli vydrž.",
      closeupHelp: "Fén už je pod kurzorem. Drž tlačítko myši a přejeď přes modré kapky.",
      actions: 4, tool: "hand-dryer", look: "wet", dwell: 0.50, confirm: "Srst je suchá",
    },
    nails: {
      title: "Stříhání drápků", help: "Až šipka dopadne do zeleného pásu, stiskni stejný směr šipkami nebo WASD.",
      closeupHelp: RHYTHM_HELP,
      actions: 4, tool: "nail-clippers", look: "normal", tempo: 1450,
      sequence: [0, 3, 1, 2], confirm: "Drápky jsou hotové",
    },
    trim: {
      title: "Úprava srsti", help: "Stříhej šipkami nebo WASD, když padající šipka vstoupí do zeleného pásu.",
      closeupHelp: RHYTHM_HELP,
      actions: 5, tool: "scissors", look: "overgrown", tempo: 1250,
      sequence: [1, 3, 2, 0, 3], confirm: "Srst je upravená",
    },
  };
  const DIFFICULTY = {
    medium: { spots: 6, nails: [7, 1200], trim: [8, 1040] },
    hard: { spots: 8, nails: [10, 940], trim: [12, 820] },
  };

  const $ = (id) => document.getElementById(id);
  const panel = $("care");
  const canvas = $("care-view");
  const ctx = canvas.getContext("2d");
  const meter = $("care-progress");
  const meterGroup = meter.closest(".care-meter");
  const spotButtons = $("spot-controls");
  const rhythm = $("rhythm-controls");
  const keyButtons = $("key-buttons");
  window.createSalonCare = function ({ paintDog, paintTool, spotsFor, playSound, onExit, closeupFor, toolSound, arrowSheet }) {
    const inGame = Boolean(closeupFor);
    const petX = inGame ? 72 : 48;
    const petY = inGame ? 66 : 59;
    const shell = $("game-shell");
    let active = null;
    let view;
    ctx.imageSmoothingEnabled = false;

    const buttons = keyButtons ? KEYS.map((key, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = key.symbol;
      button.setAttribute("aria-label", key.name);
      button.addEventListener("click", () => press(index, performance.now()));
      keyButtons.append(button);
      return button;
    }) : [];

    function feedback(message) {
      $("care-feedback").textContent = message;
    }

    function choose(index) {
      const spot = active?.spots[index];
      if (!spot || spot.done || active.doneAt) return;
      if (active.id === "wash") {
        spot.done = true;
        hit(performance.now());
      } else {
        active.selected = index;
      }
    }

    function setMeter() {
      if (active.stream) return;
      meter.value = active.count;
      meter.max = active.spec.actions;
      $("care-count").textContent = `${active.count} / ${active.spec.actions}`;
    }

    function expected() {
      const sequence = active.spec.sequence;
      return sequence[(active.count + active.dog.serial) % sequence.length];
    }

    function updateKey() {
      const index = expected();
      buttons.forEach((button, n) => { button.dataset.target = String(n === index); });
      $("rhythm-label").textContent = `Stiskni ${KEYS[index].symbol} ${KEYS[index].name.toLocaleLowerCase("cs")}`;
      $("rhythm-marker").textContent = KEYS[index].symbol;
    }

    function hit(now) {
      active.count += 1;
      active.lastHit = now;
      playSound(active.count === active.spec.actions ? "complete" : "hit");
      setMeter();
      if (active.count === active.spec.actions) {
        active.doneAt = now + 660;
        release();
        feedback(active.spec.confirm);
        return;
      }
      feedback(active.spec.sequence ? "Přesně." : "Hotovo. Zbývá další místo.");
      if (active.spec.sequence && !active.stream) {
        active.beatStart = now + 320;
        updateKey();
      }
    }

    function press(index, now) {
      if (!active?.spec.sequence || active.doneAt) return;
      if (active.stream) {
        const { notes, windowMs, lastHitAt } = active.stream;
        const noteIndex = notes.findIndex((note) => note.lane === index && Math.abs(now - note.targetAt) <= windowMs);
        if (noteIndex !== -1) {
          notes.splice(noteIndex, 1);
          lastHitAt[index] = now;
          hit(now);
        }
        return;
      }
      if (now < active.beatStart) return;
      const t = (now - active.beatStart) / active.tempo;
      const onTarget = t >= 0.50 && t <= 0.91;
      if (index === expected() && onTarget) {
        hit(now);
      } else {
        feedback(index === expected() ? "Počkej, až šipka spadne do zeleného pásu." : "Použij směr padající šipky.");
      }
    }

    function begin(id, dog, served, now, difficulty = "easy", day = 1) {
      const base = SERVICES[id];
      const level = DIFFICULTY[difficulty];
      let [actions, tempo] = level
        ? base.sequence ? level[id] : [level.spots, 0]
        : [base.actions, base.tempo];
      let stream;
      if (inGame && base.sequence) {
        const stage = day + (difficulty === "hard" ? 4 : difficulty === "medium" ? 2 : 0);
        const pressure = Math.log2(stage);
        const fallMs = Math.max(310, 940 * 0.74 ** pressure);
        actions = 24 + Math.min(20, (stage - 1) * 2) + (id === "trim" ? 4 : 0);
        stream = {
          gapMs: Math.max(105, 480 * 0.66 ** pressure),
          fallMs: difficulty === "hard" ? fallMs * 1.5 : fallMs,
          windowMs: Math.max(24, 115 - (stage - 1) * 9),
          pairChance: Math.min(0.9, 0.15 + (stage - 1) * 0.075),
          nextBeat: now + 250,
          notes: [],
          lastHitAt: KEYS.map(() => -Infinity),
        };
      }
      const spec = { ...base, actions };
      active = {
        id, dog, spec, count: 0, lastHit: -Infinity, doneAt: 0,
        scenery: closeupFor?.(id), stream,
        spots: spec.sequence ? [] : spotsFor(dog, spec.look, petX, petY, actions).map(([x, y]) => ({ x, y, coverage: 0, done: false })),
        pointer: null, selected: null, pointerId: null,
        beatStart: now + 380,
        tempo: tempo ? Math.max(level ? 700 : 920, tempo - served * 22) : 0,
      };
      panel.hidden = false;
      if (shell) shell.inert = true;
      else $("orders").hidden = true;
      $("care-title").textContent = spec.title;
      $("care-instruction").textContent = (inGame && spec.closeupHelp) || spec.help;
      canvas.setAttribute("aria-label", `${dog.spec.name} · ${spec.title}`);
      canvas.dataset.pointer = String(!spec.sequence);
      canvas.dataset.rhythm = String(Boolean(stream));
      rhythm.hidden = !spec.sequence || Boolean(stream);
      meterGroup.hidden = Boolean(stream);
      if (spotButtons) {
        spotButtons.hidden = Boolean(spec.sequence);
        spotButtons.replaceChildren();
      }
      if (!inGame) $("rhythm-marker").style.top = "10%";
      feedback("");
      setMeter();

      if (spec.sequence) {
        if (!stream) updateKey();
      } else if (spotButtons) {
        active.spots.forEach((_, index) => {
          const button = document.createElement("button");
          button.type = "button";
          button.textContent = `Místo ${index + 1}`;
          button.addEventListener("click", () => choose(index));
          spotButtons.append(button);
        });
      }
      if (shell) {
        measure();
        $("care-title").focus({ preventScroll: true });
      } else if (matchMedia("(max-width: 810px)").matches) {
        panel.scrollIntoView({ block: "nearest" });
      }
    }

    function exit(done) {
      const session = active;
      if (!session) return;
      release();
      active = null;
      panel.hidden = true;
      if (shell) shell.inert = false;
      else $("orders").hidden = false;
      onExit(session.id, done);
    }

    function measure() {
      if (!inGame || !active) return;
      view = window.PSOHRA_DISPLAY.viewport(canvas, 144, 96, true);
      const gap = Math.max(12, Math.min(22, Math.floor(view.width / 7)));
      view.lanes = KEYS.map((_, index) => Math.round(view.width / 2 + gap * (index - 1.5)));
      view.targetY = view.height - 11;
      view.startY = Math.max(13, view.targetY - 49);
    }
    if (inGame) window.addEventListener("resize", measure);

    function coordinates(event) {
      const box = canvas.getBoundingClientRect();
      const x = (event.clientX - box.left) * canvas.width / box.width;
      const y = (event.clientY - box.top) * canvas.height / box.height;
      return x >= 0 && y >= 0 && x < canvas.width && y < canvas.height ? [x, y] : null;
    }

    function toolPoint(event) {
      const point = coordinates(event);
      if (!inGame || !point) return point;
      return [point[0] - view.x, point[1] - view.y];
    }

    function atPointer([x, y]) {
      let best = -1;
      let distance = 8;
      active.spots.forEach((spot, index) => {
        const current = Math.hypot(spot.x - x, spot.y - y);
        if (!spot.done && current < distance) {
          distance = current;
          best = index;
        }
      });
      return best;
    }

    function movePointer(event) {
      if (!active?.spots.length || (active.pointerId !== null && active.pointerId !== event.pointerId)) return;
      active.pointer = toolPoint(event);
      active.selected = null;
    }

    function release(event) {
      if (!active || active.pointerId === null || (event && event.pointerId !== active.pointerId)) return;
      const id = active.pointerId;
      active.pointerId = null;
      if (canvas.hasPointerCapture(id)) canvas.releasePointerCapture(id);
      toolSound?.(active.id, false);
    }

    canvas.addEventListener("pointerenter", movePointer);
    canvas.addEventListener("pointermove", movePointer);
    canvas.addEventListener("pointerleave", () => {
      if (active) active.pointer = null;
    });
    canvas.addEventListener("pointerdown", (event) => {
      if (inGame && active?.spec.sequence && event.button === 0) {
        const point = coordinates(event);
        if (point && Math.abs(point[1] - view.targetY) <= 7) {
          const lane = view.lanes.findIndex((x) => Math.abs(point[0] - x) <= 6);
          if (lane >= 0) press(lane, performance.now());
        }
        return;
      }
      if (!active?.spots.length || active.doneAt || event.button !== 0 || active.pointerId !== null) return;
      active.pointer = toolPoint(event);
      if (!active.pointer) return;
      if (inGame) {
        event.preventDefault();
        active.pointerId = event.pointerId;
        canvas.setPointerCapture(event.pointerId);
        toolSound?.(active.id, true);
      } else {
        choose(atPointer(active.pointer));
      }
    });
    for (const event of ["pointerup", "pointercancel", "lostpointercapture"]) canvas.addEventListener(event, release);
    window.addEventListener("blur", () => release());
    document.addEventListener("visibilitychange", () => { if (document.hidden) release(); });
    $("cancel-care").addEventListener("click", () => exit(false));

    function keyboard(event) {
      if (!active) return false;
      if (event.key === "Escape") {
        exit(false);
        return true;
      }
      const index = TYPED_KEYS[event.key.toLocaleLowerCase()];
      if (active.spec.sequence && index !== undefined) {
        if (!event.repeat) press(index, performance.now());
        return true;
      }
      return false;
    }

    function dot(x, y, color, size = 1) {
      ctx.fillStyle = color;
      ctx.fillRect(Math.round(x), Math.round(y), size, size);
    }

    function paintSpot(spot) {
      const { x, y, coverage } = spot;
      const drying = active.id === "dry";
      if (inGame) {
        if (drying) {
          dot(x, y - 3, "#2b526a");
          ctx.fillStyle = "#2b526a";
          ctx.fillRect(x - 2, y - 1, 5, 3);
          dot(x - 1, y, "#8ee3ed", 2);
          dot(x + 1, y + 1, "#5db6ce");
        } else {
          dot(x - 2, y - 2, "#553932", 5);
          dot(x - 1, y - 1, "#c7835c", 3);
          dot(x + 2, y + 2, "#553932");
          dot(x - 2, y - 2, "#fff0d1");
          dot(x + 2, y - 2, "#f4d0a7");
        }
      } else {
        dot(x - 2, y - 2, drying ? "#355975" : "#4d736d", 5);
        dot(x - 1, y - 1, drying ? "#8cd6e0" : "#fef5dc", 3);
      }
      if (coverage > 0) {
        ctx.fillStyle = "#36574d";
        ctx.fillRect(x - 3, y + 5, 6, 2);
        ctx.fillStyle = "#bce7bc";
        ctx.fillRect(x - 3, y + 5, Math.ceil(6 * coverage / active.spec.dwell), 1);
      }
    }

    function paintToolCursor(now) {
      const pointer = active.pointer;
      if (!pointer) return;
      const [x, y] = pointer.map(Math.round);
      const drying = active.id === "dry";
      const flip = drying ? x > view.width - view.x - 24 : x < 22 - view.x;
      if (active.pointerId !== null) {
        const phase = Math.floor(now / 28);
        for (let i = 0; i < 7; i += 1) {
          const travel = (phase + i * 5) % 15;
          const drift = (i * 7 + phase) % 9 - 4;
          const fx = drying ? x + (flip ? travel : -travel) : x + drift;
          const fy = drying ? y + drift - 2 : y - travel;
          dot(fx, fy, drying ? "#f8ebc4" : "#5fb8d6", i % 3 === 0 ? 2 : 1);
          dot(fx, fy + 1, "#edfbf0");
        }
      }
      if (drying) {
        paintTool(ctx, active.spec.tool, x + (flip ? -12 : 12), y + 4, flip);
      } else {
        paintTool(ctx, active.spec.tool, x + (flip ? 9 : -9), y + 10, flip);
      }
      dot(x, y, "#f5f4dd");
    }

    function paintArrow(lane, row, y) {
      const cell = 11;
      ctx.drawImage(arrowSheet, lane * cell, row * cell, cell, cell, view.lanes[lane] - 5, y - 5, cell, cell);
    }

    function paintRhythm(now) {
      const { notes, fallMs, lastHitAt } = active.stream;
      view.lanes.forEach((_, index) => {
        const flash = now - lastHitAt[index] < 120;
        paintArrow(index, flash ? 2 : 0, view.targetY);
      });
      if (active.doneAt) return;
      for (const note of notes) {
        const y = view.targetY + (view.targetY - view.startY) * (now - note.targetAt) / fallMs;
        paintArrow(note.lane, 1, Math.round(y));
      }
    }

    function updateStream(now) {
      const stream = active.stream;
      const exitMs = stream.fallMs * (view.height + 5 - view.targetY) / (view.targetY - view.startY);
      stream.notes = stream.notes.filter((note) => now <= note.targetAt + exitMs);
      if (now < stream.nextBeat) return;
      const start = Math.max(stream.nextBeat, now - 50);
      const targetAt = start + stream.fallMs;
      const lanes = Math.random() < stream.pairChance
        ? OPPOSITE_LANES[Math.floor(Math.random() * OPPOSITE_LANES.length)]
        : [Math.floor(Math.random() * KEYS.length)];
      for (const lane of lanes) stream.notes.push({ lane, targetAt });
      stream.nextBeat = start + stream.gapMs * (0.85 + Math.random() * 0.30);
    }

    function renderPreview(now) {
      if (active.scenery) {
        window.PSOHRA_DISPLAY.closeup(ctx, active.scenery.back, view);
        ctx.save();
        ctx.translate(view.x, view.y);
      } else {
        ctx.fillStyle = active.id === "wash" || active.id === "dry" ? "#e4e9db" : "#efdfd0";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        for (let y = 4; y < 78; y += 8) {
          for (let x = 4; x < 94; x += 8) {
            if ((x + y) % 16 === 8) dot(x, y, "#c0a892", 1);
          }
        }
      }

      const elapsed = now - active.lastHit;
      const reacting = elapsed < 430;
      paintDog(ctx, active.dog, petX, petY, "west", look(), reacting ? "reaction" : "idle",
        reacting ? Math.min(3, Math.floor(elapsed / 110)) : Math.floor(now / 360) % 4);
      if (active.scenery?.front) ctx.drawImage(active.scenery.front, 0, 0);
      for (const spot of active.spots) if (!spot.done) paintSpot(spot);

      if (inGame) {
        paintToolCursor(now);
      } else {
        const [x, y] = active.pointer ?? [70, 54];
        paintTool(ctx, active.spec.tool, Math.max(16, Math.min(80, x + 10)), Math.max(16, Math.min(64, y + 10)));
      }
      if (reacting) {
        dot(petX + 18, petY - 37, "#f3ad59", 2);
        dot(petX + 21, petY - 40, "#fff0a8", 2);
        dot(petX + 15, petY - 40, "#a85c40", 1);
      }
      if (inGame) {
        ctx.restore();
        if (active.stream) paintRhythm(now);
      }
    }

    function update(now, dt) {
      if (!active) return;
      if (active.doneAt && now >= active.doneAt) {
        exit(true);
        return;
      }
      if ((inGame ? active.pointerId !== null : active.id === "dry") && !active.doneAt) {
        const index = active.selected ?? (active.pointer ? atPointer(active.pointer) : -1);
        const spot = active.spots[index];
        if (spot && !spot.done) {
          spot.coverage += dt;
          if (spot.coverage >= active.spec.dwell) {
            spot.done = true;
            active.selected = null;
            hit(now);
          }
        }
      }
      if (spotButtons) {
        for (let i = 0; i < active.spots.length; i += 1) {
          spotButtons.children[i].disabled = active.spots[i].done;
        }
      }
      if (active.stream) {
        if (!active.doneAt) updateStream(now);
      } else if (active.spec.sequence) {
        let phase = (now - active.beatStart) / active.tempo;
        if (phase >= 1 && !active.doneAt) {
          active.beatStart = now;
          phase = 0;
        }
        $("rhythm-marker").style.top = `${Math.min(94, Math.max(10, phase * 100))}%`;
      }
      renderPreview(now);
    }

    function look() {
      if (active.id === "trim" && active.count) return active.doneAt ? "trimmed" : "trimming";
      if (active.doneAt && active.id === "wash") return "wet";
      if (active.doneAt && active.id === "dry") return "normal";
      return active.spec.look;
    }

    return { begin, update, keyboard, look, active: () => active, cancel: () => exit(false) };
  };
})();
