// Replace this example. render(time) must draw any moment from the time alone, with no timers or CSS animations.
makeCaption("#oneCaption", ["Show", "the", "result.", "/", "*First."]);

function render(time) {
  const leaving = move(time, 3.2, 0.35);
  show(find("#one"), 1 - leaving);
  drawCaption("#oneCaption", time, [-1, -1, 0.3, 0.9], 3.2);
  const arrived = ease(time, 3.5, 0.6);
  show(find("#end"), arrived);
  find("#end").style.transform = `translateY(${mix(60, 0, arrived)}px)`;
}
