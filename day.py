#!/usr/bin/env python3
"""Ishaan's Daily Command Center"""

import json, os, sys, time
from datetime import datetime, date

DATA_FILE = os.path.expanduser("~/.ishaan_day.json")

# ── ANSI colors ──────────────────────────────────────────────────────────────
R="\033[0m"; BOLD="\033[1m"; DIM="\033[2m"
C={"red":"\033[91m","green":"\033[92m","yellow":"\033[93m","blue":"\033[94m",
   "magenta":"\033[95m","cyan":"\033[96m","white":"\033[97m","orange":"\033[38;5;208m"}

def col(text, color, bold=False):
    return f"{BOLD if bold else ''}{C.get(color,'')}{text}{R}"

# ── Motivation quotes ─────────────────────────────────────────────────────────
GYM_QUOTES = [
    "The gym doesn't care how you feel. Show up anyway. 💪",
    "Future-you is built in the next 45 minutes. Let's go.",
    "Discipline > motivation. Lace up.",
    "You've never regretted a workout. Never will.",
    "The only bad workout is the one you skipped.",
]

# ── Schedule definition ───────────────────────────────────────────────────────
SCHEDULE = [
    {"id":"gym",     "time":"08:30", "emoji":"🏋️ ", "label":"GYM",          "cat":"health",   "dur":45,  "desc":"45 min session — no excuses"},
    {"id":"coffee",  "time":"09:15", "emoji":"☕ ", "label":"COFFEE RUN",    "cat":"health",   "dur":25,  "desc":"Walk, breathe, reward"},
    {"id":"jobs",    "time":"10:00", "emoji":"🎯 ", "label":"JOB APPS",      "cat":"priority", "dur":90,  "desc":"Apply to at least 3 roles — this is #1"},
    {"id":"network", "time":"11:30", "emoji":"🤝 ", "label":"NETWORKING",    "cat":"priority", "dur":60,  "desc":"LinkedIn scouting + book 1 coffee chat"},
    {"id":"lunch",   "time":"13:15", "emoji":"🍜 ", "label":"LUNCH",         "cat":"break",    "dur":45,  "desc":"Eat. Rest. Recharge."},
    {"id":"truvera", "time":"14:00", "emoji":"🌿 ", "label":"TRUVERA",       "cat":"startup",  "dur":120, "desc":"Truvera Organics — 2hr minimum, no skipping"},
    {"id":"sp",      "time":"16:00", "emoji":"⚡ ", "label":"SP SALES",      "cat":"sidequest","dur":30,  "desc":"Side quest: SP sales push"},
    {"id":"ritesh",  "time":"16:30", "emoji":"🔩 ", "label":"STEEL DEAL",    "cat":"sidequest","dur":30,  "desc":"Side quest: Ritesh's steel deal"},
    {"id":"admin",   "time":"17:00", "emoji":"📋 ", "label":"ADMIN",         "cat":"admin",    "dur":60,  "desc":"Finances + food subscription restart"},
    {"id":"social",  "time":"18:30", "emoji":"🎉 ", "label":"FRIENDS",       "cat":"break",    "dur":90,  "desc":"Plans with the crew"},
    {"id":"wind",    "time":"22:00", "emoji":"🌙 ", "label":"WIND DOWN",     "cat":"health",   "dur":60,  "desc":"Decompress — sleep by midnight"},
]

CAT_COLORS = {
    "priority": "red", "startup": "green", "sidequest": "orange",
    "health": "cyan", "break": "yellow", "admin": "magenta",
}

# ── Data persistence ──────────────────────────────────────────────────────────
def load():
    try:
        data = json.load(open(DATA_FILE))
        if data.get("date") != str(date.today()):
            return {"date": str(date.today()), "done": [], "notes": {}}
        return data
    except:
        return {"date": str(date.today()), "done": [], "notes": {}}

def save(data):
    json.dump(data, open(DATA_FILE, "w"), indent=2)

