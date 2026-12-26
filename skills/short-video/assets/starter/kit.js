const find = (selector) => document.querySelector(selector);
const clamp = (value) => Math.min(1, Math.max(0, value));
const between = (time, start, length) => clamp((time - start) / length);
const mix = (from, to, amount) => from + (to - from) * amount;
const ease = (time, start, length = 0.5) => 1 - (1 - between(time, start, length)) ** 4;
const move = (time, start, length = 0.7) => { const x = between(time, start, length); return x * x * (3 - 2 * x); };
const show = (element, amount) => (element.style.opacity = amount);

// "/" starts a new line and "*word" uses the accent colour.
function makeCaption(id, words) {
  find(id).innerHTML = words.map((word) => word === "/" ? "<br>" : `<span class="${word.startsWith("*") ? "key" : ""}">${word.replace("*", "")}</span>`).join("");
}

function drawCaption(id, time, starts, leaves) {
  const leaving = ease(time, leaves, 0.3);
  document.querySelectorAll(`${id} span`).forEach((word, index) => {
    const arrived = ease(time, starts[index], 0.4);
    show(word, arrived * (1 - leaving));
    word.style.transform = `translateY(${mix(34, 0, arrived) - 30 * leaving}px)`;
  });
}

// Captures are shown at their size in points, so 2x captures stay sharp up to a 2x zoom.
function makeShots(id, names, width, height) {
  find(id).innerHTML = names.map((name) => `<img id="${name}" src="shots/${name}.png" width="${width}" height="${height}" decoding="sync">`).join("");
}

// steps: [[time, name], ...]; exactly one capture shows at a time.
function drawShots(time, steps) {
  const current = Math.max(0, steps.findLastIndex(([at]) => time >= at));
  steps.forEach(([, name]) => show(find(`#${name}`), 0));
  show(find(`#${steps[current][1]}`), 1);
}

// stops: [[time, [x, y, width]], ...] in the capture's points; each move ends at its time.
function camera(time, stops, length = 0.75) {
  const next = stops.findIndex(([at]) => at > time);
  if (next === 0) return stops[0][1];
  if (next === -1) return stops.at(-1)[1];
  const amount = move(time, stops[next][0] - length, length);
  return stops[next - 1][1].map((from, index) => mix(from, stops[next][1][index], amount));
}

function placeShot(id, [x, y, width], frameWidth = 1016) {
  const scale = frameWidth / width;
  find(id).style.transform = `scale(${scale}) translate(${-x}px, ${-y}px)`;
  return { x, y, scale };
}

// Puts the pointer's tip on a point of the capture. press goes from 0 to 1 and back on a click.
function drawCursor([x, y], placed, press = 0, frame = { left: 32, top: 520 }) {
  const cursor = find("#cursor");
  show(cursor, 1);
  cursor.style.transform = `translate(${frame.left + (x - placed.x) * placed.scale - 20}px, ${frame.top + (y - placed.y) * placed.scale - 14}px) scale(${1 - 0.14 * press})`;
}
