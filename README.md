
# GNSS Positioning, Signal Analysis & Experimental Validation

An independent computational and experimental physics project investigating Global Navigation Satellite Systems (GNSS) through satellite orbital modelling, numerical positioning algorithms, dual-frequency signal analysis and measurements acquired from physical GNSS hardware.

The project combines fundamental physics, mathematical modelling, scientific programming and experimental measurement analysis to investigate the behaviour, performance and limitations of satellite-based positioning systems.

---

## Project Overview

The project is divided into four principal areas:

| Research Area | Methodology |
|---|---|
| Computational Positioning | RINEX processing, satellite orbital calculations and iterative least-squares estimation |
| Experimental Hardware | Physical GNSS receiver integration, serial communication and automated data acquisition |
| Signal Characterisation | GPS L1/L5 comparison, carrier phase, Doppler and pseudorange analysis |
| Performance Evaluation | Position repeatability, signal strength, satellite geometry and environmental comparisons |

---

## 1. Computational GNSS Positioning

### Positioning Pipeline

The computational pipeline estimates receiver position from satellite pseudorange measurements using RINEX observation and broadcast navigation data.

```text
RINEX Observation + Navigation Data
                |
        Pseudorange Extraction
                |
       Broadcast Ephemerides
                |
      Satellite ECEF Positions
                |
       Satellite Clock Correction
                |
     Earth-Rotation Correction
                |
      Iterative Least Squares
                |
      Receiver ECEF Coordinates
                |
   Geodetic Coordinate Conversion
                |
       Residual Error Analysis
```

The pipeline implements:

- Broadcast ephemeris processing
- Satellite orbital position calculations
- Earth-Centred Earth-Fixed (ECEF) coordinates
- Satellite clock corrections
- Signal propagation-time corrections
- Earth-rotation (Sagnac) corrections
- Iterative nonlinear least-squares estimation
- Geodetic coordinate transformations
- Pseudorange residual analysis

### Pseudorange Measurement Model

The approximate pseudorange measurement equation is:

$$
\rho_i =
\sqrt{(x_i-x)^2+(y_i-y)^2+(z_i-z)^2}+b+\epsilon_i
$$

where:

- $(x_i,y_i,z_i)$ represents satellite ECEF coordinates
- $(x,y,z)$ represents the unknown receiver position
- $b$ represents receiver clock bias in metres
- $\epsilon_i$ represents remaining measurement and modelling errors

The receiver state contains four unknown parameters:

$$
\mathbf{x}=
\begin{bmatrix}
x & y & z & b
\end{bmatrix}^{T}
$$

The system is solved iteratively using a linearised least-squares formulation:

$$
\Delta\mathbf{x}=H^{+}\Delta\boldsymbol{\rho}
$$

where $H^{+}$ denotes the pseudoinverse of the geometry matrix.

### Signal Propagation and Earth Rotation

The approximate signal travel time is:

$$
\tau=\frac{\rho}{c}
$$

During this propagation interval, the Earth rotates. A Sagnac correction accounts for the resulting change in the relationship between satellite and receiver coordinates.

Satellite clock corrections are also applied using broadcast navigation parameters.

---

## 2. Computational Positioning Results

For the analysed sample GNSS epoch:

| Performance Metric | Result |
|---|---:|
| Pseudorange residual RMSE | 6.66 m |
| Maximum absolute residual | 11.47 m |
| Receiver clock bias | 30.12 m |

The residual root-mean-square error is calculated as:

$$
\mathrm{RMSE}=
\sqrt{\frac{1}{N}\sum_{i=1}^{N}r_i^2}
$$

where $r_i$ represents the difference between the measured and modelled pseudorange.

![GNSS Pseudorange Residuals](figures/pseudorange_residuals.png)

### Interpretation

The residuals quantify the consistency between the estimated receiver state and the observed pseudorange measurements.

Remaining discrepancies may arise from atmospheric propagation delays, multipath, receiver noise and imperfections in broadcast satellite orbit and clock models.

The residual RMSE describes measurement-model agreement rather than independently verified absolute positioning accuracy.

---

## 3. Experimental Hardware and Data Acquisition

The computational project was extended to physical GNSS hardware to investigate real receiver behaviour.

### Hardware

- LC29HDA dual-frequency GNSS receiver
- Multi-band active GNSS antenna
- USB serial communication
- Python-based acquisition and processing software

### Data Acquisition

