"""
backend/src/leadmatch/contact.py :: Contact channel recommendation and human handoff routing rules.

Customer Preferences + Consent Flags + Case History ──► Contact Route & Handoff Directive
"""

from __future__ import annotations

from typing import Any
from leadmatch.schemas import Customer, ContactRecommendation


def recommend_contact(customer: Customer) -> ContactRecommendation:
    """Recommend permitted communication channel and human handoff protocol."""
    # 1. Opt-out check (highest priority suppression)
    if customer.contact.opted_out:
        return ContactRecommendation(
            recommended_channel=None,
            channel_reason="Customer has explicitly opted out of communications. Outreach suppressed.",
            human_handoff=False,
            handoff_reason="Suppressed due to opt-out status.",
        )

    # 2. Check human handoff condition
    handoff_info = determine_handoff(customer)

    # 3. Determine permitted channels
    can_email = customer.contact.email_allowed and bool(customer.email and "@" in customer.email)
    can_whatsapp = customer.contact.whatsapp_allowed and bool(customer.phone)
    can_phone = customer.contact.phone_allowed and bool(customer.phone)

    pref = (customer.contact.preferred_channel or "").lower()

    recommended_channel: str | None = None
    channel_reason = ""

    # Preference first
    if pref == "email" and can_email:
        recommended_channel = "email"
        channel_reason = "Email is permitted and matches customer stated preference."
    elif pref == "whatsapp" and can_whatsapp:
        recommended_channel = "whatsapp"
        channel_reason = "WhatsApp is permitted and matches customer stated preference."
    elif pref == "phone" and can_phone:
        recommended_channel = "phone"
        channel_reason = "Phone call is permitted and matches customer stated preference."
    # Fallback to any permitted channel
    elif can_email:
        recommended_channel = "email"
        channel_reason = "Email is permitted and available (preferred channel unavailable or not permitted)."
    elif can_whatsapp:
        recommended_channel = "whatsapp"
        channel_reason = "WhatsApp is permitted and available."
    elif can_phone:
        recommended_channel = "phone"
        channel_reason = "Phone is permitted and contact number available."
    else:
        recommended_channel = None
        channel_reason = "No permitted contact channel with valid contact information found."

    return ContactRecommendation(
        recommended_channel=recommended_channel,
        channel_reason=channel_reason,
        human_handoff=handoff_info["human_handoff"],
        handoff_reason=handoff_info["handoff_reason"],
    )


def determine_handoff(customer: Customer) -> dict[str, Any]:
    """Check if opportunity requires human sales agent handoff."""
    if customer.insurance_history.open_sales_case:
        agent = customer.insurance_history.assigned_agent or "Existing Account Executive"
        return {
            "human_handoff": True,
            "handoff_reason": f"Active open sales case detected. Hand off to assigned agent: {agent}.",
            "assigned_agent": agent,
        }
    return {
        "human_handoff": False,
        "handoff_reason": "No open sales case. Standard digital workflow applicable.",
        "assigned_agent": None,
    }

