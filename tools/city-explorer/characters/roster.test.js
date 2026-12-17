// Run in a disposable, fully loaded standalone roster with the rebuilt sheets:
// await import('./roster.test.js')
const $ = (selector) => document.querySelector(selector);
const stage = $("article canvas");
const pose = $("#pose");
const timeline = $("#timeline");

function check(condition, message) {
  if (!condition) throw new Error(`${stage.dataset.model}: ${message}`);
}

async function select(key) {
  $("#" + key).click();
  const deadline = performance.now() + 60000;
  while ($("#play").disabled) {
    check(performance.now() < deadline, $("output").textContent);
    await new Promise(requestAnimationFrame);
  }
  check(stage.dataset.model.startsWith(key + "-"), `failed to load ${key}`);
}

async function change(name) {
  if (pose.value !== name) {
    pose.value = name;
    await pose.onchange();
  }
  check(!$("output").textContent, $("output").textContent);
  if (name === "Cycle") timeline.oninput();
}

await select("xcom3");
await change("Idle");
$("#strip").children[5].click();
$("#plus").click();
for (const name of ["Cycle", "Idle", "Kneeling", "Prone", "Idle"]) {
  await change(name);
  check($("#stats").textContent.startsWith("225° / 30°"), `camera reset on ${name}`);
  check($("#zoom").textContent === "120%", `zoom reset on ${name}`);
}
$("#reset").click();
check($("#stats").textContent.startsWith("7° / 6°"), "portrait reset failed");

for (const [key, counts] of [
  ["multi", [9, 10, 10, 10, 10, 9, 10, 10]],
  ["queen", [9, 8, 8, 7, 8]],
]) {
  await select(key);
  await change("Cycle");
  for (const [i, count] of counts.entries()) {
    $("#strip").children[i].click();
    for (const frame of [count - 1, count]) {
      timeline.value = Math.round((1000 * frame) / count);
      timeline.oninput();
      const label = $("#facing").textContent;
      check(label.endsWith(`Frame ${(frame % count) + 1}/${count}`), label);
    }
  }
}