The receiver was connected to a computer through a USB serial interface.

Python scripts were developed to record and process:

- Live NMEA messages
- Receiver positioning solutions
- GNSS fix quality
- Satellite availability
- Horizontal Dilution of Precision (HDOP)
- Satellite signal strength
- Satellite elevation and azimuth
- Raw binary receiver measurements
- Pseudorange observations
- Carrier phase observations
- Doppler measurements

Both processed receiver solutions and raw measurements were investigated to develop an understanding of GNSS beyond conventional latitude and longitude outputs.

---

## 4. Stationary Receiver Experiment

A stationary receiver experiment was conducted over approximately five minutes to investigate measurement repeatability and short-term position stability.

### Experimental Results

| Metric | Measured Result |
|---|---:|
| Number of positioning fixes | 268 |
| Mean horizontal displacement | 0.586 m |
| Maximum horizontal displacement | 1.709 m |
| Standard deviation | 0.334 m |
| 95th percentile horizontal scatter | 1.437 m |

Horizontal displacement was calculated relative to the mean measured receiver position:

$$
d_H=\sqrt{\Delta E^2+\Delta N^2}
$$

where $\Delta E$ and $\Delta N$ represent relative east and north offsets.

### Position Scatter

![Stationary Position Scatter](figures/live_gnss_scatter.png)

### Position Drift Over Time

![GNSS Position Drift](figures/live_gnss_drift.png)

### Horizontal Position Stability

![Horizontal Position Stability](figures/horizontal_stability.png)

### Satellite Availability

![Satellite Count](figures/satellites_over_time.png)

### Satellite Geometry

![HDOP Over Time](figures/hdop_over_time.png)

### Interpretation

Although the receiver remained stationary, the estimated position exhibited measurable fluctuations.

The mean horizontal displacement was 0.586 m, while the 95th percentile displacement was 1.437 m.

These results demonstrate the distinction between physical motion and changes in the estimated GNSS solution.

The measurements characterise short-term positioning repeatability relative to the mean position. They do not establish absolute positioning accuracy without an independently surveyed reference position.

---

## 5. Dual-Frequency GPS Signal Analysis

Modern GNSS receivers can observe signals transmitted at multiple frequencies.

This project investigates the behaviour of GPS L1 and L5 measurements acquired from the same receiver.

| GPS Signal | Carrier Frequency | Approximate Wavelength |
|---|---:|---:|
| L1 | 1575.42 MHz | 19.0 cm |
| L5 | 1176.45 MHz | 25.5 cm |

Carrier wavelength is calculated using:

$$
\lambda=\frac{c}{f}
$$

The comparison investigates:

- Signal availability across both frequencies
- Carrier-to-noise density ratio
- Frequency-dependent propagation behaviour
- Matched observations from individual GPS satellites
- Differences between L1 and L5 pseudoranges
- Measurement consistency across frequencies

### GPS L1 and L5 Comparison

![GPS L1 L5 Comparison](figures/gps_l1_l5_comparison.png)

### Frequency-Dependent Signal Strength

![GPS L1 versus L5](figures/gps_l1_vs_l5.png)

### Matched Dual-Frequency Observations

![Matched GPS L1 L5 Observations](figures/gps_matched_l1_l5.png)

### Physical Significance

The first-order ionospheric group delay is frequency dependent:

$$
I\propto\frac{\mathrm{TEC}}{f^2}
$$

where TEC represents the total electron content along the signal propagation path.

Observations at multiple frequencies provide additional information for investigating propagation effects and developing improved GNSS measurement models.

Observed L1/L5 differences may also contain receiver biases, satellite hardware biases, multipath and measurement noise.

---

## 6. Satellite Signal Strength and Elevation

Signal quality was investigated using the carrier-to-noise density ratio:

$$
C/N_0
$$

typically expressed in dB-Hz.

Satellite elevation is an important variable because lower-elevation signals may travel through a longer atmospheric path and be more susceptible to obstruction and multipath.

![Carrier-to-Noise Ratio versus Elevation](figures/cn0_vs_elevation.png)

This experiment investigates:

- Signal quality as a function of satellite elevation
- Variability between individual satellite observations
- Receiver measurement conditions
- Potential effects of obstruction and multipath

Signal strength is assessed alongside positioning geometry and receiver performance rather than treated as a standalone measure of positioning accuracy.

---

## 7. Doppler Shift Analysis

