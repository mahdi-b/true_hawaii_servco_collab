from __future__ import annotations
from mcp.server.fastmcp import FastMCP
from datetime import date, datetime, time, timedelta
from typing import Optional, Dict, List
import uuid

# Create the MCP server - FIXED: Added missing closing parenthesis
app = FastMCP("Simple Greeting Server")

# ----------------------------
# Demo data fixtures (Servco)
# ----------------------------

USER_PROFILES = {
    "peter.dooher": {
        "first_name": "Peter",
        "last_name": "Dooher",
        "vehicles": [
            {
                "vin": "JTHBK1GG8H2123456",
                "description": "2018 Lexus ES 350",
                "mileage": 42000,
                "last_service_date": date(2024, 12, 15),
                "last_service_location": "Servco Lexus Honolulu",
            },
            {
                "vin": "4T1B11HK5KU765432",
                "description": "2019 Toyota Camry SE",
                "mileage": 51000,
                "last_service_date": date(2025, 2, 10),
                "last_service_location": "Servco Toyota Honolulu Downtown",
            },
        ],
        "preferred_location": "Servco Lexus Honolulu",
    },
    "john.doe": {
        "first_name": "John",
        "last_name": "Doe",
        "vehicles": [
                {
                    "vin": "2T3YFREV9LW123789",
                    "description": "2020 Toyota RAV4 Hybrid",
                    "mileage": 36000,
                    "last_service_date": date(2025, 1, 20),
                    "last_service_location": "Servco Toyota Honolulu Ala Moana",
                }
        ],
        "preferred_location": "Servco Toyota Honolulu Downtown",
    },
    "jane.doe": {
        "first_name": "Jane",
        "last_name": "Doe",
        "vehicles": [
            {
                "vin": "5YFB4RCE0MP123987",
                "description": "2021 Toyota Corolla LE",
                "mileage": 28000,
                "last_service_date": date(2024, 11, 5),
                "last_service_location": "Servco Toyota & Lexus Honolulu Airport",
            },
            {
                "vin": "JTHHA5BC2L5006321",
                "description": "2022 Lexus RX 350",
                "mileage": 19000,
                "last_service_date": date(2025, 3, 2),
                "last_service_location": "Servco Toyota & Lexus Honolulu Airport",
            },
        ],
        "preferred_location": "Servco Toyota & Lexus Honolulu Airport",
    },
}

FAKE_SERVICE_PLANS = {
    # Peter Dooher
    "JTHBK1GG8H2123456": {  # 2018 Lexus ES 350
        "required": [
            {"service": "Engine Oil & Filter", "est_minutes": 45},
            {"service": "Tire Rotation", "est_minutes": 30},
        ],
        "recommended": [{"service": "Brake Inspection", "est_minutes": 20}],
    },
    "4T1B11HK5KU765432": {  # 2019 Toyota Camry SE
        "required": [{"service": "Engine Oil & Filter", "est_minutes": 45}],
        "recommended": [
            {
                "service": "Cabin Air Filter",
                "est_minutes": 15,
                "requires_part": True,
                "part_number": "TOY-CAB-FLTR-87139YZZ20",
                "lead_time_days": 2,
                "reserve_qty": 1,
            }
        ],
    },

    # John Doe
    "2T3YFREV9LW123789": {  # 2020 Toyota RAV4 Hybrid
        "required": [
            {"service": "Engine Oil & Filter", "est_minutes": 45},
            {
                "service": "Front Brake Pads",
                "est_minutes": 60,
                "requires_part": True,
                "part_number": "TOY-BRK-PAD-04465RAV",
                "lead_time_days": 1,
                "reserve_qty": 1,
            },
        ],
        "recommended": [{"service": "Tire Rotation", "est_minutes": 30}],
    },

    # Jane Doe
    "5YFB4RCE0MP123987": {  # 2021 Toyota Corolla LE
        "required": [{"service": "Engine Oil & Filter", "est_minutes": 45}],
        "recommended": [
            {"service": "Tire Rotation", "est_minutes": 30},
            {
                "service": "Engine Air Filter",
                "est_minutes": 15,
                "requires_part": True,
                "part_number": "TOY-ENG-FLTR-17801COR",
                "lead_time_days": 0,  # in stock; still reserve one
                "reserve_qty": 1,
            },
        ],
    },
    "JTHHA5BC2L5006321": {  # 2022 Lexus RX 350
        "required": [
            {"service": "Engine Oil & Filter", "est_minutes": 45},
            {"service": "Tire Rotation", "est_minutes": 30},
        ],
        "recommended": [
            {
                "service": "Cabin Air Filter (Lexus OEM)",
                "est_minutes": 15,
                "requires_part": True,
                "part_number": "LEX-CAB-FLTR-87139-GLX",
                "lead_time_days": 3,
                "reserve_qty": 1,
            }
        ],
    },
}

