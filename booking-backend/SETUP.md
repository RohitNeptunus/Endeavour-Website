# Booking system: setup guide (about 15 minutes)

The website's **Book Appointment** page sends each booking to a free Google Apps Script.
The script runs in the **clinic's own Google account** and does the following:

| When | Clinic gets | Patient gets |
|------|-------------|--------------|
| Patient books on the website | Email with all the details, plus **"WhatsApp patient to confirm"** and **"Call patient"** buttons | Booking ID on screen, a "request received" email (if they gave an email) and a button to send the booking ID to the clinic on WhatsApp |
| Clinic sets Status to **Confirmed / Rescheduled / Cancelled** in the sheet | – | Automatic email |
| Evening before the appointment (6 pm) | – | Reminder email |
| *Optional:* WhatsApp Business API switched on | Automatic WhatsApp alert | Automatic WhatsApp messages at each step above |

The clinic doesn't need a server or a monthly fee for the email-based version.

---

## 1. Create the bookings sheet

1. Sign in to the **clinic's Google account**. Use the same Gmail as the Google Business Profile.
2. Create a new Google Sheet named **Endeavour – Bookings**.
3. Click **Extensions → Apps Script**.

## 2. Paste the script

1. Delete everything in `Code.gs` and paste in the contents of `booking-backend/Code.gs`.
2. Edit the `CONFIG` block at the top:
   - `CLINIC_EMAIL`: the inbox that should receive new bookings.
   - `SLOTS`: the start times of sessions (24-hour format).
   - `CLOSED_WEEKDAYS` and `HOLIDAYS`: when the clinic is shut.
   - `MAPS_LINK` and `WEBSITE`: the real links.
3. Save (Ctrl + S).

## 3. Run setup once

1. In the function drop-down, choose **setup** and click **Run**.
2. Google asks for permissions: *Review permissions → choose the clinic account → Advanced → Go to project → Allow*.
   This screen is normal for your own scripts.
3. The sheet now has a **Bookings** tab with headers and a Status drop-down.
   The script also installs two triggers: one for status changes and a daily reminder.
4. *Optional test:* run **testBookingEmail**. You should receive both sample emails.

## 4. Publish it as a web app

1. Click **Deploy → New deployment → ⚙ → Web app**.
2. Set **Execute as:** *Me (clinic account)*.
3. Set **Who has access:** *Anyone*.
4. Click **Deploy** and copy the **Web app URL**. It ends in `/exec`.

## 5. Connect the website

1. Open `assets/js/booking.js`.
2. Paste the URL into `API_URL: ""`.
3. Make `SLOTS` and `CLOSED_WEEKDAYS` match `Code.gs`.
4. Upload the site. The yellow "Demo mode" banner disappears once the URL is set.

> **After editing Code.gs later:** go to Deploy → Manage deployments → ✏ → Version: *New version* → Deploy.
> This keeps the same URL. Don't create a new deployment, or the URL will change.

---

## Daily use for the clinic

1. A new-booking email arrives.
2. Tap **WhatsApp patient to confirm**. WhatsApp opens with a ready-made confirmation message, so just press Send.
3. *Or* open the sheet and change **Status** to **Confirmed**. The patient is emailed automatically,
   and the "Patient notified" column records it.
4. To move a booking, edit its Date or Time first, then set Status to **Rescheduled**.
5. Set Status to **Cancelled** to free the slot for others. Use **Completed** and **No-show** for record-keeping.

On a phone, the Google Sheets app works for all of this.

## Limits and safeguards built in

- **Double bookings:** a slot disappears from the website as soon as someone books it. The server re-checks before saving.
- **Booking window:** patients can book up to 30 days ahead, and no sooner than 2 hours before a slot. Both are configurable.
- **Spam:** a hidden spam trap field, and a cap of 3 open bookings per mobile number.
- **Privacy:** the form collects no health details, and there's a consent tick-box. Data stays in the clinic's own Google account. Patient-facing emails include the Tele-MANAS 14416 crisis line.
- **Email limits:** a free Gmail account can send about **100 emails a day**. Each booking uses about 2 emails, so that is roughly 40–50 bookings a day.
  A Google Workspace account (with a business email on the clinic's own domain) allows much more.

---

## Optional: fully automatic WhatsApp messages

Without this, the clinic sends WhatsApp confirmations with **one tap** from the email.
To have WhatsApp messages go out **automatically**, the clinic needs the **WhatsApp Business Platform (Cloud API)**:

1. Set up a Meta Business account and verify the business.
2. Register a phone number for the API.
   This number can't stay on the normal WhatsApp app at the same time, so many clinics use a second number.
3. Get Meta's approval for message templates.
   The template names and placeholders the script expects are listed in `CONFIG.WA_TEMPLATES`.
4. In Apps Script, go to **Project Settings → Script properties** and add `WA_TOKEN` (a permanent access token) and `WA_PHONE_NUMBER_ID`.
5. Set `WHATSAPP_API_ENABLED: true` and deploy a new version.

Meta charges per message for business-started conversations, so check its current pricing for India.
Providers such as AiSensy, Interakt or WATI can handle the setup for a monthly fee.
If you use one of them, swap their API call into `sendWhatsApp_()`.
