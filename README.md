# MFA Effectiveness Evaluation — Research Repository

**MSc Cyber Security | University of the West of England | 2025/26**

Research project: *Evaluating the Effectiveness of Multi-Factor Authentication in Preventing Account Takeover Attacks*.

This folder includes:
- literature-based Python attack simulation (AiTM + push bombing)
- Google Forms survey analysis
- chart generation for the dissertation figures

---

## Folder contents

```
simulate_data.py          Attack simulation (seed=42, reproducible)
analyze_survey.py         Reads Google Forms CSV → data/survey_summary.json
generate_charts.py        Builds figures/fig1–fig6.png
figures/                  Generated charts (safe to keep or regenerate)
*.docx / *.pdf            Ethics, survey, consent, and paper documents

Multi-Factor Authentication (MFA) User Survey.csv
                          Google Forms export (replace with full n≈50 file)
```

`data/` is **not required in the zip**. It is created automatically when you run the scripts.

---

## Setup (once)

```powershell
cd path\to\multi-factor-authentication
pip install matplotlib pandas numpy
```

---

## How to run

### A) Attack simulation charts (Fig 1–2)

```powershell
python simulate_data.py
python generate_charts.py
```

`simulate_data.py` creates the `data/` folder and writes simulation CSVs.  
Fig 1 and Fig 2 come from the attack simulation (not from the survey).

### B) Real survey charts (Fig 3–5) — when you have responses

1. In Google Forms → **Responses** → download CSV  
2. Save it in this project folder as:

```text
Multi-Factor Authentication (MFA) User Survey.csv
```

(Use this exact filename, or update `CSV_PATH` inside `analyze_survey.py`.)

3. Run:

```powershell
python analyze_survey.py
python generate_charts.py
```

This updates Fig 3 (methods used), Fig 4 (security vs ease), and Fig 5 (awareness) from the real CSV.  
The sample size `n` is taken automatically from the CSV (e.g. n=5 now, n≈50 later).

---

## Recommended full refresh

```powershell
python simulate_data.py
python analyze_survey.py
python generate_charts.py
```

---

## Notes for the project owner

- Current survey CSV is a **small pilot** (about 5 responses).  
- When you reach **n ≈ 50**, download a fresh CSV, paste it into this folder (same name), then run `analyze_survey.py` and `generate_charts.py`.  
- Do **not** overstate generalizability from a modest convenience sample.  
- Use **descriptive statistics** (counts, percentages, means).  
- Attack simulation uses literature-derived rates with `seed=42` for reproducibility.  
- Ethics record reference (when confirmed): Student Ethical Review Record **14303**.

---

## Simulation sources (attack model)

| Parameter | Source |
|-----------|--------|
| SMS OTP AiTM rate (0.90) | Ulqinaku et al. (2021) |
| TOTP AiTM rate (0.80) | Ulqinaku et al. (2021) |
| FIDO2 AiTM rate (0.00) | Lyastani et al. (2020) |
| Push bombing rates | Käfer & Trefz (2024) / CISA (2022) |

---

## Ethical compliance

- No real credentials or live systems were targeted  
- Survey responses are anonymous (no name/email collected)  
- Contact for ethics queries: researchethics@uwe.ac.uk  
