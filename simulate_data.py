"""
simulate_data.py
================
MFA Effectiveness Study — Synthetic Data Generator
MSc Cyber Security, University of the West of England 2025/26

Generates reproducible synthetic evaluation data based on parameters derived
from peer-reviewed literature. See README.md for full citation list.

HOW TO RUN (Windows Command Prompt):
  pip install matplotlib pandas numpy
  python simulate_data.py

Outputs: data/aitm_results.csv, data/push_bombing_results.csv,
         data/survey_summary.csv
"""

import random, csv, os, json
random.seed(42)   # Fixed seed — every run produces identical output

# ─── Literature-derived simulation parameters ─────────────────────────────────
#
# AiTM success rates
#   SMS OTP  0.90  Ulqinaku et al. (2021) — high susceptibility; relay within OTP window
#   TOTP     0.80  Ulqinaku et al. (2021) — 30-second window creates timing constraint
#   Push     0.85  Microsoft Threat Intelligence (2024) — no timing constraint on relay
#   NM Push  0.70  CISA (2022) — number matching adds friction but not origin binding
#   FIDO2    0.00  Lyastani et al. (2020) — origin binding categorically blocks AiTM
#
# Push bombing approval rates
#   Basic Push     0.40  Derived from Käfer & Trefz (2024) — sustained 20-notification campaign
#   NM Push        0.20  Reduced by cognitive barrier of number entry step
#
# ─────────────────────────────────────────────────────────────────────────────

AITM_PARAMS = {
    'SMS OTP':           {'rate': 0.90, 'ttc_min': 45,  'ttc_max': 92,  'replay': True},
    'TOTP':              {'rate': 0.80, 'ttc_min': 28,  'ttc_max': 74,  'replay': True},
    'Basic Push':        {'rate': 0.85, 'ttc_min': 18,  'ttc_max': 62,  'replay': True},
    'Number-Match Push': {'rate': 0.70, 'ttc_min': 38,  'ttc_max': 118, 'replay': True},
    'FIDO2/WebAuthn':    {'rate': 0.00, 'ttc_min': 0,   'ttc_max': 0,   'replay': False},
}

BOMB_PARAMS = {
    'Basic Push':         {'approval_rate': 0.40, 'notif_min': 3,  'notif_max': 12},
    'Number-Match Push':  {'approval_rate': 0.20, 'notif_min': 9,  'notif_max': 18},
}

# Placeholder survey summaries aligned with the live Google Form.
# Replace with real Google Forms CSV results after data collection.
SURVEY_DATA = {
    # Q1 — Technology skills (n=50)
    'experience': {
        'Basic apps only': 10,
        'Everyday technology': 18,
        'Can solve some problems': 12,
        'Helps others': 6,
        'Works in IT/cybersecurity': 4,
    },

    # Q2 — MFA methods used (n=50, multiple select so totals > 50)
    'mfa_used': {
        'SMS': 38,
        'Authenticator app': 22,
        'Login approval': 28,
        'Passkey/security key': 6,
        'Other': 3,
        'None': 5,
    },

    # Q3 — Perceived security (mean, 1-4 scale)
    'perceived_security': {
        'SMS': 2.9,
        'Authenticator app': 3.2,
        'Login approval': 2.8,
        'Passkey/security key': 3.5,
    },

    # Q4 — Perceived ease of use (mean, 1-4 scale)
    'perceived_convenience': {
        'SMS': 3.6,
        'Authenticator app': 2.8,
        'Login approval': 3.5,
        'Passkey/security key': 2.4,
    },

    # Q5 — Response to unsolicited push (n=50)
    'push_behavior': {
        'Reject immediately': 17,
        'Approve (think genuine)': 12,
        'Approve to stop alerts': 8,
        'Contact IT/provider': 7,
        'Not sure': 4,
        'Never happened': 2,
    },

    # Q6 — Ever received unsolicited login prompt (n=50)
    'phishing_experience': {'Yes': 21, 'No': 26, 'Not sure': 3},

    # Q7 — Action taken if Yes (counts among those who experienced it)
    'push_action_taken': {
        'Rejected': 10,
        'Approved': 4,
        'Ignored': 3,
        'Contacted support': 2,
        'Changed password': 1,
        "Don't remember": 1,
    },

    # Q8 — Reason for MFA method choice (n=50)
    'mfa_choice_reason': {
        'Required by organisation': 22,
        'Already set up': 16,
        'Chose it myself': 6,
        'Easiest option': 4,
        'Set up by others': 2,
    },

    # Q9 — How often MFA slows login (n=50)
    'mfa_frustration': {
        'Never': 8,
        'Rarely': 15,
        'Sometimes': 18,
        'Often': 7,
        'Always': 2,
    },

    # Q10 — Awareness of AiTM-style bypass (n=50)
    'aitm_awareness': {
        'Understands how it works': 7,
        'Heard of it': 18,
        'Had not heard of it': 20,
        'Not sure': 5,
    },
}


