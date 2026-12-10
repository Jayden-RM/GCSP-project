import math
import pandas as pd
import streamlit as st

st.set_page_config(page_title="GPU Power Controller", page_icon="⚡", layout="wide")
st.title("GPU Power-Shaping Controller")
st.write("Explore how staggering GPU workloads can reduce changes in total power demand.")
st.caption("Educational simulation using invented values, not live GPU or grid measurements.")

st.sidebar.header("Controls")
controller = st.sidebar.toggle("Controller ON", value=True)
load_a = st.sidebar.slider("Group A workload (%)", 0, 100, 80)
load_b = st.sidebar.slider("Group B workload (%)", 0, 100, 80)
load_c = st.sidebar.slider("Group C workload (%)", 0, 100, 80)
period = st.sidebar.slider("Workload cycle (seconds)", 10, 60, 30)

# Each group uses 5 MW at idle and up to 25 MW at full workload.
# A sine wave represents a repeating workload cycle.
times = list(range(120))
without_control = []
with_control = []
groups = [[], [], []]

for t in times:
    synchronized_total = 0
    staggered_total = 0
    for group, load in enumerate([load_a, load_b, load_c]):
        phase = 2 * math.pi * t / period
        normal_power = 5 + 20 * load / 100 * (1 + math.sin(phase)) / 2
        # Separate the three groups by one third of a cycle.
        shifted_power = 5 + 20 * load / 100 * (1 + math.sin(phase + group * 2 * math.pi / 3)) / 2
        synchronized_total += normal_power
        staggered_total += shifted_power
        groups[group].append(shifted_power if controller else normal_power)
    without_control.append(synchronized_total)
    with_control.append(staggered_total if controller else synchronized_total)

# Compare the power range, not energy savings.
original_range = max(without_control) - min(without_control)
new_range = max(with_control) - min(with_control)
reduction = 100 * (original_range - new_range) / original_range if original_range > 0 else 0

a, b, c = st.columns(3)
a.metric("Peak demand", f"{max(with_control):.1f} MW")
b.metric("Peak-to-peak fluctuation", f"{new_range:.1f} MW")
c.metric("Fluctuation reduction", f"{reduction:.1f}%")

st.subheader("Total power demand")
chart = pd.DataFrame({
    "Time (seconds)": times,
    "Without controller (MW)": without_control,
    "Selected output (MW)": with_control,
}).set_index("Time (seconds)")
st.line_chart(chart, x_label="Time (seconds)", y_label="Power demand (MW)")
st.caption("With the controller OFF, both lines overlap.")

st.subheader("GPU groups")
group_chart = pd.DataFrame({
    "Time (seconds)": times,
    "Group A (MW)": groups[0],
    "Group B (MW)": groups[1],
    "Group C (MW)": groups[2],
}).set_index("Time (seconds)")
st.line_chart(group_chart, x_label="Time (seconds)", y_label="Power demand (MW)")

st.subheader("How it works")
st.write("Without control, all three groups rise and fall together. With control, their cycles are offset so they do not all reach peak demand at the same time.")
st.write("This model changes workload timing. It does not demonstrate energy savings, real resonance detection, temperature protection, or guaranteed grid stability.")
st.caption("Equal workloads cancel the modeled oscillations almost completely. Real workloads would be less predictable.")
