// Opening hours by day (0 = Sunday), in decimal hours. Coffs Harbour time.
// If these change, also update the table and the JSON-LD block in index.html.
const HOURS = { 1: [6, 13], 2: [6, 13], 3: [6, 13], 4: [6, 13], 5: [6, 13], 6: [7, 11] };

// Days when the usual hours can't be relied on (YYYY-MM-DD). Add public holidays and shutdowns here.
const CHECK_FIRST = ["2026-12-24", "2026-12-25", "2026-12-26", "2026-12-28", "2026-12-31", "2027-01-01", "2027-01-26"];

const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const clock = h => `${((h + 11) % 12) + 1}${h < 12 ? "am" : "pm"}`;

function coffsTime(date = new Date()) {
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-AU", {
    timeZone: "Australia/Sydney", hourCycle: "h23",
    year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit"
  }).formatToParts(date).map(x => [x.type, x.value]));
  const iso = `${p.year}-${p.month}-${p.day}`;
  return { iso, day: new Date(`${iso}T00:00:00Z`).getUTCDay(), hour: +p.hour + p.minute / 60 };
}

function statusText({ iso, day, hour }) {
  if (CHECK_FIRST.includes(iso)) return "Holiday hours may differ today. Check Instagram.";
  const today = HOURS[day];
  if (today && hour >= today[0] && hour < today[1]) return `Open now until ${clock(today[1])}`;
  if (today && hour < today[0]) return `Opens at ${clock(today[0])} today`;
  for (let i = 1; i <= 7; i++) {
    const next = new Date(`${iso}T00:00:00Z`);
    next.setUTCDate(next.getUTCDate() + i);
    const d = next.getUTCDay();
    if (!HOURS[d]) continue;
    if (CHECK_FIRST.includes(next.toISOString().slice(0, 10))) return "Closed now. Holiday hours next, check Instagram.";
    return `Closed now. Opens ${i === 1 ? "tomorrow" : DAYS[d]} at ${clock(HOURS[d][0])}`;
  }
}

function refresh() {
  const now = coffsTime();
  document.querySelector("[data-status]").textContent = statusText(now);
  document.querySelectorAll("[data-days]").forEach(row =>
    row.classList.toggle("today", row.dataset.days.split(" ").includes(String(now.day))));
}

refresh();
setInterval(refresh, 60000);

// The page is dark in the lane and turns blue as the Kombi section comes up.
const shift = document.querySelector(".shift"), kombi = document.querySelector(".kombi");

function paint() {
  const blue = kombi.getBoundingClientRect().top < innerHeight * .6;
  if (blue === shift.classList.contains("blue")) return;
  shift.classList.toggle("blue", blue);
  if (blue) kombi.querySelector(".van").classList.add("roll");
}
shift.classList.add("live");
paint();
addEventListener("scroll", paint, { passive: true });
addEventListener("resize", paint);
