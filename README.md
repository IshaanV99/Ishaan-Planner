# Ishaan Planner — Deployment Guide

## Step 1 — Supabase setup (5 min)

1. Go to https://supabase.com → New project
   - Name: ishaan-planner
   - Password: (save it)
   - Region: pick closest to you

2. Once created, go to **SQL Editor** → paste the full contents of `supabase_schema.sql` → Run

3. Go to **Settings → API** and copy:
   - Project URL  →  looks like https://xxxx.supabase.co
   - anon public key  →  long JWT string

4. Open these two files and replace the placeholder values:
   - `planner-app/public/index.html`  →  line ~47-48
   - `planner-app/public/start.html` →  line ~75-76

   Replace:
   ```
   const SUPABASE_URL = 'YOUR_SUPABASE_URL';
   const SUPABASE_KEY = 'YOUR_SUPABASE_ANON_KEY';
   ```

---

## Step 2 — Deploy to Vercel (3 min)

### Option A: Vercel CLI (easiest)
```bash
npm i -g vercel
cd "/Users/ishaanvora/Desktop/Task Manager/planner-app"
vercel
```
- Follow prompts → Framework: Other → Root directory: . → Done
- You'll get a URL like `https://ishaan-planner.vercel.app`

### Option B: Vercel web UI
1. Go to https://vercel.com → New Project
2. Import from GitHub (push planner-app folder to a GitHub repo first)
   OR drag-and-drop the `planner-app` folder into Vercel's deploy box
3. Deploy → get your URL

---

## Step 3 — Deploy the Edge Function (optional, for rival push notifications)

```bash
npm i -g supabase
supabase login
supabase link --project-ref YOUR_PROJECT_REF
supabase functions deploy notify-rival
```

Get YOUR_PROJECT_REF from your Supabase project URL: `https://[THIS_PART].supabase.co`

---

## Step 4 — Share with your rival

1. Open the app at your Vercel URL
2. Go to ⚔️ Rival → "Invite a real rival"
3. Copy the invite link — send via WhatsApp
4. When they open the link and set up their name, you're linked
5. Real-time scores update live on both screens

---

## How real-time works

- Supabase Realtime is already enabled on `daily_scores` table via the schema SQL
- When your rival checks off a habit/task, their row updates in the DB
- Your browser receives the change via WebSocket and re-renders the rivalry bar instantly

---

## set as Chrome homepage

Set `https://your-vercel-url.vercel.app/start` as your Chrome homepage (Settings → On startup → Open a specific page).
