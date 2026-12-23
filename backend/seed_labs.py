from sqlalchemy import text
from .database import SessionLocal, engine
from . import models

# Reusable control presets for zero-budget instant interactivity
CTRL = {
    "rlc": [
        {"key": "resistance_ohm", "label": "Resistance (Ω)", "min": 5, "max": 100, "step": 1, "default": 20},
        {"key": "inductance_mh", "label": "Inductance (mH)", "min": 10, "max": 500, "step": 10, "default": 100},
        {"key": "capacitance_uf", "label": "Capacitance (µF)", "min": 1, "max": 100, "step": 1, "default": 25},
        {"key": "frequency_hz", "label": "AC Frequency (Hz)", "min": 10, "max": 300, "step": 1, "default": 60},
    ],
    "thin_lens": [
        {"key": "focal_length_cm", "label": "Focal Length f (cm)", "min": 5, "max": 40, "step": 1, "default": 15},
        {"key": "object_dist_cm", "label": "Object Distance d₀ (cm)", "min": 5, "max": 100, "step": 1, "default": 45},
    ],
    "titration": [
        {"key": "acid_vol_ml", "label": "HCl Volume (mL)", "min": 10, "max": 50, "step": 5, "default": 25},
        {"key": "acid_molarity", "label": "HCl Molarity (M)", "min": 0.05, "max": 0.5, "step": 0.05, "default": 0.1},
        {"key": "base_molarity", "label": "NaOH Molarity (M)", "min": 0.05, "max": 0.5, "step": 0.05, "default": 0.1},
        {"key": "added_base_ml", "label": "NaOH Added (mL)", "min": 0, "max": 60, "step": 1, "default": 10},
    ],
    "diode": [
        {"key": "voltage_v", "label": "Forward Voltage (V)", "min": 0.1, "max": 1.0, "step": 0.02, "default": 0.65},
        {"key": "temp_c", "label": "Temperature (°C)", "min": 0, "max": 100, "step": 5, "default": 27},
        {"key": "ideality", "label": "Ideality Factor (n)", "min": 1.0, "max": 2.0, "step": 0.1, "default": 1.5},
    ],
    "logic_gates": [
        {"key": "input_a", "label": "Input A (0 or 1)", "min": 0, "max": 1, "step": 1, "default": 1},
        {"key": "input_b", "label": "Input B (0 or 1)", "min": 0, "max": 1, "step": 1, "default": 0},
    ],
    "sampling": [
        {"key": "signal_freq_hz", "label": "Signal Freq fₘ (Hz)", "min": 1, "max": 15, "step": 1, "default": 5},
        {"key": "sample_freq_hz", "label": "Sampling Freq fₛ (Hz)", "min": 2, "max": 40, "step": 1, "default": 12},
        {"key": "amplitude", "label": "Amplitude (V)", "min": 0.5, "max": 2.0, "step": 0.1, "default": 1.0},
    ],
    "cpu_scheduling": [
        {"key": "burst_p1", "label": "P1 Burst (ms)", "min": 1, "max": 15, "step": 1, "default": 8},
        {"key": "burst_p2", "label": "P2 Burst (ms)", "min": 1, "max": 15, "step": 1, "default": 4},
        {"key": "burst_p3", "label": "P3 Burst (ms)", "min": 1, "max": 15, "step": 1, "default": 6},
        {"key": "burst_p4", "label": "P4 Burst (ms)", "min": 1, "max": 15, "step": 1, "default": 2},
        {"key": "quantum", "label": "RR Quantum (ms)", "min": 1, "max": 10, "step": 1, "default": 3},
    ],
    "leaky_bucket": [
        {"key": "incoming_rate_mbps", "label": "Incoming Rate (Mbps)", "min": 1, "max": 20, "step": 1, "default": 10},
        {"key": "output_rate_mbps", "label": "Output Rate (Mbps)", "min": 1, "max": 20, "step": 1, "default": 6},
        {"key": "bucket_size_mb", "label": "Bucket Capacity (Mb)", "min": 5, "max": 50, "step": 1, "default": 20},
        {"key": "duration_s", "label": "Duration (s)", "min": 2, "max": 12, "step": 1, "default": 6},
    ],
    "crc": [
        {"key": "data_bits", "label": "Payload Data (bits)", "min": 4, "max": 64, "step": 4, "default": 16},
        {"key": "crc_degree", "label": "CRC Polynomial (bits)", "min": 4, "max": 32, "step": 4, "default": 16},
        {"key": "error_rate_pct", "label": "Bit Error Rate (%)", "min": 0.5, "max": 15, "step": 0.5, "default": 5.0},
    ],
    "dijkstra": [
        {"key": "link_weight_ab", "label": "Link A→B Cost", "min": 1, "max": 15, "step": 1, "default": 4},
        {"key": "link_weight_bc", "label": "Link B→C Cost", "min": 1, "max": 15, "step": 1, "default": 5},
        {"key": "link_weight_ad", "label": "Link A→D Cost", "min": 1, "max": 15, "step": 1, "default": 2},
        {"key": "link_weight_dc", "label": "Link D→C Cost", "min": 1, "max": 15, "step": 1, "default": 8},
    ],
    "rsa_caesar": [
        {"key": "plaintext_num", "label": "Plaintext M (<55)", "min": 2, "max": 60, "step": 1, "default": 7},
        {"key": "caesar_shift", "label": "Caesar Shift Key", "min": 0, "max": 25, "step": 1, "default": 3},
    ],
    "diffie_hellman": [
        {"key": "alice_private_a", "label": "Alice Private Key (a)", "min": 2, "max": 20, "step": 1, "default": 6},
        {"key": "bob_private_b", "label": "Bob Private Key (b)", "min": 2, "max": 20, "step": 1, "default": 15},
    ],
    "gradient_descent": [
        {"key": "learning_rate", "label": "Learning Rate (α)", "min": 0.02, "max": 1.2, "step": 0.02, "default": 0.15},
        {"key": "iterations", "label": "Iterations", "min": 2, "max": 40, "step": 1, "default": 15},
        {"key": "start_w", "label": "Initial Weight (w₀)", "min": -6, "max": 8, "step": 0.5, "default": -4.0},
    ],
    "kmeans_elbow": [
        {"key": "clusters_k", "label": "Clusters (K)", "min": 1, "max": 10, "step": 1, "default": 3},
        {"key": "data_spread", "label": "Dataset Spread", "min": 0.5, "max": 3.0, "step": 0.25, "default": 1.0},
    ],
    "normal_stats": [
        {"key": "mean_mu", "label": "Mean (μ)", "min": 20, "max": 80, "step": 2, "default": 50},
        {"key": "std_dev", "label": "Std Dev (σ)", "min": 2, "max": 25, "step": 1, "default": 10},
        {"key": "probe_x", "label": "Probe Value (x)", "min": 5, "max": 95, "step": 1, "default": 60},
    ],
    "am_mod": [
        {"key": "message_amp", "label": "Message Amp Aₘ (V)", "min": 0.2, "max": 2.0, "step": 0.1, "default": 0.8},
        {"key": "carrier_amp", "label": "Carrier Amp A꜀ (V)", "min": 0.5, "max": 2.0, "step": 0.1, "default": 1.0},
        {"key": "message_freq_hz", "label": "Message Freq fₘ (Hz)", "min": 1, "max": 5, "step": 0.5, "default": 2},
        {"key": "carrier_freq_hz", "label": "Carrier Freq f꜀ (Hz)", "min": 10, "max": 40, "step": 2, "default": 20},
    ],
    "fm_mod": [
        {"key": "freq_dev_hz", "label": "Freq Deviation Δf (Hz)", "min": 1, "max": 15, "step": 1, "default": 5},
        {"key": "message_freq_hz", "label": "Message Freq fₘ (Hz)", "min": 1, "max": 6, "step": 0.5, "default": 2},
        {"key": "carrier_freq_hz", "label": "Carrier Freq f꜀ (Hz)", "min": 8, "max": 30, "step": 2, "default": 16},
    ],
    "timer_555": [
        {"key": "r1_kohm", "label": "R₁ (kΩ)", "min": 1, "max": 100, "step": 1, "default": 10},
        {"key": "r2_kohm", "label": "R₂ (kΩ)", "min": 1, "max": 100, "step": 1, "default": 10},
        {"key": "c_uf", "label": "Capacitor C (µF)", "min": 1, "max": 50, "step": 1, "default": 10},
    ],
    "opamp": [
        {"key": "input_voltage_v", "label": "Input Vin (V)", "min": 0.1, "max": 2.0, "step": 0.1, "default": 1.0},
        {"key": "r1_kohm", "label": "R₁ (kΩ)", "min": 1, "max": 50, "step": 1, "default": 10},
        {"key": "rf_kohm", "label": "Feedback Rf (kΩ)", "min": 10, "max": 200, "step": 10, "default": 50},
        {"key": "supply_rail_v", "label": "Supply Rail ±V (V)", "min": 5, "max": 18, "step": 1, "default": 12},
    ],
    "active_filter": [
        {"key": "res_kohm", "label": "Resistor R (kΩ)", "min": 1, "max": 50, "step": 1, "default": 10},
        {"key": "cap_nf", "label": "Capacitor C (nF)", "min": 1, "max": 100, "step": 1, "default": 16},
        {"key": "test_freq_hz", "label": "Test Freq (Hz)", "min": 50, "max": 20000, "step": 50, "default": 1000},
    ],
    "dc_motor": [
        {"key": "supply_voltage_v", "label": "Supply Voltage V (V)", "min": 100, "max": 250, "step": 10, "default": 220},
        {"key": "armature_res_ohm", "label": "Armature Rₐ (Ω)", "min": 0.5, "max": 5.0, "step": 0.5, "default": 1.0},
        {"key": "armature_current_a", "label": "Armature Current Iₐ (A)", "min": 2, "max": 50, "step": 1, "default": 15},
        {"key": "flux_factor", "label": "Field Flux Factor", "min": 0.5, "max": 2.0, "step": 0.1, "default": 1.0},
    ],
    "complexity": [
        {"key": "input_size_n", "label": "Input Size (n)", "min": 4, "max": 64, "step": 2, "default": 16},
    ],
    "hybrid": [
        {"key": "workload_pct", "label": "Workload (%)", "min": 10, "max": 100, "step": 5, "default": 50},
        {"key": "scale_factor", "label": "Scale / Resources", "min": 0.5, "max": 5.0, "step": 0.5, "default": 2.0},
    ],
}