Relative motion between a GNSS satellite and receiver produces a measurable frequency shift.

The approximate Doppler relationship is:

$$
f_D\approx-\frac{v_r}{c}f_c
$$

where:

- $f_D$ is the measured Doppler shift
- $v_r$ is relative radial velocity
- $f_c$ is the carrier frequency
- $c$ is the speed of light

The sign depends on the adopted velocity and receiver measurement conventions.

### GPS Satellite Doppler Measurements

![GPS Satellite Doppler](figures/gps18_doppler.png)

### Doppler Rate

![GPS Satellite Doppler Rate](figures/gps18_doppler_rate.png)

The analysis investigates the time-dependent behaviour of the measured frequency shift and its relationship to satellite-receiver relative motion.

Receiver and satellite clock-frequency errors can also contribute to measured Doppler.

---

## 8. Carrier Phase and Doppler Consistency

Carrier phase measurements provide information about changes in the received electromagnetic wave phase.

Under a commonly used GNSS observation convention:

$$
D\approx-\frac{d\Phi}{dt}
$$

where $\Phi$ is carrier phase expressed in cycles and $D$ is Doppler expressed in hertz.

The corresponding carrier-phase range rate is:

$$
\dot{\rho}_{\Phi}=
\lambda\frac{d\Phi}{dt}
$$

### Carrier Phase and Doppler Comparison

![Carrier Phase Doppler Comparison](figures/gps18_phase_doppler_comparison.png)

Comparing these observables provides a method for investigating measurement consistency, signal tracking behaviour and potential discontinuities.

The relationship must be interpreted using consistent units, measurement intervals and receiver sign conventions.

---

## 9. Pseudorange Analysis

Pseudorange observations were extracted from raw receiver measurements to investigate the behaviour of individual satellite signals.

### Dual-Frequency Pseudorange Differences

![GPS Pseudorange Difference](figures/gps18_pseudorange_difference.png)

Differences between simultaneous observations on separate frequencies may contain contributions from:

- Ionospheric propagation delays
- Frequency-dependent hardware biases
- Multipath
- Receiver measurement noise
- Signal tracking behaviour

This analysis provides a foundation for investigating more advanced dual-frequency positioning techniques.

---

## 10. Environmental Performance Comparison

Receiver performance was investigated under different measurement environments.

The comparison considers four principal variables:

1. Satellite availability
2. Horizontal Dilution of Precision
3. GPS L1 and L5 signal strength
4. Horizontal positioning repeatability

### Mean Satellite Availability

![Environmental Satellite Comparison](figures/environment_mean_satellites.png)

### Mean HDOP

![Environmental HDOP Comparison](figures/environment_mean_hdop.png)

### Mean GPS L1 Signal Strength

![Environmental GPS L1 Signal Strength](figures/environment_mean_gps_l1_c_n0.png)

### Mean GPS L5 Signal Strength

![Environmental GPS L5 Signal Strength](figures/environment_mean_gps_l5_c_n0.png)

### Horizontal Position Scatter

![Environmental Position Scatter](figures/environment_95th_percentile_scatter_m.png)

### HDOP and Position Scatter

![HDOP versus Position Scatter](figures/hdop_vs_position_scatter.png)

### Combined Satellite Availability and Geometry

![Satellite Availability and HDOP](figures/satellites_hdop_over_time.png)

### Interpretation

Environmental conditions can influence GNSS measurement quality through signal obstruction, reflection and changes in the available satellite geometry.

The comparative analysis investigates how these factors relate to signal strength and short-term positioning repeatability.

The experiment does not isolate individual environmental effects under fully controlled laboratory conditions, so the observed relationships should not automatically be interpreted as causal.

---

## 11. Repository Structure

```text
gnss-positioning-analysis/
|
|-- README.md
|-- requirements.txt
|-- .gitignore
|
|-- src/
|   |-- read_rinex.py
|   |-- read_navigation.py
|   |-- satellite_position.py
|   |-- positioning.py
|   |-- coordinates.py
|   |
|   |-- live_gnss.py
|   |-- log_satellites.py
|   |-- record_raw_nmea.py
|   |-- record_binary_gnss.py
|   |
|   |-- extract_pseudorange.py
|   |-- extract_carrier_phase.py
|   |-- extract_doppler.py
|   |-- inspect_binary.py
|   |
|   |-- analyse_live_gnss.py
|   |-- analyse_fix_quality.py
|   |-- analyse_satellite_signals.py
|   |-- compare_environments.py
|   |-- compare_gnss_signals.py
|   |-- compare_gps_frequencies.py
|   |-- compare_phase_doppler.py
|   |-- verify_gps_signals.py
|   |-- plot_gps_doppler.py
|   |-- plot_pseudorange_difference.py
|   |-- test_setup.py
|
|-- figures/
```

