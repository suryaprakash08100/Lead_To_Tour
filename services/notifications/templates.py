def tour_reminder_24h(name: str, start_time: str) -> str:
    return f"""
Hi {name},

Just a reminder about your gym tour scheduled tomorrow.

🕒 Time: {start_time}

Looking forward to seeing you!

– Team
"""


def tour_reminder_3h(name: str, start_time: str) -> str:
    return f"""
Hi {name},

Your gym tour is coming up in a few hours.

🕒 Time: {start_time}

Please let us know if you need to reschedule.

– Team
"""


def tour_reminder_30m(name: str, start_time: str) -> str:
    return f"""
Hi {name},

Your gym tour starts in 30 minutes.

🕒 Time: {start_time}

We’ll be waiting for you 🙂

– Team
"""


def no_show_followup(name: str) -> str:
    return f"""
Hi {name},

We noticed you couldn’t attend your tour today.

No worries — would you like to reschedule?

Reply to this email and we’ll take care of it.

– Team
"""
