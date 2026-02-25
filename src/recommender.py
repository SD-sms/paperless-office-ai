
from typing import List, Dict

def generate_actions(duplex_rate: float, color_rate: float, top_depts_text: str) -> List[str]:
    actions = []
    if duplex_rate < 70:
        actions.append("Set **duplex (double-sided) printing as the default** on all queues; enforce via group policy.")
    else:
        actions.append("Maintain duplex default; audit exceptions monthly.")
    if color_rate > 15:
        actions.append("Restrict color printing to whitelisted users/queues; enable cost prompts before color jobs.")
    else:
        actions.append("Keep color access limited; communicate policy during onboarding.")
    actions.append("Adopt **digital signatures (e-sign)** for approvals instead of printing forms.")
    actions.append("Migrate repetitive forms to **fillable PDFs / web forms** (admissions, leave, reimbursements).")
    actions.append("Enable **print quotas** per department; review top 5 departments: " + top_depts_text.replace("\n","; "))
    actions.append("Apply **margin & font optimization** (e.g., 0.5-inch margins, Ecofont) in templates to reduce pages 5–10%.")
    actions.append("Set **auto-delete** of uncollected print jobs after 30 minutes (pull printing).")
    return actions
