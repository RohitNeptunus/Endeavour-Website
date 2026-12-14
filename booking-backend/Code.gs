/**
 * Endeavour Mind & Body Clinic — Appointment booking backend
 * Google Apps Script, bound to a Google Sheet in the CLINIC's Google account.
 *
 * What it does
 *  - GET  ?action=slots&date=YYYY-MM-DD → which time slots are free that day
 *  - POST (JSON)                          → saves a booking, emails the clinic + the patient
 *  - When the clinic changes "Status" in the sheet (Confirmed / Cancelled / Rescheduled)
 *    → the patient is emailed automatically
 *  - Every evening → reminder email for tomorrow's confirmed appointments
 *  - Optional: automatic WhatsApp messages via the WhatsApp Business (Cloud) API
 *
 * Setup: see SETUP.md in this folder. Run setup() once after pasting this file.
 */

const CONFIG = {
  CLINIC_NAME: 'Endeavour Mind & Body Clinic',
  DOCTOR_NAME: 'Dr. Amey Jadyar',
  CLINIC_EMAIL: 'care@endeavourmindbody.in',        // PLACEHOLDER: inbox that receives new bookings
  CLINIC_WHATSAPP: '918879992413',                   // international format, no "+"
  CLINIC_PHONE: '+91 88799 92413',
  ADDRESS: 'Shop No. 4, Vaidya Building, Ground Floor, Old Mumbai Road, Charai, Thane (W) 400601',
  MAPS_LINK: 'https://maps.google.com/?q=Endeavour+Mind+%26+Body+Clinic+Charai+Thane', // PLACEHOLDER: Google Business Profile link
  WEBSITE: 'https://www.endeavourmindbody.in',       // PLACEHOLDER

  TIMEZONE: 'Asia/Kolkata',
  SHEET_NAME: 'Bookings',

  // Time slots (24h "HH:mm"). Keep in sync with assets/js/booking.js (demo mode only).
  SLOTS: ['10:00', '10:45', '11:30', '12:15', '18:00', '18:45', '19:30', '20:15'], // PLACEHOLDER: confirm session length
  CLOSED_WEEKDAYS: [0],          // 0 = Sunday … 6 = Saturday. PLACEHOLDER: confirm working days
  HOLIDAYS: [],                  // e.g. ['2027-01-26', '2027-03-14']
  MAX_DAYS_AHEAD: 30,            // how far ahead patients can book
  MIN_HOURS_NOTICE: 2,           // can't book a slot starting sooner than this
  MAX_OPEN_BOOKINGS_PER_PHONE: 3,// simple anti-spam limit

  SERVICES: ['Counselling & Psychotherapy', 'Hypnotherapy & NLP', 'Ayurvedic Consultation',
             'Holistic Wellness', 'Not sure yet'],
  MODES: ['At the clinic', 'Online (video)'],

  SEND_REMINDERS: true,

  // Optional automatic WhatsApp (Meta WhatsApp Cloud API). Needs a verified WhatsApp Business
  // account and approved message templates. Token + phone number ID go in Script Properties
  // (Project Settings → Script properties): WA_TOKEN, WA_PHONE_NUMBER_ID.
  WHATSAPP_API_ENABLED: false,
  WA_TEMPLATES: {
    PATIENT_RECEIVED: 'booking_received',   // params: name, booking id, date, time
    PATIENT_CONFIRMED: 'booking_confirmed', // params: name, date, time
    PATIENT_CANCELLED: 'booking_cancelled', // params: name, date, time
    PATIENT_REMINDER: 'booking_reminder',   // params: name, date, time
    CLINIC_NEW: 'new_booking_alert'         // params: name, phone, service, date, time
  },
  WA_LANG: 'en'
};

const STATUSES = ['Requested', 'Confirmed', 'Rescheduled', 'Cancelled', 'Completed', 'No-show'];
const HEADERS = ['Booking ID', 'Created', 'Status', 'Date', 'Time', 'Name', 'Mobile', 'Email',
                 'Service', 'Mode', 'Consent', 'Patient notified', 'Reminder sent'];
