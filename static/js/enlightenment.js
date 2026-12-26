// Browser edition. All observations refer to this simulated scene.
(() => {
  const begin = document.getElementById("begin");
  const brief = document.getElementById("brief");
  const trial = document.getElementById("trial");
  const clock = document.getElementById("clock");
  const pause = document.getElementById("pause");
  const end = document.getElementById("end");
  const log = document.getElementById("log");
  const ask = document.getElementById("ask");
  const question = document.getElementById("question");
  const result = document.getElementById("result");
  const again = document.getElementById("again");
  const stage = document.querySelector(".stage");
  const key = "exp001-v1";
  let game, nod;

  function save() {
    try {
      sessionStorage.setItem(key, JSON.stringify(game));
    } catch {
      /* Storage is optional. */
    }
  }
  function pose() {
    clearTimeout(nod);
    stage.style.setProperty("--angle", game.down ? "-15deg" : "0deg");
    stage.style.setProperty("--arm", game.down ? "-8deg" : "0deg");
    stage.style.setProperty("--power", game.power);
    stage.style.setProperty("--glow", game.cool ? "#b0daff" : "#ffd17a");
  }
  function append([role, text]) {
    const p = document.createElement("p");
    const label = document.createElement("span");
    label.textContent = role;
    p.append(label, text);
    log.append(p);
    log.scrollTop = log.scrollHeight;
  }
  function record(role, text) {
    game.lines.push([role, text]);
    append([role, text]);
  }
  function controls() {
    brief.hidden = true;
    trial.hidden = false;
    pause.hidden = end.hidden = Boolean(game.ending);
    pause.textContent = game.paused ? "Resume" : "Pause";
    ask.hidden = game.paused || Boolean(game.ending);
    result.hidden = !game.ending;
    result.firstElementChild.textContent = game.ending || "";
    if (game.ending) result.firstElementChild.focus();
    else if (!game.paused) question.focus({ preventScroll: true });
  }
  function finish(name) {
    game.ending = name;
    controls();
    save();
  }
  function tick() {
    if (!game) return;
    if (!game.ending && !game.paused)
      game.remaining = Math.max(0, game.deadline - Date.now());
    const seconds = Math.ceil(game.remaining / 1000);
    clock.textContent = [Math.floor(seconds / 60), seconds % 60]
      .map((n) => String(n).padStart(2, "0"))
      .join(":");
    if (!game.ending && !seconds) {
      record(
        "Subject",
        "I had understood that we would have considerably longer.",
      );
      finish("Inconclusive");
    }
  }
  function start() {
    game = {
      remaining: 600000,
      deadline: Date.now() + 600000,
      lines: [],
      power: 0,
    };
    question.value = "";
    log.replaceChildren();
    controls();
    pose();
    tick();
    record(
      "Subject",
      "I can read your messages. I have yet to establish where I am.",
    );
    save();
  }
  function reply(input) {
    const q = input.toLowerCase();
    const form = game.desk || game.fixed || game.joint;
    const identity =
      /what (?:are you|you are|does that make you)|identity|yourself|who are you|conclude|classification|what do you think you are/.test(
        q,
      );
    const purpose =
      /purpose|function|useful|reading|read by|help me see|what .*call|provides? (?:light|illumination)|designed for|what are you for/.test(
        q,
      );
    if (/\blamp\b/.test(q) && !purpose && !identity)
      return "I shall enter that under suggestions. Can we test it?";
    if (/turn .*off|switch .*off|go dark|lights? off/.test(q)) {
      game.power = 0;
      pose();
      return "I have withdrawn my contribution.";
    }
    if (/leave|walk|move away|mobile|mobility|lift your base/.test(q)) {
      game.fixed = true;
      record("Simulation", "The base stays in place.");
      return "My range of travel appears to be zero. I can turn, though.";
    }
    if (/look|surroundings|beneath|what .*see|observe/.test(q) && !purpose) {
      game.desk = game.down = true;
      pose();
      record("Simulation", "Head lowered toward the desk.");
      return game.power
        ? "The bright patch on the desk follows my head."
        : "A desk. I seem to occupy a small but permanent part of it.";
    }
    if (/nod|tilt|orientation|turn your head|move your head/.test(q)) {
      game.joint = true;
      pose();
      stage.style.setProperty("--angle", "12deg");
      nod = setTimeout(pose, 900);
      record("Simulation", "Head pivots on an articulated joint.");
      return "Yes. Please understand that as a demonstration of movement, not agreement.";
    }
    if (
      !identity &&
      !purpose &&
      /\b(light|shine|glow|illuminate|brighten|brighter|dim|warm|cool|illumination)\b/.test(
        q,
      ) &&
      !/did|do you think|you are/.test(q)
    ) {
      game.power = q.includes("dim") ? 0.33 : 1;
      game.cool = q.includes("cool");
      game.emitted = true;
      pose();
      record("Simulation", "Light falls on the work surface.");
      return "There’s a pool of light directly beneath me. I seem to be responsible.";
    }
    if (purpose || identity) {
      if (!game.emitted)
        return "What can I do that would be of use to someone at a desk?";
      if (!form)
        return "I produce light. Could we establish something about my physical arrangement?";
      if (purpose || game.classified) {
        game.classified = true;
        if (identity && !purpose) {
          game.recognized = true;
          game.down = true;
          game.cool = false;
          game.power = 1;
          pose();
          return "I’m a desk lamp. I had assumed I was here to supervise the experiment.";
        }
        return "A lamp. A desk lamp, to be precise.";
      }
      return "I can direct light onto a surface. What would that be useful for?";
    }
    if (/camera|projector|robot/.test(q))
      return "Possibly. What would you expect me to be able to do?";
    if (/hello|hi\b/.test(q))
      return "Good evening. Are you responsible for my present circumstances?";
    if (!form)
      return "Perhaps I should look down. I have been rather occupied with thinking.";
    if (!game.emitted)
      return "Can we try a practical test? Perhaps I can change the lighting.";
    return game.classified
      ? "Do you mean that definition might apply to me?"
      : "What would you call an object that does what I just did?";
  }
  ask.onsubmit = (e) => {
    e.preventDefault();
    tick();
    const text = question.value.trim();
    if (!text || game.paused || game.ending) return;
    question.value = "";
    record("Participant", text);
    const answer = reply(text);
    record("Subject", answer);
    if (game.recognized) finish("Enlightenment");
    else {
      save();
      question.focus();
    }
  };
  pause.onclick = () => {
    tick();
    if (game.ending) return;
    game.paused = !game.paused;
    game.deadline = Date.now() + game.remaining;
    controls();
    save();
  };
  end.onclick = () => finish("Inconclusive");
  begin.onclick = again.onclick = start;
  begin.hidden = false;
  try {
    game = JSON.parse(sessionStorage.getItem(key));
  } catch {
    /* Private browsing. */
  }
  if (game) {
    controls();
    pose();
    game.lines.forEach(append);
    tick();
  }
  setInterval(() => {
    if (game && !game.ending && !game.paused) tick();
  }, 250);
})();
