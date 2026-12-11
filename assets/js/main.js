/* =========================================================
   Endeavour Mind & Body Clinic — site script
   Edit CLINIC below to update contact details site-wide.
   ========================================================= */
const CLINIC = {
  whatsapp: "918879992413",          // international format, no "+"
  phoneDisplay: "+91 88799 92413",
  defaultMessage: "Hello, I would like to book an appointment at Endeavour Mind & Body Clinic."
};

// Mobile menu
document.addEventListener("click", (e) => {
  const toggle = e.target.closest(".menu-toggle");
  if (toggle) {
    const nav = document.querySelector(".nav");
    const open = nav.classList.toggle("open");
    toggle.setAttribute("aria-expanded", open);
  }
});

// Mark the active nav link
(() => {
  const here = location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".nav a").forEach((a) => {
    if (a.getAttribute("href") === here) a.classList.add("active");
  });
})();

// Placeholder highlight toggle (dev only — remove .show-ph from <body> before launch)
document.addEventListener("click", (e) => {
  if (e.target.matches("[data-hide-ph]")) document.body.classList.remove("show-ph");
});

// Enquiry form → pre-filled WhatsApp message. Nothing is stored on the server.
(() => {
  const form = document.getElementById("enquiry-form");
  if (!form) return;
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const data = new FormData(form);
    const name = (data.get("name") || "").trim();
    const phone = (data.get("phone") || "").trim();
    const service = data.get("service") || "";
    const time = data.get("time") || "";
    const consent = form.querySelector("#consent").checked;

    let ok = true;
    const show = (id, cond) => { document.getElementById(id).style.display = cond ? "block" : "none"; if (cond) ok = false; };
    show("err-name", name.length < 2);
    show("err-phone", !/^[+\d][\d\s-]{8,14}$/.test(phone));
    show("err-consent", !consent);
    if (!ok) return;

    const msg =
      `Hello, I would like to book an appointment.\n` +
      `Name: ${name}\nPhone: ${phone}\n` +
      (service ? `Interested in: ${service}\n` : "") +
      (time ? `Preferred time: ${time}\n` : "") +
      `(Sent from the clinic website)`;
    window.open(`https://wa.me/${CLINIC.whatsapp}?text=${encodeURIComponent(msg)}`, "_blank", "noopener");
    window.location.href = "thank-you.html";
  });
})();
