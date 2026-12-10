import math

import pandas as pd
import streamlit as st


def apply_preset(controller, load_b):
    """Reset the demo through widget keys before Streamlit reruns the page."""
    st.session_state.update(
        controller=controller, load_a=80, load_b=load_b, load_c=80, period=30
    )


st.set_page_config(page_title="GPU Power Controller", page_icon="?", layout="wide")
st.title("GPU Power-Shaping Controller")
st.write("Explore how staggering GPU workloads can reduce changes in total power demand.")
st.caption("Educational simulation using invented values, not live GPU or grid measurements.")

defaults = dict(controller=True, load_a=80, load_b=80, load_c=80, period=30)
for key, value in defaults.items():
    st.session_state.setdefault(key, value)

st.sidebar.header("Demo presets")
st.sidebar.button(
    "Baseline (OFF)", key="preset_baseline", on_click=apply_preset, args=(False, 80)
)
st.sidebar.button(
    "Equal workloads (ON)", key="preset_equal", on_click=apply_preset, args=(True, 80)
)
st.sidebar.button(
    "Unequal workloads (ON)", key="preset_unequal", on_click=apply_preset, args=(True, 40)
)
st.sidebar.caption("Presets reset the cycle to 30 seconds and Groups A and C to 80%.")

st.sidebar.header("Controls")
controller = st.sidebar.toggle("Controller ON", key="controller")
load_a = st.sidebar.slider("Group A workload (%)", 0, 100, key="load_a")
load_b = st.sidebar.slider("Group B workload (%)", 0, 100, key="load_b")
load_c = st.sidebar.slider("Group C workload (%)", 0, 100, key="load_c")
period = st.sidebar.slider("Workload cycle (seconds)", 10, 60, key="period")

if controller:
    st.success("Controller ON - staggered workloads")
else:
    st.info("Controller OFF - synchronized workloads")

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

# Compare the power range, not energy savings. Ignore floating-point noise.
original_range = max(without_control) - min(without_control)
new_range = max(with_control) - min(with_control)
if new_range < 1e-9:
    new_range = 0.0
reduction = (
    100 * (original_range - new_range) / original_range
    if original_range > 1e-9 else None
)

peak_baseline, peak_selected = st.columns(2)
peak_baseline.metric("Peak demand � without controller", f"{max(without_control):.1f} MW")
peak_selected.metric("Peak demand � selected output", f"{max(with_control):.1f} MW")

a, b, c = st.columns(3)
a.metric("Fluctuation � without controller", f"{original_range:.1f} MW")
b.metric("Fluctuation � selected output", f"{new_range:.1f} MW")
c.metric("Fluctuation reduction", f"{reduction:.1f}%" if reduction is not None else "-")
st.caption("Fluctuation = highest demand minus lowest demand over the displayed time window.")
if reduction is None:
    st.caption("No baseline fluctuation to reduce: all three groups remain at their idle power.")
elif controller and load_a == load_b == load_c:
    st.caption("Ideal cancellation for equal repeating workloads; 100% refers to fluctuation, not energy use.")

st.subheader("Total power demand")
selected_label = "Controller ON: staggered (MW)" if controller else "Controller OFF: synchronized (MW)"
chart = pd.DataFrame({
    "Time (seconds)": times,
    "Without controller (MW)": without_control,
    selected_label: with_control,
}).set_index("Time (seconds)")
st.line_chart(chart, x_label="Time (seconds)", y_label="Power demand (MW)")
if controller:
    st.caption("Compare staggered output with synchronized demand at the same workload settings.")
else:
    st.caption("With the controller OFF, both lines overlap because they show the same demand.")

st.subheader("GPU groups")
group_chart = pd.DataFrame({
    "Time (seconds)": times,
    "Group A (MW)": groups[0],
    "Group B (MW)": groups[1],
    "Group C (MW)": groups[2],
}).set_index("Time (seconds)")
st.line_chart(group_chart, x_label="Time (seconds)", y_label="Power demand (MW)")
if controller:
    st.caption(f"Cycle offsets: A = 0 s, B = {period / 3:.1f} s, C = {2 * period / 3:.1f} s. Each group represents many GPUs.")
else:
    st.caption("All three cycles are synchronized. Equal group curves overlap. Each group represents many GPUs.")

st.subheader("How it works")
st.write("Without control, all three groups rise and fall together. With control, their cycles are offset so they do not all reach peak demand at the same time.")
st.write("This model changes workload timing. It does not demonstrate energy savings, real resonance detection, temperature protection, or guaranteed grid stability.")
st.caption("Equal workloads cancel the modeled oscillations almost completely. Real workloads would be less predictable.")