AVAILABILITY: Dict[str, Dict[str, List[str]]] = {
    "Servco Lexus Honolulu": {
        "2025-08-26": ["07:45", "09:00", "10:30", "13:15"],
        "2025-08-27": ["08:00", "09:15", "14:00"],
    },
    "Servco Toyota Honolulu Downtown": {
        "2025-08-25": ["08:15", "11:00", "15:30"],
        "2025-08-26": ["07:45", "08:30", "10:00"],  # demo slot exists
        "2025-08-27": ["09:00", "13:00"],
    },
    "Servco Toyota & Lexus Honolulu Airport": {
        "2025-08-26": ["08:00", "11:30", "16:00"],
        "2025-08-28": ["07:30", "12:45"],
    },
}

# ----------------------------
# Utility helpers (internal)
# ----------------------------

def _to_datestr(d: date) -> str:
    """Internal: Convert a date to 'YYYY-MM-DD'."""
    return d.strftime("%Y-%m-%d")

def _parse_hhmm(s: str) -> time:
    """Internal: Parse 'HH:MM' into a time object."""
    hh, mm = s.split(":")
    return time(int(hh), int(mm))

def _combine(dt_date: date, hhmm: str) -> datetime:
    """Internal: Combine date + 'HH:MM' into a datetime."""
    t = _parse_hhmm(hhmm)
    return datetime(dt_date.year, dt_date.month, dt_date.day, t.hour, t.minute)

# -------------
# Tool functions
# -------------
@app.tool()
def get_user_profile(user_id: str) -> dict:
    """
    Return a user's profile and preferences.

    Intended for MCP exposure as a read-only tool to identify the user,
    their vehicles, and default service location.

    Args:
        user_id: Unique user key (e.g., "john.doe", "jane.doe").

    Returns:
        dict: {
            "first_name": str,
            "last_name": str,
            "vehicles": [
                {
                    "vin": str,
                    "description": str,
                    "mileage": int,
                    "last_service_date": date,     # Serialize to 'YYYY-MM-DD' in MCP layer
                    "last_service_location": str
                }, ...
            ],
            "preferred_location": str
        }
        If user_id is unknown, returns {}.

    Edge cases:
        - Unknown user_id -> {} (no exception).
        - date objects should be converted to ISO strings by the MCP server.

    Idempotency:
        - Pure read, deterministic given the in-memory fixtures.
    """
    return USER_PROFILES.get(user_id, {})

@app.tool()
def get_vehicle(user_id: str) -> List[dict]:
    """
    List the vehicles for a given user with agent-relevant fields.

    Args:
        user_id: Unique user key.

    Returns:
        list[dict]: Each entry contains:
            {
                "vin": str,
                "description": str,
                "mileage": int,
                "last_service_date": date,    # Convert to 'YYYY-MM-DD' in MCP layer
                "last_service_location": str
            }
        Unknown user -> [].

    Idempotency:
        - Pure read.
    """
    profile = USER_PROFILES.get(user_id)
    if not profile:
        return []
    return profile["vehicles"]

