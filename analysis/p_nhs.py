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
DUR_ORDER = ["1-5 Minutes", "6-10 Minutes", "11-15 Minutes", "16-20 Minutes", "21-30 Minutes", "31-60 Minutes"]
DUR_LABEL = ["1–5 min", "6–10 min", "11–15 min", "16–20 min", "21–30 min", "31–60 min"]
# England & Wales bank holidays in the study window (gov.uk/bank-holidays); GP practices are mostly closed.
BANK_HOLIDAYS = pd.to_datetime(["2021-08-30", "2021-12-27", "2021-12-28", "2022-01-03", "2022-04-15",
                                "2022-04-18", "2022-05-02", "2022-06-02", "2022-06-03"])
BANDS = [0, 1.0e6, 1.1e6, 1.2e6, 1.3e6, 1.4e6, 9e9]
BAND_LABEL = ["Under 1.0m", "1.0–1.1m", "1.1–1.2m", "1.2–1.3m", "1.3–1.4m", "1.4m+"]


def working_days(n):
    """Daily totals on working days (Mon–Fri, excluding bank holidays)."""
    day = n.groupby("appointment_date").count_of_appointments.sum()
    return day[(day.index.dayofweek < 5) & ~day.index.isin(BANK_HOLIDAYS)]


def icb_names(nc):
    """ICB name from the sub-ICB location name ('NHS X ICB - 00L' -> 'X')."""
    s = nc.drop_duplicates("icb_ons_code").set_index("icb_ons_code").sub_icb_location_name
    return s.str.split(" - ").str[0].str.replace(r"^NHS ", "", regex=True).str.replace(r" ICB$", "", regex=True)


def load():
    nc = pd.read_excel(D / "national_categories.xlsx", engine="openpyxl")
    nc["appointment_date"] = pd.to_datetime(nc["appointment_date"])
    nc["month"] = nc["appointment_date"].dt.to_period("M").astype(str)
    ar = pd.read_csv(D / "appointments_regional.csv")
    ar["appointment_month"] = ar["appointment_month"].astype(str)
    ad = pd.read_csv(D / "actual_duration.csv")
    ad["appointment_date"] = pd.to_datetime(ad["appointment_date"], format="%d-%b-%y")
    ad["month"] = ad["appointment_date"].dt.to_period("M").astype(str)
    return nc, ar, ad


