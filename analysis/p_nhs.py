"""NHS England GP appointments (Aug 2021 - Jun 2022): dashboard spec built from the LSE DA201 data."""
from pathlib import Path
import pandas as pd, numpy as np
from helpers import *

D = Path(__file__).resolve().parent.parent / "data"

PERIODS = {
    "Aug 2021 – Jun 2022 (all)": ("2021-08", "2022-06"),
    "Autumn 2021 (Sep–Nov)": ("2021-09", "2021-11"),
    "Winter 2021/22 (Dec–Feb)": ("2021-12", "2022-02"),
    "Spring 2022 (Mar–May)": ("2022-03", "2022-05"),
}
WAIT_ORDER = ["Same Day", "1 Day", "2 to 7 Days", "8  to 14 Days", "15  to 21 Days", "22  to 28 Days", "More than 28 Days"]
WAIT_LABEL = ["Same day", "1 day", "2–7 days", "8–14 days", "15–21 days", "22–28 days", "28+ days"]


def load():
    nc = pd.read_excel(D / "national_categories.xlsx", engine="openpyxl")
    nc["appointment_date"] = pd.to_datetime(nc["appointment_date"])
    nc["month"] = nc["appointment_date"].dt.to_period("M").astype(str)
    ar = pd.read_csv(D / "appointments_regional.csv")
    ar["appointment_month"] = ar["appointment_month"].astype(str)
    return nc, ar