def _step(num, instruction, hint, rule=None):
    return {
        "step_number": num,
        "instruction": instruction,
        "hint": hint,
        "target_rule": rule or {"type": "observe"},
    }


def _exp(exp_id, title, solver, theory, steps=None):
    return {
        "id": exp_id,
        "title": title,
        "solver": solver,
        "theory": theory,
        "controls": CTRL[solver],
        "steps": steps or [
            _step(1, f"Explore the controls for '{title}' and observe how readings update live.", "Ask the AI Tutor for the governing formula or real-world meaning.")
        ],
    }


def _ensure_schema():
    """Rebuilds labs & lab_steps tables cleanly if old DB lacks Year or experiments column."""
    with engine.connect() as conn:
        res = conn.execute(text("PRAGMA table_info(labs)")).fetchall()
        cols = {row[1] for row in res}
        if cols and ("year" not in cols or "experiments" not in cols):
            conn.execute(text("DROP TABLE IF EXISTS lab_steps"))
            conn.execute(text("DROP TABLE IF EXISTS experiment_sessions"))
            conn.execute(text("DROP TABLE IF EXISTS labs"))
            conn.commit()
    models.Base.metadata.create_all(bind=engine)


# Discipline-specific extra experiments so every lab has 10 meaningful, unique experiments
_EXTRA_EXP_POOLS = {
    "Chemistry": [
        ("Acid-Base Equivalence Curve Analysis", "titration", "Locate the steep pH jump around the equivalence point and compare endpoint sharpness."),
        ("Weak vs Strong Titrant Sensitivity", "titration", "Observe how molarity ratios shift the neutral point volume."),
        ("Buffer Region Stability Check", "titration", "Test small base additions before equivalence to verify minimal pH change."),
        ("Analytical Precision & Gaussian Spread", "normal_stats", "Compute mean, standard deviation, and outlier z-scores for repeated titrations."),
        ("Calibration Error Distribution", "normal_stats", "Inspect systematic vs random spread in volumetric glassware readings."),
        ("Reagent Concentration Scaling", "hybrid", "Compare reaction rate and throughput across molarity and volume scales."),
        ("Thermal Conductivity / Diode Sensor Check", "diode", "Model a thermistor/diode temperature probe used in calorimetry setups."),
        ("Spectrophotometer Signal Sampling", "sampling", "Verify adequate sampling rate when digitizing absorbance curves."),
    ],
    "Physics": [
        ("Focal Length vs Magnification Sweep", "thin_lens", "Measure image distance and magnification across object positions beyond and inside 2F."),
        ("Virtual Image Formation (d₀ < f)", "thin_lens", "Move the object inside the focal length to produce an upright virtual image."),
        ("Optical Bench Error Distribution", "normal_stats", "Analyze repeated focal-length measurement spread using normal statistics."),
        ("Wave Superposition & Beat Frequency", "sampling", "Compare signal and sampling frequencies to observe constructive/destructive beats."),
        ("Nyquist Aliasing Demonstration", "sampling", "Sample below 2·fₘ to trigger aliasing distortion and inspect reconstructed waves."),
        ("RC Low-Pass Cutoff Frequency", "active_filter", "Determine the -3 dB corner frequency f꜀ = 1 / (2πRC)."),
        ("Series RLC Resonance Peak", "rlc", "Match inductive and capacitive reactances so phase angle approaches 0°."),
        ("Semiconductor Diode Turn-On Curve", "diode", "Plot forward I–V exponential behavior and observe temperature drift."),
    ],
    "Electrical": [
        ("Series RLC Impedance & Phase Angle", "rlc", "Vary R, L, and C to track capacitive vs inductive reactance dominance."),
        ("Resonant Frequency Quality Factor", "rlc", "Measure sharpness of resonance as resistance R decreases."),
        ("DC Motor Back-EMF & Speed Control", "dc_motor", "Adjust supply voltage and field flux to analyze speed-torque response."),
        ("Armature Resistance Power Loss", "dc_motor", "Evaluate I²Rₐ copper losses and motor efficiency under heavy current."),
        ("PWM Duty-Cycle Timing (IC 555)", "timer_555", "Tune R₁, R₂, and C to adjust switching frequency and duty cycle."),
        ("Op-Amp Signal Conditioning Gain", "opamp", "Compute closed-loop voltage gain and detect supply-rail clipping."),
        ("Active Filter Harmonic Attenuation", "active_filter", "Test filter roll-off against higher-order harmonic frequencies."),
        ("Power Diode Thermal Conduction", "diode", "Inspect forward voltage drop and thermal runaway thresholds."),
        ("Protective Relay Logic Interlocks", "logic_gates", "Verify AND/OR/XOR trip conditions for binary fault inputs."),
        ("Meter Error & Uncertainty Analysis", "normal_stats", "Quantify calibration spread across repeated instrument readings."),
    ],
    "ECE": [
        ("AM Modulation Index & Over-Modulation", "am_mod", "Vary message amplitude Aₘ relative to carrier A꜀ and spot envelope distortion."),
        ("FM Deviation & Carson's Bandwidth", "fm_mod", "Calculate modulation index β = Δf / fₘ and total transmission bandwidth."),
        ("Nyquist Sampling & Aliasing Check", "sampling", "Confirm distortion-free reconstruction when fₛ ≥ 2·fₘ."),
        ("IC 555 Astable Clock Generator", "timer_555", "Design square-wave clock frequency and duty cycle with R₁, R₂, C."),
        ("Op-Amp Inverting/Non-Inverting Gain", "opamp", "Test closed-loop gain linearity and output clipping rails."),
        ("First-Order Active Low-Pass Filter", "active_filter", "Sweep test frequency past f꜀ to verify -3 dB attenuation."),
        ("PN Junction Diode Characteristics", "diode", "Examine Shockley exponential current and ideality factor effects."),
        ("CMOS Universal Logic Truth Table", "logic_gates", "Verify NAND, NOR, and XOR gate responses for all binary input pairs."),
        ("RF Impedance Matching (RLC)", "rlc", "Tune resonant frequency for maximum power transfer."),
        ("Noise Floor & Histogram Analysis", "normal_stats", "Measure signal variance and outlier z-scores in noisy channels."),
    ],
    "Data Analytics": [
        ("Gradient Descent Learning-Rate Sweep", "gradient_descent", "Compare slow, optimal, and oscillating α values on a quadratic loss surface."),
        ("Over-Stepping & Loss Divergence", "gradient_descent", "Trigger oscillation at high learning rates and restore smooth convergence."),
        ("K-Means Elbow Method Evaluation", "kmeans_elbow", "Plot WCSS across cluster counts K to identify the optimal elbow point."),
        ("High-Spread Cluster Sensitivity", "kmeans_elbow", "Increase dataset spread and observe how cluster inertia responds."),
        ("Gaussian Distribution & Z-Score Probe", "normal_stats", "Compute z-score and probability density as mean μ and σ shift."),
        ("Outlier & Skewness Detection", "normal_stats", "Test extreme probe values beyond ±2σ to flag statistical anomalies."),
        ("Pipeline Batch Scaling & Latency", "hybrid", "Balance dataset workload against compute capacity to stay under SLA."),
        ("Algorithm Time Complexity Scaling", "complexity", "Compare O(log n), O(n), O(n log n), and O(n²) growth across input sizes."),
        ("Feature Hash / Bitwise Logic Ops", "logic_gates", "Verify binary masking rules used in feature encoding."),
        ("Streaming Data Rate Limiting", "leaky_bucket", "Smooth bursty ingestion streams to avoid buffer overflow drops."),
    ],
    "AI": [
        ("Structured Output Formatting Test", "hybrid", "Compare free-form prompts against explicit JSON/table output constraints."),
        ("Role & Persona Framing Analysis", "hybrid", "Measure response quality when specifying audience level and domain role."),
        ("Iterative Prompt Refinement Loop", "gradient_descent", "Simulate converging toward higher output accuracy over refinement passes."),
        ("Temperature & Consistency Spread", "normal_stats", "Track variation across repeated generations using mean and std dev."),
        ("Context Window Load vs Latency", "hybrid", "Balance prompt token workload against model throughput scale."),
        ("Hallucination Guardrail Verification", "normal_stats", "Probe outlier claims beyond normal confidence bounds."),
        ("Few-Shot Example Count Scaling", "complexity", "Compare token cost growth as example count n increases."),
        ("Prompt Injection & Rate Limiting", "leaky_bucket", "Model request throttling and burst safety on an AI API endpoint."),
    ],
    "IoT": [
        ("MQTT Broker Throughput Scaling", "hybrid", "Balance sensor publish rate against gateway compute capacity."),
        ("Edge Gateway Traffic Shaping", "leaky_bucket", "Buffer bursty telemetry spikes and prevent dropped sensor frames."),
        ("PWM Actuator Duty-Cycle Control", "timer_555", "Adjust R₁, R₂, and C for precise servo/relay pulse timing."),
        ("Sensor Threshold Alarm Logic", "logic_gates", "Verify digital alert outputs across binary threshold combinations."),
        ("Analog Sensor Signal Filtering", "active_filter", "Attenuate high-frequency noise from raw transducer readings."),
        ("Sampling Rate vs Sensor Bandwidth", "sampling", "Ensure ADC sampling frequency satisfies Nyquist criteria."),
        ("Telemetry Latency Queue Model", "cpu_scheduling", "Compare FCFS, SJF, and Round-Robin scheduling for edge tasks."),
        ("Device Anomaly & Z-Score Alerting", "normal_stats", "Flag abnormal sensor readings beyond ±2σ from baseline."),
    ],
    "CS": [
        ("Time Complexity Growth Comparison", "complexity", "Compare binary search, linear search, merge sort, and bubble sort operations as n grows."),
        ("CPU Scheduling: FCFS vs SJF vs RR", "cpu_scheduling", "Vary process burst times and quantum to minimize average waiting time."),
        ("Round-Robin Quantum Tuning", "cpu_scheduling", "Compare small vs large time quanta on turnaround and wait latency."),
        ("Leaky Bucket Congestion Control", "leaky_bucket", "Test incoming burst rates against output drain rate and bucket size."),
        ("CRC Error Detection Probability", "crc", "Adjust payload bits, polynomial width, and bit-error rate to track overhead."),
        ("Dijkstra Shortest-Path Routing", "dijkstra", "Modify link weights to trigger route switches between A→B→C and A→D→C."),
        ("Symmetric & Asymmetric Cipher Check", "rsa_caesar", "Encrypt and decrypt plaintext values with Caesar shift and RSA keys."),
        ("Diffie-Hellman Session Key Exchange", "diffie_hellman", "Verify Alice and Bob derive identical shared secrets over a public channel."),
        ("Bitwise Logic & Masking Operations", "logic_gates", "Test AND, OR, XOR, and NAND outputs for binary control flags."),
        ("System Load & SLA Latency Scaling", "hybrid", "Balance concurrent workload against server scale factor to prevent timeouts."),
        ("Statistical Runtime Profiling", "normal_stats", "Measure average execution latency, variance, and outlier runs."),
    ],
}


