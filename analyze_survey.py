"""
analyze_survey.py
=================
Reads the Google Forms CSV export and writes data/survey_summary.json
for generate_charts.py.

Usage:
  python analyze_survey.py
  python generate_charts.py
"""

import csv
import json
import os
import re
from collections import Counter

CSV_PATH = "Multi-Factor Authentication (MFA) User Survey.csv"
OUT_JSON = "data/survey_summary.csv"
OUT_SUMMARY = "data/survey_summary.json"


def find_col(headers, *keywords):
    for h in headers:
        low = h.lower()
        if all(k.lower() in low for k in keywords):
            return h
    return None


def find_grid_cols(headers, keyword):
    cols = []
    for h in headers:
        if keyword.lower() in h.lower() and "[" in h:
            label = h[h.rfind("[") + 1 : h.rfind("]")].strip()
            cols.append((label, h))
    return cols


def split_multi(value):
    if value is None or str(value).strip() == "" or str(value).lower() == "nan":
        return []
    return [p.strip() for p in str(value).split(";") if p.strip()]


def short_method(label):
    low = label.lower()
    if "sms" in low or "text message" in low:
        return "SMS"
    if "authenticator" in low:
        return "Authenticator app"
    if "approval" in low or "push" in low or "notification" in low:
        return "Login approval"
    if "passkey" in low or "security key" in low:
        return "Passkey/security key"
    if "other" in low:
        return "Other"
    if "not used" in low or "none" in low:
        return "None"
    return label


def short_tech(label):
    mapping = {
        "I only use basic apps and websites": "Basic apps only",
        "I am comfortable using everyday technology": "Everyday technology",
        "I can solve some technical problems myself": "Can solve some problems",
        "I often help others with technology": "Helps others",
        "I work in IT or cybersecurity": "Works in IT/cybersecurity",
    }
    return mapping.get(label, label)


def short_push(label):
    mapping = {
        "Reject it immediately.": "Reject immediately",
        "Approve it because I think it is genuine.": "Approve (think genuine)",
        "Approve it to stop the notifications.": "Approve to stop alerts",
        "Contact IT support or the service provider.": "Contact IT/provider",
        "I'm not sure.": "Not sure",
        "This has never happened to me.": "Never happened",
    }
    return mapping.get(label, label)


def short_action(label):
    mapping = {
        "Rejected the request.": "Rejected",
        "Approved the request.": "Approved",
        "Ignored it.": "Ignored",
        "Contacted IT or customer support.": "Contacted support",
        "Changed my password.": "Changed password",
        "I don't remember.": "Don't remember",
    }
    return mapping.get(label, label)


def short_reason(label):
    mapping = {
        "It is required by my school, workplace, or organisation.": "Required by organisation",
        "It was already set up when I created my account.": "Already set up",
        "I chose it myself.": "Chose it myself",
        "It was the easiest option.": "Easiest option",
        "Someone else set it up for me.": "Set up by others",
    }
    return mapping.get(label, label)


def short_awareness(label):
    mapping = {
        "Yes, I understand how it works.": "Understands how it works",
        "I have heard of it but do not know much about it.": "Heard of it",
        "No, I had not heard of it.": "Had not heard of it",
        "I'm not sure.": "Not sure",
    }
    return mapping.get(label, label)


def mean(nums):
    nums = [float(x) for x in nums if x not in (None, "", "nan")]
    return round(sum(nums) / len(nums), 2) if nums else None


def main():
    if not os.path.exists(CSV_PATH):
        raise SystemExit(f"[ERROR] CSV not found: {CSV_PATH}")

    with open(CSV_PATH, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    if not rows:
        raise SystemExit("[ERROR] CSV has no responses.")

    headers = list(rows[0].keys())
    n = len(rows)
    print(f"Loaded {n} responses from CSV")

    consent_col = find_col(headers, "agree to participate")
    tech_col = find_col(headers, "technology skills")
    mfa_col = find_col(headers, "have you used")
    push_col = find_col(headers, "login approval request")
    ever_col = find_col(headers, "ever received")
    action_col = find_col(headers, "what did you do")
    reason_col = find_col(headers, "why do you mainly")
    slow_col = find_col(headers, "slow you down")
    aware_col = find_col(headers, "fake websites")

    security_cols = find_grid_cols(headers, "how secure")
    ease_cols = find_grid_cols(headers, "how easy")

    # Keep only consented / completed responses
    consented = []
    for r in rows:
        ans = (r.get(consent_col) or "")
        if "yes" in ans.lower():
            consented.append(r)
    if not consented:
        consented = rows
    n = len(consented)
    print(f"Using {n} consented responses")

    experience = Counter(short_tech(r[tech_col]) for r in consented if r.get(tech_col))

    mfa_used = Counter()
    for r in consented:
        for item in split_multi(r.get(mfa_col)):
            mfa_used[short_method(item)] += 1

    perceived_security = {}
    for label, col in security_cols:
        vals = [r[col] for r in consented if r.get(col) not in (None, "")]
        perceived_security[short_method(label)] = mean(vals)

    perceived_convenience = {}
    for label, col in ease_cols:
        vals = [r[col] for r in consented if r.get(col) not in (None, "")]
        perceived_convenience[short_method(label)] = mean(vals)

    push_behavior = Counter(short_push(r[push_col]) for r in consented if r.get(push_col))
    phishing_experience = Counter(r[ever_col] for r in consented if r.get(ever_col))

    push_action_taken = Counter()
    for r in consented:
        for item in split_multi(r.get(action_col)):
            push_action_taken[short_action(item)] += 1

    mfa_choice_reason = Counter(short_reason(r[reason_col]) for r in consented if r.get(reason_col))

    mfa_frustration = Counter()
    for r in consented:
        v = r.get(slow_col)
        if v not in (None, ""):
            mfa_frustration[v] += 1

    aitm_awareness = Counter(short_awareness(r[aware_col]) for r in consented if r.get(aware_col))

    summary = {
        "n": n,
        "experience": dict(experience),
        "mfa_used": dict(mfa_used),
        "perceived_security": perceived_security,
        "perceived_convenience": perceived_convenience,
        "push_behavior": dict(push_behavior),
        "phishing_experience": dict(phishing_experience),
        "push_action_taken": dict(push_action_taken),
        "mfa_choice_reason": dict(mfa_choice_reason),
        "mfa_frustration": dict(mfa_frustration),
        "aitm_awareness": dict(aitm_awareness),
        "notes": [],
    }

    if not mfa_frustration:
        summary["notes"].append(
            "Q9 (how often MFA slows login) has no answers in this CSV — "
            "likely added after these responses were collected."
        )

    os.makedirs("data", exist_ok=True)
    with open(OUT_SUMMARY, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    # Flat CSV for reference
    flat = []
    for section, data in summary.items():
        if section in ("n", "notes"):
            continue
        if isinstance(data, dict):
            for category, value in data.items():
                flat.append({"Section": section, "Category": category, "Value": value})
    with open(OUT_JSON, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Section", "Category", "Value"])
        writer.writeheader()
        writer.writerows(flat)

    print(f"[OK] Wrote {OUT_SUMMARY}")
    print(f"[OK] Wrote {OUT_JSON}")
    print(json.dumps(summary, indent=2))
    if summary["notes"]:
        print("\nNOTES:")
        for note in summary["notes"]:
            print(" -", note)


if __name__ == "__main__":
    main()