def nhs():
    nc, ar = load()
    views = {}
    for key, (a, b) in PERIODS.items():
        n = nc[(nc.month >= a) & (nc.month <= b)]
        r = ar[(ar.appointment_month >= a) & (ar.appointment_month <= b)]
        total = n.count_of_appointments.sum()
        wk = n.set_index("appointment_date").count_of_appointments.resample("W-SUN").sum()
        # drop part-weeks at the edges (fewer than 7 days of data)
        days = n.set_index("appointment_date").count_of_appointments.resample("W-SUN").apply(lambda s: s.index.normalize().nunique())
        wk = wk[days == 7]
        st = r.groupby("appointment_status").count_of_appointments.sum()
        dna_rate = st["DNA"] / (st["Attended"] + st["DNA"]) * 100
        mode = r.groupby("appointment_mode").count_of_appointments.sum().sort_values(ascending=False)
        wait = r.groupby("time_between_book_and_appointment").count_of_appointments.sum()
        wait_known = wait[WAIT_ORDER]
        wait_pct = wait_known / wait_known.sum() * 100
        ss = n.groupby("service_setting").count_of_appointments.sum().sort_values(ascending=False)
        gp_share = ss["General Practice"] / total * 100
        m_st = r.pivot_table(index="appointment_month", columns="appointment_status", values="count_of_appointments", aggfunc="sum")
        m_dna = m_st["DNA"] / (m_st["Attended"] + m_st["DNA"]) * 100
        loc = n.groupby("sub_icb_location_name").count_of_appointments.sum().sort_values(ascending=False).head(10)
        loc.index = [s.replace(" ICB - ", " · ") for s in loc.index]
        views[key] = {
            "kpis": [
                ["Appointments", money(total, ""), f"{n.appointment_date.min():%d %b %Y} to {n.appointment_date.max():%d %b %Y}"],
                ["General Practice share", pct(gp_share), "of appointments, by service setting"],
                ["Missed (DNA) rate", pct(dna_rate, 2), "of appointments with a known outcome"],
                ["Booked same day", pct(wait_pct["Same Day"]), "of appointments with a known wait"],
            ],
            "charts": [
                ch("line", "Weekly appointments", "Total appointments per full week (Mon–Sun), all service settings", [f"{d - pd.Timedelta(days=6):%d %b %y}" for d in wk.index], [S("Appointments", wk.values)], fmt="num", span=2, tall=True),
                ch("hbar", "Appointments by service setting", "Share of all appointments", list(ss.index), [S("Share", (ss / total * 100).values)], fmt="pct"),
                ch("hbar", "Appointment outcome", "Share of all appointments (regional file)", list(st.sort_values(ascending=False).index), [S("Share", (st.sort_values(ascending=False) / st.sum() * 100).values, colors=[0, "muted", 7] if st.sort_values(ascending=False).index[1] == "Unknown" else [0, 7, "muted"])], fmt="pct"),
                ch("hbar", "Appointment mode", "Share of all appointments", list(mode.index), [S("Share", (mode / mode.sum() * 100).values)], fmt="pct"),
                ch("bar", "Time from booking to appointment", "Share of appointments with a known wait", WAIT_LABEL, [S("Share", wait_pct.values)], fmt="pct"),
                ch("line", "Missed appointment (DNA) rate by month", "DNA ÷ (Attended + DNA), regional file", [pd.Period(m).strftime("%b %y") for m in m_dna.index], [S("DNA rate", m_dna.values)], fmt="dec2", suffix="%", span=2, zero=False),
                ch("hbar", "Busiest sub-ICB locations", "Top 10 by total appointments", list(loc.index), [S("Appointments", loc.values)], fmt="num", span=2),
            ],
        }

    # ---- findings, all from the full study window ----
    a, b = PERIODS["Aug 2021 – Jun 2022 (all)"]
    n = nc; r = ar[(ar.appointment_month >= a) & (ar.appointment_month <= b)]
    mon = n.groupby("month").count_of_appointments.sum()
    peak, low = mon.idxmax(), mon.drop("2021-08").idxmin()
    wd = n[n.appointment_date.dt.dayofweek < 5]
    st = r.groupby("appointment_status").count_of_appointments.sum()
    dna_rate = st["DNA"] / (st["Attended"] + st["DNA"]) * 100
    m_st = r.pivot_table(index="appointment_month", columns="appointment_status", values="count_of_appointments", aggfunc="sum")
    m_dna = m_st["DNA"] / (m_st["Attended"] + m_st["DNA"]) * 100
    dna5 = st["DNA"] * 0.05
    ss = n.groupby("service_setting").count_of_appointments.sum()
    gp = ss["General Practice"] / ss.sum() * 100
    mode = r.groupby("appointment_mode").count_of_appointments.sum(); mode = mode / mode.sum() * 100
    wait = r.groupby("time_between_book_and_appointment").count_of_appointments.sum()[WAIT_ORDER]; wait = wait / wait.sum() * 100
    m_wait = r[r.time_between_book_and_appointment.isin(WAIT_ORDER)].pivot_table(index="appointment_month", columns="time_between_book_and_appointment", values="count_of_appointments", aggfunc="sum")
    long_share = (m_wait["More than 28 Days"] / m_wait.sum(axis=1) * 100)
    fmtm = lambda m: pd.Period(m).strftime("%B %Y")
    insights = [
        f"Demand is seasonal, not runaway: monthly appointments peaked at {mon.max()/1e6:.1f}m in {fmtm(peak)}, fell to {mon['2021-12']/1e6:.1f}m in December, recovered to {mon['2022-03']/1e6:.1f}m in March 2022 and dropped to {mon[low]/1e6:.1f}m in {fmtm(low)}.",
        f"General Practice delivers {gp:.0f}% of appointments; every other service setting together is under {100-gp:.0f}%, so capacity planning is mainly a GP-practice question.",
        f"{st['DNA']/1e6:.1f}m appointments were missed (DNA), {dna_rate:.2f}% of those with a known outcome. The rate peaked at {m_dna.max():.2f}% in {fmtm(m_dna.idxmax())} and stayed between {m_dna['2022-01':].min():.1f}% and {m_dna['2022-01':].max():.1f}% through 2022: a steady loss, not a growing one.",
        f"Access is fast for most patients: {wait['Same Day']:.0f}% are booked for the same day and {wait[['Same Day','1 Day','2 to 7 Days']].sum():.0f}% within a week; waits over 28 days stayed between {long_share.min():.1f}% and {long_share.max():.1f}% a month.",
        f"Face-to-face is still the main mode ({mode['Face-to-Face']:.0f}%), telephone second ({mode['Telephone']:.0f}%); video/online is only {mode['Video/Online']:.1f}%. Cutting missed appointments by 5% would free about {dna5/1e6:.1f}m appointments over the period.",
    ]
    return {
        "slug": "nhs-appointments-analysis",
        "title": "NHS GP Appointments 2021–22",
        "eyebrow": "Public sector · Healthcare analytics · LSE DA201",
        "lede": f"Diagnostic analysis of {ss.sum()/1e6:.0f}m NHS England GP appointments (August 2021 to June 2022): seasonality, service settings, missed appointments and booking waits, to test whether the NHS needs more staff or better use of the capacity it has.",
        "source": "NHS England appointments in general practice (extracts provided by LSE for the DA201 course: national_categories.xlsx, appointments_regional.csv)",
        "filterLabel": "Period",
        "views": views,
        "insights": insights,
        "method": [
            "Service settings, daily volumes and sub-ICB locations come from national_categories.xlsx (Aug 2021 – Jun 2022); outcome, mode and booking wait come from appointments_regional.csv, limited to the same months.",
            "DNA rate = DNA ÷ (Attended + DNA): appointments with an Unknown outcome are excluded, as in Michael's notebook.",
            "Booking-wait shares exclude the 'Unknown / Data Quality' band; weekly totals use full Monday–Sunday weeks only.",
            "The extracts were pre-cleaned by LSE; GP systems have no national data-entry standard, so results describe trends rather than exact operational counts.",
        ],
        "deck": {"headline": "Optimise before expanding: demand is seasonal and missed appointments are a steady, fixable loss"},
        "map": [("Weekly appointments", 0), ("Appointments by service setting", 1), ("Missed appointment (DNA) rate by month", 2), ("Time from booking to appointment", 3)],
    }