def _expand_labs_to_10(catalog):
    """Ensures every lab in the catalog has exactly 10 unique, discipline-relevant experiments."""
    for item in catalog:
        exps = item["experiments"]
        if len(exps) >= 10:
            continue
        existing_titles = {e["title"].lower() for e in exps}
        slug = item["slug"]
        disc = item.get("discipline", "CS")
        pool = _EXTRA_EXP_POOLS.get(disc, _EXTRA_EXP_POOLS["CS"]) + _EXTRA_EXP_POOLS["CS"]
        idx = len(exps) + 1
        for title, solver, theory in pool:
            if len(exps) >= 10:
                break
            if title.lower() in existing_titles:
                continue
            existing_titles.add(title.lower())
            exp_id = f"{slug}-x{idx}"
            exps.append(
                _exp(
                    exp_id,
                    title,
                    solver,
                    theory,
                    steps=[
                        _step(1, f"Observe the default readings for '{title}'.", "Check the telemetry cards and live scope waveform before adjusting parameters."),
                        _step(2, f"Vary one parameter slider at a time and note how outputs respond.", "Watch for any amber anomaly banner or peak shift on the graph."),
                        _step(3, "Ask Simu-Bot to explain the key trade-off or formula behind your current readings.", "Use the AI Tutor panel on the right for a step-by-step walkthrough."),
                    ],
                )
            )
            idx += 1



