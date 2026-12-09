# NHS GP Appointments 2021–22

*Public sector · Healthcare analytics · LSE DA201*

Does the NHS need more GP staff, or better use of the capacity it already has? This project is my diagnostic analysis of 296m NHS England GP appointments from August 2021 to June 2022. It covers seasonality, service settings, missed appointments and booking waits. It was my Course 2 assignment (Data Analytics using Python) on the LSE Data Analytics Career Accelerator.

**[Open the interactive dashboard](https://mgonella-alt.github.io/nhs-appointments-analysis/)** · [Findings deck (PDF)](deck/nhs-appointments-analysis-findings.pdf) · [My report (PDF)](coursework/Gonella_Michael_DA201_Report.pdf) · [My notebook](coursework/Gonella_Michael_DA201_Assignment_Notebook_Final_Submission.ipynb)

![Dashboard screenshot](images/dashboard.png)

## Recommendation

**Optimise before expanding.** Demand is high but follows a predictable seasonal pattern, and the missed-appointment rate is steady rather than rising. The data does not support an immediate large-scale rise in staff. The better levers are:

1. **Reduce missed appointments** with reminders and more flexible booking.
2. **Plan staffing around the known seasonal peaks** (autumn and early spring).
3. **Standardise how appointment data is recorded,** so capacity can be monitored reliably (about 4% of appointments have an unknown outcome, and some service settings are unmapped).

## At a glance

| Appointments | General Practice share | Missed (DNA) rate | Booked same day |
|---|---|---|---|
| **296.05m** | **91.5%** | **4.69%** | **44.3%** |

## Key findings

- Demand is seasonal, not runaway: monthly appointments peaked at 30.4m in November 2021, fell to 25.1m in December, recovered to 29.6m in March 2022 and dropped to 23.9m in April 2022.
- General Practice delivers 91% of appointments; every other service setting together is under 9%, so capacity planning is mainly a GP-practice question.
- 13.3m appointments were missed (DNA), 4.69% of those with a known outcome. The rate peaked at 5.45% in October 2021 and stayed between 4.4% and 4.7% through 2022: a steady loss, not a growing one.
- Access is fast for most patients: 44% are booked for the same day and 74% within a week; waits over 28 days stayed between 2.2% and 4.1% a month.
- Face-to-face is still the main mode (62%), telephone second (34%); video/online is only 0.5%. Cutting missed appointments by 5% would free about 0.7m appointments over the period.

## What's in this repo

```
coursework/                my original assignment: notebook, report (PDF) and presentation
index.html                 interactive dashboard (self-contained, Chart.js), with a period filter by season
analysis/                  Python that rebuilds the dashboard from data/
deck/                      findings deck (.pptx and .pdf)
data/                      the four course data files and the NHS metadata note
images/                    dashboard screenshots (light and dark)
```

The analysis in `coursework/` is my own submitted work and has not been rewritten. The dashboard and findings deck were added afterwards. They are computed from the same data with the same definitions, to make the results easier to explore.

## Data & method

- **Source:** NHS England, *Appointments in General Practice*. The extracts were prepared by LSE for the DA201 course: `actual_duration.csv`, `appointments_regional.csv`, `national_categories.xlsx`, plus `tweets.csv` for the social-media section of the notebook. All files are under 50 MB and included as provided.
- Service settings, daily volumes and sub-ICB locations come from `national_categories.xlsx` (Aug 2021 – Jun 2022). Outcome, mode and booking wait come from `appointments_regional.csv`, limited to the same months.
- **DNA rate** = DNA ÷ (Attended + DNA). Appointments with an Unknown outcome are excluded.
- Booking-wait shares exclude the "Unknown / Data Quality" band. Weekly totals use full Monday–Sunday weeks only.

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

To rerun the notebook, copy the files from `data/` next to it. When rerun on pandas 3 it reproduces the submitted outputs, except one appendix chart (Summer 2021 weekly by service setting) that stops with a dtype error. The notebook was written on pandas 2.x, so use pandas 2.x for that cell.

## Tools

Python (pandas, NumPy, Matplotlib, Seaborn) · Jupyter · Chart.js · PowerPoint · GitHub Pages

---
Michael Gonella · Data Analytics Portfolio · Data: NHS England via LSE Data Analytics Career Accelerator (Course 2, DA201)
