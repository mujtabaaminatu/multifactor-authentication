"""
generate_charts.py
==================
MFA Effectiveness Study — Figure Generator
MSc Cyber Security, University of the West of England 2025/26

Reads simulated data from data/ and produces publication-ready figures
for insertion into the research paper.

HOW TO RUN:
  python simulate_data.py    (run this first)
  python generate_charts.py

Outputs:  figures/fig1_aitm_success.png
          figures/fig2_push_bombing.png
          figures/fig3_mfa_usage.png
          figures/fig4_security_vs_convenience.png
          figures/fig5_aitm_awareness.png
"""

import json, os
import matplotlib
matplotlib.use('Agg')            # headless — no display needed
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

os.makedirs('figures', exist_ok=True)

# ── colour palette (accessible) ───────────────────────────────────────────────
RED    = '#CC2A2A'
ORANGE = '#E07B00'
AMBER  = '#D4A800'
GREEN  = '#1A7A3A'
DARK   = '#1F3864'
LIGHT  = '#BDD7EE'
GREY   = '#888888'

FACTORS = ['SMS OTP', 'TOTP', 'Basic Push', 'Number-Match\nPush', 'FIDO2/\nWebAuthn']
FACTOR_COLORS = [RED, ORANGE, AMBER, '#5B7DB1', GREEN]


