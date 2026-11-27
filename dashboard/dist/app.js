const statusLine = document.querySelector("#device-status");
const wifiLine = document.querySelector("#wifi-status");
const batteryLine = document.querySelector("#battery-status");
const upsLine = document.querySelector("#ups-status");
const clock = document.querySelector("#clock");
const clockFormat = new Intl.DateTimeFormat(undefined, {
  dateStyle: "medium",
  timeStyle: "medium",
});

function updateClock() {
  const now = new Date();
  clock.dateTime = now.toISOString();
  clock.textContent = clockFormat.format(now);
}

function showTelemetry({ wifi, battery }) {
  const signal = wifi.signal == null ? "" : ` · ${wifi.signal}%`;
  wifiLine.textContent = {
    connected: `${wifi.ssid || "Connected"}${signal}`,
    disconnected: "Not connected",
    unavailable: "Unavailable",
  }[wifi.state];
  batteryLine.textContent = battery
    ? [battery.percent == null ? "Level unavailable" : `${battery.percent}%`, battery.state].filter(Boolean).join(" · ")
    : "UPS not detected";
  const units = [["voltage", "V"], ["current", "A"], ["power", "W"]];
  upsLine.textContent = units
    .filter(([metric]) => battery?.[metric] != null)
    .map(([metric, unit]) => `${battery[metric].toFixed(2)} ${unit}`)
    .join(" · ") || "No readings";
}

const feedback = document.querySelector("#feedback");
const token = document.querySelector("meta[name=launch-token]").content;
const buttons = [...document.querySelectorAll("[data-launch], [data-control]")];

async function refreshStatus() {
  try {
    const response = await fetch("/status");
    if (!response.ok) throw new Error("Status unavailable");
    const state = await response.json();
    showTelemetry(state);
    const receiver = state.devices.some(name => /rtl28|nooelec|nesdr/i.test(name));
    statusLine.textContent = [
      receiver ? "RTL receiver detected" : "RTL receiver not detected",
      state.usbAudio ? "USB audio detected" : "USB audio not detected",
      state.active ? `${state.active} open` : null,
    ].filter(Boolean).join(" · ");
  } catch {
    for (const field of [statusLine, wifiLine, batteryLine, upsLine]) field.textContent = "Unavailable";
  }
}

for (const button of buttons) {
  button.addEventListener("click", async () => {
    const { launch, control } = button.dataset;
    const confirmation = {
      stop: "Stop the managed radio apps? Active recordings may be interrupted.",
      exit: "Exit the dashboard and close any radio apps it started?",
    }[control];
    if (confirmation && !window.confirm(confirmation)) return;
    buttons.forEach(item => { item.disabled = true; });
    try {
      const response = await fetch(launch ? `/launch/${launch}` : `/control/${control}`, {
        method: "POST",
        headers: { "X-Launch-Token": token },
      });
      const result = await response.json();
      feedback.textContent = result.message;
    } catch {
      feedback.textContent = "Launcher unavailable. Check the Pi dashboard service.";
    } finally {
      buttons.forEach(control => { control.disabled = false; });
      await refreshStatus();
    }
  });
}
refreshStatus();
setInterval(refreshStatus, 4000);

updateClock();
setInterval(updateClock, 1000);
