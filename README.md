# Logic Detective

Automated digital circuit verification: simulate a gate-level circuit over many
input vectors, compare against a reference, and localize the faulty gate.

## Run
    python -m venv .venv ; .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    streamlit run ui\app.py
    python -m core.run examples\full_adder.net --inject --seed 3
    python -m core.bench
    python -m pytest -q

## How it works
1. Parse a text netlist into a Circuit (clear errors for bad input)
2. Topologically sort gates (detects combinational loops)
3. Bit-parallel simulation: every wire is a Python int, one bit per test vector
4. Test generation: exhaustive up to 20 inputs, else random + corner cases
5. Compare with a golden netlist or Python reference model
6. Localize: fan-in cone of failing outputs, then rank gates by repair effect

## Scope
In: combinational gate-level logic. Out: sequential logic, delays, x/z values.

## Results
(paste benchmarks.csv table and fault-campaign numbers here)