const COL = {};
HEADERS.forEach((h, i) => COL[h] = i + 1);

/* ============================== ONE-TIME SETUP ============================== */

function setup() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  PropertiesService.getScriptProperties().setProperty('SHEET_ID', ss.getId());

  let sh = ss.getSheetByName(CONFIG.SHEET_NAME);
  if (!sh) sh = ss.insertSheet(CONFIG.SHEET_NAME);
  sh.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS])
    .setFontWeight('bold').setBackground('#1f6f8b').setFontColor('#ffffff');
  sh.setFrozenRows(1);
  // Keep dates/times as plain text so Sheets doesn't reformat them
  sh.getRange('A:A').setNumberFormat('@');
  sh.getRange(2, COL['Date'], sh.getMaxRows() - 1, 2).setNumberFormat('@');
  sh.getRange(2, COL['Mobile'], sh.getMaxRows() - 1, 1).setNumberFormat('@');
  // Status dropdown
  const rule = SpreadsheetApp.newDataValidation().requireValueInList(STATUSES, true).build();
  sh.getRange(2, COL['Status'], sh.getMaxRows() - 1, 1).setDataValidation(rule);
  sh.autoResizeColumns(1, HEADERS.length);

  // Triggers (remove old ones first so setup() can be re-run safely)
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('onStatusChange').forSpreadsheet(ss).onEdit().create();
  if (CONFIG.SEND_REMINDERS) {
    ScriptApp.newTrigger('sendReminders').timeBased().everyDays(1).atHour(18)
      .inTimezone(CONFIG.TIMEZONE).create();
  }
  Logger.log('Setup complete. Now Deploy → New deployment → Web app.');
}

/* ============================== WEB ENDPOINTS ============================== */

function doGet(e) {
  const p = (e && e.parameter) || {};
  if (p.action === 'slots') return json_(getSlots_(p.date));
  return json_({ ok: true, service: CONFIG.CLINIC_NAME + ' booking API' });
}

function doPost(e) {
  let data;
  try { data = JSON.parse(e.postData.contents); }
  catch (err) { return json_({ ok: false, error: 'Invalid request.' }); }

  // Honeypot: real people never fill the hidden "website" field
  if (data.website) return json_({ ok: true, id: 'EMC-000000' });

  const v = validate_(data);
  if (v.error) return json_({ ok: false, error: v.error });

  const lock = LockService.getScriptLock();
  if (!lock.tryLock(15000)) return json_({ ok: false, error: 'The system is busy. Please try again.' });
  try {
    const sh = sheet_();
    const rows = rows_(sh);

    const slotTaken = rows.some(r => r.date === v.date && r.time === v.time && isActive_(r.status));
    if (slotTaken) return json_({ ok: false, error: 'Sorry, that slot was just booked. Please pick another time.', code: 'SLOT_TAKEN' });

    const open = rows.filter(r => r.mobile === v.mobile && isActive_(r.status) && r.date >= today_()).length;
    if (open >= CONFIG.MAX_OPEN_BOOKINGS_PER_PHONE) {
      return json_({ ok: false, error: 'You already have upcoming bookings. Please WhatsApp the clinic to change them.' });
    }

    const id = newId_();
    const created = Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'yyyy-MM-dd HH:mm');
    sh.appendRow([id, created, 'Requested', v.date, v.time, safe_(v.name), v.mobile, safe_(v.email),
                  v.service, v.mode, 'Yes', '', '']);
    SpreadsheetApp.flush();
    lock.releaseLock();

    const booking = Object.assign({ id: id }, v);
    notifyNewBooking_(booking);
    return json_({ ok: true, id: id, date: v.date, time: v.time });
  } finally {
    try { lock.releaseLock(); } catch (e) {}
  }
}

/* ============================== SHEET TRIGGERS ============================== */

