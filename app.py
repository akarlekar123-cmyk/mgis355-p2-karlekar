import calendar
from datetime import date

import joblib
import numpy as np
import pandas as pd
import streamlit as st


@st.cache_resource
def load():
    return joblib.load("model.joblib"), joblib.load("app_artifacts.joblib")


model, art = load()

THRESHOLD = art["THRESHOLD"]
FN_COST = art["FN_COST"]
FP_COST = art["FP_COST"]
NUM = art["numeric_ranges"]
CAT = art["categorical_values"]
FEATURES = art["numeric_features"] + art["categorical_features"]
test_proba = art["test_proba"]
test_y = art["test_y"]
comparison = art["comparison"]
segments = art["segments"]

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
LABELS = {
    "lead_time": "Lead time (days between booking and arrival)",
    "adr": "Average daily rate (€)",
    "days_in_waiting_list": "Days on the waiting list",
    "arrival_month": "Arrival month",
    "arrival_weekday": "Arrival weekday",
    "stays_in_weekend_nights": "Weekend nights",
    "stays_in_week_nights": "Week nights",
    "adults": "Adults",
    "children": "Children",
    "babies": "Babies",
    "is_repeated_guest": "Repeat guest",
    "previous_cancellations": "Previous cancellations",
    "previous_bookings_not_canceled": "Previous bookings not cancelled",
    "meal": "Meal plan",
    "market_segment": "Market segment",
    "distribution_channel": "Distribution channel",
    "customer_type": "Customer type",
    "reserved_room_type": "Reserved room type",
    "deposit_type": "Deposit type",
}


def eur(x):
    return f"€{int(round(x)):,}"


def nice_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


def count_select(col, values=None):
    values = values if values is not None else NUM[col]["values"]
    default = NUM[col]["default"]
    index = values.index(default) if default in values else 0
    return st.selectbox(LABELS[col], values, index=index, key=col)


def cat_select(col, options=None, exclude=()):
    options = options if options is not None else [c for c in CAT[col]["categories"] if c not in exclude]
    default = CAT[col]["default"]
    index = options.index(default) if default in options else 0
    return st.selectbox(LABELS[col], options, index=index, key=col)


# 1. Who it is for
st.title("City Hotel: Resell or Hold?")
st.write(
    "For the City Hotel revenue manager: when a booking comes in, "
    "should you resell the room in case the guest cancels?"
)

# 2. Prediction view
st.header("Prediction")
st.write("Describe the booking. Every input is limited to values seen in the training data.")

row = {}
left, right = st.columns(2)
with left:
    for col in ["lead_time", "days_in_waiting_list"]:
        r = NUM[col]
        row[col] = st.slider(LABELS[col], r["min"], r["max"], r["default"], step=1, key=col)
    r = NUM["adr"]
    row["adr"] = st.slider(
        LABELS["adr"], float(r["min"]), float(r["max"]), float(r["default"]), step=0.5, key="adr"
    )
    month_values = NUM["arrival_month"]["values"]
    row["arrival_month"] = st.selectbox(
        LABELS["arrival_month"], month_values,
        index=month_values.index(NUM["arrival_month"]["default"]),
        format_func=lambda m: calendar.month_name[m], key="arrival_month",
    )
    weekdays = [d for d in WEEKDAYS if d in CAT["arrival_weekday"]["categories"]]
    row["arrival_weekday"] = cat_select("arrival_weekday", options=weekdays)
    row["stays_in_weekend_nights"] = count_select("stays_in_weekend_nights")
    row["stays_in_week_nights"] = count_select("stays_in_week_nights")
    row["adults"] = count_select("adults")
    row["children"] = count_select("children")
    row["babies"] = count_select("babies", values=[0, 1, 2])
with right:
    repeat = st.selectbox(LABELS["is_repeated_guest"], ["No", "Yes"], key="is_repeated_guest")
    row["is_repeated_guest"] = 1 if repeat == "Yes" else 0
    row["previous_cancellations"] = count_select("previous_cancellations")
    row["previous_bookings_not_canceled"] = count_select("previous_bookings_not_canceled")
    row["market_segment"] = cat_select("market_segment", exclude=("Undefined",))
    row["distribution_channel"] = cat_select("distribution_channel", exclude=("Undefined",))
    for col in ["customer_type", "deposit_type", "meal", "reserved_room_type"]:
        row[col] = cat_select(col)

booking = pd.DataFrame([row])[FEATURES]
proba = float(model.predict_proba(booking)[0, 1])
action = "Resell" if proba >= THRESHOLD else "Hold"

