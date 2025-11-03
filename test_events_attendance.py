#!/usr/bin/env python3
"""
Integration tests for Events and Event Attendance APIs.
Run: python3 test_events_attendance.py
"""

import requests
from datetime import datetime

BASE = "http://localhost:8000/api/v1"


def assert_status(resp, expected=200, msg=""):
    if resp.status_code != expected:
        raise AssertionError(f"Expected {expected}, got {resp.status_code}: {resp.text} {msg}")


def create_event() -> int:
    payload = {
        "name": "Integration Test Event",
        "event_code": f"ITEST{int(datetime.now().timestamp())}",
        "description": "Integration test event",
        "event_type": "Conference",
        "start_date": "2026-01-10T09:00:00",
        "end_date": "2026-01-12T17:00:00",
        "city": "Austin",
        "state": "TX",
        "country": "USA",
        "is_virtual": False,
        "expected_attendees": 100
    }
    resp = requests.post(f"{BASE}/events/", json=payload, headers={"Content-Type": "application/json"})
    assert_status(resp, 200, "create_event")
    data = resp.json()
    return data["id"]


def list_events():
    resp = requests.get(f"{BASE}/events/?upcoming_only=false")
    assert_status(resp, 200, "list_events")


def get_event(event_id: int):
    resp = requests.get(f"{BASE}/events/{event_id}")
    assert_status(resp, 200, "get_event")


def update_event(event_id: int):
    resp = requests.put(
        f"{BASE}/events/{event_id}",
        json={"description": "Updated description"},
        headers={"Content-Type": "application/json"}
    )
    assert_status(resp, 200, "update_event")


def upcoming_events():
    resp = requests.get(f"{BASE}/events/upcoming?days_ahead=3650")
    assert_status(resp, 200, "upcoming_events")


def create_attendance(event_id: int) -> int:
    payload = {
        "event_id": event_id,
        "company_name": "Integration Co.",
        "participation_type": "Sponsor",
        "registration_status": "Confirmed",
        "registered": 10,
        "attended": 9
    }
    resp = requests.post(f"{BASE}/event-attendance/", json=payload, headers={"Content-Type": "application/json"})
    assert_status(resp, 200, "create_attendance")
    return resp.json()["id"]


def list_attendance(event_id: int):
    resp = requests.get(f"{BASE}/events/{event_id}/attendance")
    assert_status(resp, 200, "list_event_attendance")


def stats(event_id: int):
    resp = requests.get(f"{BASE}/events/{event_id}/statistics")
    assert_status(resp, 200, "event_statistics")


def patch_attendance(att_id: int):
    resp = requests.patch(
        f"{BASE}/event-attendance/{att_id}",
        json={"registered": 12, "attended": 11},
        headers={"Content-Type": "application/json"}
    )
    assert_status(resp, 200, "patch_attendance")


def soft_delete_attendance(att_id: int):
    resp = requests.delete(f"{BASE}/event-attendance/{att_id}")
    assert_status(resp, 200, "delete_attendance")


def main():
    # Events
    event_id = create_event()
    list_events()
    get_event(event_id)
    update_event(event_id)
    upcoming_events()

    # Attendance
    att_id = create_attendance(event_id)
    list_attendance(event_id)
    stats(event_id)
    patch_attendance(att_id)
    soft_delete_attendance(att_id)
    list_attendance(event_id)

    print("✅ Integration tests for events and attendance passed")


if __name__ == "__main__":
    main()