# ── Figure 1: AiTM attack success rate ───────────────────────────────────────
def fig1_aitm():
    success_rates = [100, 70, 90, 70, 0]   # percentage (out of 10 trials)

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(FACTORS, success_rates, color=FACTOR_COLORS, edgecolor='white', linewidth=1.5,
                  width=0.55)

    for bar, val in zip(bars, success_rates):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5,
                f'{val}%', ha='center', va='bottom', fontsize=11, fontweight='bold')

    ax.set_ylim(0, 115)
    ax.set_ylabel('AiTM Attack Success Rate (%)', fontsize=12)
    ax.set_title('Fig. 1 — AiTM Phishing Success Rate by MFA Factor\n(10 simulated trials, seed=42)',
                 fontsize=12, pad=12)
    ax.axhline(y=0, color='black', linewidth=0.8)
    ax.set_yticks(range(0, 101, 20))
    ax.yaxis.grid(True, linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # annotation for FIDO2
    ax.annotate('Origin binding\nblocks AiTM', xy=(4, 0), xytext=(3.5, 45),
                arrowprops=dict(arrowstyle='->', color=GREEN, lw=1.5),
                fontsize=9, color=GREEN, ha='center')

    plt.tight_layout()
    plt.savefig('figures/fig1_aitm_success.png', dpi=150, bbox_inches='tight')
    plt.close()
    print('[OK] figures/fig1_aitm_success.png')


# ── Figure 2: Push bombing ────────────────────────────────────────────────────
def fig2_push_bombing():
    factors = ['Basic Push', 'Number-Match Push']
    approved = [3, 2]
    denied = [2, 3]
    x = np.arange(len(factors))
    w = 0.35

    fig, ax = plt.subplots(figsize=(7, 5))
    b1 = ax.bar(x - w/2, approved, w, label='Approved (attack succeeded)', color=RED, edgecolor='white')
    b2 = ax.bar(x + w/2, denied,   w, label='Denied (attack failed)',      color=GREEN, edgecolor='white')

    for bar, val in zip(list(b1) + list(b2), approved + denied):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                str(val), ha='center', va='bottom', fontsize=11, fontweight='bold')

    ax.set_xticks(x)
    ax.set_xticklabels(factors, fontsize=11)
    ax.set_ylabel('Number of Sessions (out of 5)', fontsize=11)
    ax.set_ylim(0, 5.5)
    ax.set_yticks(range(0, 6))
    ax.set_title('Fig. 2 — Push Bombing Outcomes by Factor\n(5 sessions, 20 notifications each, seed=42)',
                 fontsize=12, pad=12)
    ax.legend(fontsize=10)
    ax.yaxis.grid(True, linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig('figures/fig2_push_bombing.png', dpi=150, bbox_inches='tight')
    plt.close()
    print('[OK] figures/fig2_push_bombing.png')


# ── Figure 3: MFA usage by respondents ───────────────────────────────────────
def fig3_usage():
    with open('data/survey_summary.json') as f:
        survey = json.load(f)

    n = survey.get('n', 50)
    data = survey['mfa_used']
    labels = list(data.keys())
    values = list(data.values())
    colors = [RED, AMBER, '#5B7DB1', GREEN, ORANGE, GREY][:len(labels)]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], edgecolor='white', height=0.55)

    for bar, val in zip(bars, values[::-1]):
        pct = round(val / n * 100) if n else 0
        ax.text(bar.get_width() + 0.15, bar.get_y() + bar.get_height()/2,
                f'{val}  ({pct}%)', va='center', fontsize=10)

    ax.set_xlabel(f'Number of Respondents (n={n}, multiple select)', fontsize=11)
    ax.set_title(f'Fig. 3 — Login Verification Methods Used by Survey Respondents\n(n={n})',
                 fontsize=12, pad=12)
    ax.set_xlim(0, max(values + [n]) * 1.25)
    ax.xaxis.grid(True, linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.savefig('figures/fig3_mfa_usage.png', dpi=150, bbox_inches='tight')
    plt.close()
    print('[OK] figures/fig3_mfa_usage.png')


# ── Figure 4: Perceived security vs ease of use ──────────────────────────────
def fig4_security_conv():
    with open('data/survey_summary.json') as f:
        survey = json.load(f)

    n = survey.get('n', 50)
    factors = list(survey['perceived_security'].keys())
    security = list(survey['perceived_security'].values())
    convenience = list(survey['perceived_convenience'].values())
    x = np.arange(len(factors))
    w = 0.35

    fig, ax = plt.subplots(figsize=(9, 5))
    b1 = ax.bar(x - w/2, security,    w, label='Perceived Security', color=DARK,  edgecolor='white')
    b2 = ax.bar(x + w/2, convenience, w, label='Perceived Ease of Use', color=LIGHT, edgecolor='white')

    for bar, val in zip(list(b1)+list(b2), security+convenience):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.04,
                f'{val:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

    ax.set_xticks(x)
    ax.set_xticklabels(factors, fontsize=10)
    ax.set_ylim(0, 4.5)
    ax.set_ylabel('Mean Rating (1=Low, 4=High)', fontsize=11)
    ax.set_title(f'Fig. 4 — Perceived Security vs. Ease of Use by MFA Method\n(n={n}, 4-point scale)',
                 fontsize=12, pad=12)
    ax.legend(fontsize=10)
    ax.yaxis.grid(True, linestyle='--', alpha=0.5)
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.axhline(y=3.0, color='red', linestyle=':', linewidth=1, alpha=0.7)
    ax.text(len(factors) - 1.2, 3.08, 'Mid-high threshold (3.0)', fontsize=8, color='red', alpha=0.8)

    plt.tight_layout()
    plt.savefig('figures/fig4_security_vs_convenience.png', dpi=150, bbox_inches='tight')
    plt.close()
    print('[OK] figures/fig4_security_vs_convenience.png')


# ── Figure 5: AiTM-style attack awareness ────────────────────────────────────
def fig5_awareness():
    with open('data/survey_summary.json') as f:
        survey = json.load(f)

    n = survey.get('n', 50)
    data = survey['aitm_awareness']
    labels = list(data.keys())
    values = list(data.values())
    colors = [GREEN, AMBER, RED, GREY][:len(labels)]

    fig, ax = plt.subplots(figsize=(7, 5))
    wedges, texts, autotexts = ax.pie(
        values, labels=None, colors=colors, autopct='%1.0f%%',
        startangle=90, pctdistance=0.75, wedgeprops={'edgecolor': 'white', 'linewidth': 2})

    for at in autotexts:
        at.set_fontsize(12)
        at.set_fontweight('bold')
        at.set_color('white')

    legend_labels = [f'{l}  (n={v})' for l, v in zip(labels, values)]
    ax.legend(wedges, legend_labels, loc='lower center', bbox_to_anchor=(0.5, -0.18),
              ncol=1, fontsize=10)
    ax.set_title(f'Fig. 5 — Respondent Awareness of Login Bypass Attacks\n(n={n})',
                 fontsize=12, pad=12)

    plt.tight_layout()
    plt.savefig('figures/fig5_aitm_awareness.png', dpi=150, bbox_inches='tight')
    plt.close()
    print('[OK] figures/fig5_aitm_awareness.png')


# ── Figure 6: Unexpected login prompt experience (Q6) — donut chart ─────────
def fig6_unexpected_prompt():
    """Q6: Have you ever received a login code/approval when not signing in?"""
    with open('data/survey_summary.json') as f:
        survey = json.load(f)

    n = survey.get('n', 50)
    data = survey.get('phishing_experience', {})
    if not data:
        print('[SKIP] figures/fig6_unexpected_prompt.png — no Q6 data yet')
        return

    # Stable order: Yes, No, then any other labels (e.g. Not sure)
    preferred = ['Yes', 'No', 'Not sure', 'Unsure']
    labels = [k for k in preferred if k in data] + [k for k in data if k not in preferred]
    values = [data[k] for k in labels]
    color_map = {'Yes': RED, 'No': GREEN, 'Not sure': AMBER, 'Unsure': AMBER}
    colors = [color_map.get(k, GREY) for k in labels]

    fig, ax = plt.subplots(figsize=(7, 5))
    wedges, texts, autotexts = ax.pie(
        values,
        labels=None,
        colors=colors,
        autopct='%1.0f%%',
        startangle=90,
        pctdistance=0.78,
        wedgeprops={'width': 0.45, 'edgecolor': 'white', 'linewidth': 2},
    )

    for at in autotexts:
        at.set_fontsize(12)
        at.set_fontweight('bold')
        at.set_color('white')

    # Centre label — makes this a donut (different from Fig. 5 pie)
    ax.text(0, 0, f'n={n}', ha='center', va='center', fontsize=14, fontweight='bold', color=DARK)

    legend_labels = [f'{l}  (n={v})' for l, v in zip(labels, values)]
    ax.legend(wedges, legend_labels, loc='lower center', bbox_to_anchor=(0.5, -0.18),
              ncol=1, fontsize=10)
    ax.set_title(
        f'Fig. 6 — Ever Received an Unexpected Login Code or Approval?\n(n={n})',
        fontsize=12, pad=12,
    )

    plt.tight_layout()
    plt.savefig('figures/fig6_unexpected_prompt.png', dpi=150, bbox_inches='tight')
    plt.close()
    print('[OK] figures/fig6_unexpected_prompt.png')


if __name__ == '__main__':
    print('MFA Effectiveness Study — Chart Generator')
    if not os.path.exists('data/survey_summary.json'):
        print('[ERROR] data/survey_summary.json not found.')
        print('     Run: python analyze_survey.py   (for real survey CSV)')
        print('     or:  python simulate_data.py    (for placeholder/simulation data)')
    else:
        fig1_aitm()
        fig2_push_bombing()
        fig3_usage()
        fig4_security_conv()
        fig5_awareness()
        fig6_unexpected_prompt()
        print('\n[OK] All figures saved to figures/ folder')
        print('     Insert into the research paper as Figures 1-6')