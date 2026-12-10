import math
import pandas as pd
import streamlit as st


def set_demo(on, group_b):
    st.session_state.controller = on
    st.session_state.load_a = 80
    st.session_state.load_b = group_b
    st.session_state.load_c = 80
    st.session_state.period = 30


st.set_page_config(page_title="GPU Power Controller", layout="wide")
st.title("GPU Power-Shaping Controller")
st.write("Explore how staggering GPU workloads changes total power demand.")
st.caption("Simulated values, not live GPU or grid measurements.")

if "controller" not in st.session_state:
    set_demo(True, 80)

st.sidebar.header("Demo presets")
st.sidebar.button("Baseline (OFF)", key="preset_baseline",
                  on_click=set_demo, args=(False, 80))
st.sidebar.button("Equal workloads (ON)", key="preset_equal",
                  on_click=set_demo, args=(True, 80))
st.sidebar.button("Unequal workloads (ON)", key="preset_unequal",
                  on_click=set_demo, args=(True, 40))
st.sidebar.caption("Presets use a 30-second cycle and set Groups A and C to 80%.")

st.sidebar.header("Controls")
controller = st.sidebar.toggle("Controller ON", key="controller")
load_a = st.sidebar.slider("Group A workload (%)", 0, 100, key="load_a")
load_b = st.sidebar.slider("Group B workload (%)", 0, 100, key="load_b")
load_c = st.sidebar.slider("Group C workload (%)", 0, 100, key="load_c")
period = st.sidebar.slider("Workload cycle (seconds)", 10, 60, key="period")

if controller:
    st.success("Controller ON - staggered workloads")
    selected_label = "Controller ON: staggered (MW)"
else:
    st.info("Controller OFF - synchronized workloads")
    selected_label = "Controller OFF: synchronized (MW)"

times = list(range(120))
without_control = []
with_control = []
groups = [[], [], []]

# Each group starts at 5 MW. A sine wave models its repeating workload.
for t in times:
    normal_total = 0
    selected_total = 0
    phase = 2 * math.pi * t / period

    for group, load in enumerate([load_a, load_b, load_c]):
        size = 20 * load / 100
        normal_power = 5 + size * (1 + math.sin(phase)) / 2
        power = normal_power

        if controller:
            # Spread the three groups evenly across the cycle.
            offset = group * 2 * math.pi / 3
            power = 5 + size * (1 + math.sin(phase + offset)) / 2

        normal_total += normal_power
        selected_total += power
        groups[group].append(power)

    without_control.append(normal_total)
    with_control.append(selected_total)

original_range = max(without_control) - min(without_control)
new_range = max(with_control) - min(with_control)

# Treat tiny rounding errors as zero.
if new_range < 1e-9:
    new_range = 0.0

if original_range > 1e-9:
    reduction = 100 * (original_range - new_range) / original_range
    reduction_text = f"{reduction:.1f}%"
else:
    reduction_text = "N/A"

left, right = st.columns(2)
left.metric("Peak demand without controller", f"{max(without_control):.1f} MW")
right.metric("Peak demand with current settings", f"{max(with_control):.1f} MW")

a, b, c = st.columns(3)
a.metric("Fluctuation without controller", f"{original_range:.1f} MW")
b.metric("Fluctuation with current settings", f"{new_range:.1f} MW")
c.metric("Fluctuation reduction", reduction_text)
st.caption("Fluctuation = highest demand minus lowest demand.")

if original_range <= 1e-9:
    st.caption("All groups are idle, so there is no fluctuation to reduce.")
elif controller and load_a == load_b == load_c:
    st.caption("Equal repeating workloads cancel ideally. 100% means less fluctuation, not less energy.")

st.subheader("Total power demand")
chart = pd.DataFrame({
    "Time (seconds)": times,
    "Without controller (MW)": without_control,
    selected_label: with_control,
}).set_index("Time (seconds)")
st.line_chart(chart, x_label="Time (seconds)", y_label="Power demand (MW)")

if controller:
    st.caption("Both lines use the same workload settings, with different timing.")
else:
    st.caption("With the controller OFF, both lines overlap.")

st.subheader("GPU groups")
group_chart = pd.DataFrame({
    "Time (seconds)": times,
    "Group A (MW)": groups[0],
    "Group B (MW)": groups[1],
    "Group C (MW)": groups[2],
}).set_index("Time (seconds)")
st.line_chart(group_chart, x_label="Time (seconds)", y_label="Power demand (MW)")

if controller:
    st.caption(f"Cycle offsets: A = 0 s, B = {period / 3:.1f} s, C = {2 * period / 3:.1f} s.")
else:
    st.caption("The groups rise and fall together. Equal group lines overlap.")
st.caption("Each group represents many GPUs.")

st.subheader("How it works")
st.write("Without control, all three groups rise and fall together. With control, their cycles are offset so their peaks occur at different times.")
st.write("This model only changes workload timing. It does not demonstrate energy savings, resonance detection, temperature protection, or guaranteed grid stability.")
st.caption("Real workloads would be less predictable than these repeating patterns.")
