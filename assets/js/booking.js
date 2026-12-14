/* =========================================================
   Appointment booking — front end
   Talks to the Google Apps Script backend (booking-backend/Code.gs).
   ========================================================= */
const BOOKING = {
  // PLACEHOLDER: paste the Web app URL from Apps Script (Deploy → New deployment → Web app).
  // While empty, the form runs in DEMO mode: nothing is sent or saved.
  API_URL: "",

  // Used in DEMO mode only. The live slots come from the backend.
  SLOTS: ["10:00", "10:45", "11:30", "12:15", "18:00", "18:45", "19:30", "20:15"],
  CLOSED_WEEKDAYS: [0],
  MAX_DAYS_AHEAD: 30,
};

(() => {
  const form = document.getElementById("booking-form");
  if (!form) return;
  const DEMO = !BOOKING.API_URL;
  const $ = (id) => document.getElementById(id);
  const dateInput = $("b-date");
  const slotBox = $("slot-box");
  const slotMsg = $("slot-msg");
  const submitBtn = $("b-submit");
  const formMsg = $("form-msg");

  if (DEMO) $("demo-banner").hidden = false;

  // Date limits (local date in India)
  const ymd = (d) => d.toLocaleDateString("en-CA", { timeZone: "Asia/Kolkata" });
  const today = new Date();
  dateInput.min = ymd(today);
  dateInput.max = ymd(new Date(today.getTime() + BOOKING.MAX_DAYS_AHEAD * 864e5));

  const pretty = (t) => {
    const [h, m] = t.split(":").map(Number);
    return `${((h + 11) % 12) + 1}:${String(m).padStart(2, "0")} ${h < 12 ? "am" : "pm"}`;
  };

  async function fetchSlots(date) {
    if (DEMO) {
      const wd = new Date(date + "T12:00:00+05:30").getUTCDay();
      if (BOOKING.CLOSED_WEEKDAYS.includes(wd)) return { ok: true, closed: true, reason: "The clinic is closed on this day.", slots: [] };
      const now = Date.now();
      return { ok: true, closed: false, slots: BOOKING.SLOTS.map((t, i) => ({
        time: t, label: pretty(t),
        available: new Date(`${date}T${t}:00+05:30`).getTime() - now > 2 * 3600e3 && i !== 2 // demo: 3rd slot shows as booked
      })) };
    }
    const r = await fetch(`${BOOKING.API_URL}?action=slots&date=${encodeURIComponent(date)}`);
    return r.json();
  }

  function renderSlots(res) {
    slotBox.innerHTML = "";
    if (!res.ok) { slotMsg.textContent = res.error || "Couldn't load times. Please try again."; return; }
    if (res.closed) { slotMsg.textContent = res.reason; return; }
    const groups = { Morning: res.slots.filter((s) => s.time < "14:00"), Evening: res.slots.filter((s) => s.time >= "14:00") };
    let anyFree = false;
    for (const [label, slots] of Object.entries(groups)) {
      if (!slots.length) continue;
      const g = document.createElement("div");
      g.className = "slot-group";
      g.innerHTML = `<div class="slot-label">${label}</div>`;
      const row = document.createElement("div");
      row.className = "slot-row";
      slots.forEach((s) => {
        if (s.available) anyFree = true;
        row.insertAdjacentHTML("beforeend",
          `<label class="slot${s.available ? "" : " taken"}">
             <input type="radio" name="time" value="${s.time}" ${s.available ? "" : "disabled"}>
             <span>${s.label}${s.available ? "" : "<small>Booked</small>"}</span>
           </label>`);
      });
      g.appendChild(row);
      slotBox.appendChild(g);
    }
    slotMsg.textContent = anyFree ? "" : "All slots on this day are taken. Please try another date.";
  }

  dateInput.addEventListener("change", async () => {
    slotBox.innerHTML = "";
    if (!dateInput.value) return;
    slotMsg.textContent = "Checking available times…";
    try { renderSlots(await fetchSlots(dateInput.value)); }
    catch { slotMsg.textContent = "Couldn't load times. Please check your connection or WhatsApp us."; }
  });

  // Clear a field's error as soon as the patient fixes it
  const errFor = { "b-name": "e-name", "b-mobile": "e-mobile", "b-email": "e-email", "b-date": "e-date", "b-consent": "e-consent" };
  form.addEventListener("input", (e) => { const id = errFor[e.target.id]; if (id) $(id).style.display = "none"; });
  form.addEventListener("change", (e) => { if (e.target.name === "time") $("e-time").style.display = "none"; if (e.target.id === "b-consent") $("e-consent").style.display = "none"; });

  const setErr = (id, on) => { $(id).style.display = on ? "block" : "none"; return on; };

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    formMsg.textContent = "";
    const fd = new FormData(form);
    const data = {
      name: (fd.get("name") || "").trim(),
      mobile: (fd.get("mobile") || "").trim(),
      email: (fd.get("email") || "").trim(),
      service: fd.get("service"),
      mode: fd.get("mode"),
      date: dateInput.value,
      time: fd.get("time") || "",
      consent: $("b-consent").checked,
      website: fd.get("website") || "", // honeypot
    };
    const digits = data.mobile.replace(/\D/g, "");
    let bad = false;
    bad = setErr("e-name", data.name.length < 2) || bad;
    bad = setErr("e-mobile", !(digits.length === 10 || (digits.length === 12 && digits.startsWith("91")))) || bad;
    bad = setErr("e-email", data.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email)) || bad;
    bad = setErr("e-date", !data.date) || bad;
    bad = setErr("e-time", !!data.date && !data.time) || bad;
    bad = setErr("e-consent", !data.consent) || bad;
    if (bad) { form.querySelector(".error[style*='block']")?.scrollIntoView({ behavior: "smooth", block: "center" }); return; }

    submitBtn.disabled = true;
    submitBtn.textContent = "Booking…";
    try {
      let res;
      if (DEMO) {
        await new Promise((r) => setTimeout(r, 700));
        res = { ok: true, id: "EMC-DEMO01", date: data.date, time: data.time };
      } else {
        // text/plain avoids a CORS preflight, which Apps Script doesn't support
        const r = await fetch(BOOKING.API_URL, { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, body: JSON.stringify(data) });
        res = await r.json();
      }
      if (!res.ok) {
        formMsg.textContent = res.error || "Something went wrong. Please try again or WhatsApp us.";
        if (res.code === "SLOT_TAKEN") dateInput.dispatchEvent(new Event("change"));
        return;
      }
      const q = new URLSearchParams({ id: res.id, d: res.date, t: res.time, e: data.email ? "1" : "0" });
      location.href = `thank-you.html?${q}`;
    } catch {
      formMsg.textContent = "We couldn't reach the booking system. Please WhatsApp or call the clinic.";
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Confirm booking request";
    }
  });
})();

