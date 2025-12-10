import json
import time
import requests
import threading
from datetime import datetime, timedelta

# ==========================
# CONFIGURATION
# ==========================
DB_FILE = "termin.json"               # JSON file to store all appointments
TOKEN = "<TOKEN>"                     # Telegram bot token
CHAT_ID = 7842965357                  # Telegram chat ID
CHECK_INTERVAL_SECONDS = 60           # Interval to check for reminders

# ==========================
# HELPER FUNCTIONS
# ==========================

def load_all_appointments():
    """Load all appointments from the JSON file."""
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_all_appointments(data):
    """Save all appointments to the JSON file."""
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except:
        print("Failed to save data")

# ==========================
# APPOINTMENT MANAGEMENT
# ==========================

def add_appointment():
    """Add a new appointment."""
    title = input("Appointment title: ")
    date_str = input("Date (YYYY-MM-DD HH:MM): ")
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
    except:
        print("Invalid date format")
        return
    data = load_all_appointments()
    data.append({"id": len(data)+1, "title": title, "date": date.isoformat(), "reminded": False})
    save_all_appointments(data)
    print("Appointment added successfully!")

def show_all_appointments():
    """Display all appointments."""
    data = load_all_appointments()
    print("-------------")
    for t in data:
        date = datetime.fromisoformat(t['date'])
        print(f"{t['id']} - {t['title']} - {date.strftime('%Y-%m-%d %H:%M')}")

def next_appointment():
    """Display the next upcoming appointment."""
    data = load_all_appointments()
    now = datetime.now()
    upcoming = [t for t in data if datetime.fromisoformat(t["date"]) >= now]
    if not upcoming:
        print("No upcoming appointments")
        return
    next_app = min(upcoming, key=lambda t: datetime.fromisoformat(t["date"]))
    date = datetime.fromisoformat(next_app["date"])
    print(f"{next_app['id']} - {next_app['title']} - {date.strftime('%Y-%m-%d %H:%M')}")

def appointments_within(minutes):
    """Return appointments within a time range from now."""
    now = datetime.now()
    limit = now + timedelta(minutes=minutes)
    data = load_all_appointments()
    return [t for t in data if now <= datetime.fromisoformat(t["date"]) <= limit]

def delete_appointment():
    """Delete an appointment by title."""
    title = input("Enter the title to delete: ")
    data = load_all_appointments()
    new_data = [t for t in data if t.get("title") != title]
    save_all_appointments(new_data)
    print("Appointment deleted if existed.")

def edit_appointment():
    """Edit an existing appointment."""
    title = input("Enter the title to edit: ")
    data = load_all_appointments()
    for t in data:
        if t["title"] == title:
            while True:
                choice = input("What do you want to change?\n1 - Title\n2 - Date\n3 - Reminder\n4 - Exit\nChoose: ")
                if choice == "1":
                    t["title"] = input("New title: ")
                    save_all_appointments(data)
                    print("Title updated!")
                elif choice == "2":
                    try:
                        t["date"] = datetime.strptime(input("New date (YYYY-MM-DD HH:MM): "), "%Y-%m-%d %H:%M").isoformat()
                        save_all_appointments(data)
                        print("Date updated!")
                    except:
                        print("Invalid date")
                elif choice == "3":
                    t["reminded"] = input("Reminder (True/False): ").strip().lower() == "true"
                    save_all_appointments(data)
                    print("Reminder status updated!")
                else:
                    break

# ==========================
# TELEGRAM NOTIFICATIONS
# ==========================

def send_telegram_message(text):
    """Send a message to Telegram."""
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": text}
    try:
        requests.post(url, data=data, timeout=10)
    except:
        print("Failed to send Telegram message")

def send_reminders(remind_minutes=10):
    """Send reminders for upcoming appointments."""
    upcoming = appointments_within(remind_minutes)
    for t in upcoming:
        if not t["reminded"]:
            # Update reminder status
            all_data = load_all_appointments()
            for main_t in all_data:
                if main_t["title"] == t["title"]:
                    main_t["reminded"] = True
            save_all_appointments(all_data)

            # Calculate remaining time
            delta = datetime.fromisoformat(t['date']) - datetime.now()
            seconds = int(delta.total_seconds())
            if seconds < 0:
                seconds = 0
            minutes = seconds // 60
            seconds = seconds % 60

            send_telegram_message(f"🔔 You need to do '{t['title']}' in {minutes:02d}:{seconds:02d} minutes!")

def run_reminders():
    """Background thread to run reminders periodically."""
    print("Telegram reminder running in background...")
    while True:
        send_reminders()
        time.sleep(CHECK_INTERVAL_SECONDS)

# Start the background reminder thread
thread = threading.Thread(target=run_reminders, daemon=True)
thread.start()

# ==========================
# MAIN MENU
# ==========================

while True:
    print("\n=== APPOINTMENT BOT ===")
    print("1. Add appointment")
    print("2. Show all appointments")
    print("3. Next appointment")
    print("4. Delete appointment")
    print("5. Edit appointment")
    print("6. Exit")
    choice = input("Choose an option: ").strip()

    if choice == "1":
        add_appointment()
    elif choice == "2":
        show_all_appointments()
    elif choice == "3":
        next_appointment()
    elif choice == "4":
        delete_appointment()
    elif choice == "5":
        edit_appointment()
    elif choice == "6":
        print("Bye!")
        break
    else:
        print("Unknown option")
