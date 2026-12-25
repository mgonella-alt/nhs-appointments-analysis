# NHS GP Appointments 2021–22: Is capacity the problem?

*Public sector · Healthcare analytics · LSE DA201*

Does the NHS need more GP staff, or better use of the capacity it already has? This project is my diagnostic analysis of 296m NHS England GP appointments from August 2021 to June 2022. It covers seasonality, daily load, service settings, missed appointments (by booking wait and by region), booking waits and appointment length. It was my Course 2 assignment (Data Analytics using Python) on the LSE Data Analytics Career Accelerator.

**[Open the interactive dashboard](https://mgonella-alt.github.io/nhs-appointments-analysis/)** · [Findings deck (PDF)](deck/nhs-appointments-analysis-findings.pdf) · [My report (PDF)](coursework/Gonella_Michael_DA201_Report.pdf) · [My notebook](coursework/Gonella_Michael_DA201_Assignment_Notebook_Final_Submission.ipynb)

![Dashboard screenshot](images/dashboard.png)

## My approach

This was my Course 2 assignment. I started from the brief’s question about capacity and looked at demand over time first, then at missed appointments, because a missed slot is capacity that already exists. I recommended optimising before expanding: fewer missed appointments, and staffing planned around the seasonal peaks. My notebook listed booking delay as the next thing to test. That was added in December 2026, and it supports the case for reminders: 1.8% of same-day appointments are missed, against 10.8% of those booked 28 or more days ahead.

*The files in `coursework/` are my own submitted work. The web dashboard, deck and later analysis were built with AI assistance (Claude). Figures checked against the source data.*

## Recommendation

**Optimise before expanding.** Demand is high but follows a predictable seasonal pattern, and the missed-appointment rate is steady rather than rising. The data does not support an immediate large-scale rise in staff. The better levers are:

1. **Reduce missed appointments** with reminders aimed at pre-booked appointments (they carry 83% of missed ones) and at the ICBs with the highest DNA rates.
2. **Plan staffing around the known seasonal peaks** (autumn and early spring).
3. **Standardise how appointment data is recorded,** so capacity can be monitored reliably (about 4% of appointments have an unknown outcome, and some service settings are unmapped).

## At a glance

| Appointments | General Practice share | Missed (DNA) rate | Booked same day |
|---|---|---|---|
| **296.05m** | **91.5%** | **4.69%** | **44.3%** |

## Key findings

- Demand is high but seasonal, not runaway: monthly appointments peaked at 30.4m in November 2021 and dropped to 23.9m in April 2022. An average working day carried 1.26m appointments; November 2021 averaged 1.35m a day and the busiest single day was 15 November 2021 (1.48m).
- 13.3m appointments were missed (DNA), 4.69% of those with a known outcome. The rate peaked at 5.45% in October 2021 and stayed between 4.4% and 4.7% through 2022: a steady loss, not a growing one. Cutting missed appointments by 5% would free about 0.67m appointments over the period.
- The longer the wait, the more patients miss: 1.8% of same-day appointments are missed, against 10.8% of those booked more than 28 days ahead. Appointments booked a day or more ahead are 56% of the total but 83% of DNAs, so reminders should target pre-booked slots.
- Missed appointments vary twofold by region: the DNA rate ranges from 3.1% in Mid and South Essex to 6.4% in Greater Manchester, and all 5 London ICBs are above 5%. A national target would miss where the loss is concentrated.
- Most appointments are short and quick to get: 49% of those with a recorded duration last 10 minutes or less and only 7% run over 30 minutes (Dec 2021 – Jun 2022; 24% have no duration recorded). 44% are booked for the same day.

### Added in December 2026

The dashboard now also shows appointments per working day (by month, and how many working days fall in each daily-volume band), the missed-appointment rate by booking wait, the missed-appointment rate for all 42 Integrated Care Boards, and how long appointments last (from `actual_duration.csv`). The findings above and the deck were updated to match.

There is no capacity line on the daily chart yet: the data files hold no official capacity figure, and I only want to draw one from a source I can cite. The chart shows the actual daily load, so a threshold can be added once that figure is confirmed.

## What's in this repo

```
coursework/                my original assignment: notebook, report (PDF) and presentation
index.html                 interactive dashboard (self-contained, Chart.js), with a period filter by season
analysis/                  Python that rebuilds the dashboard from data/
analysis/notebook/         a copy of my notebook with one pandas-3 fix, rerun end to end
deck/                      findings deck (.pptx and .pdf)
data/                      the four course data files and the NHS metadata note
images/                    dashboard screenshots (light and dark)
```

The analysis in `coursework/` is my own submitted work and has not been rewritten. The dashboard and findings deck were added afterwards. They are computed from the same data with the same definitions, to make the results easier to explore.

## Data & method

- **Source:** NHS England, *Appointments in General Practice*. The extracts were prepared by LSE for the DA201 course: `actual_duration.csv`, `appointments_regional.csv`, `national_categories.xlsx`, plus `tweets.csv` for the social-media section of the notebook. All files are under 50 MB and included as provided.
- Service settings, daily volumes and sub-ICB locations come from `national_categories.xlsx` (Aug 2021 – Jun 2022). Outcome, mode and booking wait come from `appointments_regional.csv`, limited to the same months.
- **DNA rate** = DNA ÷ (Attended + DNA). Appointments with an Unknown outcome are excluded.
- Booking-wait shares and DNA rates by wait exclude the "Unknown / Data Quality" band. Weekly totals use full Monday–Sunday weeks only.
- **Working days** are Monday to Friday, excluding the 9 England bank holidays in the window (GP practices are mostly closed on those days).
- **ICB names** come from the sub-ICB location names in `national_categories.xlsx`, matched on `icb_ons_code`.
- **Appointment length** comes from `actual_duration.csv`, which only covers December 2021 to June 2022. 24% of appointments in it have no duration recorded; those are left out of the shares.

### Data quality notes

- GP systems have no national data-entry standard, and the extracts were pre-cleaned by LSE. The results show trends rather than exact operational counts.
- About 4% of appointments have an Unknown outcome. Some service settings are "Unmapped", and some context types are "Inconsistent Mapping".
- `appointments_regional.csv` starts in January 2020. The dashboard uses only August 2021 to June 2022, so all files cover the same months.

### Correction to the original notebook

The "Quantified Operational Impact" cell in my notebook estimates the gain from a **5% reduction in missed appointments**. However, it applies 5% to *all* appointments (14.8m) instead of to missed ones. Applied to the 13.3m missed appointments in the same months, a 5% reduction frees about **0.67m appointments**. That is still a useful gain, but far smaller. The notebook is left as submitted. The corrected figure is used in the dashboard, deck and this README.

## Reproduce

```bash
pip install -r analysis/requirements.txt
python analysis/build.py      # rebuilds index.html from data/
```

To rerun the notebook, copy the files from `data/` next to it. When rerun on pandas 3 it reproduces the submitted outputs, except one appendix chart (Appendix A1, Summer 2021 weekly by service setting) that stops with a dtype error. [`analysis/notebook/DA201_notebook_pandas3_rerun.ipynb`](analysis/notebook/DA201_notebook_pandas3_rerun.ipynb) is a copy with one line changed in that cell (`np.issubdtype(..., np.datetime64)` becomes `pd.api.types.is_datetime64_any_dtype(...)`), rerun end to end on pandas 3.0 with no errors. The submitted notebook in `coursework/` is unchanged.

## Tools

Python (pandas, NumPy, Matplotlib, Seaborn) · Jupyter · Chart.js · PowerPoint · GitHub Pages

---
Michael Gonella · Data Analytics Portfolio · Data: NHS England via LSE Data Analytics Career Accelerator (Course 2, DA201)
