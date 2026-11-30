(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const source = window.PSOHRA_SPRITES;
  const room = window.PSOHRA_ROOM;
  const stationData = window.PSOHRA_STATIONS;
  const groomer = window.PSOHRA_PLAYER;
  const standalone = document.body.dataset.mode === "game";
  const display = window.PSOHRA_DISPLAY;
  const stage = $("room");
  const ctx = stage.getContext("2d");
  const stations = new Map();
  const images = new Map();
  const tools = new Map();
  const spotCache = new Map();
  const SERVICE = [
    { name: "Mytí a fénování", steps: ["wash", "dry"], price: 110, color: "#397976" },
    { name: "Stříhání drápků", steps: ["nails"], price: 70, color: "#925469" },
    { name: "Úprava srsti", steps: ["trim"], price: 100, color: "#a75944" },
  ];
  const LABELS = { wash: "Mytí", dry: "Fén", nails: "Drápky", trim: "Srst", checkout: "Recepce" };
  const POSES = { wash: "wash", dry: "dryer", nails: "nailClip", trim: "furTrim" };
  const ACTORS = ["toy-poodle", "pug", "siberian-husky", "basset", "pomeranian"];
  const CLOSEUPS = Object.fromEntries(Object.keys(POSES).map((id) => [id, `assets/salon/closeups/${id}.png`]));
  const WASH_FRONT = "assets/salon/closeups/wash-front.png";
  const ARROWS = "assets/salon/rhythm/arrows.png";
  const DIRECTION_KEYS = {
    w: [0, -1], arrowup: [0, -1], a: [-1, 0], arrowleft: [-1, 0],
    s: [0, 1], arrowdown: [0, 1], d: [1, 0], arrowright: [1, 0],
  };
  const FRONT = { south: [0, 17], west: [-20, 0], east: [20, 0], north: [0, -17] };
  const pressed = new Set();
  const playerStart = [192, 180];
  const player = { p: [...playerStart], direction: "south", path: [], action: null, moving: false };
  const pathMarker = { p: null, until: 0 };
  const roster = [];
  let makePath;
  let care;
  let startup;
  let shift;
  let difficulty = "easy";
  let day = 1;
  let roomView;
  let playing = false;
  let held = null;
  let dogs = [];
  let serial = 0;
  let completed = 0;
  let cash = 0;
  let startedAt = 0;
  let nextArrival = Infinity;
  let lastTick = 0;
  let frame;
  let soundOn = true;
  let audio;
  let noise;
  let runningTool;
  let hover = null;
  let nearby = null;

  function fail(message) {
    $("load-error").textContent = message;
    $("load-error").hidden = false;
    $("nearby").textContent = "Salon je potřeba znovu načíst.";
    if (standalone) $("intro-loading").hidden = true;
    startup?.fail();
  }

  if (!source || !room || !stationData || !groomer) {
    fail("Chybí data pro salon. Otevři projekt se všemi soubory ve složce assets.");
    return;
  }

  function imageFor(path) {
    return images.get(path);
  }

  function load(path) {
    return new Promise((resolve, reject) => {
      const image = new Image();
      image.onload = () => {
        images.set(path, image);
        resolve(image);
      };
      image.onerror = () => reject(new Error(path));
      image.src = path;
    });
  }

  function plantScene() {
    stage.width = room.width;
    stage.height = room.height;
    ctx.imageSmoothingEnabled = false;
    stationData.stations.forEach((entry, index) => {
      const x = 60 + index * 88;
      const y = 94;
      const [bx, by, bw, bh] = entry.footprint;
      stations.set(entry.id, { ...entry, x, y, box: [x + bx, y + by, bw, bh], approach: [x, y + by + bh + 13] });
    });
    stationData.tools.forEach((entry) => tools.set(entry.id, entry));
    const obstacles = [
      ...Array.from(stations.values(), (station) => station.box),
      ...room.furniture.map((item) => [item.x + item.footprint[0], item.y + item.footprint[1], ...item.footprint.slice(2)]),
    ];
    makePath = window.createSalonNavigation(room.bounds, obstacles);
    for (const id of ACTORS) {
      const dog = source.dogs.find((entry) => entry.id === id);
      if (dog) roster.push(dog);
    }
    roster.push(...source.dogs.filter((entry) => !ACTORS.includes(entry.id)));
  }

  function animation(now, step = 125) {
    return Math.floor(now / step) % 4;
  }

  function cell(dog, direction, look, motion, frame) {
    const row = source.looks.indexOf(look) * source.directions.length + source.directions.indexOf(direction);
    const column = dog.palette * source.paletteWidth + source.motions.indexOf(motion) * source.frames + frame;
    return [column * source.size, row * source.size];
  }

  function paintDog(target, dog, x, y, direction, look, motion, frame) {
    const [sx, sy] = cell(dog, direction, look, motion, frame);
    const size = source.size;
    target.drawImage(imageFor(dog.spec.sheet), sx, sy, size, size,
      Math.round(x) - 24, Math.round(y) - 40, size, size);
  }

  function paintTool(target, id, x, y, mirrored = false) {
    const item = tools.get(id);
    if (!item) return;
    const image = imageFor(item.path);
    const left = Math.round(x - image.width / 2);
    const top = Math.round(y - image.height / 2);
    if (mirrored) {
      target.save();
      target.translate(left + image.width, top);
      target.scale(-1, 1);
      target.drawImage(image, 0, 0);
      target.restore();
    } else {
      target.drawImage(image, left, top);
    }
  }

  function spotsFor(dog, look, x, y, count) {
    const key = `${dog.spec.id}:${dog.palette}:${look}:${count}`;
    if (!spotCache.has(key)) {
      const surface = document.createElement("canvas");
      surface.width = surface.height = 48;
      const buffer = surface.getContext("2d", { willReadFrequently: true });
      const [sx, sy] = cell(dog, "west", look, "idle", 0);
      const fallback = [[13, 26], [20, 21], [26, 28], [33, 26]];
      let marks = fallback;
      let candidates = [[14, 18], [26, 17], [34, 21], [18, 31], [29, 34], [37, 31]];
      try {
        buffer.drawImage(imageFor(dog.spec.sheet), sx, sy, 48, 48, 0, 0, 48, 48);
        const bytes = buffer.getImageData(0, 0, 48, 48).data;
        const opaque = (px, py) => bytes[(py * 48 + px) * 4 + 3] === 255;
        const columns = [];
        const interior = [];
        for (let px = 3; px < 45; px += 1) {
          const middle = [];
          for (let py = 5; py < 40; py += 1) {
            if (opaque(px, py) && opaque(px - 2, py) && opaque(px + 2, py) &&
                opaque(px, py - 2) && opaque(px, py + 2)) middle.push(py);
          }
          if (middle.length > 3) {
            columns.push([px, middle[Math.floor(middle.length * 0.55)]]);
            for (const py of middle) interior.push([px, py]);
          }
        }
        if (columns.length >= 14) {
          marks = [0.10, 0.36, 0.64, 0.90].map((q) => columns[Math.round(q * (columns.length - 1))]);
          candidates = interior;
        }
      } catch {
        // Local file previews may restrict reading pixels from sibling images.
      }
      while (marks.length < count) {
        let best = candidates[0];
        let separation = -1;
        for (const point of candidates) {
          const distance = Math.min(...marks.map(([px, py]) => (point[0] - px) ** 2 + (point[1] - py) ** 2));
          if (distance > separation) {
            best = point;
            separation = distance;
          }
        }
        marks.push(best);
      }
      spotCache.set(key, marks);
    }
    return spotCache.get(key).map(([px, py]) => [px + x - 24, py + y - 40]);
  }

  function tone(event) {
    if (!soundOn || !audio || audio.state !== "running") return;
    const notes = {
      hit: [587], complete: [523, 659, 784], sale: [659, 784, 1046],
      pick: [392], drop: [329], hover: [740], start: [392, 523, 659],
    }[event];
    notes.forEach((freq, index) => {
      const start = audio.currentTime + index * 0.072;
      const oscillator = audio.createOscillator();
      const gain = audio.createGain();
      oscillator.type = "triangle";
      oscillator.frequency.value = freq;
      gain.gain.setValueAtTime(0, start);
      gain.gain.linearRampToValueAtTime(event === "hover" ? 0.016 : 0.032, start + 0.012);
      gain.gain.exponentialRampToValueAtTime(0.0004, start + 0.115);
      oscillator.connect(gain).connect(audio.destination);
      oscillator.start(start);
      oscillator.stop(start + 0.119);
    });
  }

  function enableAudio() {
    if (!soundOn) return;
    const Audio = window.AudioContext || window.webkitAudioContext;
    if (!Audio) return;
    audio ??= new Audio();
    if (audio.state === "suspended") return audio.resume().catch(() => {});
  }

  function toolSound(kind, playing) {
    if (runningTool) {
      const { source, gain } = runningTool;
      const now = audio.currentTime;
      gain.gain.cancelScheduledValues(now);
      gain.gain.setTargetAtTime(0, now, 0.028);
      source.stop(now + 0.14);
      runningTool = null;
    }
    if (!playing || !soundOn || audio?.state !== "running") return;
    if (!noise) {
      noise = audio.createBuffer(1, audio.sampleRate, audio.sampleRate);
      const samples = noise.getChannelData(0);
      for (let i = 0; i < samples.length; i += 1) samples[i] = Math.random() * 2 - 1;
    }
    const source = audio.createBufferSource();
    const filter = audio.createBiquadFilter();
    const gain = audio.createGain();
    const washing = kind === "wash";
    source.buffer = noise;
    source.loop = true;
    filter.type = "bandpass";
    filter.frequency.value = washing ? 2400 : 520;
    filter.Q.value = 0.8;
    gain.gain.value = 0;
    gain.gain.setTargetAtTime(washing ? 0.035 : 0.055, audio.currentTime, 0.04);
    source.connect(filter).connect(gain).connect(audio.destination);
    source.start();
    runningTool = { source, gain };
  }

  function facing(dx, dy) {
    return Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? "east" : "west") : (dy > 0 ? "south" : "north");
  }

  function walk(actor, budget) {
    while (actor.path.length) {
      const [x, y] = actor.path[0];
      const dx = x - actor.p[0];
      const dy = y - actor.p[1];
      const gap = Math.hypot(dx, dy);
      if (gap > 0.5) actor.direction = facing(dx, dy);
      if (gap > budget) {
        actor.p = [actor.p[0] + dx * budget / gap, actor.p[1] + dy * budget / gap];
        return;
      }
      actor.p = [x, y];
      actor.path.shift();
      budget -= gap;
    }
  }

  function movePlayer(dt) {
    const speed = held ? 104 : 122;
    const directions = [...pressed].map((key) => DIRECTION_KEYS[key]);
    const dx = Math.sign(directions.reduce((sum, v) => sum + v[0], 0));
    const dy = Math.sign(directions.reduce((sum, v) => sum + v[1], 0));
    const before = player.p;
    if (dx || dy) {
      const distance = speed * dt / Math.hypot(dx, dy);
      const [x, y] = player.p;
      const ideal = [x + dx * distance, y + dy * distance];
      const candidates = [ideal, [ideal[0], y], [x, ideal[1]]];
      player.p = candidates.find((point) => makePath.canStandAt(point)) ?? before;
      player.direction = facing(dx, dy);
    } else {
      walk(player, speed * dt);
    }
    player.moving = player.p[0] !== before[0] || player.p[1] !== before[1];
  }

  function stationTarget(id) {
    return id === "checkout" ? { kind: "checkout", id, p: room.checkout, title: "Recepce" } :
      { kind: "station", id, p: stations.get(id).approach, title: stations.get(id).name };
  }

  function dogTarget(dog) {
    return { kind: "dog", id: dog.serial, dog, p: [dog.p[0] + 13, dog.p[1] - 7], title: dog.spec.name };
  }

  function availableDog(dog) {
    return dog.state === "waiting" || dog.state === "ground";
  }

  function placeDog() {
    if (!held || care.active()) return;
    const [x, y] = player.p;
    const offsets = [FRONT[player.direction], ...Object.values(FRONT)];
    const spot = offsets.map(([dx, dy]) => [Math.round(x + dx), Math.round(y + dy)]).find((point) =>
      makePath.canStandAt(point) && !dogs.some((dog) => availableDog(dog) && distance(point, dog.p) < 20));
    if (!spot) {
      announce("Tady není dost místa. Zkus kousek vedle.");
      return;
    }
    held.p = spot;
    held.direction = player.direction;
    held.state = "ground";
    announce(`${held.spec.name} je na zemi. Znovu ho zvedneš klávesou E.`);
    held = null;
    tone("drop");
    updateOrders();
  }

  function startWalk(point, action) {
    if (care.active()) return;
    player.path = makePath(player.p, point);
    player.action = action;
    if (!player.path.length) {
      player.action = null;
      announce("Sem se z podlahy salonu nedá dojít.");
      return;
    }
    pathMarker.p = player.path[player.path.length - 1];
    pathMarker.until = performance.now() + 940;
  }

  function call(target) {
    if (target.kind === "dog" && held) {
      announce(standalone ? "Nejdřív polož psa, kterého neseš." : `Nejdřív dokonči rozpracovanou zakázku. Čeká ${held.spec.name}.`);
      return;
    }
    if (standalone && isNear(target)) {
      arrive(target, performance.now());
      return;
    }
    pressed.clear();
    startWalk(target.p, standalone ? null : target);
    announce(`Cíl · ${target.title}`);
  }

  function dogStep(dog) {
    return dog.service.steps[dog.step] ?? "checkout";
  }

  function stepNeeded() {
    return held ? dogStep(held) : null;
  }

  function arrive(target, now) {
    if (care.active()) return;
    if (shift && !shift.update(now, completed)) return;
    pressed.clear();
    player.path = [];
    player.action = null;
    if (target.kind === "dog") {
      if (!held && availableDog(target.dog)) {
        held = target.dog;
        const returning = held.state === "ground";
        const [x, y] = held.p;
        held.state = "held";
        player.direction = facing(x - player.p[0], y - player.p[1]);
        tone("pick");
        announce(standalone ? `Neseš ${held.spec.name} · ${nextInstruction()}` : `${returning ? "Pes zvednut." : "Zakázka přijata."} ${nextInstruction()}`);
        updateOrders();
      }
      return;
    }
    if (target.kind === "checkout") {
      player.direction = "east";
      if (stepNeeded() === "checkout") {
        cash += held.service.price;
        completed += 1;
        held.state = "leaving";
        held.p = [room.checkout[0] - 5, room.checkout[1] + 4];
        held.direction = "west";
        held.path = makePath(held.p, room.entry);
        announce(`Zakázka vyřízena. +${held.service.price} Kč`);
        if (!standalone) {
          $("cash").textContent = `${cash} Kč`;
          $("served").textContent = completed === 1 ? "1 hotová zakázka" :
            `${completed} ${completed >= 2 && completed <= 4 ? "hotové zakázky" : "hotových zakázek"}`;
        }
        held = null;
        if (completed === 1) nextArrival = Math.min(nextArrival, now + 2600);
        tone("sale");
        updateOrders();
        shift?.update(now, completed);
      } else {
        announce(held ? "K pokladně psa odnes až po dokončení péče." : "Na recepci se uzavírá hotová zakázka.");
      }
      return;
    }

    player.direction = "north";
    if (stepNeeded() === target.id) {
      held.state = "care";
      care.begin(target.id, held, completed, now, difficulty, day);
    } else {
      announce(held ? nextInstruction() : "Nejdřív zvedni psa, který si tuto péči objednal.");
    }
  }

  function afterCare(id, done) {
    held.state = "held";
    if (done) {
      held.step += 1;
      held.look = { wash: "wet", dry: "normal", nails: "normal", trim: "trimmed" }[id];
      announce(nextInstruction());
    } else {
      announce("Péče přerušena. Psa můžeš kdykoli znovu přinést k jeho stanovišti.");
    }
    updateOrders();
  }

  function nextInstruction() {
    const next = stepNeeded();
    if (next === "checkout") return `Péče je hotová. Odnes psa k recepci a vyzvedni ${held.service.price} Kč.`;
    return `Další krok · ${stations.get(next).name}`;
  }

  function spawn() {
    const occupied = new Set(dogs.filter((dog) => ["arriving", "waiting"].includes(dog.state)).map((dog) => dog.slot));
    const slot = room.queue.findIndex((_, i) => !occupied.has(i));
    if (slot === -1) return;
    const dog = {
      serial, slot, spec: roster[serial % roster.length], palette: Math.floor(serial / 3) % 3,
      service: SERVICE[serial % SERVICE.length], p: [...room.entry],
      path: makePath(room.entry, room.queue[slot]), direction: "north", state: "arriving", step: 0, look: "normal",
    };
    serial += 1;
    dogs.push(dog);
  }

  function announce(message) {
    $("order-status").textContent = message;
  }

  function updateOrders() {
    if (standalone) {
      const drop = $("place-dog");
      drop.hidden = drop.disabled = !held;
      return;
    }
    const queue = $("queue");
    const current = $("current-order");
    queue.replaceChildren();
    const waiting = dogs.filter((dog) => dog.state === "waiting");
    for (const dog of waiting) {
      const button = document.createElement("button");
      const name = document.createElement("span");
      name.textContent = dog.spec.name;
      const service = document.createElement("small");
      service.textContent = dog.service.name;
      button.type = "button";
      button.append(name, service);
      button.addEventListener("click", () => call(dogTarget(dog)));
      queue.append(button);
    }

    const next = stepNeeded();
    current.hidden = !held;
    current.replaceChildren();
    if (held) {
      const portrait = document.createElement("canvas");
      portrait.width = portrait.height = 48;
      paintDog(portrait.getContext("2d"), held, 24, 40, "south", held.look, "idle", 0);
      const div = document.createElement("div");
      const title = document.createElement("h3");
      const detail = document.createElement("p");
      title.textContent = `${held.spec.name} · ${held.service.price} Kč`;
      const route = [...held.service.steps.map((id) => LABELS[id]), "Recepce"];
      detail.textContent = route.map((label, index) => index < held.step ? `✓ ${label}` : label).join("  →  ");
      div.append(title, detail);
      current.append(portrait, div);
    }
    for (const button of $("station-shortcuts").children) button.dataset.required = String(button.dataset.id === next);
  }

  function distance(a, b) {
    return Math.hypot(a[0] - b[0], a[1] - b[1]);
  }

  function targetDistance(target) {
    return distance(standalone && target.kind === "dog" ? target.dog.p : target.p, player.p);
  }

  function isNear(target) {
    return targetDistance(target) <= (standalone && target.kind === "dog" ? 23 : 17);
  }

  function getNearby() {
    if (player.path.length || care.active()) return null;
    const options = [...stations.keys(), "checkout"].map(stationTarget);
    if (!held) {
      const pets = dogs.filter(availableDog).map(dogTarget).filter(isNear);
      if (standalone && pets.length) {
        return pets.reduce((nearest, pet) => targetDistance(pet) < targetDistance(nearest) ? pet : nearest);
      }
      options.push(...pets);
    }
    let chosen = null;
    for (const option of options) {
      if (isNear(option) && (!chosen || targetDistance(option) < targetDistance(chosen))) chosen = option;
    }
    return chosen;
  }

  function updateNearby() {
    const next = getNearby();
    if (next?.id === nearby?.id) return;
    nearby = next;
    const use = $("use-nearby");
    use.disabled = !nearby;
    $("nearby").textContent = nearby ? `V dosahu · ${nearby.title}` : standalone ? "" : "Vyber cíl na herní ploše nebo v panelu zakázky.";
    if (standalone) {
      use.hidden = !nearby;
      $("use-label").textContent = nearby?.kind === "dog" ? "Zvednout" : nearby?.kind === "checkout" ? "Odevzdat" : "Použít";
    }
  }

  function hitTest(x, y) {
    const dog = dogs.filter(availableDog)
      .find((pet) => Math.abs(x - pet.p[0]) < 22 && y >= pet.p[1] - 38 && y <= pet.p[1] + 4);
    if (dog) return dogTarget(dog);
    const desk = room.furniture.find((item) => item.id === "counter");
    if (desk && Math.abs(x - desk.x) <= 34 && y >= desk.y - 43 && y <= desk.y + 3) return stationTarget("checkout");
    for (const station of stations.values()) {
      if (Math.abs(x - station.x) < 34 && y >= station.y - 56 && y <= station.approach[1] + 2) return stationTarget(station.id);
    }
    return null;
  }

  function scenePoint(event) {
    const box = stage.getBoundingClientRect();
    return [(event.clientX - box.left) * stage.width / box.width - (roomView?.x ?? 0),
      (event.clientY - box.top) * stage.height / box.height - (roomView?.y ?? 0)];
  }

  function marker(x, y, color) {
    ctx.fillStyle = color;
    ctx.fillRect(x - 6, y, 3, 1);
    ctx.fillRect(x + 4, y, 3, 1);
    ctx.fillRect(x, y - 3, 1, 2);
    ctx.fillRect(x, y + 2, 1, 2);
  }

  function tag(text, x, y, color, foreground = "#fff3de") {
    if (roomView) {
      const label = display.bitmapLabel(text, foreground);
      const left = Math.round(x - label.width / 2);
      const top = Math.round(y - 10);
      ctx.fillStyle = color;
      ctx.fillRect(left - 2, top, label.width + 4, 12);
      ctx.drawImage(label, left, top);
      return;
    }
    ctx.font = "600 8px system-ui";
    const half = Math.ceil(ctx.measureText(text).width / 2) + 3;
    ctx.fillStyle = color;
    ctx.fillRect(x - half, y - 9, half * 2, 10);
    ctx.fillStyle = foreground;
    ctx.textAlign = "center";
    ctx.fillText(text, x, y - 1);
  }

  function paintStation(station, now) {
    const session = care.active();
    const active = session?.id === station.id;
    const frame = active ?
      station.states.active[Math.floor(now / station.activeFrameMs) % station.states.active.length] :
      station.states.idle[0];
    const { x, y, width, height, anchor, sheet } = station;
    ctx.drawImage(imageFor(sheet), frame * width, 0, width, height, x - anchor[0], y - anchor[1], width, height);
    if (active) {
      const elapsed = now - session.lastHit;
      const reaction = elapsed < 420;
      paintDog(ctx, held, x + station.pet[0], y + station.pet[1], "west", care.look(),
        reaction ? "reaction" : "idle", reaction ? Math.min(3, Math.floor(elapsed / 110)) : animation(now, 360));
    }
  }

  function paintPlayer(now) {
    const [x, y] = player.p.map(Math.round);
    const direction = player.direction;
    const moving = player.moving;
    const session = care.active();
    const carried = held && !session;
    const motion = session ? POSES[session.id] : carried ? (moving ? "carryWalk" : "carryIdle") : moving ? "walk" : "idle";
    const row = groomer.directions.indexOf(direction);
    const col = groomer.motions.indexOf(motion) * groomer.frames + animation(now, moving ? 125 : session ? 140 : 330);
    ctx.fillStyle = "#94755e";
    ctx.fillRect(x - 8, y - 1, 16, 3);
    const [ax, ay] = groomer.anchor;
    const behind = groomer.carryDogBehind.includes(direction);
    const { width, height } = groomer;
    function layer(path) {
      ctx.drawImage(imageFor(path), col * width, row * height, width, height, x - ax, y - ay, width, height);
    }
    function carryDog() {
      const [dx, dy] = groomer.carry[direction];
      paintDog(ctx, held, x + dx, y + dy, groomer.carryDogFacing[direction], held.look, "idle", animation(now, 400));
    }
    if (carried && behind) carryDog();
    layer(groomer.sheet);
    if (carried && !behind) {
      carryDog();
      layer(groomer.carryOverlay);
    }
  }

  function render(now) {
    if (roomView) {
      display.follow(roomView, room.width, room.height, player.p);
      display.outside(ctx, roomView);
      ctx.save();
      ctx.translate(roomView.x, roomView.y);
    }
    ctx.drawImage(imageFor(room.background), 0, 0);
    if (pathMarker.p && now < pathMarker.until) marker(...pathMarker.p.map(Math.round), "#ae644b");

    const drawables = [{ y: player.p[1], render: () => paintPlayer(now) }];
    room.furniture.forEach((item) => drawables.push({
      y: item.y,
      render: () => ctx.drawImage(imageFor(item.path), item.x - item.anchor[0], item.y - item.anchor[1]),
    }));
    for (const station of stations.values()) {
      drawables.push({ y: station.y, render: () => paintStation(station, now) });
      const accented = stepNeeded() === station.id || hover?.id === station.id;
      tag(LABELS[station.id], station.x, station.y + 11, accented ? "#2d635d" : "#6f4d42");
    }
    for (const dog of dogs) {
      if (dog.state === "held" || dog.state === "care") continue;
      drawables.push({
        y: dog.p[1],
        render: () => paintDog(ctx, dog, ...dog.p, dog.direction, dog.look,
          dog.path.length ? "walk" : "idle", animation(now, dog.path.length ? 125 : 360)),
      });
    }
    drawables.sort((a, b) => a.y - b.y).forEach((item) => item.render());
    for (const dog of dogs) {
      if (availableDog(dog)) {
        const [x, y] = dog.p;
        tag(LABELS[dogStep(dog)], x, Math.min(249, y + 15), dog.service.color);
      }
    }
    if (stepNeeded() === "checkout") tag("Recepce", room.checkout[0], room.checkout[1] + 13, "#2d635d");
    if (roomView) ctx.restore();
  }

  function loop(now) {
    if (shift && !shift.update(now, completed)) return;
    const dt = Math.min(0.05, (now - lastTick) / 1000);
    lastTick = now;
    if (now >= nextArrival) {
      spawn();
      nextArrival = now + Math.max(shift ? 3800 : 6800,
        23700 - (day - 1) * 1500 - completed * 1450 - (now - startedAt) * 0.016);
    }

    movePlayer(dt);
    if (player.action && !player.path.length) {
      const target = player.action;
      player.action = null;
      arrive(target, now);
      if (!playing) return;
    }

    let orderChanged = false;
    for (const dog of dogs) {
      if (dog.state !== "arriving" && dog.state !== "leaving") continue;
      walk(dog, 65 * dt);
      if (dog.path.length) continue;
      if (dog.state === "leaving") {
        dog.state = "gone";
      } else {
        dog.direction = "south";
        dog.state = "waiting";
        if (!held && !player.action && !dogs.some((pet) => pet.state === "ground")) {
          announce(standalone ? "V čekárně je pes. Dojdi k němu a stiskni E." :
            "Pes čeká na převzetí. Klikni na něj v salonu nebo v seznamu.");
        }
        orderChanged = true;
      }
    }
    dogs = dogs.filter((dog) => dog.state !== "gone");
    if (orderChanged) updateOrders();
    care.update(now, dt);
    updateNearby();
    render(now);
    frame = requestAnimationFrame(loop);
  }

  function addAssetGroup(title, items, expanded = false) {
    const details = document.createElement("details");
    details.className = "asset-group";
    details.open = expanded;
    const summary = document.createElement("summary");
    summary.textContent = title;
    const grid = document.createElement("div");
    grid.className = "asset-grid";
    for (const { name, path, width, height, x = 0 } of items) {
      const image = imageFor(path);
      const w = width ?? image.width;
      const h = height ?? image.height;
      const box = document.createElement("a");
      box.className = "asset-card";
      box.href = path;
      box.download = "";
      const tile = document.createElement("canvas");
      tile.width = w;
      tile.height = h;
      tile.setAttribute("aria-hidden", "true");
      tile.getContext("2d").drawImage(image, x, 0, w, h, 0, 0, w, h);
      const text = document.createElement("span");
      text.textContent = name;
      box.append(tile, text);
      grid.append(box);
    }
    details.append(summary, grid);
    $("assets").append(details);
  }

  function input() {
    const shortcuts = $("station-shortcuts");
    if (shortcuts) {
      for (const id of [...stations.keys(), "checkout"]) {
        const target = stationTarget(id);
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = target.title;
        button.dataset.id = id;
        button.addEventListener("click", () => call(target));
        shortcuts.append(button);
      }
    }

    stage.addEventListener("pointerup", (event) => {
      if (!playing || event.button !== 0 || care.active()) return;
      const p = scenePoint(event);
      const target = hitTest(...p);
      if (target) call(target);
      else {
        pressed.clear();
        startWalk(p, null);
      }
    });
    stage.addEventListener("pointermove", (event) => {
      hover = care.active() ? null : hitTest(...scenePoint(event));
      stage.dataset.action = String(Boolean(hover));
    });
    stage.addEventListener("pointerleave", () => { hover = null; });
    function useNearby() {
      const target = getNearby();
      if (target) arrive(target, performance.now());
    }
    $("use-nearby").addEventListener("click", useNearby);
    $("place-dog")?.addEventListener("click", placeDog);
    document.addEventListener("keydown", (event) => {
      if (!playing || event.altKey || event.metaKey || event.ctrlKey) return;
      enableAudio();
      if (care.active()) {
        if (care.keyboard(event)) event.preventDefault();
        return;
      }
      const key = event.key.toLowerCase();
      if (standalone && Object.hasOwn(DIRECTION_KEYS, key)) {
        event.preventDefault();
        pressed.add(key);
        player.path = [];
        player.action = null;
        pathMarker.p = null;
      } else if (key === "e" && !event.repeat) {
        event.preventDefault();
        useNearby();
      } else if (standalone && event.code === "Space" && !event.repeat && event.target.tagName !== "BUTTON") {
        event.preventDefault();
        placeDog();
      }
    });
    document.addEventListener("keyup", (event) => { pressed.delete(event.key.toLowerCase()); });
    window.addEventListener("blur", () => pressed.clear());
    document.addEventListener("visibilitychange", () => { if (document.hidden) pressed.clear(); });
    document.addEventListener("pointerdown", enableAudio);
    $("sound").addEventListener("click", () => {
      soundOn = !soundOn;
      if (soundOn) enableAudio();
      else toolSound(null, false);
      $("sound").setAttribute("aria-pressed", String(soundOn));
      const label = soundOn ? "Zvuk zapnutý" : "Zvuk vypnutý";
      if (standalone) {
        $("sound").setAttribute("aria-label", label);
      } else {
        $("sound").textContent = label;
      }
    });

    const viewport = $("viewport");
    function measure() {
      if (standalone) {
        roomView = display.viewport(stage, room.width, room.height);
        render(performance.now());
        return;
      }
      const scale = Math.max(1, Math.min(3, Math.floor(viewport.clientWidth / stage.width)));
      stage.style.width = `${stage.width * scale}px`;
      stage.style.height = `${stage.height * scale}px`;
    }
    measure();
    const resize = new ResizeObserver(measure);
    resize.observe(viewport);
    window.addEventListener("resize", measure);
    if (standalone) document.addEventListener("fullscreenchange", measure);
  }

  function enterFullscreen() {
    if (document.fullscreenEnabled && !document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(() => {});
    }
  }

  function buildAdmin() {
    $("room-download").href = room.background;
    addAssetGroup("Nástroje", stationData.tools, true);
    addAssetGroup("Stanoviště · klid a provoz", stationData.stations.flatMap((station) => [
      { name: station.name, path: station.sheet, width: station.width, height: station.height },
      { name: `${station.name} v provozu`, path: station.sheet, width: station.width, height: station.height, x: station.width },
    ]));
    addAssetGroup("Nábytek a dekorace", [...room.furniture, ...room.props]);
    addAssetGroup("Postava · všechny animace v PNG", [
      { name: "Kadeřnice", path: groomer.sheet, width: groomer.width, height: groomer.height },
      { name: "Přenášení psa", path: groomer.sheet, width: groomer.width, height: groomer.height, x: groomer.width * groomer.frames * groomer.motions.indexOf("carryIdle") },
      { name: "Přední vrstva úchopu", path: groomer.carryOverlay, width: groomer.width, height: groomer.height, x: groomer.width * groomer.frames * groomer.motions.indexOf("carryIdle") },
    ]);
    $("nearby").textContent = "Vyber cíl na herní ploše nebo v panelu zakázky.";
  }

  function beginShift(now = performance.now(), nextDay = 1) {
    const shell = $("game-shell");
    if (shell) shell.inert = false;
    if (shift) {
      day = nextDay;
      completed = 0;
      dogs = [];
      held = null;
      player.p = [...playerStart];
      player.direction = "south";
      player.moving = false;
      hover = null;
      pathMarker.p = null;
      announce("");
      updateOrders();
    }
    playing = true;
    startedAt = lastTick = now;
    nextArrival = startedAt + 900;
    frame = requestAnimationFrame(loop);
  }

  function endShift() {
    playing = false;
    cancelAnimationFrame(frame);
    pressed.clear();
    player.path = [];
    player.action = null;
    care.cancel();
    $("game-shell").inert = true;
  }

  plantScene();
  const paths = [...new Set([
    roster[0].sheet, room.background, groomer.sheet, groomer.carryOverlay,
    ...room.furniture.map((entry) => entry.path),
    ...stationData.stations.map((entry) => entry.sheet), ...stationData.tools.map((entry) => entry.path),
    ...source.dogs.map((entry) => entry.sheet),
    ...(standalone ? [...Object.values(CLOSEUPS), WASH_FRONT, ARROWS] : room.props.map((entry) => entry.path)),
  ])];
  if (standalone) {
    startup = window.createSalonStart((preview, motion, frame) => {
      if (imageFor(roster[0].sheet)) paintDog(preview, { spec: roster[0], palette: 0 }, 24, 39, "south",
        "overgrown", motion, frame);
    }, tone);
    $("intro-card").addEventListener("pointerdown", enableAudio);
  }
  let loaded = 0;
  const font = standalone ? document.fonts.load('8px "Press Start 2P"') : Promise.resolve();
  Promise.all([font, ...paths.map((path) => load(path).then(() => startup?.update(++loaded / paths.length)))]).then(() => {
    care = window.createSalonCare({
      paintDog, paintTool, spotsFor, playSound: tone, onExit: afterCare,
      toolSound,
      closeupFor: standalone ? (id) => ({ back: imageFor(CLOSEUPS[id]), front: id === "wash" ? imageFor(WASH_FRONT) : null }) : null,
      arrowSheet: standalone ? imageFor(ARROWS) : null,
    });
    input();
    if (startup) {
      shift = window.createSalonShift({ onStart: beginShift, onFinish: endShift });
      render(performance.now());
      startup.ready((level) => {
        difficulty = level;
        Promise.resolve(enableAudio()).then(() => tone("start"));
        enterFullscreen();
        shift.begin();
      });
    } else {
      buildAdmin();
      beginShift();
    }
  }).catch((error) => fail(`Salon se nepodařilo načíst. Zkontroluj asset ${error.message}.`));
})();