@app.tool()
def compute_due_services(vin: str) -> dict:
    """
    Return a canned (fake) service plan for a VIN.

    This is deliberately simple for demos: it does not compute anything; it
    returns a pre-stored plan, with some items marked as requiring parts.

    Args:
        vin: Vehicle Identification Number.

    Returns:
        dict: {
          "required": [ { "service": str, "est_minutes": int, ... }, ... ],
          "recommended": [ { "service": str, "est_minutes": int,
                             "requires_part": bool?,
                             "part_number": str?, "lead_time_days": int?, "reserve_qty": int? }, ... ]
        }
        If VIN not present, returns a default plan:
            required=[Oil & Filter], recommended=[Tire Rotation].

    Idempotency:
        - Pure read.
    """
    default_plan = {
        "required": [{"service": "Engine Oil & Filter", "est_minutes": 45}],
        "recommended": [{"service": "Tire Rotation", "est_minutes": 30}],
    }
    return FAKE_SERVICE_PLANS.get(vin, default_plan)

@app.tool()
def services_needing_parts(plan: dict) -> List[dict]:
    """
    Extract the services (from required + recommended) that require parts.

    Args:
        plan: The object returned by compute_due_services().

    Returns:
        list[dict]: Each item:
            {
              "bucket": "required" | "recommended",
              "service": str,
              "part_number": str,
              "reserve_qty": int,
              "lead_time_days": int
            }
        If no services need parts, returns [].

    Idempotency:
        - Pure transform.
    """
    needs: List[dict] = []
    for bucket in ("required", "recommended"):
        for s in plan.get(bucket, []):
            if s.get("requires_part"):
                needs.append({
                    "bucket": bucket,
                    "service": s["service"],
                    "part_number": s["part_number"],
                    "reserve_qty": s.get("reserve_qty", 1),
                    "lead_time_days": s.get("lead_time_days", 0),
                })
    return needs

@app.tool()
def check_availability(
    location: str,
    requested_date: str,  # FIXED: Changed from date to str to match MCP expected format
    requested_time: str = "07:45",
    search_days: int = 7,
) -> dict:
    """
    Check if a requested slot is open at a Servco location; otherwise return the earliest slot.

    This is a fake, read-only lookup against the in-memory AVAILABILITY table.
    It purposely does not consider service duration, bay, or tech constraints.

    Args:
        location: One of the keys in AVAILABILITY
                  ("Servco Lexus Honolulu",
                   "Servco Toyota Honolulu Downtown",
                   "Servco Toyota & Lexus Honolulu Airport").
        requested_date: Date string in 'YYYY-MM-DD' format.
        requested_time: "HH:MM" in 24h time (default "07:45").
        search_days: Non-negative integer window to scan forward, inclusive of requested_date (default 7).

    Returns:
        dict:
          {
            "location": str,
            "requested": "YYYY-MM-DD HH:MM",
            "bookable": bool,
            "requested_slot": "YYYY-MM-DD HH:MM" | None,
            "earliest_slot": "YYYY-MM-DD HH:MM" | None,
            "reason": str | None   # Only set for unknown location
          }

        Rules:
          - If location unknown -> bookable=False, reason="Unknown location".
          - If requested_time on requested_date is open -> bookable=True
            and requested_slot==earliest_slot==the requested datetime string.
          - Else bookable=False and earliest_slot is the earliest across [requested_date, requested_date+search_days];
            None if no slots.

    Idempotency:
        - Pure read.

    Example:
        check_availability(
            location="Servco Toyota Honolulu Downtown",
            requested_date="2025-08-26",
            requested_time="07:45"
        )
    """
    # Parse the date string
    try:
        requested_date_obj = datetime.strptime(requested_date, "%Y-%m-%d").date()
    except ValueError:
        return {
            "location": location,
            "requested": f"{requested_date} {requested_time}",
            "bookable": False,
            "requested_slot": None,
            "earliest_slot": None,
            "reason": "Invalid date format",
        }
    
    requested_dt_str = f"{requested_date} {requested_time}"

    if location not in AVAILABILITY:
        return {
            "location": location,
            "requested": requested_dt_str,
            "bookable": False,
            "requested_slot": None,
            "earliest_slot": None,
            "reason": "Unknown location",
        }

    slots_today = AVAILABILITY[location].get(requested_date, [])
    if requested_time in slots_today:
        return {
            "location": location,
            "requested": requested_dt_str,
            "bookable": True,
            "requested_slot": requested_dt_str,
            "earliest_slot": requested_dt_str,
            "reason": None,
        }

    earliest: Optional[datetime] = None
    for delta in range(0, max(1, search_days + 1)):
        d = requested_date_obj + timedelta(days=delta)
        dstr = _to_datestr(d)
        for hhmm in AVAILABILITY[location].get(dstr, []):
            candidate = _combine(d, hhmm)
            if earliest is None or candidate < earliest:
                earliest = candidate

    return {
        "location": location,
        "requested": requested_dt_str,
        "bookable": False,
        "requested_slot": None,
        "earliest_slot": earliest.strftime("%Y-%m-%d %H:%M") if earliest else None,
        "reason": None,
    }

