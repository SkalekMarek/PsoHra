(() => {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const data = window.PSOHRA_SPRITES;
  const error = $("load-error");
  if (!data?.dogs.length) {
    error.textContent = "Chybí data sprite sheetů. Vygeneruj je podle README.";
    error.hidden = false;
    return;
  }

  const LOOK_NAMES = {
    normal: "Běžná",
    overgrown: "Před střihem",
    trimming: "Při střihu",
    trimmed: "Po střihu",
    wet: "Mokrá",
  };
  const MOTION_NAMES = { idle: "Stání", walk: "Chůze", reaction: "Reakce" };
  const DIRECTION_NAMES = { south: "Dolů", west: "Vlevo", east: "Vpravo", north: "Nahoru" };
  const ARROWS = { south: "↓", west: "←", east: "→", north: "↑" };
  const normalize = (value) => value.toLocaleLowerCase("cs").normalize("NFD").replace(/\p{Diacritic}/gu, "");
  const sheets = new Map();
  const galleryCards = new Map();
  const inspector = $("sprite").getContext("2d");
  const frameSlider = $("frame");
  const sheetDetails = $("atlas");
  const spriteSize = data.size;
  let activeDog = data.dogs.find((dog) => dog.id === "toy-poodle") || data.dogs[0];
  let palette = 0;
  let direction = "west";
  let look = activeDog.id === "toy-poodle" ? "overgrown" : "normal";
  let motion = "idle";
  let frame = 0;
  let playing = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  let speed = 1;
  let deadline = 0;
  let animationRequest = null;

  function sheetFor(dog) {
    if (!sheets.has(dog.id)) {
      const sheet = new Image();
      const loaded = new Promise((resolve, reject) => {
        sheet.onload = () => {
          if (sheet.naturalWidth !== data.columns * spriteSize || sheet.naturalHeight !== data.rows * spriteSize) {
            reject(new Error(dog.name));
            return;
          }
          resolve(sheet);
        };
        sheet.onerror = () => reject(new Error(dog.name));
      });
      sheets.set(dog.id, { sheet, loaded });
      sheet.src = dog.sheet;
    }
    return sheets.get(dog.id);
  }

  function paint(ctx, sheet, col, row) {
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, spriteSize, spriteSize);
    ctx.drawImage(sheet, col * spriteSize, row * spriteSize, spriteSize, spriteSize, 0, 0, spriteSize, spriteSize);
  }

  function position() {
    return {
      row: data.looks.indexOf(look) * data.directions.length + data.directions.indexOf(direction),
      col: palette * data.paletteWidth + data.motions.indexOf(motion) * data.frames + frame,
    };
  }

  function showFrame() {
    const { col, row } = position();
    const { sheet } = sheetFor(activeDog);
    if (sheet.complete && sheet.naturalWidth === data.columns * spriteSize && sheet.naturalHeight === data.rows * spriteSize) {
      paint(inspector, sheet, col, row);
    }
    frameSlider.value = String(frame + 1);
    $("frame-display").value = `${frame + 1} / ${data.frames}`;
    $("cell").textContent = `Sloupec ${col + 1} · Řádek ${row + 1} · x ${col * spriteSize} px · y ${row * spriteSize} px`;
  }

  function showPlayback() {
    $("play").textContent = playing ? "Ⅱ Pozastavit" : "▶ Přehrát";
  }

  function tick(now) {
    animationRequest = null;
    if (now >= deadline) {
      if (motion === "reaction" && frame === data.frames - 1) {
        playing = false;
        showPlayback();
        return;
      }
      frame = (frame + 1) % data.frames;
      showFrame();
      deadline = now + data.clipTimesMs[motion][frame] / speed;
    }
    animationRequest = requestAnimationFrame(tick);
  }

  function restartClock() {
    if (animationRequest !== null) cancelAnimationFrame(animationRequest);
    deadline = performance.now() + data.clipTimesMs[motion][frame] / speed;
    animationRequest = playing ? requestAnimationFrame(tick) : null;
    showPlayback();
  }

  function setOption(container, value) {
    for (const button of container.children) {
      button.setAttribute("aria-pressed", String(button.dataset.value === String(value)));
    }
  }

  function addOptions(id, options, selected, onChange) {
    const container = $(id);
    container.replaceChildren();
    for (const option of options) {
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.value = option.value;
      if (option.swatch || option.icon) {
        const span = document.createElement("span");
        span.setAttribute("aria-hidden", "true");
        if (option.swatch) {
          span.className = "swatch";
          const color = Array.isArray(option.swatch) ? `rgb(${option.swatch.join(",")})` : option.swatch;
          span.style.setProperty("--swatch", color);
        } else {
          span.textContent = option.icon;
        }
        button.append(span);
      }
      button.append(option.label);
      button.addEventListener("click", () => {
        onChange(option.value);
        setOption(container, option.value);
        frame = 0;
        updateLabel();
        showFrame();
        restartClock();
      });
      container.append(button);
    }
    setOption(container, selected);
  }

  function updateLabel() {
    $("sprite").setAttribute("aria-label", `${activeDog.name}, ${activeDog.palettes[palette].name}, ${LOOK_NAMES[look]}, ${MOTION_NAMES[motion]}, ${DIRECTION_NAMES[direction]}`);
  }

  function updateAtlas() {
    if (sheetDetails.open) $("atlas-image").src = activeDog.sheet;
    $("atlas-image").alt = `Sprite sheet plemene ${activeDog.name}`;
  }

  function reportError(dog) {
    error.textContent = `Sprity se nepodařilo načíst. Zkontroluj soubor ${dog.sheet}.`;
    error.hidden = false;
    error.className = "empty";
  }

  function selectDog(dog) {
    const oldCard = galleryCards.get(activeDog.id);
    oldCard?.setAttribute("aria-pressed", "false");
    activeDog = dog;
    galleryCards.get(dog.id).setAttribute("aria-pressed", "true");
    palette = 0;
    frame = 0;
    error.hidden = true;
    $("dog-name").textContent = dog.name;
    $("dog-description").textContent = dog.description;
    $("sheet-link").href = dog.sheet;
    $("sheet-link").setAttribute("aria-label", `Stáhnout sprite sheet plemene ${dog.name}`);
    $("atlas-name").textContent = `· ${dog.name}`;
    addOptions("palettes", dog.palettes.map(({ name, swatch }, value) => ({ value, label: name, swatch })), palette, (value) => { palette = value; });
    inspector.clearRect(0, 0, spriteSize, spriteSize);
    updateLabel();
    updateAtlas();
    showFrame();
    restartClock();
    sheetFor(dog).loaded.then(() => {
      if (activeDog === dog) showFrame();
    }).catch(() => {
      if (activeDog === dog) reportError(dog);
    });
  }

  function addDogCard(dog) {
    const button = document.createElement("button");
    button.className = "dog";
    button.type = "button";
    button.setAttribute("aria-pressed", "false");
    const art = document.createElement("span");
    art.className = "dog-art";
    art.setAttribute("aria-hidden", "true");
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = spriteSize;
    art.append(canvas);
    const label = document.createElement("span");
    label.className = "dog-name";
    label.textContent = dog.name;
    button.append(art, label);
    button.addEventListener("click", () => {
      selectDog(dog);
      if (matchMedia("(max-width: 680px)").matches) $("inspector").scrollIntoView({ block: "start" });
    });
    $("gallery").append(button);
    galleryCards.set(dog.id, button);
    sheetFor(dog).loaded.then((sheet) => paint(canvas.getContext("2d"), sheet, 0, data.directions.indexOf("west")))
      .catch(() => button.classList.add("missing-art"));
  }

  addOptions("looks", data.looks.map((value) => ({ value, label: LOOK_NAMES[value] })), look, (value) => { look = value; });
  addOptions("motions", data.motions.map((value) => ({ value, label: MOTION_NAMES[value] })), motion, (value) => {
    motion = value;
    if (motion === "reaction") playing = true;
  });
  addOptions("directions", data.directions.map((value) => ({ value, label: DIRECTION_NAMES[value], icon: ARROWS[value] })), direction, (value) => { direction = value; });
  data.dogs.forEach(addDogCard);
  selectDog(activeDog);
  $("summary").textContent = `${data.dogs.length} plemen · 3 zbarvení na psa · mřížka ${spriteSize} × ${spriteSize} px`;
  $("sheet-size").textContent = `Průhledný PNG · ${data.columns * spriteSize} × ${data.rows * spriteSize} px · ${data.columns} sloupců a ${data.rows} řádků`;
  frameSlider.max = String(data.frames);
  $("play").addEventListener("click", () => {
    playing = !playing;
    if (playing && motion === "reaction" && frame === data.frames - 1) {
      frame = 0;
      showFrame();
    }
    restartClock();
  });
  $("speed").addEventListener("change", (event) => {
    speed = Number(event.target.value);
    restartClock();
  });
  frameSlider.addEventListener("input", () => {
    playing = false;
    frame = Number(frameSlider.value) - 1;
    restartClock();
    showFrame();
  });
  $("search").addEventListener("input", (event) => {
    const query = normalize(event.target.value.trim());
    let matches = 0;
    for (const dog of data.dogs) {
      const found = normalize(dog.name).includes(query);
      galleryCards.get(dog.id).hidden = !found;
      matches += Number(found);
    }
    $("no-results").hidden = matches > 0;
  });
  sheetDetails.addEventListener("toggle", updateAtlas);
  const resize = new ResizeObserver(() => {
    const width = $("sprite").getBoundingClientRect().width;
    $("stage-scale").textContent = `${width / spriteSize}×`;
  });
  resize.observe($("sprite"));
})();