/* Thank-you page: show booking details + WhatsApp button */
(() => {
  const box = document.getElementById("booking-summary");
  if (!box) return;
  const p = new URLSearchParams(location.search);
  const id = p.get("id");
  if (!id || !/^EMC-[A-Z0-9]{6}$/.test(id)) return;
  const date = p.get("d") || "", time = p.get("t") || "";
  const [h, m] = time.split(":").map(Number);
  const prettyTime = isNaN(h) ? "" : `${((h + 11) % 12) + 1}:${String(m).padStart(2, "0")} ${h < 12 ? "am" : "pm"}`;
  const prettyDate = date ? new Date(date + "T12:00:00+05:30").toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long", year: "numeric" }) : "";
  document.getElementById("s-id").textContent = id;
  document.getElementById("s-when").textContent = `${prettyDate} · ${prettyTime}`;
  document.getElementById("s-email").hidden = p.get("e") !== "1";
  const msg = `Hello, I have booked an appointment on ${prettyDate} at ${prettyTime}. Booking ID: ${id}`;
  document.getElementById("s-wa").href = `https://wa.me/${typeof CLINIC !== "undefined" ? CLINIC.whatsapp : "918879992413"}?text=${encodeURIComponent(msg)}`;
  box.hidden = false;
  document.getElementById("generic-thanks").hidden = true;
})();
