"""Deployment seed data — Hunter Region LGAs, planning status.

Doctrine §11: rollout starts in the Hunter / Newcastle / Lake Macquarie
area. Every LGA is seeded as status "planned" with ZERO deployed: no
sphere and no hand units are claimed as deployed anywhere. The deployment
lock (1 UNI-SPHERE + 10 hand units per LGA) is enforced by
app.services.deployment.model — this seed only states intent.
"""

HUNTER_LGAS: list[dict] = [
    {"lga_name": "Newcastle", "region": "Hunter"},
    {"lga_name": "Lake Macquarie", "region": "Hunter"},
    {"lga_name": "Maitland", "region": "Hunter"},
    {"lga_name": "Cessnock", "region": "Hunter"},
    {"lga_name": "Singleton", "region": "Hunter"},
    {"lga_name": "Muswellbrook", "region": "Hunter"},
]