def nhs():
    nc, ar, ad = load()
    names = icb_names(nc)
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
        wd = working_days(n)
        wd_m = wd.groupby(wd.index.to_period("M")).mean()
        band = pd.cut(wd, BANDS, labels=BAND_LABEL, right=False).value_counts().reindex(BAND_LABEL)
        wst = r[r.time_between_book_and_appointment.isin(WAIT_ORDER)].pivot_table(index="time_between_book_and_appointment", columns="appointment_status", values="count_of_appointments", aggfunc="sum").reindex(WAIT_ORDER)
        dna_wait = wst["DNA"] / (wst["Attended"] + wst["DNA"]) * 100
        ist = r.pivot_table(index="icb_ons_code", columns="appointment_status", values="count_of_appointments", aggfunc="sum")
        dna_icb = (ist["DNA"] / (ist["Attended"] + ist["DNA"]) * 100).rename(index=names).sort_values(ascending=False)
        d = ad[(ad.month >= a) & (ad.month <= b)]
        dur_note = "Share of appointments with a known duration"
        if d.empty:
            d = ad
            dur_note = "No duration data for this period (file starts Dec 2021): showing Dec 2021 – Jun 2022"
        dur = d.groupby("actual_duration").count_of_appointments.sum()
        dur_known = dur[DUR_ORDER]
        dur_pct = dur_known / dur_known.sum() * 100
        views[key] = {
            "kpis": [
                ["Appointments", money(total, ""), f"{n.appointment_date.min():%d %b %Y} to {n.appointment_date.max():%d %b %Y}"],
                ["General Practice share", pct(gp_share), "of appointments, by service setting"],
                ["Missed (DNA) rate", pct(dna_rate, 2), "of appointments with a known outcome"],
                ["Booked same day", pct(wait_pct["Same Day"]), "of appointments with a known wait"],
            ],
            "charts": [
                ch("line", "Weekly appointments", "Total appointments per full week (Mon–Sun), all service settings", [f"{d - pd.Timedelta(days=6):%d %b %y}" for d in wk.index], [S("Appointments", wk.values)], fmt="num", span=2, tall=True),
                ch("bar", "Appointments per working day, by month", "Average daily total, Mon–Fri excluding bank holidays", [p.strftime("%b %y") for p in wd_m.index], [S("Per working day", wd_m.values)], fmt="num"),
                ch("bar", "How busy are working days?", f"Number of working days by daily appointment total ({len(wd)} working days)", BAND_LABEL, [S("Working days", band.values)], fmt="int"),
                ch("hbar", "Appointments by service setting", "Share of all appointments", list(ss.index), [S("Share", (ss / total * 100).values)], fmt="pct"),
                ch("hbar", "Appointment outcome", "Share of all appointments (regional file)", list(st.sort_values(ascending=False).index), [S("Share", (st.sort_values(ascending=False) / st.sum() * 100).values, colors=[0, "muted", 7] if st.sort_values(ascending=False).index[1] == "Unknown" else [0, 7, "muted"])], fmt="pct"),
                ch("hbar", "Appointment mode", "Share of all appointments", list(mode.index), [S("Share", (mode / mode.sum() * 100).values)], fmt="pct"),
                ch("bar", "Time from booking to appointment", "Share of appointments with a known wait", WAIT_LABEL, [S("Share", wait_pct.values)], fmt="pct"),
                ch("line", "Missed appointment (DNA) rate by month", "DNA ÷ (Attended + DNA), regional file", [pd.Period(m).strftime("%b %y") for m in m_dna.index], [S("DNA rate", m_dna.values)], fmt="dec2", suffix="%", span=2, zero=False),
                ch("bar", "DNA rate by booking wait", "DNA ÷ (Attended + DNA) for each wait band", WAIT_LABEL, [S("DNA rate", dna_wait.values, slot=7)], fmt="pct"),
                ch("bar", "How long appointments last", dur_note + " (actual_duration.csv)", DUR_LABEL, [S("Share", dur_pct.values, slot=2)], fmt="pct"),
                ch("hbar", "DNA rate by Integrated Care Board", "DNA ÷ (Attended + DNA), all 42 ICBs, highest first", list(dna_icb.index), [S("DNA rate", dna_icb.values)], fmt="pct", span=2),
                ch("hbar", "Busiest sub-ICB locations", "Top 10 by total appointments", list(loc.index), [S("Appointments", loc.values)], fmt="num", span=2),
            ],
        }

    # ---- findings, all from the full study window ----
    a, b = PERIODS["Aug 2021 – Jun 2022 (all)"]
    n = nc; r = ar[(ar.appointment_month >= a) & (ar.appointment_month <= b)]
    mon = n.groupby("month").count_of_appointments.sum()
    peak, low = mon.idxmax(), mon.drop("2021-08").idxmin()
    wd = working_days(n)
    wd_m = wd.groupby(wd.index.to_period("M")).mean()
    st = r.groupby("appointment_status").count_of_appointments.sum()
    dna_rate = st["DNA"] / (st["Attended"] + st["DNA"]) * 100
    m_st = r.pivot_table(index="appointment_month", columns="appointment_status", values="count_of_appointments", aggfunc="sum")
    m_dna = m_st["DNA"] / (m_st["Attended"] + m_st["DNA"]) * 100
    dna5 = st["DNA"] * 0.05
    ss = n.groupby("service_setting").count_of_appointments.sum()
    wst = r[r.time_between_book_and_appointment.isin(WAIT_ORDER)].pivot_table(index="time_between_book_and_appointment", columns="appointment_status", values="count_of_appointments", aggfunc="sum").reindex(WAIT_ORDER)
    dna_wait = wst["DNA"] / (wst["Attended"] + wst["DNA"]) * 100
    wtot = wst.sum(axis=1)
    pre_share = wtot.drop("Same Day").sum() / wtot.sum() * 100
    pre_dna_share = wst["DNA"].drop("Same Day").sum() / wst["DNA"].sum() * 100
    ist = r.pivot_table(index="icb_ons_code", columns="appointment_status", values="count_of_appointments", aggfunc="sum")
    dna_icb = (ist["DNA"] / (ist["Attended"] + ist["DNA"]) * 100).rename(index=icb_names(nc)).sort_values()
    london = dna_icb[[k for k in dna_icb.index if "London" in k]]
    dur = ad.groupby("actual_duration").count_of_appointments.sum()
    dk = dur[DUR_ORDER]; dk = dk / dk.sum() * 100
    dur_unknown = dur["Unknown / Data Quality"] / dur.sum() * 100
    wait = r.groupby("time_between_book_and_appointment").count_of_appointments.sum()[WAIT_ORDER]; wait = wait / wait.sum() * 100
    fmtm = lambda m: pd.Period(m).strftime("%B %Y")
    insights = [
        f"Demand is high but seasonal, not runaway: monthly appointments peaked at {mon.max()/1e6:.1f}m in {fmtm(peak)} and dropped to {mon[low]/1e6:.1f}m in {fmtm(low)}. An average working day carried {wd.mean()/1e6:.2f}m appointments; {fmtm(str(wd_m.idxmax()))} averaged {wd_m.max()/1e6:.2f}m a day and the busiest single day was {wd.idxmax():%d %B %Y} ({wd.max()/1e6:.2f}m).",
        f"{st['DNA']/1e6:.1f}m appointments were missed (DNA), {dna_rate:.2f}% of those with a known outcome. The rate peaked at {m_dna.max():.2f}% in {fmtm(m_dna.idxmax())} and stayed between {m_dna['2022-01':].min():.1f}% and {m_dna['2022-01':].max():.1f}% through 2022: a steady loss, not a growing one. Cutting missed appointments by 5% would free about {dna5/1e6:.2f}m appointments over the period.",
        f"The longer the wait, the more patients miss: {dna_wait['Same Day']:.1f}% of same-day appointments are missed, against {dna_wait['More than 28 Days']:.1f}% of those booked more than 28 days ahead. Appointments booked a day or more ahead are {pre_share:.0f}% of the total but {pre_dna_share:.0f}% of DNAs, so reminders should target pre-booked slots.",
        f"Missed appointments vary twofold by region: the DNA rate ranges from {dna_icb.iloc[0]:.1f}% in {dna_icb.index[0]} to {dna_icb.iloc[-1]:.1f}% in {dna_icb.index[-1]}, and all {len(london)} London ICBs are above {london.min():.0f}%. A national target would miss where the loss is concentrated.",
        f"Most appointments are short and quick to get: {dk[DUR_ORDER[:2]].sum():.0f}% of those with a recorded duration last 10 minutes or less and only {dk['31-60 Minutes']:.0f}% run over 30 minutes (Dec 2021 – Jun 2022; {dur_unknown:.0f}% have no duration recorded). {wait['Same Day']:.0f}% are booked for the same day.",
    ]
    return {
        "slug": "nhs-appointments-analysis",
        "title": "NHS GP Appointments 2021–22",
        "subtitle": "Is capacity the problem?",
        "og_description": f"Python analysis of {ss.sum()/1e6:.0f}m NHS England GP appointments: seasonal demand, daily load, missed appointments by booking wait and region, and appointment length.",
        "eyebrow": "Public sector · Healthcare analytics · LSE DA201",
        "lede": f"Diagnostic analysis of {ss.sum()/1e6:.0f}m NHS England GP appointments (August 2021 to June 2022): seasonality, daily load, service settings, missed appointments by booking wait and region, booking waits and appointment length, to test whether the NHS needs more staff or better use of the capacity it has.",
        "source": "NHS England appointments in general practice (extracts provided by LSE for the DA201 course: national_categories.xlsx, appointments_regional.csv, actual_duration.csv)",
        "filterLabel": "Period",
        "views": views,
        "insights": insights,
        "method": [
            "Service settings, daily volumes and sub-ICB locations come from national_categories.xlsx (Aug 2021 – Jun 2022); outcome, mode and booking wait come from appointments_regional.csv, limited to the same months.",
            "DNA rate = DNA ÷ (Attended + DNA): appointments with an Unknown outcome are excluded, as in Michael's notebook.",
            "Booking-wait shares and DNA-by-wait exclude the 'Unknown / Data Quality' band; weekly totals use full Monday–Sunday weeks only. Working days are Monday–Friday excluding the 9 England bank holidays in the window; no capacity threshold is drawn because the data includes no official capacity figure.",
            "ICB names come from the sub-ICB location names in national_categories.xlsx, matched on icb_ons_code. Appointment length comes from actual_duration.csv, which covers Dec 2021 – Jun 2022 only; 'Unknown / Data Quality' durations are excluded from the shares.",
            "The extracts were pre-cleaned by LSE; GP systems have no national data-entry standard, so results describe trends rather than exact operational counts.",
        ],
        "deck": {"headline": "Optimise before expanding: demand is seasonal, and missed appointments cluster in pre-booked slots and a few regions"},
        "map": [("Weekly appointments", 0), ("Missed appointment (DNA) rate by month", 1), ("DNA rate by booking wait", 2), ("DNA rate by Integrated Care Board", 3)],
    }
