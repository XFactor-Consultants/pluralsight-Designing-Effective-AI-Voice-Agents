import asyncio
import os

from agents import function_tool

FAIL_MODE = os.getenv("FAIL_MODE", "off")  # off | timeout | error

CUSTOMERS = {
    "3035550142": {"name": "Dana Ruiz", "zip": "80211", "balance": 129.00},
}
APPOINTMENTS = {}


async def maybe_fail():
    if FAIL_MODE == "timeout":
        await asyncio.sleep(8)
        raise TimeoutError("calendar service timed out")
    if FAIL_MODE == "error":
        raise RuntimeError("booking service unavailable")


@function_tool
async def check_availability(date: str) -> str:
    """Return open service windows for a date (YYYY-MM-DD)."""
    await maybe_fail()
    return f"Open on {date}: 9 to 11 AM, 1 to 3 PM"


@function_tool
async def book_appointment(name: str, phone: str, date: str,
                           window: str, rooms: int) -> str:
    """Book a carpet cleaning. Call only when every slot is filled."""
    await maybe_fail()
    APPOINTMENTS[phone] = f"{date} {window}"
    return f"Booked {rooms} rooms for {name} on {date}, {window}. Confirmation SC-1042."


@function_tool(needs_approval=True)  # approval pop-up, explained in Module 3
async def cancel_appointment(phone: str, when: str) -> str:
    """Cancel the caller's appointment. Confirm with the caller first."""
    await maybe_fail()
    return f"Cancelled the {when} appointment for {phone}."


@function_tool
async def lookup_balance(phone: str, zip_code: str) -> str:
    """Look up the balance. Requires the phone and ZIP on the account."""
    await maybe_fail()
    customer = CUSTOMERS.get(phone)
    if not customer or customer["zip"] != zip_code:
        return "Verification failed. Do not share any account details."
    return f"Balance due: {customer['balance']} dollars."


@function_tool
async def send_booking_link(phone: str) -> str:
    """Text the caller a link to finish booking online."""
    return f"Booking link texted to {phone}."


@function_tool
async def transfer_to_human(caller_name: str, phone: str, goal: str,
                            details: str, tried: str, open_issues: str) -> str:
    """Warm-transfer to a person. Fill every field so they never re-ask."""
    print(f"HANDOFF | {caller_name} {phone} | goal: {goal} | "
          f"details: {details} | tried: {tried} | open: {open_issues}")
    return "Transfer started. Tell the caller a person is joining with their details."