c1, c2 = st.columns(2)
c1.metric("Chance this booking cancels", f"{proba:.1%}")
c2.metric(f"Action at threshold {THRESHOLD:.2f}", action)

seg = row["market_segment"]
if seg in segments:
    st.write(
        f"For {seg} bookings, the model was wrong {segments[seg]['error_rate']:.1%} "
        f"of the time on the test set."
    )
else:
    st.write(f"There were no {seg} bookings in the test set, so the model's accuracy for them is unknown.")

# 3. How good is this
st.header("How good is this")
test_start, test_end = art["test_dates"]
st.write(
    f"Results on the test set: {len(test_y):,} City Hotel bookings arriving "
    f"{nice_date(test_start)} to {nice_date(test_end)}, which the model never saw in training."
)

table = pd.DataFrame(
    [
        {
            "Approach": name,
            "Accuracy": f"{r['accuracy']:.1%}",
            "AUC": f"{r['AUC']:.3f}" if r["AUC"] is not None else "—",
            "Missed cancellations": f"{r['FN']:,}",
            "Walked guests": f"{r['FP']:,}",
            "Cost": eur(r["cost_eur"]),
        }
        for name, r in comparison.items()
    ]
).set_index("Approach")
st.table(table)

t = st.slider("Threshold: resell when the chance of cancelling is at least", 0.05, 0.95, 0.50, step=0.05)
t = round(t, 2)
pred = test_proba >= t
tp = int(np.sum(pred & (test_y == 1)))
fp = int(np.sum(pred & (test_y == 0)))
fn = int(np.sum(~pred & (test_y == 1)))
tn = int(np.sum(~pred & (test_y == 0)))
cost = fn * FN_COST + fp * FP_COST

st.table(pd.DataFrame(
    {
        "Guest cancelled": [f"Resold & cancelled: {tp:,}", f"Held & cancelled: {fn:,}"],
        "Guest arrived": [f"Resold & guest arrived: {fp:,}", f"Held & guest arrived: {tn:,}"],
    },
    index=["Resold", "Held"],
))

m1, m2, m3 = st.columns(3)
m1.metric("Walked guests", f"{fp:,}")
m2.metric("Missed cancellations", f"{fn:,}")
m3.metric("Total cost", eur(cost))

non_refund_cost = comparison["Non Refund rule"]["cost_eur"]
diff = cost - non_refund_cost
if diff < 0:
    vs = f"{eur(-diff)} less than the Non Refund rule"
elif diff > 0:
    vs = f"{eur(diff)} more than the Non Refund rule"
else:
    vs = "the same as the Non Refund rule"
st.write(
    f"At a threshold of {t:.2f}, the model would have walked {fp:,} guests and missed "
    f"{fn:,} cancellations from April to August 2017, costing {eur(cost)} — {vs}."
)
st.caption(f"Costs assumed: {eur(FN_COST)} for a missed cancellation, {eur(FP_COST)} for a walked guest.")

# 4. Limits
st.header("Limits — when not to trust it")
worst = max(segments, key=lambda s: segments[s]["error_rate"])
w = segments[worst]
train_start, train_end = art["train_dates"]
st.markdown(
    f"- **Weakest segment:** {worst}. The model was wrong on {w['error_rate']:.1%} of {worst} test bookings, "
    f"and {worst} is {w['rows'] / len(test_y):.1%} of all test bookings.\n"
    f"- **Data:** trained on City Hotel (Lisbon) arrivals from {nice_date(train_start)} to {nice_date(train_end)}; "
    f"tested on {nice_date(test_start)} to {nice_date(test_end)}.\n"
    f"- **Do not use for:** the Resort Hotel, pricing decisions, or bookings outside the ranges below.\n"
    f"- **Walk cost is incomplete:** it does not include transport or lost goodwill. "
    f"If those are large, the threshold should be higher."
)

st.subheader("Input ranges seen in training")


def show(col, v):
    if col == "arrival_month":
        return calendar.month_name[v]
    if col == "is_repeated_guest":
        return "Yes" if v else "No"
    return f"{v:,}" if NUM[col]["integer"] else f"{v:,.2f}"


ranges = pd.DataFrame(
    [{"Input": LABELS[c], "Min": show(c, r["min"]), "Max": show(c, r["max"])} for c, r in NUM.items()]
).set_index("Input")
st.table(ranges)
cats = pd.DataFrame(
    [{"Input": LABELS[c], "Values seen": ", ".join(v["categories"])} for c, v in CAT.items()]
).set_index("Input")
st.table(cats)