/** Installable onEdit: emails the patient when the clinic changes Status. */
function onStatusChange(e) {
  const range = e && e.range;
  if (!range || range.getSheet().getName() !== CONFIG.SHEET_NAME) return;
  if (range.getColumn() !== COL['Status'] || range.getRow() < 2 || range.getNumRows() !== 1) return;

  const sh = range.getSheet();
  const row = range.getRow();
  const b = rowToBooking_(sh.getRange(row, 1, 1, HEADERS.length).getValues()[0]);
  const status = b.status;
  if (['Confirmed', 'Rescheduled', 'Cancelled'].indexOf(status) === -1) return;

  if (b.email) {
    const t = statusEmail_(status, b);
    MailApp.sendEmail({ to: b.email, subject: t.subject, htmlBody: t.html, name: CONFIG.CLINIC_NAME, replyTo: CONFIG.CLINIC_EMAIL });
  }
  const tpl = status === 'Cancelled' ? CONFIG.WA_TEMPLATES.PATIENT_CANCELLED : CONFIG.WA_TEMPLATES.PATIENT_CONFIRMED;
  sendWhatsApp_(b.mobile, tpl, [b.name, prettyDate_(b.date), prettyTime_(b.time)]);

  sh.getRange(row, COL['Patient notified']).setValue(status + ' · ' +
    Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'dd MMM HH:mm') + (b.email ? ' · email' : ' · no email — WhatsApp manually'));
}

/** Daily: reminder for tomorrow's confirmed appointments. */
function sendReminders() {
  const sh = sheet_();
  const tomorrow = Utilities.formatDate(new Date(Date.now() + 864e5), CONFIG.TIMEZONE, 'yyyy-MM-dd');
  const values = sh.getDataRange().getValues();
  for (let i = 1; i < values.length; i++) {
    const b = rowToBooking_(values[i]);
    if (b.date !== tomorrow || ['Confirmed', 'Rescheduled'].indexOf(b.status) === -1 || values[i][COL['Reminder sent'] - 1]) continue;
    if (b.email) {
      MailApp.sendEmail({ to: b.email, name: CONFIG.CLINIC_NAME, replyTo: CONFIG.CLINIC_EMAIL,
        subject: `Reminder: your appointment tomorrow at ${prettyTime_(b.time)}`,
        htmlBody: emailShell_(`Hello ${esc_(b.name)},`, `<p>This is a reminder of your appointment <b>tomorrow</b>.</p>${detailsTable_(b)}
          <p>If you can't make it, please let us know on WhatsApp so the slot can go to someone else.</p>`, b) });
    }
    sendWhatsApp_(b.mobile, CONFIG.WA_TEMPLATES.PATIENT_REMINDER, [b.name, prettyDate_(b.date), prettyTime_(b.time)]);
    sh.getRange(i + 1, COL['Reminder sent']).setValue(Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'dd MMM HH:mm'));
  }
}

/* ============================== NOTIFICATIONS ============================== */