def seed_database():
    _ensure_schema()
    db = SessionLocal()

    catalog = [
        # ============ 1ST YEAR (COMMON — 1 WORKSHOP + LABS) ============
        {
            "slug": "rlc-resonance", "title": "EEE Workshop",
            "discipline": "Electrical", "year": 1, "semester": "I-I", "branches": ["ALL"],
            "category": "Workshop", "lab_mode": "Interactive Sim",
            "theory": "Hands-on electrical & electronics fundamentals: resonance, diode junctions, and basic logic.",
            "experiments": [
                _exp("eee-rlc", "Series RLC Resonance Circuit", "rlc", "Resonance occurs when XL = XC, impedance Z = R, and phase angle is 0°.", [
                    _step(1, "Observe whether the circuit is capacitive (-) or inductive (+) at 60 Hz.", "When XC > XL, phase angle is negative."),
                    _step(2, "Tune AC Frequency until Phase Angle is between -2° and +2°.", "For L=100 mH and C=25 µF, f₀ ≈ 101 Hz.", {"output_key": "phase_angle_deg", "min": -2.0, "max": 2.0}),
                ]),
                _exp("eee-diode", "PN Junction Diode V-I Characteristics", "diode", "Silicon diodes conduct sharply around 0.7 V forward bias."),
                _exp("eee-gates", "Basic Logic Gates Verification", "logic_gates", "Verify AND, OR, XOR, NAND, NOR, and XNOR truth tables."),
            ],
        },
        {
            "slug": "thin-lens-optics", "title": "Engineering Physics Lab",
            "discipline": "Physics", "year": 1, "semester": "I-I", "branches": ["ALL"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Core optics, wave superposition, and RC filter response experiments.",
            "experiments": [
                _exp("phy-lens", "Converging Thin Lens Optics", "thin_lens", "1/f = 1/do + 1/di. At do = 2f, magnification is -1.0.", [
                    _step(1, "Set Object Distance so magnification is between -1.05 and -0.95 (do = 2f).", "With f=15 cm, try do=30 cm.", {"output_key": "magnification", "min": -1.05, "max": -0.95}),
                ]),
                _exp("phy-wave", "Wave Superposition & Sampling", "sampling", "Explore sinusoidal signals and Nyquist sampling rate."),
                _exp("phy-rc", "RC Low-Pass Frequency Response", "active_filter", "Measure -3 dB cutoff frequency fc = 1/(2πRC)."),
            ],
        },
        {
            "slug": "computer-programming-lab", "title": "Computer Programming Lab (C)",
            "discipline": "CS", "year": 1, "semester": "I-I", "branches": ["ALL"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Searching, sorting, recursion, and bit-level logic fundamentals in C.",
            "experiments": [
                _exp("c-search", "Linear vs Binary Search Complexity", "complexity", "Compare O(n) linear scan against O(log n) binary search."),
                _exp("c-sort", "Bubble Sort vs Merge Sort Growth", "complexity", "Observe O(n²) vs O(n log n) operations as n scales up."),
                _exp("c-bitwise", "Bitwise Logic Operators (AND/OR/XOR)", "logic_gates", "Explore binary truth tables for bitwise C operators."),
            ],
        },
        {
            "slug": "engineering-chemistry-lab", "title": "Engineering Chemistry Lab",
            "discipline": "Chemistry", "year": 1, "semester": "I-II", "branches": ["ALL"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Volumetric titration, pH equivalence, and statistical error analysis.",
            "experiments": [
                _exp("chem-titration", "Strong Acid-Base Titration (pH Curve)", "titration", "Equivalence occurs at pH 7.0 when moles of H⁺ equal OH⁻.", [
                    _step(1, "Add NaOH until pH is between 6.5 and 7.5.", "With equal molarity and 25 mL HCl, equivalence is at 25 mL.", {"output_key": "current_ph", "min": 6.5, "max": 7.5}),
                ]),
                _exp("chem-buffer", "High-Concentration Endpoint Sensitivity", "titration", "Set acid molarity to 0.3 M and observe the steeper equivalence jump."),
                _exp("chem-stats", "Analytical Measurement Spread (Gaussian)", "normal_stats", "Analyze mean, variance, and outliers in repeated lab readings."),
            ],
        },
        {
            "slug": "data-structures-lab", "title": "Data Structures Lab",
            "discipline": "CS", "year": 1, "semester": "I-II", "branches": ["CSE", "CSE (AI&ML)", "AI&ML", "CSD", "IT"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Core stacks, queues, trees, sorting, and shortest-path graph algorithms.",
            "experiments": [
                _exp("ds-search", "Binary Search & BST Lookup", "complexity", "Compare O(log n) tree/binary lookup against O(n) scan."),
                _exp("ds-sort", "Sorting Algorithm Growth Comparison", "complexity", "Visualize O(n log n) vs O(n²) sorting cost."),
                _exp("ds-graph", "Shortest Path on Weighted Graph", "dijkstra", "Compute optimal route cost across competing paths."),
            ],
        },
        {
            "slug": "electrical-circuits-lab", "title": "Electrical Circuits Lab",
            "discipline": "Electrical", "year": 1, "semester": "I-II", "branches": ["EEE", "ECE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "AC steady-state analysis, resonance, and first-order RC filter networks.",
            "experiments": [
                _exp("ec-rlc", "Series RLC Resonance & Impedance", "rlc", "Minimize impedance Z = R by matching XL and XC."),
                _exp("ec-lpf", "First-Order RC Low-Pass Filter", "active_filter", "Determine -3 dB cutoff frequency fc = 1/(2πRC)."),
                _exp("ec-opamp", "Basic Voltage Amplifier Gain", "opamp", "Observe linear gain and supply rail clipping."),
            ],
        },

        # ============ 2ND YEAR (II-I & II-II) ============
        {
            "slug": "ads-algorithms-lab", "title": "Advanced Data Structures & Algorithms Lab",
            "discipline": "CS", "year": 2, "semester": "II-I", "branches": ["CSE", "CSE (AI&ML)", "AI&ML", "IT"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Asymptotic complexity, graph shortest paths, and dynamic programming trade-offs.",
            "experiments": [
                _exp("ads-asymp", "Asymptotic Time Complexity Lab", "complexity", "Compare O(log n), O(n), O(n log n), and O(n²)."),
                _exp("ads-dijkstra", "Dijkstra Shortest Path Routing", "dijkstra", "Find minimum-cost path by adjusting graph edge weights."),
                _exp("ads-sched", "Greedy Job Scheduling Comparison", "cpu_scheduling", "Compare FCFS vs Shortest-Job-First greedy ordering."),
            ],
        },
        {
            "slug": "oop-java-lab", "title": "OOP Through Java Lab",
            "discipline": "CS", "year": 2, "semester": "II-I", "branches": ["CSE", "CSE (AI&ML)", "AI&ML", "CSD", "IT"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Collections performance, multithreading throughput, and design patterns in Java.",
            "experiments": [
                _exp("java-coll", "Collections Lookup Complexity (List vs Tree)", "complexity", "Compare linear ArrayList scan vs O(log n) TreeMap."),
                _exp("java-thread", "Multithreading Latency & Scaling", "hybrid", "Model request throughput as thread-pool size scales."),
                _exp("java-sched", "Thread Scheduling (FCFS vs RR)", "cpu_scheduling", "Observe how time quantum impacts waiting time."),
            ],
        },
        {
            "slug": "data-science-lab", "title": "Data Science Lab",
            "discipline": "Data Analytics", "year": 2, "semester": "II-I", "branches": ["CSD"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Distributions, regression optimization, and clustering elbow selection.",
            "experiments": [
                _exp("ds-stats", "Normal Distribution & Outlier Z-Score", "normal_stats", "Spot outliers where |z| ≥ 2.0."),
                _exp("ds-gd", "Linear Regression Gradient Descent", "gradient_descent", "Minimize MSE loss by tuning learning rate α."),
                _exp("ds-kmeans", "K-Means Elbow Selection", "kmeans_elbow", "Choose optimal K where WCSS curve bends."),
            ],
        },
        {
            "slug": "edc-lab", "title": "Electronic Devices & Circuits (EDC) Lab",
            "discipline": "ECE", "year": 2, "semester": "II-I", "branches": ["ECE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Semiconductor diodes, temperature effects, and active bias circuits.",
            "experiments": [
                _exp("edc-diode", "PN Junction Diode I-V Curve", "diode", "Analyze exponential forward current via Shockley equation."),
                _exp("edc-temp", "Thermal Voltage & Temp Drift", "diode", "Raise temperature to observe forward-current shift."),
                _exp("edc-rlc", "AC Rectifier Filter Impedance", "rlc", "Examine frequency-dependent reactance in filter networks."),
            ],
        },
        {
            "slug": "stld-lab", "title": "Switching Theory & Logic Design (STLD) Lab",
            "discipline": "ECE", "year": 2, "semester": "II-I", "branches": ["ECE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Boolean algebra, universal gates, and clock-signal timing.",
            "experiments": [
                _exp("stld-gates", "Basic & Universal Logic Gates", "logic_gates", "Verify AND, OR, XOR, NAND, NOR, and XNOR outputs."),
                _exp("stld-clk", "Clock Pulse Generation (555 Astable)", "timer_555", "Generate square-wave clock pulses with target duty cycle."),
                _exp("stld-xor", "Half-Adder Sum/Carry Verification", "logic_gates", "XOR gives Sum bit and AND gives Carry bit."),
            ],
        },
        {
            "slug": "basic-electrical-sim-lab", "title": "Basic Electrical Simulation Lab",
            "discipline": "Electrical", "year": 2, "semester": "II-I", "branches": ["EEE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "AC impedance, RC filters, and motor equivalent-circuit simulations.",
            "experiments": [
                _exp("bes-rlc", "Series RLC Resonance Sweep", "rlc", "Locate resonant frequency f₀ where Z = R."),
                _exp("bes-lpf", "RC Low-Pass Bode Plot", "active_filter", "Measure attenuation above cutoff frequency."),
                _exp("bes-motor", "DC Equivalent Circuit Analysis", "dc_motor", "Calculate back-EMF and armature voltage drop."),
            ],
        },
        {
            "slug": "dc-machines-lab", "title": "DC Machines & Transformers Lab",
            "discipline": "Electrical", "year": 2, "semester": "II-I", "branches": ["EEE"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Speed control, flux weakening, and armature-resistance losses in DC machines.",
            "experiments": [
                _exp("dcm-speed", "DC Shunt Motor Speed vs Load Current", "dc_motor", "Observe speed droop as Ia increases."),
                _exp("dcm-flux", "Field Flux Control Characteristics", "dc_motor", "Lower flux factor to raise motor speed."),
                _exp("dcm-rlc", "Transformer Inductive Reactance Check", "rlc", "Analyze reactance scaling with frequency."),
            ],
        },
        {
            "slug": "operating-systems-lab", "title": "Operating Systems Lab",
            "discipline": "CS", "year": 2, "semester": "II-II", "branches": ["CSE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "CPU scheduling, queue congestion, and paging performance.",
            "experiments": [
                _exp("os-sched", "CPU Scheduling (FCFS / SJF / Round Robin)", "cpu_scheduling", "Compare average waiting times across 3 schedulers."),
                _exp("os-rr", "Round Robin Quantum Trade-Off", "cpu_scheduling", "Observe context-switch impact when quantum = 1 ms."),
                _exp("os-load", "Memory / I/O Queue Latency Model", "hybrid", "Analyze response time under high process load."),
            ],
        },
        {
            "slug": "os-se-lab", "title": "Operating Systems & Software Engineering Lab",
            "discipline": "CS", "year": 2, "semester": "II-II", "branches": ["IT"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "CPU scheduling alongside software capacity and latency modeling.",
            "experiments": [
                _exp("osse-sched", "FCFS vs SJF vs Round Robin", "cpu_scheduling", "Determine which policy minimizes wait time."),
                _exp("osse-load", "System Load & Scalability Testing", "hybrid", "Balance workload % against scaling resources."),
                _exp("osse-comp", "Algorithm Efficiency Review", "complexity", "Compare O(n log n) vs O(n²) module cost."),
            ],
        },
        {
            "slug": "dbms-lab", "title": "Database Management Systems (DBMS) Lab",
            "discipline": "CS", "year": 2, "semester": "II-II", "branches": ["CSE", "CSE (AI&ML)", "AI&ML", "CSD", "IT"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Indexing complexity, query latency, and concurrency scaling.",
            "experiments": [
                _exp("db-idx", "Full Table Scan vs B-Tree Index", "complexity", "Compare O(n) scan vs O(log n) indexed lookup."),
                _exp("db-scale", "Query Latency & Connection Pooling", "hybrid", "Scale resources to keep query latency under 180 ms."),
                _exp("db-lock", "Transaction Queue Scheduling", "cpu_scheduling", "Observe waiting times across competing transactions."),
            ],
        },
        {
            "slug": "ml-lab-y2", "title": "Machine Learning Lab",
            "discipline": "Data Analytics", "year": 2, "semester": "II-II", "branches": ["CSE (AI&ML)"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Statistical preprocessing, gradient descent, and K-Means clustering.",
            "experiments": [
                _exp("ml2-gd", "Linear Regression Gradient Descent", "gradient_descent", "Tune α to converge without oscillation."),
                _exp("ml2-km", "K-Means Clustering (Elbow Method)", "kmeans_elbow", "Select optimal cluster count K."),
                _exp("ml2-stats", "Data Standardization & Z-Score Outliers", "normal_stats", "Detect points with |z| ≥ 2.0."),
            ],
        },
        {
            "slug": "ai-ml-lab", "title": "AI & ML Lab",
            "discipline": "Data Analytics", "year": 2, "semester": "II-II", "branches": ["AI&ML"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Optimization curves, clustering error, and feature distribution.",
            "experiments": [
                _exp("aiml-gd", "Gradient Descent Convergence", "gradient_descent", "Observe MSE loss dropping across iterations."),
                _exp("aiml-km", "K-Means WCSS vs K", "kmeans_elbow", "Identify the elbow region K=3–4."),
                _exp("aiml-stats", "Feature Distribution Analysis", "normal_stats", "Inspect variance and outlier z-scores."),
            ],
        },
        {
            "slug": "data-engineering-lab", "title": "Data Engineering Lab",
            "discipline": "Data Analytics", "year": 2, "semester": "II-II", "branches": ["CSD"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "ETL throughput, back-pressure buffers, and batch complexity.",
            "experiments": [
                _exp("de-etl", "ETL Pipeline Throughput & Latency", "hybrid", "Scale workers to maintain healthy latency."),
                _exp("de-buf", "Stream Buffer (Leaky Bucket Back-Pressure)", "leaky_bucket", "Prevent dropped events during burst ingestion."),
                _exp("de-stats", "Batch Data Quality (Outlier Check)", "normal_stats", "Spot anomalous records in skewed batches."),
            ],
        },
        {
            "slug": "signals-systems-lab", "title": "Signals & Systems Lab",
            "discipline": "ECE", "year": 2, "semester": "II-II", "branches": ["ECE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Sampling theorem, frequency modulation, and filter magnitude response.",
            "experiments": [
                _exp("ss-nyq", "Nyquist Sampling Theorem & Aliasing", "sampling", "Keep fs ≥ 2·fm to avoid aliasing distortion."),
                _exp("ss-lpf", "LTI Low-Pass System Response", "active_filter", "Trace -3 dB cutoff frequency of RC systems."),
                _exp("ss-fm", "FM Spectral Bandwidth (Carson's Rule)", "fm_mod", "Calculate BW = 2(Δf + fm)."),
            ],
        },
        {
            "slug": "eca-lab", "title": "Electronic Circuit Analysis (ECA) Lab",
            "discipline": "ECE", "year": 2, "semester": "II-II", "branches": ["ECE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Amplifier gain, filter bandwidth, and semiconductor conduction.",
            "experiments": [
                _exp("eca-opamp", "Non-Inverting Amplifier Gain & Clipping", "opamp", "Check linear range vs supply rail limits."),
                _exp("eca-lpf", "Active Low-Pass Filter Response", "active_filter", "Observe roll-off above fc."),
                _exp("eca-diode", "Temperature Effect on Junction Current", "diode", "Study thermal drift of I-V curve."),
            ],
        },
        {
            "slug": "induction-sync-machines-lab", "title": "Induction & Synchronous Machines Lab",
            "discipline": "Electrical", "year": 2, "semester": "II-II", "branches": ["EEE"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Load-current speed regulation, flux control, and reactive impedance.",
            "experiments": [
                _exp("ism-speed", "Machine Speed vs Load Current", "dc_motor", "Track efficiency and voltage drop under load."),
                _exp("ism-flux", "Excitation / Flux Factor Sweep", "dc_motor", "Observe inverse speed-flux behavior."),
                _exp("ism-rlc", "Power Factor & Resonance Check", "rlc", "Match inductive and capacitive reactances."),
            ],
        },
        {
            "slug": "control-systems-lab", "title": "Control Systems Lab",
            "discipline": "Electrical", "year": 2, "semester": "II-II", "branches": ["EEE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "System frequency response, motor plant modeling, and amplifier gain.",
            "experiments": [
                _exp("cs-motor", "Armature-Controlled DC Motor Plant", "dc_motor", "Vary voltage and flux to regulate RPM."),
                _exp("cs-bode", "First-Order System Bode Plot", "active_filter", "Locate -3 dB corner frequency."),
                _exp("cs-gain", "Proportional Gain & Saturation", "opamp", "Observe actuator clipping above supply rail."),
            ],
        },
        {
            "slug": "ds-python-lab-eee", "title": "Data Structures Using Python Lab",
            "discipline": "CS", "year": 2, "semester": "II-II", "branches": ["EEE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Searching, sorting, and graph shortest-path algorithms in Python.",
            "experiments": [
                _exp("dspe-sort", "Sorting Time Complexity Comparison", "complexity", "Compare O(n log n) vs O(n²)."),
                _exp("dspe-dijk", "Dijkstra Shortest Path", "dijkstra", "Compute minimum-cost route across nodes."),
                _exp("dspe-stats", "Array Mean, Variance & Z-Score", "normal_stats", "Analyze numeric list spread."),
            ],
        },

        # ============ 3RD YEAR (III-I & III-II) ============
        {
            "slug": "computer-networks-lab", "title": "Computer Networks Lab",
            "discipline": "CS", "year": 3, "semester": "III-I", "branches": ["CSE", "CSE (AI&ML)", "CSD", "IT"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Framing, CRC error detection, routing algorithms, and congestion control.",
            "experiments": [
                _exp("cn-leaky", "Leaky Bucket Congestion Control", "leaky_bucket", "Prevent drops by tuning output rate and bucket size.", [
                    _step(1, "Tune output rate or bucket size until total_dropped_mb = 0.", "Match output rate ≥ incoming rate.", {"output_key": "total_dropped_mb", "min": 0.0, "max": 0.0}),
                ]),
                _exp("cn-crc", "CRC-12 / CRC-16 Framing & Error Probability", "crc", "Analyze overhead bits, efficiency, and frame error risk."),
                _exp("cn-dijk", "Dijkstra Shortest Path Routing", "dijkstra", "Adjust edge delays and watch optimal routing switch."),
            ],
        },
        {
            "slug": "data-mining-lab", "title": "Data Mining Lab",
            "discipline": "Data Analytics", "year": 3, "semester": "III-I", "branches": ["CSE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Clustering, regression optimization, and distribution analysis.",
            "experiments": [
                _exp("dm-kmeans", "K-Means Clustering (Elbow Plot)", "kmeans_elbow", "Select optimal cluster count K."),
                _exp("dm-gd", "Model Optimization (Gradient Descent)", "gradient_descent", "Minimize MSE loss below 0.05."),
                _exp("dm-stats", "Attribute Distribution & Outliers", "normal_stats", "Identify outliers via z-score."),
            ],
        },
        {
            "slug": "information-retrieval-lab", "title": "Information Retrieval Lab",
            "discipline": "CS", "year": 3, "semester": "III-I", "branches": ["CSE (AI&ML)"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Inverted index lookup, query scaling, and ranking optimization.",
            "experiments": [
                _exp("ir-idx", "Inverted Index Lookup Complexity", "complexity", "Compare scan vs indexed posting-list retrieval."),
                _exp("ir-scale", "Search Cluster Query Latency", "hybrid", "Scale index shards under heavy search traffic."),
                _exp("ir-gd", "Learning-to-Rank Loss Optimization", "gradient_descent", "Tune α to converge ranking error."),
            ],
        },
        {
            "slug": "advanced-java-lab", "title": "Advanced Java Lab",
            "discipline": "CS", "year": 3, "semester": "III-I", "branches": ["IT"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "JDBC throughput, Servlet/JSP concurrency, and secure key exchange.",
            "experiments": [
                _exp("aj-jdbc", "JDBC Connection Pool Latency", "hybrid", "Model concurrent database request latency."),
                _exp("aj-sched", "Servlet Request Queue Scheduling", "cpu_scheduling", "Compare FCFS vs Round Robin wait times."),
                _exp("aj-dh", "TLS / Session Key Exchange (Diffie-Hellman)", "diffie_hellman", "Verify shared secret agreement for web sessions."),
            ],
        },
        {
            "slug": "ml-lab-y3", "title": "Machine Learning Lab",
            "discipline": "Data Analytics", "year": 3, "semester": "III-I", "branches": ["CSD", "IT", "ECE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Statistical preprocessing, regression convergence, and K-Means clustering.",
            "experiments": [
                _exp("ml3-stats", "Central Tendency & Z-Score Outliers", "normal_stats", "Inspect mean, variance, and outliers."),
                _exp("ml3-gd", "Regression Gradient Descent", "gradient_descent", "Converge MSE loss below 0.05."),
                _exp("ml3-km", "K-Means Clustering Evaluation", "kmeans_elbow", "Find the elbow cluster count K."),
            ],
        },
        {
            "slug": "nlp-lab", "title": "Natural Language Processing (NLP) Lab",
            "discipline": "Data Analytics", "year": 3, "semester": "III-I", "branches": ["AI&ML"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Embedding optimization, vocabulary clustering, and inference scaling.",
            "experiments": [
                _exp("nlp-scale", "Transformer Inference Latency", "hybrid", "Balance batch workload vs GPU scale."),
                _exp("nlp-gd", "Word-Embedding Loss Convergence", "gradient_descent", "Tune learning rate for stable convergence."),
                _exp("nlp-km", "Topic Clustering (Elbow Method)", "kmeans_elbow", "Evaluate topic counts using WCSS."),
            ],
        },
        {
            "slug": "deep-learning-lab", "title": "Deep Learning Lab",
            "discipline": "Data Analytics", "year": 3, "semester": "III-I", "branches": ["AI&ML", "CSE (AI&ML)", "CSD"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Backpropagation optimization, learning-rate instability, and GPU scaling.",
            "experiments": [
                _exp("dl-gd", "SGD / Gradient Descent Loss Curve", "gradient_descent", "Trigger oscillation at α ≥ 1.0, then converge."),
                _exp("dl-scale", "Batch Size vs Training Latency", "hybrid", "Balance training load against compute scale."),
                _exp("dl-stats", "Activation Distribution Check", "normal_stats", "Check weight/activation z-score spread."),
            ],
        },
        {
            "slug": "analog-digital-ic-lab", "title": "Analog & Digital IC Applications Lab",
            "discipline": "ECE", "year": 3, "semester": "III-I", "branches": ["ECE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Op-Amp circuits, active filters, and IC 555 astable multivibrators.",
            "experiments": [
                _exp("ic-555", "IC 555 Astable Multivibrator", "timer_555", "Tune R₁, R₂, and C for target frequency and duty cycle."),
                _exp("ic-opamp", "Op-Amp Non-Inverting Amplifier", "opamp", "Calculate closed-loop gain and clipping limit."),
                _exp("ic-lpf", "First-Order Active Low-Pass Filter", "active_filter", "Measure -3 dB cutoff frequency fc."),
            ],
        },
        {
            "slug": "analog-digital-comm-lab", "title": "Analog & Digital Communications Lab",
            "discipline": "ECE", "year": 3, "semester": "III-I", "branches": ["ECE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Amplitude Modulation, Frequency Modulation, and Nyquist sampling.",
            "experiments": [
                _exp("comm-am", "AM Modulation & Envelope Detection", "am_mod", "Optimize modulation index μ = Am/Ac near 1.0."),
                _exp("comm-fm", "FM Modulation & Carson's Bandwidth", "fm_mod", "Compute β = Δf/fm and BW = 2(Δf + fm)."),
                _exp("comm-nyq", "Verification of Sampling Theorem", "sampling", "Avoid aliasing by keeping fs ≥ 2·fm."),
            ],
        },
        {
            "slug": "pcb-antennas-lab", "title": "Design of PCB & Antennas Lab",
            "discipline": "ECE", "year": 3, "semester": "III-I", "branches": ["ECE"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "RF carrier resonance, filter response, and signal waveform inspection.",
            "experiments": [
                _exp("pcb-rlc", "Impedance Matching (RLC Resonance)", "rlc", "Tune resonant frequency for maximum transfer."),
                _exp("pcb-lpf", "RF Low-Pass Filter Response", "active_filter", "Attenuate out-of-band harmonics."),
                _exp("pcb-wave", "Carrier Sampling Verification", "sampling", "Inspect reconstructed waveform fidelity."),
            ],
        },
        {
            "slug": "power-electronics-lab", "title": "Power Electronics Lab",
            "discipline": "Electrical", "year": 3, "semester": "III-I", "branches": ["EEE"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Converter voltage control, PWM duty-cycle generation, and diode conduction.",
            "experiments": [
                _exp("pe-drive", "DC Motor Drive Voltage Control", "dc_motor", "Vary supply voltage to regulate speed and efficiency."),
                _exp("pe-pwm", "PWM Gate Trigger (555 Duty Cycle)", "timer_555", "Adjust R₁/R₂ ratio to change PWM duty cycle."),
                _exp("pe-diode", "Power Diode Forward Conduction", "diode", "Monitor diode current under thermal stress."),
            ],
        },
        {
            "slug": "analog-digital-circuits-eee", "title": "Analog & Digital Circuits Lab",
            "discipline": "Electrical", "year": 3, "semester": "III-I", "branches": ["EEE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Op-Amp amplifiers, 555 timing circuits, and Boolean logic gates.",
            "experiments": [
                _exp("adce-555", "IC 555 Astable Timer", "timer_555", "Generate square waves with adjustable duty cycle."),
                _exp("adce-opamp", "Op-Amp Voltage Amplifier", "opamp", "Measure linear gain and saturation rail."),
                _exp("adce-gates", "Combinational Logic Gates", "logic_gates", "Verify truth tables of universal gates."),
            ],
        },
        {
            "slug": "tinkering-lab-eee", "title": "Tinkering Lab",
            "discipline": "IoT", "year": 3, "semester": "III-I", "branches": ["EEE"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Rapid prototyping with PWM timers, digital sensors, and IoT latency.",
            "experiments": [
                _exp("tink-pwm", "PWM Servo Control Signal", "timer_555", "Tune duty cycle for actuator control."),
                _exp("tink-gates", "Sensor Threshold Digital Logic", "logic_gates", "Test alarm outputs for binary sensor states."),
                _exp("tink-iot", "Sensor Telemetry Throughput", "hybrid", "Balance publish rate against broker capacity."),
            ],
        },
        {
            "slug": "cloud-computing-lab", "title": "Cloud Computing Lab",
            "discipline": "CS", "year": 3, "semester": "III-II", "branches": ["CSE", "IT"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Auto-scaling latency, traffic shaping, and container job scheduling.",
            "experiments": [
                _exp("cld-scale", "VM / Container Horizontal Scaling", "hybrid", "Keep simulated latency below 100 ms under load."),
                _exp("cld-lb", "Load Balancer Traffic Shaping", "leaky_bucket", "Smooth bursty requests without packet drops."),
                _exp("cld-sched", "Task Scheduler (FCFS / SJF / RR)", "cpu_scheduling", "Compare container queue waiting times."),
            ],
        },
        {
            "slug": "cryptography-lab", "title": "Cryptography & Network Security Lab",
            "discipline": "CS", "year": 3, "semester": "III-II", "branches": ["CSE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Symmetric ciphers, asymmetric RSA encryption, and Diffie-Hellman key exchange.",
            "experiments": [
                _exp("cry-rsa", "RSA Encryption & Decryption (p=5, q=11)", "rsa_caesar", "Verify M' = C^d mod n matches plaintext M."),
                _exp("cry-dh", "Diffie-Hellman Key Exchange (p=23, g=5)", "diffie_hellman", "Verify Alice and Bob derive the same shared secret."),
                _exp("cry-xor", "Bitwise XOR / Logic Cipher Ops", "logic_gates", "Verify fundamental XOR masking property."),
            ],
        },
        {
            "slug": "big-data-lab", "title": "Big Data Analytics Lab",
            "discipline": "Data Analytics", "year": 3, "semester": "III-II", "branches": ["AI&ML"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Distributed MapReduce latency, cluster scaling, and large-scale clustering.",
            "experiments": [
                _exp("bd-mr", "MapReduce Cluster Node Scaling", "hybrid", "Add worker nodes to cut batch latency."),
                _exp("bd-km", "Large-Scale K-Means Elbow Test", "kmeans_elbow", "Pick optimal K for segmented datasets."),
                _exp("bd-stats", "Data Skew & Outlier Detection", "normal_stats", "Inspect variance and extreme z-scores."),
            ],
        },
        {
            "slug": "data-visualization-lab", "title": "Data Visualization Lab",
            "discipline": "Data Analytics", "year": 3, "semester": "III-II", "branches": ["CSE (AI&ML)", "AI&ML", "CSD"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Visualizing distributions, convergence curves, and bar comparisons.",
            "experiments": [
                _exp("dv-dist", "Normal Density Plot & Outliers", "normal_stats", "Explore bell-curve shape as μ and σ vary."),
                _exp("dv-km", "Elbow Curve Visualization", "kmeans_elbow", "Spot diminishing returns visually."),
                _exp("dv-bar", "Algorithm Complexity Bar Chart", "complexity", "Compare linear, log, and quadratic bars."),
            ],
        },
        {
            "slug": "vlsi-design-lab", "title": "VLSI Design Lab",
            "discipline": "ECE", "year": 3, "semester": "III-II", "branches": ["ECE"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "CMOS universal gates, inverter/clock timing, and diode conduction.",
            "experiments": [
                _exp("vlsi-gates", "CMOS Universal Gates (NAND / NOR / XOR)", "logic_gates", "Verify static CMOS logic outputs."),
                _exp("vlsi-osc", "Ring Oscillator Square Wave", "timer_555", "Simulate oscillating pulse frequency and duty cycle."),
                _exp("vlsi-diode", "PN Junction I-V Characteristics", "diode", "Observe turn-on voltage and thermal drift."),
            ],
        },
        {
            "slug": "microprocessors-lab", "title": "Microprocessors & Microcontrollers Lab",
            "discipline": "ECE", "year": 3, "semester": "III-II", "branches": ["ECE", "EEE"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "ALU bitwise operations, PWM timer generation, and interrupt scheduling.",
            "experiments": [
                _exp("mp-alu", "8086 / 8051 ALU Bitwise Logic", "logic_gates", "Test AND, OR, XOR flags for binary operands."),
                _exp("mp-pwm", "Timer / PWM Signal Generation", "timer_555", "Tune R₁, R₂, C for target pulse width."),
                _exp("mp-sched", "Interrupt / Task Queue Scheduling", "cpu_scheduling", "Compare response latency across tasks."),
            ],
        },
        {
            "slug": "electrical-measurements-lab", "title": "Electrical Measurements & Instrumentation Lab",
            "discipline": "Electrical", "year": 3, "semester": "III-II", "branches": ["EEE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "AC impedance bridge nulling, instrumentation gain, and error statistics.",
            "experiments": [
                _exp("em-bridge", "AC Impedance Bridge Nulling", "rlc", "Balance reactances so phase angle → 0°."),
                _exp("em-amp", "Instrumentation Amplifier Gain", "opamp", "Amplify small sensor voltages without clipping."),
                _exp("em-err", "Measurement Error Distribution", "normal_stats", "Evaluate variance and outliers in meter readings."),
            ],
        },
        {
            "slug": "iot-electrical-lab", "title": "IoT Applications of Electrical Engineering Lab",
            "discipline": "IoT", "year": 3, "semester": "III-II", "branches": ["EEE"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "Smart-grid telemetry ingestion, rate limiting, and PWM actuation.",
            "experiments": [
                _exp("iot-broker", "MQTT Broker Ingestion Scaling", "hybrid", "Keep telemetry latency under 180 ms."),
                _exp("iot-rate", "Edge Gateway Rate Limiting", "leaky_bucket", "Prevent packet drops during sensor spikes."),
                _exp("iot-pwm", "Remote Actuator PWM Control", "timer_555", "Adjust pulse duty cycle for smart relays."),
            ],
        },

        # ============ 4TH YEAR (IV-I) ============
        {
            "slug": "prompt-engineering-sec", "title": "Prompt Engineering (SEC)",
            "discipline": "AI", "year": 4, "semester": "IV-I", "branches": ["CSE", "CSE (AI&ML)", "AI&ML", "IT"],
            "category": "Lab", "lab_mode": "AI Practice",
            "theory": "Practice zero-shot, few-shot, and chain-of-thought prompting directly with your live Groq AI Tutor!",
            "experiments": [
                _exp("pe-zero", "Zero-Shot vs Few-Shot Prompting", "hybrid", "Ask the Groq AI Tutor a concept directly, then with 2 examples."),
                _exp("pe-cot", "Chain-of-Thought Reasoning", "gradient_descent", "Compare concise vs step-by-step tutor explanations."),
                _exp("pe-eval", "Output Consistency & Token Efficiency", "normal_stats", "Track clarity and brevity across repeated prompts."),
            ],
        },
        {
            "slug": "fsd-2-sec", "title": "Full Stack Development – 2 (SEC)",
            "discipline": "CS", "year": 4, "semester": "IV-I", "branches": ["CSD"],
            "category": "Lab", "lab_mode": "Hybrid Sim",
            "theory": "API latency scaling, rate limiting, and secure token exchange.",
            "experiments": [
                _exp("fsd-api", "API Gateway Latency & Scaling", "hybrid", "Keep API response latency under 100 ms."),
                _exp("fsd-rate", "Rate Limiter (Leaky Bucket)", "leaky_bucket", "Prevent server overload from bursty clients."),
                _exp("fsd-auth", "Secure Key Exchange (Diffie-Hellman)", "diffie_hellman", "Verify shared secret generation for sessions."),
            ],
        },
        {
            "slug": "dsip-lab", "title": "Digital Signal & Image Processing Lab",
            "discipline": "ECE", "year": 4, "semester": "IV-I", "branches": ["ECE"],
            "category": "Lab", "lab_mode": "Interactive Sim",
            "theory": "Sampling theorem, low-pass filtering, and pixel intensity distributions.",
            "experiments": [
                _exp("dsip-nyq", "Sampling Theorem & Aliasing", "sampling", "Avoid aliasing by keeping fs ≥ 2·fm."),
                _exp("dsip-lpf", "Low-Pass Filter Frequency Cutoff", "active_filter", "Suppress high-frequency noise above fc."),
                _exp("dsip-hist", "Image Intensity Histogram & Outliers", "normal_stats", "Analyze pixel mean, variance, and extremes."),
            ],
        },
    ]

    # Expand every lab to at least 10 realistic experiments (preserving the original 3 IDs)
    _expand_labs_to_10(catalog)

    # Always refresh if schema changed or experiment counts don't match (>= 10 per lab)
    existing = db.query(models.Lab).all()
    if len(existing) == len(catalog) and all(len(l.experiments or []) >= 10 for l in existing):
        db.close()
        return

    db.query(models.LabStep).delete()
    db.query(models.Lab).delete()
    db.commit()

    for item in catalog:
        first_exp = item["experiments"][0]
        lab = models.Lab(
            slug=item["slug"],
            title=item["title"],
            discipline=item["discipline"],
            year=item["year"],
            semester=item["semester"],
            branches=item["branches"],
            category=item["category"],
            lab_mode=item["lab_mode"],
            theory=item["theory"],
            default_config={"controls": first_exp["controls"]},
            experiments=item["experiments"],
        )
        db.add(lab)
        db.flush()
        for s in first_exp["steps"]:
            db.add(models.LabStep(lab_id=lab.id, **s))

    db.commit()
    db.close()
    total_exps = sum(len(x["experiments"]) for x in catalog)
    print(f"[OK] Seeded {len(catalog)} labs with {total_exps} total experiments!")
