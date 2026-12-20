"""UNI-FORCE threat catalogue — grounded in verifiable public sources.

Prototype. No pilot, no customer, no deployment, no certification.

First threat: phishing / business email compromise is PROPOSED as the
first threat to prove. Matt decides which single threat is proven first;
nothing here claims that decision has been made.

Sources (checked 20 Dec 2026):
- ACSC Small Business Cyber Security Guide (scam messages, phishing,
  business email compromise, malicious software; MFA, updates, backups):
  https://www.westpac.com.au/content/dam/public/wbc/documents/pdf/security/wbc_small-business-cybersecurity-guide.pdf
- ACSC, "Protecting against business email compromise":
  https://www.cyber.gov.au/publication/protecting-against-business-email-compromise
- Bunnings data breach notice (identified 9 Dec 2026; about 70,000
  customer and supplier records; names, email addresses and some phone
  numbers; no passwords, dates of birth, credit card details or
  transaction information; second incident disclosed 14 Dec 2026 on
  e-commerce order platforms, count not disclosed):
  https://www.bunnings.com.au/media-centre/media-releases/2026/notice-regarding-bunnings-data-breach
- Yotpo breach and Kidstuff (Yotpo learned of the claims 10 Dec 2026,
  access contained 14 Dec 2026; Kidstuff customers told 18 Dec 2026
  their details may have been exposed; names and email addresses;
  numbers not stated):
  https://www.axiumcyber.com.au/news/yotpo-reviews-loyalty-platform-breach
- IronSights Australian data breach tracker, December 2026 entries:
  https://ironsights.com.au/australian-data-breach-tracker/2026

Grounding gaps (what could NOT be verified — written here, not invented):
- Bunnings was a vulnerability in Bunnings' own account systems, not a
  third-party breach. It is cited under the supply-chain threat only as
  the pattern of customer data exposed through a connected system; the
  "third-party" label applies to Kidstuff via Yotpo.
- Kidstuff: the number of affected customers was not disclosed, and the
  specific data fields for Kidstuff customers were not confirmed beyond
  contact details (names, email addresses).
- Bunnings second incident (14 Dec 2026): the number of affected
  customers was not disclosed.
- No victim counts or dollar losses are claimed for any threat in this
  catalogue. Severity ratings are the engine's own judgement for
  prioritising small-business defence, not ACSC figures.
- The attacker, method details and duration of the Bunnings and Yotpo
  incidents were not disclosed by the organisations; none are stated here.
"""

from __future__ import annotations

from dataclasses import dataclass

FIRST_THREAT_ID = "phishing-bec"

SEVERITY_RANK = {"low": 1, "medium": 2, "high": 3, "critical": 4}


@dataclass(frozen=True)
class Indicator:
    """One observable sign of a threat, with a weight for scoring (1-10)."""

    id: str
    label: str
    weight: int


@dataclass(frozen=True)
class PlaybookStep:
    """One step of a threat's defence playbook."""

    step: str
    detail: str


@dataclass(frozen=True)
class Playbook:
    """The defence playbook for one threat."""

    title: str
    steps: tuple[PlaybookStep, ...]


@dataclass(frozen=True)
class Threat:
    """One threat in the UNI-FORCE catalogue."""

    id: str
    name: str
    category: str
    severity: str  # low | medium | high | critical
    summary: str
    how_it_works: str
    targets: tuple[str, ...]
    warning_signs: tuple[str, ...]
    indicators: tuple[Indicator, ...]
    playbook: Playbook
    first_threat_proposed: bool = False

    @property
    def total_indicator_weight(self) -> int:
        """Sum of all indicator weights for this threat."""
        return sum(ind.weight for ind in self.indicators)

    def to_summary_dict(self) -> dict:
        """The short form returned by GET /uniforce/threats."""
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "severity": self.severity,
            "summary": self.summary,
            "targets": list(self.targets),
            "warning_signs": list(self.warning_signs),
        }

    def to_dict(self) -> dict:
        """The full form returned by GET /uniforce/threats/{threat_id}."""
        data = self.to_summary_dict()
        data["how_it_works"] = self.how_it_works
        data["indicators"] = [
            {"id": ind.id, "label": ind.label, "weight": ind.weight}
            for ind in self.indicators
        ]
        data["playbook"] = {
            "title": self.playbook.title,
            "steps": [
                {"step": s.step, "detail": s.detail} for s in self.playbook.steps
            ],
        }
        data["first_threat_proposed"] = self.first_threat_proposed
        return data


