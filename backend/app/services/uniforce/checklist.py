"""UNI-FORCE defence posture checklist.

The checklist is the per-site defence posture: a fixed set of controls
drawn from the ACSC Small Business Cyber Security Guide (turn on
multi-factor authentication, update software, back up information, use
strong passwords and passkeys, verify payment changes, block untrusted
macros). Scoring is a transparent weighted sum — no ML, no randomness:

    score = round(100 * completed_weight / total_weight)

Prototype. No pilot, no customer, no deployment, no certification.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ChecklistItem:
    """One posture control: id, plain-English label, weight, guidance."""

    id: str
    label: str
    weight: int
    guidance: str


CHECKLIST: tuple[ChecklistItem, ...] = (
    ChecklistItem(
        "mfa-email",
        "Multi-factor authentication is on for business email",
        10,
        "Turn on MFA for every email account. A stolen password alone "
        "must not be enough to get in.",
    ),
    ChecklistItem(
        "mfa-finance",
        "Multi-factor authentication is on for banking and finance systems",
        10,
        "Turn on MFA for bank portals, accounting software and any system "
        "that moves money.",
    ),
    ChecklistItem(
        "auto-updates",
        "Automatic updates are on for operating systems and apps",
        9,
        "Turn on automatic updates so security fixes arrive without "
        "waiting on someone to install them.",
    ),
    ChecklistItem(
        "patch-internet-facing",
        "Internet-facing devices are patched promptly",
        8,
        "Patch routers, remote access and any service facing the internet "
        "as soon as a fix is available.",
    ),
    ChecklistItem(
        "backups-offline",
        "Backups are kept offline and restore is tested",
        10,
        "Keep a copy of critical data the attacker cannot reach, and test "
        "that it restores.",
    ),
    ChecklistItem(
        "strong-passwords",
        "Every account has its own strong password or a passkey",
        8,
        "No password is reused between accounts. Use passkeys where the "
        "service offers them.",
    ),
    ChecklistItem(
        "verify-payment-changes",
        "Bank detail changes are verified by phone before paying",
        9,
        "Ring the supplier on a number you already have before paying to "
        "new bank details. Never trust the number in the email.",
    ),
    ChecklistItem(
        "phishing-training",
        "Staff know how to spot a phishing message",
        7,
        "Staff check the sender, the link and the urgency before clicking "
        "or paying, and know who to tell.",
    ),
    ChecklistItem(
        "email-auth",
        "SPF, DKIM and DMARC are set on the business domain",
        6,
        "Publish email authentication records so criminals cannot easily "
        "send mail that looks like it came from you.",
    ),
    ChecklistItem(
        "limit-admin",
        "Staff do not browse or open email as administrators",
        7,
        "Everyday work happens on a normal account. Admin rights are used "
        "only when needed.",
    ),
    ChecklistItem(
        "limit-access",
        "Access to financial systems is limited to those who need it",
        6,
        "Only the staff who must pay or approve payments can reach the "
        "finance systems.",
    ),
    ChecklistItem(
        "incident-plan",
        "There is a written plan for what to do when attacked",
        7,
        "Write down who to ring, what to disconnect and who to report to "
        "before anything happens.",
    ),
    ChecklistItem(
        "secure-wifi",
        "Wi-Fi is secured and guests are on a separate network",
        5,
        "Use a strong Wi-Fi password and keep guest devices off the "
        "business network.",
    ),
    ChecklistItem(
        "block-macros",
        "Untrusted Office macros from the internet are blocked",
        6,
        "Block macros in documents that arrive from outside the business.",
    ),
)

_ITEMS_BY_ID: dict[str, ChecklistItem] = {item.id: item for item in CHECKLIST}

TOTAL_WEIGHT: int = sum(item.weight for item in CHECKLIST)


def get_item(item_id: str) -> ChecklistItem | None:
    """Return the checklist item with this id, or None if unknown."""
    return _ITEMS_BY_ID.get(item_id)


def list_items() -> list[ChecklistItem]:
    """Return the checklist in its fixed order."""
    return list(CHECKLIST)


def score_checklist(done_ids: set[str]) -> tuple[int, int, int]:
    """Score a set of completed item ids.

    Returns (score, completed_count, total_count). Score is
    round(100 * completed_weight / total_weight). Unknown ids are ignored.
    """
    completed_weight = sum(
        _ITEMS_BY_ID[item_id].weight for item_id in done_ids if item_id in _ITEMS_BY_ID
    )
    completed = sum(1 for item_id in done_ids if item_id in _ITEMS_BY_ID)
    score = round(100 * completed_weight / TOTAL_WEIGHT) if TOTAL_WEIGHT else 0
    return score, completed, len(CHECKLIST)
