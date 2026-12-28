# Ranch Tasks

A phone-friendly task list, how-to guide library, time clock and payroll
export for the ranch. It runs on **Cloudflare's free plan** (Workers + D1
database), so hosting costs nothing.

## What it does

| Need | How it works |
|---|---|
| **Task list** | Tasks are grouped as Overdue, Today, Anytime, Next 7 days and Later; tap a task to open it and mark it complete from there. The owner can **rank** tasks with no due date (1, 2, 3…); ranked tasks sit at the top of Anytime with a #1, #2 badge. Hands see tasks that are unassigned or assigned to any hand, but not tasks assigned to the owner. A dropdown filters the list to **All tasks**, **Unassigned**, or one person. With a person picked, a card shows their estimated time for each due date (a task shared by two people counts for each). A task can be assigned to several people at once. |
| **Recurring tasks** | Repeat every day, weekdays, **Mon/Wed/Fri**, **Tue/Thu**, weekly, every 2 weeks, monthly, quarterly, **twice a year**, yearly, a custom rule like "every 3 days", or **Again as soon as it's done**: a task with no due date that goes straight back on the list each time it's completed (used for the owner's **Property check**). When someone completes a recurring task it moves to the next due date by itself, and missed days don't stack up. One-time tasks close when they're done. |
| **Reusable instructions** | **Guides** hold how-to notes, such as how to hook up and run the bush hog, written once and attached to any number of tasks. When a hand opens the task, the guide's steps show as tick-boxes. Lines that start with `!` show as yellow safety callouts. **Routes** (the feed routes and Property check) are guides whose stops list what each stop can need, e.g. `## Sharpers (15 bulls)` followed by `[ ] Hay -> Put out hay`. On the task, each stop shows orange need buttons (Hay, Mineral, Liquid feed) and a green **All good** button. Tapping a need adds that stop to the supply's to-do right away ("Put out hay: Sharpers, Lake field", high priority, open to anyone, no due date), tapping it again takes it back off, and the route shows how many stops are checked. Notes in parentheses after a stop stay in the guide but not on to-dos. Only the owner creates guides; the owner can **archive** guides and use **Sort stops A–Z** in the guide editor. |
| **Roles** | **Owner** and **Hand**, and you can have several of each. Everyone can create tasks, write guides and mark work complete. A hand's new-task form is just **What needs doing?** and **Estimated time**, with **Save** or **Save & mark complete** (for jobs they already did). Their tasks are due today and open to anyone. Owners get the full form and can edit anything, review completed work, manage people, see everyone's hours, and run payroll. |
| **Owner review** | Each completion lands in **More → Review** with who did it, when, whether it was late, and the hand's notes. You can **Approve** it, or **Flag** it with a note, which also puts a one-time task back on the list. "Approve all" clears the queue. |
| **Time clock** | Big Clock in / Clock out button. Anyone still on the clock after **14 hours** is clocked out automatically, and the next time they open the app it asks them for their real clock-out time. Employees can add a missed punch (a reason is optional) or fix their own punches (a reason is required). |
| **Change log** | Every manual change, whether a missed punch, a changed time, a deleted punch, PTO, or an automatic 14-hour clock-out, is kept with the before and after times, who made it, and why. Changes made by hands and automatic clock-outs are **flagged ⚑ Needs review**: they're listed at the top of the owner's **Time** tab (with a count on the Time tab), each with a **✓ Reviewed** button (and Undo), plus **Mark all reviewed**. The change log shows who reviewed each one. Changed punches are also marked in the payroll CSV. |
| **Payroll report** | Pay periods run the **1st–15th** and the **16th–end of the month**. **Time** tab → pick a pay period → **⬇ CSV** gives every punch, its hours, and any changes, plus each person's worked, PTO and total hours. It can also be emailed automatically on the 1st and 16th. See below. |
| **PTO** | On the **Time** tab the owner taps **+ Add PTO** and enters the employee, date and number of hours. PTO counts toward the pay period total, shows separately as "PTO" on the payroll report and CSV, and isn't counted as worked hours in productivity. |
| **Productivity** | **More → Team** shows each person's hours, tasks done, tasks/day, on-time %, flagged work, and how many of their punches were changed or auto clocked out. Hands only see their own numbers. |
| **Property photos** | Under **Properties**, the owner adds each property and uploads an aerial photo. Large photos are shrunk on the phone before uploading. When a task is given a property, its photo shows on the task. On the task form the owner can tap **📍 Spot** to drop as many spots as needed, or **✏️ Line** and drag a finger to draw lines (fences, routes, ditches), with Undo and Clear. Each property's page shows every open task's spots and lines, numbered and color-coded (red overdue, orange today, green upcoming, blue anytime). |

On iPhone, open the site in Safari → Share → **Add to Home Screen** and it works like an app.

## Is it free on Cloudflare?

Yes. Everything here fits in the Workers **Free** plan:

- Workers: 100,000 requests/day (a busy ranch day is a few hundred)
- D1 database: 5 GB storage, 5 million row reads/day
- Hourly cron trigger (auto clock-out and the payroll email): included
- Your site address will be `https://ranch-task.<your-name>.workers.dev`

The only optional cost is a domain name (~$10/yr), and you need one **only** if
you want the app to send the payroll email itself (Cloudflare can only send
email from a domain you own). Without it, download the CSV and send it yourself.

## Deploy (about 10 minutes, one time)

You need [Node.js](https://nodejs.org) 20+ and a free
[Cloudflare account](https://dash.cloudflare.com/sign-up).

```bash
cd ranch-tasks
npm install
npx wrangler login                    # opens a browser to sign in to Cloudflare
npx wrangler d1 create ranch-tasks    # prints a database_id
```

Paste the printed `database_id` into `wrangler.toml` (replace
`REPLACE_WITH_YOUR_DATABASE_ID`), then:

```bash
npm run db:remote    # creates the tables + starter guides
npm run deploy       # prints your https://ranch-task.<name>.workers.dev URL
```

Open the URL. The first screen creates the **owner** account. Then go to
**More → Team → + Add person** to give each hand a username and a PIN.

To ship updates later: `npm run deploy` (plus `npm run db:remote` if a new file
appears in `migrations/`). If you deploy from GitHub with the deploy command
`npx wrangler d1 migrations apply ranch-tasks --remote && npx wrangler deploy`,
database updates are applied automatically on every deploy.

> **Auto-deploy from GitHub (optional):** in the Cloudflare dashboard go to
> Workers & Pages → Create → Import a repository, pick this repo, and set the
> root directory to `ranch-tasks`. Every push to `main` then redeploys.

## Payroll / ShiftFlow

The CSV has one row per punch (`Employee, Date, Clock In, Clock Out, Hours,
Changes, Note`) followed by a per-employee summary (`Total Hours`, punches
changed by hand, auto clock-outs).

- **If your payroll provider takes a file upload or import**, upload the CSV
  (you may need to match column names once on their side).
- **If they just want the hours sent to them**, use the email option below,
  or download the CSV and forward it.

### Emailing payroll (optional)

1. Put a domain on Cloudflare and turn on **Email → Email Routing**.
2. Under Email Routing → Destination addresses, add and **verify** the payroll
   address.
3. In `wrangler.toml`, uncomment the `[[send_email]]` block and set
   `PAYROLL_FROM` to an address on your domain (e.g. `timeclock@yourranch.com`).
   `npm run deploy`.
4. In the app: **More → Settings**, enter the payroll email and tick
   **Email the pay period that just ended on the 1st and 16th**. An
   **✉ Email to payroll** button also appears on the Time tab for sending any
   period by hand.

The email goes out at 8 am ranch time (the time zone in Settings) on the 1st
(for the 16th–end of last month) and the 16th (for the 1st–15th).

## Keeping years of history

Nothing is ever thrown away: completions, punches, PTO and the time change log
all stay. That's fine on the free plan. A test with five years of made-up
history (55,000 completions, 9,000 punches, 9,000 finished tasks) came to
about **10 MB** of the 5 GB D1 allows. Aerial photos are the biggest items, at
under 2 MB each. Every screen you use daily reads through an index, so pages
don't slow down as history grows, and the Finished & archived list shows the
newest 200.

## Passwords

Passwords and PINs are stored scrambled (PBKDF2 hashes), so nobody, including
the owner, can look them up. That protects your hands if they reuse a password
somewhere else. If someone forgets theirs, the owner sets a new one under
**More → Team → Edit**.

## Writing guides

```
## Hook up
1. Back up square to the cutter
2. Attach the LEFT lower arm first
! Engine OFF and key out before connecting the PTO
- Grease U-joints
```

`## Heading`, `1. step`, `- bullet`, `**bold**`, `! safety warning`,
`[link](https://...)`. Guides attached to a task show their steps as
tick-boxes, so a hand can check them off in the field.

## Local development

```bash
npm install
npm run db:local     # local SQLite copy of the database
npm run dev          # http://localhost:8787
npm test             # recurrence, payroll and guide-rendering tests
```

## How it's built

```
ranch-tasks/
  wrangler.toml          Cloudflare config (D1 binding, cron, optional email)
  migrations/            database schema + starter guides
  src/worker.js          JSON API: auth, tasks, guides, review, time clock + change log, payroll, stats, properties/photos
  src/auth.js            PBKDF2 password hashing, session cookies
  src/payroll.js         hours, change markers, CSV (pure functions, tested)
  src/email.js           builds the payroll email with the CSV attached
  public/                the app (plain HTML/CSS/JS, no build step)
    app.js               screens and routing
    recurrence.js        repeat rules, shared by the browser and the server
    md.js                safe guide formatter
    payperiod.js         1st–15th / 16th–end pay periods, shared with the server
  test/                  node --test unit tests
```

- Logins use a username plus a password or PIN, with 30-day sessions in an
  HttpOnly cookie. An account locks for 15 minutes after 8 wrong tries.
- All dates use the ranch time zone (Settings), so "today" and payroll days
  are right no matter where the server runs.
- Archiving a task keeps its history, so productivity numbers stay accurate.