THREATS: tuple[Threat, ...] = (
    Threat(
        id="phishing-bec",
        name="Phishing / business email compromise",
        category="Email and messaging",
        severity="high",
        summary=(
            "Fake emails, texts or messages that pretend to be someone you "
            "trust — a supplier, a boss, a bank — to trick staff into "
            "clicking a link, handing over a password, or sending money to "
            "the wrong account. The ACSC names phishing and business email "
            "compromise among the leading threats to Australian small "
            "businesses."
        ),
        how_it_works=(
            "A criminal sends a message that looks like it came from a "
            "supplier, a manager or a known service. It asks for something "
            "urgent: pay an invoice, change bank details, or log in through "
            "a link. The link opens a fake login page that steals the "
            "password, or the reply goes to the criminal, who then watches "
            "real invoices go past and swaps in their own bank details."
        ),
        targets=("Small businesses", "Councils", "Suppliers and tradies"),
        warning_signs=(
            "An urgent or overdue payment request you were not expecting",
            "A supplier's bank details have suddenly changed",
            "The sender's email address is almost right but not quite",
            "A link to log in that does not go to the real website",
            "Pressure to act fast and keep it quiet",
        ),
        indicators=(
            Indicator("ph-urgent-payment", "Urgent or overdue payment request", 9),
            Indicator("ph-domain-mismatch", "Sender address looks almost right but is not", 9),
            Indicator("ph-bank-details-change", "Supplier bank details have changed", 10),
            Indicator("ph-fake-login-link", "Link to a login page that is not the real site", 8),
            Indicator("ph-unexpected-attachment", "Unexpected attachment, often an invoice or document", 6),
            Indicator("ph-secrecy-pressure", "Pressure to act quickly and keep it quiet", 5),
        ),
        playbook=Playbook(
            title="Phishing / business email compromise playbook",
            steps=(
                PlaybookStep(
                    "Stop and check",
                    "Do not click, reply or pay. Check the sender's full "
                    "email address against a previous real email.",
                ),
                PlaybookStep(
                    "Verify out of band",
                    "Ring the supplier or manager on a phone number you "
                    "already have — never the number in the suspicious "
                    "message — before paying or changing bank details.",
                ),
                PlaybookStep(
                    "Change passwords and turn on MFA",
                    "If anyone clicked or logged in, change that password "
                    "at once and turn on multi-factor authentication.",
                ),
                PlaybookStep(
                    "Tell the bank and report it",
                    "If money went out, ring the bank immediately, then "
                    "report the incident to the ACSC at cyber.gov.au and "
                    "to Scamwatch.",
                ),
            ),
        ),
        first_threat_proposed=True,
    ),
    Threat(
        id="ransomware",
        name="Ransomware",
        category="Malware",
        severity="critical",
        summary=(
            "Malicious software that locks your files or your whole "
            "computer and demands payment to unlock them. The ACSC lists "
            "malicious software, including ransomware, as a core threat to "
            "small businesses, and its first advice is backups and updates."
        ),
        how_it_works=(
            "It usually arrives through a phishing email attachment, a fake "
            "download, or an unpatched internet-facing service. Once it "
            "runs, it encrypts files so they cannot be opened, and leaves a "
            "note demanding payment. Paying does not guarantee the files "
            "come back."
        ),
        targets=("Small businesses", "Councils", "Any business holding customer records"),
        warning_signs=(
            "Files that will not open, or have strange new extensions",
            "A ransom note on screen demanding payment",
            "Computers or systems locked all at once",
            "Backups that are missing or also encrypted",
        ),
        indicators=(
            Indicator("rw-files-encrypted", "Files will not open or have strange new extensions", 10),
            Indicator("rw-ransom-note", "A ransom note demanding payment is on screen", 10),
            Indicator("rw-systems-locked", "Systems or computers locked all at once", 9),
            Indicator("rw-backups-affected", "Backups are missing or also encrypted", 7),
        ),
        playbook=Playbook(
            title="Ransomware playbook",
            steps=(
                PlaybookStep(
                    "Isolate the machine",
                    "Disconnect the affected computer from the network and "
                    "turn off Wi-Fi so the infection cannot spread.",
                ),
                PlaybookStep(
                    "Do not pay",
                    "Do not pay the ransom. Payment does not guarantee "
                    "recovery and marks the business as willing to pay.",
                ),
                PlaybookStep(
                    "Restore from a clean backup",
                    "Restore files from an offline backup that was made "
                    "before the infection, after the machine is cleaned.",
                ),
                PlaybookStep(
                    "Report it",
                    "Report the incident to the ACSC at cyber.gov.au and "
                    "tell affected customers what happened, plainly.",
                ),
            ),
        ),
    ),
    Threat(
        id="third-party-breach",
        name="Third-party / supply-chain breach",
        category="Supply chain",
        severity="high",
        summary=(
            "Your customers' details are exposed because a supplier or "
            "service you use was breached. In December 2026 Kidstuff "
            "customers were told their details may have been exposed in the "
            "breach at Yotpo, a reviews and loyalty platform, and Bunnings "
            "reported about 70,000 customer and supplier records accessed "
            "through a vulnerability in its own account systems."
        ),
        how_it_works=(
            "A business hands customer names, emails and order details to a "
            "supplier — a reviews platform, a booking system, a delivery "
            "service. If that supplier is breached, the data goes with it, "
            "even though the small business itself was never attacked. The "
            "exposed details are then used for phishing and scams."
        ),
        targets=("Retailers", "Online stores", "Any business using a third-party platform"),
        warning_signs=(
            "A supplier tells you they have had a breach",
            "Customers report scam emails using details only you hold",
            "A supplier goes quiet or will not answer questions",
            "Your business is named in a breach notice",
        ),
        indicators=(
            Indicator("tp-supplier-breach-notice", "A supplier has told you they had a breach", 9),
            Indicator("tp-customer-data-exposed", "Customer details you hold are turning up in scams", 9),
            Indicator("tp-supplier-silence", "A supplier has gone quiet about a security question", 6),
            Indicator("tp-unusual-supplier-contact", "Unusual contact claiming to be from a supplier", 7),
        ),
        playbook=Playbook(
            title="Third-party / supply-chain breach playbook",
            steps=(
                PlaybookStep(
                    "Ask the supplier in writing",
                    "Ask what data was exposed, when, and what they have "
                    "done about it. Keep their answer.",
                ),
                PlaybookStep(
                    "Tell affected customers plainly",
                    "Tell customers what was exposed and what to watch "
                    "for. Do not downplay it.",
                ),
                PlaybookStep(
                    "Warn customers about follow-on scams",
                    "Tell customers to expect phishing using their exposed "
                    "details, and to check any message that asks for money "
                    "or passwords.",
                ),
                PlaybookStep(
                    "Review the supplier",
                    "Check what data the supplier holds, whether the "
                    "contract covers breaches, and whether you still need "
                    "them to hold it.",
                ),
            ),
        ),
    ),
    Threat(
        id="credential-stuffing",
        name="Credential stuffing and password reuse",
        category="Accounts and passwords",
        severity="high",
        summary=(
            "Criminals take passwords leaked in one breach and try them on "
            "other accounts. If staff reuse the same password for email, "
            "banking and suppliers, one leak opens everything. The ACSC's "
            "advice is strong unique passwords or passkeys, plus "
            "multi-factor authentication."
        ),
        how_it_works=(
            "Passwords stolen in breaches are sold or shared. Automated "
            "tools try those email-and-password pairs against many sites at "
            "once. Where the same password was reused, the login works, and "
            "the criminal is inside the email, the bank portal or the "
            "supplier account without any phishing at all."
        ),
        targets=("Small businesses", "Councils", "Staff with shared or reused passwords"),
        warning_signs=(
            "Many failed logins in a short time",
            "Logins from places or devices you do not recognise",
            "Accounts locking out for no clear reason",
            "Staff using the same password in more than one place",
        ),
        indicators=(
            Indicator("cs-many-failed-logins", "Many failed logins in a short time", 9),
            Indicator("cs-logins-new-locations", "Logins from unfamiliar places or devices", 8),
            Indicator("cs-password-reuse", "The same password is used on more than one account", 8),
            Indicator("cs-account-lockouts", "Accounts locking out for no clear reason", 6),
        ),
        playbook=Playbook(
            title="Credential stuffing playbook",
            steps=(
                PlaybookStep(
                    "Force password resets",
                    "Reset passwords on every affected account, starting "
                    "with email and banking.",
                ),
                PlaybookStep(
                    "Turn on MFA everywhere",
                    "Turn on multi-factor authentication on email, finance "
                    "and remote access. It stops a stolen password working "
                    "on its own.",
                ),
                PlaybookStep(
                    "Stop reusing passwords",
                    "Give every account its own password, or use passkeys "
                    "where the service offers them.",
                ),
                PlaybookStep(
                    "Check what was accessed",
                    "Look at sent mail, forwarding rules and recent "
                    "activity on each account for signs of misuse.",
                ),
            ),
        ),
    ),
    Threat(
        id="invoice-fraud",
        name="Invoice / payment fraud",
        category="Payments",
        severity="high",
        summary=(
            "A fake or altered invoice tricks a business into paying a "
            "criminal instead of the real supplier. The ACSC describes "
            "invoice fraud as a common business email compromise scam: a "
            "vendor's email is compromised and legitimate invoices are used "
            "to redirect payment."
        ),
        how_it_works=(
            "A criminal gets into a supplier's email, or pretends to be the "
            "supplier, and sends an invoice that looks genuine but carries "
            "the criminal's bank details — or sends a short note saying the "
            "bank details have changed. The business pays the real amount "
            "to the wrong account."
        ),
        targets=("Small businesses", "Councils", "Anyone paying supplier invoices"),
        warning_signs=(
            "New bank details on an invoice, or in a separate email",
            "The invoice amount or due date has changed",
            "Urgent pressure to pay right now",
            "The supplier's email address is slightly different",
        ),
        indicators=(
            Indicator("if-new-bank-details", "New bank details on an invoice or in a follow-up email", 10),
            Indicator("if-invoice-amount-changed", "The invoice amount or due date has changed", 8),
            Indicator("if-urgent-payment-pressure", "Urgent pressure to pay immediately", 8),
            Indicator("if-supplier-email-changed", "The supplier's email address is slightly different", 7),
        ),
        playbook=Playbook(
            title="Invoice / payment fraud playbook",
            steps=(
                PlaybookStep(
                    "Do not pay yet",
                    "Hold the payment until the details are verified.",
                ),
                PlaybookStep(
                    "Ring the supplier on a known number",
                    "Confirm the bank details by phone, using a number you "
                    "already have — not one from the invoice or email.",
                ),
                PlaybookStep(
                    "Ring the bank if money went out",
                    "If the payment already went to the wrong account, ring "
                    "the bank at once and ask about recalling it.",
                ),
                PlaybookStep(
                    "Report it",
                    "Report the fraud to the ACSC at cyber.gov.au and to "
                    "Scamwatch, and keep the invoice and emails.",
                ),
            ),
        ),
    ),
    Threat(
        id="fake-update-malware",
        name="Malicious software via fake updates",
        category="Malware",
        severity="medium",
        summary=(
            "Pop-ups and ads that pretend to be a software update, a "
            "security warning or a needed download, and install malicious "
            "software instead. The ACSC warns that scam messages arrive by "
            "email, text, phone and social media, and that malicious "
            "software is a core small-business threat."
        ),
        how_it_works=(
            "A staff member sees a warning that their software is out of "
            "date, or a download they need. The button installs malicious "
            "software that can steal passwords, watch keystrokes, or open "
            "the door to ransomware."
        ),
        targets=("Small businesses", "Councils", "Staff browsing or downloading at work"),
        warning_signs=(
            "A pop-up insisting on an update right now",
            "A download from a site you do not recognise",
            "A browser warning about the site",
            "New toolbars or programs nobody installed",
        ),
        indicators=(
            Indicator("fu-pop-up-update", "A pop-up insisting on an urgent update", 8),
            Indicator("fu-unknown-installer", "A download or installer from an unfamiliar site", 9),
            Indicator("fu-browser-warning", "The browser warns about the site", 7),
            Indicator("fu-new-toolbar", "New toolbars or programs nobody installed", 5),
        ),
        playbook=Playbook(
            title="Fake update / malicious software playbook",
            steps=(
                PlaybookStep(
                    "Do not install it",
                    "Close the pop-up. Only install updates from the "
                    "software's own updater or the official site.",
                ),
                PlaybookStep(
                    "Run a scan",
                    "If anything was installed, run the device's security "
                    "software and remove what it finds.",
                ),
                PlaybookStep(
                    "Change passwords",
                    "If the software may have run, change passwords, "
                    "starting with email and banking.",
                ),
                PlaybookStep(
                    "Turn on automatic updates",
                    "Turn on automatic updates so staff are not prompted "
                    "by fake ones.",
                ),
            ),
        ),
    ),
    Threat(
        id="unpatched-exposed-services",
        name="Unpatched internet-exposed services",
        category="Network and systems",
        severity="high",
        summary=(
            "A service left open to the internet — remote access, a "
            "router, a camera system, a website — that has not been patched "
            "or still uses a default password. Criminals scan the internet "
            "for these constantly. The ACSC's small-business advice is to "
            "update software and turn on automatic updates."
        ),
        how_it_works=(
            "Automated scanners find services facing the internet, then try "
            "known flaws and default passwords. A service that was safe when "
            "it was installed becomes a way in once a flaw is published and "
            "no patch is applied."
        ),
        targets=("Small businesses", "Councils", "Any site with remote access or smart devices"),
        warning_signs=(
            "A service open to the internet that has not been updated",
            "Remote access with no multi-factor authentication",
            "Patches that have been put off for months",
            "Devices still using a default password",
        ),
        indicators=(
            Indicator("ue-public-service-old", "An internet-facing service that has not been updated", 9),
            Indicator("ue-remote-access-open", "Remote access open with no multi-factor authentication", 9),
            Indicator("ue-missing-patches", "Patches put off for months", 8),
            Indicator("ue-default-password", "A device still using a default password", 8),
        ),
        playbook=Playbook(
            title="Unpatched internet-exposed services playbook",
            steps=(
                PlaybookStep(
                    "Patch now",
                    "Apply the missing updates to the exposed service at "
                    "once, starting with the ones facing the internet.",
                ),
                PlaybookStep(
                    "Change default passwords",
                    "Replace every default password with a strong unique "
                    "one.",
                ),
                PlaybookStep(
                    "Add MFA to remote access",
                    "Turn on multi-factor authentication on remote access "
                    "and any admin login.",
                ),
                PlaybookStep(
                    "Close what is not needed",
                    "Turn off or firewall any internet-facing service the "
                    "business does not actually use.",
                ),
            ),
        ),
    ),
)

_THREATS_BY_ID: dict[str, Threat] = {t.id: t for t in THREATS}

# Every indicator id in the catalogue, for fast lookup. Unknown ids are
# ignored by the engine (not an error).
_INDICATOR_TO_THREAT: dict[str, Threat] = {
    ind.id: threat for threat in THREATS for ind in threat.indicators
}


def get_threat(threat_id: str) -> Threat | None:
    """Return the threat with this id, or None if there is no such threat."""
    return _THREATS_BY_ID.get(threat_id)


def get_threat_for_indicator(indicator_id: str) -> Threat | None:
    """Return the threat an indicator belongs to, or None if unknown."""
    return _INDICATOR_TO_THREAT.get(indicator_id)


def list_threats() -> list[Threat]:
    """Return the catalogue in its fixed order."""
    return list(THREATS)


def first_threat_proposed() -> Threat:
    """The single threat proposed as the first to prove (Matt decides)."""
    return _THREATS_BY_ID[FIRST_THREAT_ID]