# ── Rendering ─────────────────────────────────────────────────────────────────
def clear(): os.system("clear")

def header():
    now = datetime.now()
    day_str = now.strftime("%A, %B %d")
    time_str = now.strftime("%I:%M %p")
    print(col("╔══════════════════════════════════════════════════════╗", "cyan"))
    print(col("║", "cyan") + col("      ⚡  ISHAAN'S DAILY COMMAND CENTER  ⚡      ", "white", bold=True) + col("║", "cyan"))
    print(col("║", "cyan") + col(f"         {day_str}   ·   {time_str}          ", "yellow") + col("║", "cyan"))
    print(col("╚══════════════════════════════════════════════════════╝", "cyan"))
    print()

def progress_bar(done, total, width=30):
    filled = int(width * done / total) if total else 0
    bar = col("█" * filled, "green") + col("░" * (width - filled), "white")
    pct = int(100 * done / total) if total else 0
    return f"[{bar}] {col(f'{pct}%', 'green', bold=True)}"

def current_block():
    now = datetime.now()
    current_minutes = now.hour * 60 + now.minute
    for i, block in enumerate(SCHEDULE):
        h, m = map(int, block["time"].split(":"))
        start = h * 60 + m
        end = start + block["dur"]
        if start <= current_minutes < end:
            return i, "active"
        if current_minutes < start:
            return i, "next"
    return len(SCHEDULE) - 1, "done"

def show_schedule(data):
    done_ids = set(data["done"])
    now_idx, _ = current_block()
    now = datetime.now()
    now_min = now.hour * 60 + now.minute

    print(col("  TODAY'S MISSION BOARD", "white", bold=True))
    print(col("  " + "─" * 52, "white"))

    for i, b in enumerate(SCHEDULE):
        h, m = map(int, b["time"].split(":"))
        start_min = h * 60 + m
        end_min = start_min + b["dur"]

        is_done = b["id"] in done_ids
        is_active = start_min <= now_min < end_min
        is_past = now_min >= end_min

        # Status indicator
        if is_done:
            status = col("  ✅", "green")
        elif is_active:
            status = col("  ▶ ", "yellow", bold=True)
        elif is_past:
            status = col("  ✗ ", "red")
        else:
            status = col("  ○ ", "white")

        # Time
        time_label = col(f"{b['time']}", "cyan" if not is_past or is_done else "white")

        # Label colored by category
        cat_col = CAT_COLORS.get(b["cat"], "white")
        label = col(f"{b['emoji']}{b['label']}", cat_col, bold=is_active)

        # Duration
        dur = col(f"({b['dur']}m)", "white") if not is_done else col("(done)", "green")

        line = f"{status} {time_label}  {label:<30} {dur}"

        if is_active:
            mins_left = end_min - now_min
            line += col(f"  ← {mins_left}min left", "yellow", bold=True)

        print(line)

        if b.get("id") in data.get("notes", {}):
            print(f"         {col('↳ ' + data['notes'][b['id']], 'white')}")

    print()
    # Progress summary
    completable = [b for b in SCHEDULE if b["cat"] not in ("break",)]
    done_count = len([b for b in completable if b["id"] in done_ids])
    print(f"  {progress_bar(done_count, len(completable))}  {col(f'{done_count}/{len(completable)} tasks', 'white')}")
    print()

def show_goals(data):
    done_ids = set(data["done"])
    goals = [
        ("🎯", "JOB APPLICATIONS", "jobs",    "red",    "Priority #1 — apply daily"),
        ("🤝", "NETWORKING",        "network", "red",    "LinkedIn + coffee chats"),
        ("🌿", "TRUVERA ORGANICS",  "truvera", "green",  "Min 2hr/day"),
        ("⚡", "SP SALES",          "sp",      "orange", "Side quest"),
        ("🔩", "STEEL DEAL",        "ritesh",  "orange", "Side quest w/ Ritesh"),
        ("🛒", "FOOD SUBSCRIPTION", "admin",   "magenta","Restart it today"),
        ("💰", "FINANCES",          "admin",   "magenta","Get it in order"),
    ]
    print(col("  GOAL TRACKER", "white", bold=True))
    print(col("  " + "─" * 52, "white"))
    for emoji, name, task_id, color, note in goals:
        done = "✅" if task_id in done_ids else col("○", "white")
        print(f"  {done}  {col(emoji + ' ' + name, color, bold=True)}")
        print(f"       {col(note, 'white')}")
    print()