function notifyNewBooking_(b) {
  // 1) Clinic email — with one-tap WhatsApp + call buttons to reach the patient
  const confirmText = `Hello ${b.name}, this is ${CONFIG.CLINIC_NAME}. Your appointment on ${prettyDate_(b.date)} at ${prettyTime_(b.time)} is confirmed. Booking ID: ${b.id}. Address: ${CONFIG.ADDRESS}`;
  const waPatient = `https://wa.me/${b.mobile}?text=${encodeURIComponent(confirmText)}`;
  const sheetUrl = SpreadsheetApp.openById(sheetId_()).getUrl();
  MailApp.sendEmail({
    to: CONFIG.CLINIC_EMAIL,
    replyTo: b.email || CONFIG.CLINIC_EMAIL,
    name: 'Website bookings',
    subject: `New booking: ${b.name} · ${prettyDate_(b.date)} ${prettyTime_(b.time)} (${b.id})`,
    htmlBody: emailShell_('New appointment request', `${detailsTable_(b, true)}
      <p style="margin:22px 0 8px">
        ${button_(waPatient, 'WhatsApp patient to confirm', '#25d366')}
        ${button_('tel:+' + b.mobile, 'Call patient', '#1f6f8b')}
      </p>
      <p style="font-size:13px;color:#4a5a62">To confirm by email instead, open the <a href="${sheetUrl}">bookings sheet</a> and set Status to <b>Confirmed</b> — the patient is emailed automatically.</p>`, b, true)
  });

  // 2) Patient email — "request received"
  if (b.email) {
    MailApp.sendEmail({
      to: b.email, name: CONFIG.CLINIC_NAME, replyTo: CONFIG.CLINIC_EMAIL,
      subject: `We've received your appointment request (${b.id})`,
      htmlBody: emailShell_(`Hello ${esc_(b.name)},`, `<p>Thank you for booking with ${CONFIG.CLINIC_NAME}. We've received your request and will confirm it shortly on WhatsApp or email.</p>
        ${detailsTable_(b)}
        <p>Need to change something? Message us on WhatsApp.</p>
        <p>${button_(`https://wa.me/${CONFIG.CLINIC_WHATSAPP}?text=${encodeURIComponent('Hello, about my booking ' + b.id)}`, 'WhatsApp the clinic', '#25d366')}</p>`, b)
    });
  }

  // 3) Optional automatic WhatsApp (only if WHATSAPP_API_ENABLED)
  sendWhatsApp_(b.mobile, CONFIG.WA_TEMPLATES.PATIENT_RECEIVED, [b.name, b.id, prettyDate_(b.date), prettyTime_(b.time)]);
  sendWhatsApp_(CONFIG.CLINIC_WHATSAPP, CONFIG.WA_TEMPLATES.CLINIC_NEW, [b.name, '+' + b.mobile, b.service, prettyDate_(b.date), prettyTime_(b.time)]);
}

function statusEmail_(status, b) {
  if (status === 'Cancelled') {
    return { subject: `Your appointment on ${prettyDate_(b.date)} has been cancelled`,
      html: emailShell_(`Hello ${esc_(b.name)},`, `<p>Your appointment below has been cancelled. If you'd like a new time, please book again or message us on WhatsApp.</p>${detailsTable_(b)}
        <p>${button_(CONFIG.WEBSITE + '/book.html', 'Book a new time', '#1f6f8b')}</p>`, b) };
  }
  const word = status === 'Rescheduled' ? 'rescheduled' : 'confirmed';
  return { subject: `Appointment ${word}: ${prettyDate_(b.date)} at ${prettyTime_(b.time)}`,
    html: emailShell_(`Hello ${esc_(b.name)},`, `<p>Your appointment is <b>${word}</b>.</p>${detailsTable_(b)}
      <p><b>Please arrive 5 minutes early.</b> Bring any recent reports or prescriptions and a list of medicines you take.</p>
      <p>${button_(CONFIG.MAPS_LINK, 'Get directions', '#1f6f8b')}</p>`, b) };
}

function sendWhatsApp_(to, template, params) {
  if (!CONFIG.WHATSAPP_API_ENABLED) return;
  const props = PropertiesService.getScriptProperties();
  const token = props.getProperty('WA_TOKEN'), phoneId = props.getProperty('WA_PHONE_NUMBER_ID');
  if (!token || !phoneId) return;
  try {
    UrlFetchApp.fetch(`https://graph.facebook.com/v21.0/${phoneId}/messages`, {
      method: 'post', contentType: 'application/json', muteHttpExceptions: true,
      headers: { Authorization: 'Bearer ' + token },
      payload: JSON.stringify({
        messaging_product: 'whatsapp', to: to, type: 'template',
        template: { name: template, language: { code: CONFIG.WA_LANG },
          components: [{ type: 'body', parameters: params.map(t => ({ type: 'text', text: String(t) })) }] }
      })
    });
  } catch (err) { console.error('WhatsApp send failed', err); }
}

/* ============================== EMAIL HTML ============================== */

function emailShell_(greeting, inner, b, internal) {
  const footer = internal ? '' : `<p style="font-size:12px;color:#7a8a92;margin-top:28px;border-top:1px solid #dfe5e7;padding-top:14px">
    ${CONFIG.CLINIC_NAME} · ${CONFIG.ADDRESS} · ${CONFIG.CLINIC_PHONE}<br>
    In a crisis, please call Tele-MANAS 14416 (free, 24×7) or 112. This email inbox is not monitored for emergencies.</p>`;
  return `<div style="font-family:Arial,Helvetica,sans-serif;background:#f8f6f1;padding:24px">
    <div style="max-width:560px;margin:auto;background:#fff;border-radius:14px;overflow:hidden;border:1px solid #dfe5e7">
      <div style="background:#1f6f8b;color:#fff;padding:18px 24px;font-size:18px;font-weight:bold">${CONFIG.CLINIC_NAME}</div>
      <div style="padding:24px;color:#1b2a31;font-size:15px;line-height:1.6">
        <p style="font-size:17px;font-weight:bold;margin-top:0">${greeting}</p>${inner}${footer}
      </div></div></div>`;
}

function detailsTable_(b, internal) {
  const rows = [['Booking ID', b.id], ['Date', prettyDate_(b.date)], ['Time', prettyTime_(b.time)],
    ['Service', b.service], ['Mode', b.mode], ['With', CONFIG.DOCTOR_NAME]];
  if (internal) rows.splice(1, 0, ['Name', b.name], ['Mobile', '+' + b.mobile], ['Email', b.email || '—']);
  else rows.push(['Where', b.mode === 'Online (video)' ? 'Video link will be sent before the session' : CONFIG.ADDRESS]);
  return '<table style="width:100%;border-collapse:collapse;margin:14px 0">' + rows.map(r =>
    `<tr><td style="padding:8px 10px;border-bottom:1px solid #eef2f3;color:#4a5a62;width:120px">${r[0]}</td>
     <td style="padding:8px 10px;border-bottom:1px solid #eef2f3;font-weight:bold">${esc_(r[1])}</td></tr>`).join('') + '</table>';
}

function button_(href, label, color) {
  return `<a href="${href}" style="display:inline-block;background:${color};color:#fff;text-decoration:none;padding:11px 18px;border-radius:999px;font-weight:bold;margin:0 8px 8px 0">${label}</a>`;
}

/* ============================== SLOTS & VALIDATION ============================== */

function getSlots_(date) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date || '')) return { ok: false, error: 'Invalid date.' };
  const closed = closedReason_(date);
  if (closed) return { ok: true, date: date, closed: true, reason: closed, slots: [] };
  const taken = rows_(sheet_()).filter(r => r.date === date && isActive_(r.status)).map(r => r.time);
  return { ok: true, date: date, closed: false,
    slots: CONFIG.SLOTS.map(t => ({ time: t, label: prettyTime_(t), available: taken.indexOf(t) === -1 && !tooSoon_(date, t) })) };
}