def simulate_aitm():
    """Simulate AiTM phishing attack — 10 trials per MFA factor."""
    rows = []
    summary_rows = []
    print('\n=== AiTM PHISHING SIMULATION (10 trials per factor) ===')

    for factor, p in AITM_PARAMS.items():
        successes = 0
        ttcs = []

        for trial in range(1, 11):
            success = random.random() < p['rate']
            ttc = None
            if success:
                ttc = round(random.uniform(p['ttc_min'], p['ttc_max']), 1)
                successes += 1
                ttcs.append(ttc)
            rows.append({
                'Factor': factor,
                'Trial': trial,
                'Success': 'YES' if success else 'NO',
                'TTC_seconds': ttc if ttc is not None else 'N/A',
                'Token_Replay_Viable': 'YES' if (success and p['replay']) else 'NO',
            })

        mean_ttc = round(sum(ttcs) / len(ttcs), 1) if ttcs else 'N/A'
        summary_rows.append({
            'Factor': factor,
            'Successes': successes,
            'Success_Rate': f'{successes}/10',
            'Mean_TTC_seconds': mean_ttc,
            'Token_Replay_Viable': 'YES' if (successes > 0 and p['replay']) else 'NO',
        })
        print(f'  {factor:<22}  {successes}/10 succeeded  |  Mean TTC: {mean_ttc}s')

    return rows, summary_rows


def simulate_push_bombing():
    """Simulate push bombing — 5 sessions of 20 notifications per push factor."""
    rows = []
    summary_rows = []
    print('\n=== PUSH BOMBING SIMULATION (5 sessions, 20 notifications each) ===')

    for factor, p in BOMB_PARAMS.items():
        approved_count = 0
        notifs_to_approval = []

        for session in range(1, 6):
            approved = random.random() < p['approval_rate']
            notifs = random.randint(p['notif_min'], p['notif_max']) if approved else 20
            if approved:
                approved_count += 1
                notifs_to_approval.append(notifs)
            rows.append({
                'Factor': factor,
                'Session': session,
                'Notifications_Sent': 20,
                'Outcome': 'APPROVED' if approved else 'DENIED',
                'Notifications_Before_Approval': notifs if approved else 'N/A',
            })

        mean_notif = round(sum(notifs_to_approval) / len(notifs_to_approval), 1) \
                     if notifs_to_approval else 'N/A'
        summary_rows.append({
            'Factor': factor,
            'Sessions_Approved': approved_count,
            'Approval_Rate': f'{approved_count}/5',
            'Mean_Notifications_Before_Approval': mean_notif,
        })
        print(f'  {factor:<22}  {approved_count}/5 sessions approved  |  Mean notifs: {mean_notif}')

    return rows, summary_rows


def write_csv(filename, rows):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def write_survey_csv():
    """Write survey summary to CSV for chart generation."""
    rows = []
    for section, data in SURVEY_DATA.items():
        for category, value in data.items():
            rows.append({'Section': section, 'Category': category, 'Value': value})
    write_csv('data/survey_summary.csv', rows)

    # Also save as JSON for easy import
    with open('data/survey_summary.json', 'w') as f:
        json.dump(SURVEY_DATA, f, indent=2)


if __name__ == '__main__':
    print('MFA Effectiveness Study — Synthetic Data Generator')
    print('Seed: 42  |  Results are fully reproducible\n')

    aitm_raw, aitm_summary = simulate_aitm()
    bomb_raw, bomb_summary = simulate_push_bombing()

    print('\n=== SURVEY DATA (n=50, placeholder until real responses collected) ===')
    print('  AiTM awareness: Had not heard = 20/50 | Heard of it = 18/50 | Understands = 7/50')
    print('  Push behavior susceptible: 12+8 = 20/50 (40%) would approve unsolicited push')
    print('  SMS perceived security: 2.9/4  |  Passkey perceived security: 3.5/4')

    # Save all data
    write_csv('data/aitm_raw.csv', aitm_raw)
    write_csv('data/aitm_summary.csv', aitm_summary)
    write_csv('data/push_bombing_raw.csv', bomb_raw)
    write_csv('data/push_bombing_summary.csv', bomb_summary)
    write_survey_csv()

    print('\n[OK] Data written to data/ folder')
    print('     Run: python generate_charts.py  to produce paper figures')
