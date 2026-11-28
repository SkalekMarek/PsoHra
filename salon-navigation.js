(() => {
  "use strict";

  const STEP = 4;
  const PAD = 4;
  const NEIGHBORS = [
    [0, -1], [-1, 0], [1, 0], [0, 1],
    [-1, -1], [1, -1], [-1, 1], [1, 1],
  ];

  window.createSalonNavigation = function (bounds, boxes) {
    const [left, top, right, bottom] = bounds;
    const cols = Math.floor((right - left) / STEP) + 1;
    const rows = Math.floor((bottom - top) / STEP) + 1;
    const walkable = new Uint8Array(cols * rows);
    const point = (index) => [left + (index % cols) * STEP, top + Math.floor(index / cols) * STEP];
    const valid = ([x, y]) => x >= left && x <= right && y >= top && y <= bottom &&
      !boxes.some(([bx, by, bw, bh]) => x >= bx - PAD && x <= bx + bw + PAD && y >= by - PAD && y <= by + bh + PAD);

    for (let i = 0; i < walkable.length; i += 1) walkable[i] = Number(valid(point(i)));

    function nearest([x, y]) {
      const col = Math.min(cols - 1, Math.max(0, Math.round((x - left) / STEP)));
      const row = Math.min(rows - 1, Math.max(0, Math.round((y - top) / STEP)));
      const rounded = row * cols + col;
      if (walkable[rounded]) return rounded;
      let best = -1;
      let distance = Infinity;
      for (let i = 0; i < walkable.length; i += 1) {
        if (!walkable[i]) continue;
        const [px, py] = point(i);
        const nextDistance = (px - x) ** 2 + (py - y) ** 2;
        if (nextDistance < distance) {
          best = i;
          distance = nextDistance;
        }
      }
      return best;
    }

    function lineOpen(from, to) {
      const checks = Math.ceil(Math.hypot(to[0] - from[0], to[1] - from[1]) / 2);
      for (let i = 1; i < checks; i += 1) {
        const t = i / checks;
        if (!valid([from[0] + (to[0] - from[0]) * t, from[1] + (to[1] - from[1]) * t])) return false;
      }
      return valid(to);
    }

    function findPath(from, to) {
      const start = nearest(from);
      const goal = nearest(to);
      if (start < 0 || goal < 0) return [];
      const end = valid(to) ? to : point(goal);
      if (lineOpen(from, end)) return [end];

      const previous = new Int32Array(walkable.length).fill(-1);
      const queue = new Int32Array(walkable.length);
      previous[start] = start;
      queue[0] = start;
      let count = 1;
      for (let head = 0; head < count && previous[goal] < 0; head += 1) {
        const at = queue[head];
        const c = at % cols;
        const r = Math.floor(at / cols);
        for (const [dx, dy] of NEIGHBORS) {
          const next = at + dx + dy * cols;
          if (c + dx < 0 || c + dx >= cols || r + dy < 0 || r + dy >= rows ||
              !walkable[next] || previous[next] >= 0) continue;
          if (dx && dy && (!walkable[at + dx] || !walkable[at + dy * cols])) continue;
          previous[next] = at;
          queue[count] = next;
          count += 1;
        }
      }
      if (previous[goal] < 0) return [];

      const route = [end];
      for (let at = goal; at !== start; at = previous[at]) route.push(point(at));
      route.push(point(start));
      route.reverse();

      const waypoints = [];
      let anchor = from;
      for (let i = 0; i < route.length; i += 1) {
        if (i + 1 < route.length && lineOpen(anchor, route[i + 1])) continue;
        anchor = route[i];
        waypoints.push(anchor);
      }
      return waypoints;
    }

    findPath.canStandAt = valid;
    return findPath;
  };
})();