function closedReason_(date) {
  const d = new Date(date + 'T12:00:00+05:30');
  const today = today_();
  const maxDate = Utilities.formatDate(new Date(Date.now() + CONFIG.MAX_DAYS_AHEAD * 864e5), CONFIG.TIMEZONE, 'yyyy-MM-dd');
  if (date < today) return 'This date has passed.';
  if (date > maxDate) return `Bookings open up to ${CONFIG.MAX_DAYS_AHEAD} days ahead.`;
  const weekday = Number(Utilities.formatDate(d, CONFIG.TIMEZONE, 'u')) % 7; // u: 1=Mon … 7=Sun
  if (CONFIG.CLOSED_WEEKDAYS.indexOf(weekday) !== -1) return 'The clinic is closed on this day.';
  if (CONFIG.HOLIDAYS.indexOf(date) !== -1) return 'The clinic is closed for a holiday.';
  return '';
}

function tooSoon_(date, time) {
  const slot = new Date(`${date}T${time}:00+05:30`).getTime();
  return slot - Date.now() < CONFIG.MIN_HOURS_NOTICE * 3600e3;
}

function validate_(d) {
  const name = String(d.name || '').trim().slice(0, 80);
  const email = String(d.email || '').trim().toLowerCase().slice(0, 120);
  const mobile = normPhone_(d.mobile);
  const date = String(d.date || ''), time = String(d.time || '');
  if (name.length < 2) return { error: 'Please enter your name.' };
  if (!mobile) return { error: 'Please enter a valid 10-digit mobile number.' };
  if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return { error: 'Please enter a valid email address.' };
  if (d.consent !== true) return { error: 'Please tick the consent box.' };
  if (CONFIG.SLOTS.indexOf(time) === -1) return { error: 'Please choose a time slot.' };
  const closed = closedReason_(date);
  if (closed) return { error: closed };
  if (tooSoon_(date, time)) return { error: 'That time is too soon. Please choose a later slot.' };
  const service = CONFIG.SERVICES.indexOf(d.service) !== -1 ? d.service : 'Not sure yet';
  const mode = CONFIG.MODES.indexOf(d.mode) !== -1 ? d.mode : CONFIG.MODES[0];
  return { name: name, email: email, mobile: mobile, date: date, time: time, service: service, mode: mode };
}