Raw experimental recordings are retained locally and are not included in this public repository.

The repository contains the scientific analysis code and selected experimental visualisations.

---

## 12. Software and Technologies

| Technology | Application |
|---|---|
| Python | Scientific programming and automation |
| NumPy | Numerical calculations and linear algebra |
| pandas | Measurement processing and statistical analysis |
| Matplotlib | Scientific visualisation |
| GeoRinex | RINEX observation and navigation processing |
| xarray | Multidimensional scientific datasets |
| pyserial | Hardware communication and data acquisition |
| Git/GitHub | Version control and research documentation |

Additional technologies and concepts include:

- NMEA communication protocols
- RINEX observation formats
- Raw binary GNSS measurements
- Numerical linear algebra
- Electromagnetic wave propagation
- Orbital mechanics
- Coordinate transformations
- Statistical measurement analysis

---

## 13. Installation and Reproducibility

Clone the repository:

```bash
git clone https://github.com/cescalx/gnss-positioning-analysis.git
cd gnss-positioning-analysis
```

Create a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

### Computational Positioning

Supply compatible RINEX observation and navigation files in the expected local data directory.

Run:

```bash
python3 src/read_rinex.py
```

### Live Receiver Acquisition

Connect a compatible GNSS receiver and configure the serial port and receiver settings.

```bash
python3 src/live_gnss.py
```

### Stationary Measurement Analysis

```bash
python3 src/analyse_live_gnss.py
```

### Advanced Signal Analysis

After acquiring the appropriate receiver measurements:

```bash
python3 src/analyse_satellite_signals.py
python3 src/compare_gps_frequencies.py
python3 src/compare_phase_doppler.py
python3 src/compare_environments.py
```

Some scripts require specific input files or receiver configurations.

As the original experimental datasets are not distributed, reproducing the exact published figures requires equivalent local measurements.

---

## 14. Scientific Findings

The project established several key results:

- Implemented a GNSS positioning pipeline estimating four unknown receiver state parameters from satellite pseudorange measurements.

- Obtained a pseudorange residual RMSE of 6.66 m for the analysed RINEX epoch.

- Acquired 268 positioning fixes during a five-minute stationary receiver experiment.

- Measured a mean horizontal displacement of 0.586 m relative to the mean receiver position.

- Obtained a 95th percentile horizontal scatter of 1.437 m, characterising short-term receiver repeatability.

- Extended the experimental investigation to GPS L1/L5 signals, satellite elevation, carrier-to-noise density, carrier phase, Doppler and pseudorange measurements.

- Developed automated scientific workflows connecting physical measurements with numerical analysis and visualisation.

---

## 15. Limitations and Future Research

Potential extensions include:

- Explicit ionospheric and tropospheric delay models
- Ionosphere-free dual-frequency combinations
- Improved satellite clock and relativistic corrections
- Weighted least-squares positioning
- Extended Kalman filtering
- Carrier-phase ambiguity resolution
- Cycle-slip detection
- Longer controlled receiver experiments
- Comparison against an independently surveyed reference position
- Integration of raw receiver measurements into the custom positioning solver

These extensions would enable a more comprehensive evaluation of absolute positioning accuracy, measurement uncertainty and advanced GNSS estimation techniques.

---

## Conclusion

This project combines computational physics, satellite orbital mechanics, electromagnetic signal propagation, numerical optimisation and experimental instrumentation.

Beginning with a mathematical positioning pipeline, the investigation progressed to physical receiver integration, automated measurement acquisition and dual-frequency signal characterisation.

The project demonstrates an independent approach to scientific investigation: developing computational models, acquiring experimental measurements, evaluating physical behaviour and critically assessing the limitations of the resulting analysis.

---

## Author

**Carolina Escalante**

BSc (Hons) Physics with Astrophysics  
Queen Mary University of London

Research interests: astrophysics, quantum mechanics, general relativity, gravitational physics and scientific computing.

[LinkedIn](https://www.linkedin.com/in/cescalx) | [GitHub](https://github.com/cescalx)
