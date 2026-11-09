# GCSP-project

Simple GPU power-shaping controller demo built with Streamlit. Adjust the three workload sliders and toggle the controller to compare synchronized and staggered power demand.

All values are simulated. The controller offsets repeating GPU workloads by one third of a cycle. Fluctuation reduction measures the change in peak-to-peak power, not energy savings.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy

In Streamlit Community Cloud, select `Jayden-RM/GCSP-project`, branch `main`, and main file `app.py`. Streamlit needs private-repository access because this repo is private.