def gym_motivate():
    import random
    clear()
    print()
    print(col("╔══════════════════════════════════════════════════╗", "cyan", bold=True))
    print(col("║                                                  ║", "cyan"))
    print(col("║", "cyan") + col("           LET'S GET IT. GYM TIME. 🔥           ", "yellow", bold=True) + col("║", "cyan"))
    print(col("║                                                  ║", "cyan"))
    quote = random.choice(GYM_QUOTES)
    padded = f"  {quote:<48}"
    print(col("║", "cyan") + col(padded, "white") + col("║", "cyan"))
    print(col("║                                                  ║", "cyan"))
    print(col("╚══════════════════════════════════════════════════╝", "cyan", bold=True))
    print()
    input(col("  Press ENTER when you're out the door → ", "green", bold=True))

def menu():
    print(col("  ACTIONS", "white", bold=True))
    actions = [
        ("1", "Mark task done"),
        ("2", "Add note to task"),
        ("3", "Gym motivation boost 🔥"),
        ("4", "Show goal tracker"),
        ("5", "Reset today"),
        ("q", "Quit"),
    ]
    for key, label in actions:
        print(f"  {col(f'[{key}]', 'cyan', bold=True)} {label}")
    print()
    return input(col("  → ", "yellow", bold=True)).strip().lower()

def pick_task(prompt="Select task"):
    print()
    for i, b in enumerate(SCHEDULE):
        print(f"  {col(str(i+1), 'cyan')}. {b['emoji']}{b['label']}")
    print()
    try:
        idx = int(input(col(f"  {prompt} (1-{len(SCHEDULE)}): ", "yellow"))) - 1
        if 0 <= idx < len(SCHEDULE):
            return SCHEDULE[idx]
    except:
        pass
    return None

# ── Main loop ─────────────────────────────────────────────────────────────────
def main():
    data = load()
    while True:
        clear()
        header()
        show_schedule(data)
        choice = menu()

        if choice == "1":
            task = pick_task("Mark as done")
            if task and task["id"] not in data["done"]:
                data["done"].append(task["id"])
                save(data)
                print(col(f"\n  ✅  {task['label']} marked done!", "green", bold=True))
                time.sleep(1)

        elif choice == "2":
            task = pick_task("Add note to")
            if task:
                note = input(col(f"  Note for {task['label']}: ", "yellow")).strip()
                if note:
                    data.setdefault("notes", {})[task["id"]] = note
                    save(data)
                time.sleep(0.5)

        elif choice == "3":
            gym_motivate()
            if "gym" not in data["done"]:
                if input(col("  Mark gym as done? (y/n): ", "cyan")).lower() == "y":
                    data["done"].append("gym")
                    save(data)

        elif choice == "4":
            clear()
            header()
            show_goals(data)
            input(col("  Press ENTER to go back → ", "white"))

        elif choice == "5":
            confirm = input(col("  Reset today's progress? (yes/no): ", "red")).strip()
            if confirm == "yes":
                data = {"date": str(date.today()), "done": [], "notes": {}}
                save(data)

        elif choice == "q":
            done_count = len(data["done"])
            total = len([b for b in SCHEDULE if b["cat"] != "break"])
            print()
            print(col(f"  {done_count}/{total} tasks completed today.", "cyan", bold=True))
            print(col("  Stay consistent. See you tomorrow. 👊", "white"))
            print()
            sys.exit(0)

if __name__ == "__main__":
    main()