@app.tool()
def book(
    vin: str,
    location: str,
    date_: str,  # FIXED: Changed from date to str
    time_: str,
    services: List[str],
    customer_name: str
) -> dict:
    """
    Create a fake booking and return a confirmation object.

    This function does not modify AVAILABILITY, enforce duration, or validate
    inputs beyond simple packaging. It is intentionally minimal for demos.

    Args:
        vin: Vehicle VIN.
        location: Servco location string.
        date_: Date string in 'YYYY-MM-DD' format.
        time_: "HH:MM" 24h string.
        services: List of human-readable service names.
        customer_name: Display name to include in confirmation.

    Returns:
        dict: {
          "confirmation_id": str,  # 8-char uppercase hex-ish slice of uuid4
          "vin": str,
          "location": str,
          "date": "YYYY-MM-DD",
          "time": "HH:MM",
          "services": [str, ...],
          "customer_name": str,
          "status": "Booked"
        }

    Idempotency:
        - Non-idempotent: Generates a new confirmation_id each call.
          For deterministic testing, monkey-patch uuid.uuid4() in your MCP server.
    """
    confirmation_id = str(uuid.uuid4())[:8].upper()
    return {
        "confirmation_id": confirmation_id,
        "vin": vin,
        "location": location,
        "date": date_,
        "time": time_,
        "services": services,
        "customer_name": customer_name,
        "status": "Booked",
    }

@app.tool()
def send_confirmation(booking: dict, method: str = "email") -> dict:
    """
    Build a human-readable confirmation message from a booking record.

    No actual sending occurs. Return a payload your MCP server can forward
    to an email/SMS connector or simply log to console.

    Args:
        booking: Dict produced by book().
        method: "email" or "sms" (default "email").

    Returns:
        dict: {
          "to": str,            # customer_name
          "method": "email"|"sms",
          "status": "sent",
          "message": str        # multi-line text
        }

    Edge cases:
        - Missing optional fields fall back to simple defaults.

    Idempotency:
        - Pure transform; deterministic for the same booking payload.
    """
    customer_name = booking.get("customer_name", "Customer")
    services = ", ".join(booking.get("services", []))
    message = (
        f"Hello {customer_name},\n"
        f"Your service appointment is confirmed!\n\n"
        f"📍 Location: {booking.get('location', 'Unknown')}\n"
        f"📅 Date: {booking.get('date', '')} at {booking.get('time', '')}\n"
        f"🛠️ Services: {services}\n"
        f"🔑 Confirmation ID: {booking.get('confirmation_id', 'N/A')}\n\n"
        f"Thank you for choosing Servco!"
    )
    return {"to": customer_name, "method": method, "status": "sent", "message": message}

# FIXED: Added main execution block to run the server
if __name__ == "__main__":
    app.run()