function normPhone_(p) {
  let digits = String(p || '').replace(/\D/g, '');
  if (digits.length === 10) digits = '91' + digits;
  if (digits.length === 11 && digits[0] === '0') digits = '91' + digits.slice(1);
  return /^91[6-9]\d{9}$/.test(digits) ? digits : (/^\d{11,15}$/.test(digits) && digits.slice(0, 2) !== '91' ? digits : '');
}

/* ============================== HELPERS ============================== */

function sheetId_() { return PropertiesService.getScriptProperties().getProperty('SHEET_ID'); }
function sheet_() { return SpreadsheetApp.openById(sheetId_()).getSheetByName(CONFIG.SHEET_NAME); }
function today_() { return Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'yyyy-MM-dd'); }
function isActive_(s) { return ['Cancelled', 'No-show'].indexOf(s) === -1; }

function rows_(sh) {
  const last = sh.getLastRow();
  if (last < 2) return [];
  return sh.getRange(2, 1, last - 1, HEADERS.length).getValues().map(rowToBooking_);
}

function rowToBooking_(r) {
  return { id: String(r[COL['Booking ID'] - 1]), status: String(r[COL['Status'] - 1]),
    date: asDate_(r[COL['Date'] - 1]), time: asTime_(r[COL['Time'] - 1]),
    name: String(r[COL['Name'] - 1]).replace(/^'/, ''), mobile: String(r[COL['Mobile'] - 1]).replace(/\D/g, ''),
    email: String(r[COL['Email'] - 1]).replace(/^'/, ''), service: String(r[COL['Service'] - 1]), mode: String(r[COL['Mode'] - 1]) };
}

function asDate_(v) { return v instanceof Date ? Utilities.formatDate(v, CONFIG.TIMEZONE, 'yyyy-MM-dd') : String(v); }
function asTime_(v) { return v instanceof Date ? Utilities.formatDate(v, CONFIG.TIMEZONE, 'HH:mm') : String(v); }

function prettyDate_(d) {
  return Utilities.formatDate(new Date(d + 'T12:00:00+05:30'), CONFIG.TIMEZONE, 'EEEE, d MMMM yyyy');
}
function prettyTime_(t) {
  const [h, m] = t.split(':').map(Number);
  return `${((h + 11) % 12) + 1}:${String(m).padStart(2, '0')} ${h < 12 ? 'am' : 'pm'}`;
}

function newId_() {
  const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  let s = '';
  for (let i = 0; i < 6; i++) s += chars[Math.floor(Math.random() * chars.length)];
  return 'EMC-' + s;
}

/** Stops spreadsheet formula injection (values starting with = + - @). */
function safe_(s) { return /^[=+\-@]/.test(s) ? "'" + s : s; }
function esc_(s) { return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
function json_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

/** Run from the editor to test emails without the website. */
function testBookingEmail() {
  notifyNewBooking_({ id: 'EMC-TEST01', name: 'Test Patient', mobile: '919999999999', email: Session.getActiveUser().getEmail(),
    date: Utilities.formatDate(new Date(Date.now() + 864e5), CONFIG.TIMEZONE, 'yyyy-MM-dd'), time: '10:00',
    service: 'Counselling & Psychotherapy', mode: 'At the clinic' });
}
