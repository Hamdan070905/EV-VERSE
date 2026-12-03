# EVVERSE: SIMULATION WORKFLOW & PHYSICS PIPELINE
## Mathematical Modeling, Numerical Integration, and Energy Accounting

---

## 1. Longitudinal Vehicle Dynamics

The simulation engine models vehicle motion based on classical Newtonian mechanics along the longitudinal axis of travel.

```mermaid
flowchart LR
    Driver["Driver Controls\n(Throttle / Brake / Slope)"] --> Tractive["Tractive Force\nCalculation"]
    Resistances["Road Resistances\n(Drag + Rolling + Gravity)"] --> NetForce["Net Longitudinal\nForce (F_net)"]
    Tractive --> NetForce
    NetForce --> Accel["Acceleration\na = F_net / m"]
    Accel --> Integrator["Euler Forward\nIntegrator"]
    Integrator --> Speed["Velocity (v)\n& Distance (x)"]
    Speed --> Motor["Motor Shaft\nTorque & RPM"]
    Motor --> Electrical["DC Inverter &\nBattery Bus"]
```

### 1.1 Resistive Forces

1. **Aerodynamic Drag Force ($F_{\text{aero}}$):**
   $$F_{\text{aero}} = \frac{1}{2} \cdot \rho_{\text{air}} \cdot C_d \cdot A_f \cdot v^2$$
   - $\rho_{\text{air}} = 1.225\text{ kg/m}^3$ (air density at sea level, $15^\circ\text{C}$)
   - $C_d = 0.28$ (aerodynamic drag coefficient)
   - $A_f = 2.2\text{ m}^2$ (frontal cross-sectional area)
   - $v$ = longitudinal vehicle speed ($\text{m/s}$)

2. **Rolling Resistance Force ($F_{\text{roll}}$):**
   $$F_{\text{roll}} = C_{rr} \cdot m \cdot g \cdot \cos(\theta)$$
   - $C_{rr} = 0.015$ (rolling resistance coefficient on asphalt)
   - $m = 1850.0\text{ kg}$ (curb vehicle mass with lumped battery pack)
   - $g = 9.81\text{ m/s}^2$ (gravitational acceleration)
   - $\theta$ = road gradient angle ($\text{rad}$)

3. **Gradient Resistance Force ($F_{\text{grade}}$):**
   $$F_{\text{grade}} = m \cdot g \cdot \sin(\theta)$$

4. **Total Tractive Resistance ($F_{\text{resist}}$):**
   $$F_{\text{resist}} = F_{\text{aero}} + F_{\text{roll}} + F_{\text{grade}}$$

---

## 2. Motor and Drivetrain Powertrain Model

### 2.1 Wheel Speed to Motor RPM
The traction motor is coupled to the drive axle via a single-speed fixed reduction gearbox and differential:
$$\omega_{\text{wheel}} = \frac{v}{r_{\text{wheel}}}$$
$$\omega_{\text{motor}} = \omega_{\text{wheel}} \cdot G_{\text{ratio}}$$
$$N_{\text{motor}} = \omega_{\text{motor}} \cdot \frac{60}{2\pi}\text{ [RPM]}$$
- $r_{\text{wheel}} = 0.34\text{ m}$ (effective rolling tire radius)
- $G_{\text{ratio}} = 9.0$ (gearbox reduction ratio)

### 2.2 Motor Mechanical Torque & Power Limits
The motor produces drive torque up to a maximum physical torque boundary ($T_{\text{max}} = 350.0\text{ N}\cdot\text{m}$) and is strictly capped by maximum mechanical shaft power:
$$P_{\text{mech}} = T_{\text{motor}} \cdot \omega_{\text{motor}}$$
$$\text{If } P_{\text{mech}} > P_{\text{motor,max}} \implies P_{\text{mech}} = 150,000.0\text{ W } (150.0\text{ kW})$$
$$T_{\text{motor}} = \frac{P_{\text{mech}}}{\omega_{\text{motor}}}$$

---

## 3. High-Voltage Battery & Equivalent Circuit Model (ECM)

### 3.1 Terminal Electrical Power & Inverter Conversion
The electrical power exchanged between the traction inverter and the high-voltage battery DC bus is governed by the inverter conversion efficiency:
- **Traction / Propulsion ($P_{\text{mech}} \ge 0$):**
  $$P_{\text{elec}} = \frac{P_{\text{mech}}}{\eta_{\text{motor}}} = \frac{P_{\text{mech}}}{0.93}$$
- **Regenerative Braking ($P_{\text{mech}} < 0$):**
  $$P_{\text{elec}} = P_{\text{mech}} \cdot \eta_{\text{regen}} = P_{\text{mech}} \cdot 0.85$$

### 3.2 Battery Terminal Voltage & Current Integration
The battery pack is modeled using an open-circuit voltage polynomial $V_{\text{ocv}}(\text{SoC})$ with lumped internal ohmic resistance $R_{\text{int}}$:
$$V_{\text{ocv}}(\text{SoC}) = V_{\text{min}} + (V_{\text{max}} - V_{\text{min}}) \cdot \text{SoC}$$
- $V_{\text{min}} = 320.0\text{ V}$, $V_{\text{max}} = 420.0\text{ V}$, $V_{\text{nominal}} = 400.0\text{ V}$
- Pack internal resistance $R_{\text{int}} = 0.05\,\Omega$

The terminal current $I$ satisfies the electrical power equation:
$$P_{\text{elec}} = V_{\text{term}} \cdot I = (V_{\text{ocv}} - I \cdot R_{\text{int}}) \cdot I$$
$$R_{\text{int}} \cdot I^2 - V_{\text{ocv}} \cdot I + P_{\text{elec}} = 0$$

Solving for terminal current $I$:
$$I = \frac{V_{\text{ocv}} - \sqrt{V_{\text{ocv}}^2 - 4 \cdot R_{\text{int}} \cdot P_{\text{elec}}}}{2 \cdot R_{\text{int}}}$$

### 3.3 State of Charge (SoC) Integration
Using Coulomb counting with discrete integration step $\Delta t = 0.1\text{ s}$:
$$Q_{\text{discharged}}(t + \Delta t) = Q_{\text{discharged}}(t) + \frac{I \cdot \Delta t}{3600}\text{ [A}\cdot\text{h]}$$
$$\text{SoC}(t + \Delta t) = \text{SoC}(t) - \frac{I \cdot \Delta t}{C_{\text{capacity, Ah}} \cdot 3600} \cdot 100\%$$
- Nominal pack capacity: $75.0\text{ kWh} \implies C_{\text{capacity}} = \frac{75,000\text{ Wh}}{400\text{ V}} = 187.5\text{ A}\cdot\text{h}$

---

## 4. Regenerative Braking & Energy Conservation

During deceleration or downhill travel, the electric motor operates as a generator, delivering electrical power back into the battery terminals.

```mermaid
flowchart TD
    Kinetic["Vehicle Kinetic Energy\n(1/2 * m * v^2)"] --> WheelTorque["Braking Torque on Wheels"]
    WheelTorque --> MotorGen["Motor Operating as Generator\n(Shaft Mech Power P_mech < 0)"]
    MotorGen --> InverterEff["Inverter Rectification (eta = 85%)"]
    InverterEff --> TerminalElec["Terminal Electrical Energy\nDelivered into DC Bus (P_term * dt)"]
    TerminalElec --> JouleLoss["Cell Internal Resistance\nJoule Heating (I^2 * R_int)"]
    TerminalElec --> ChemEnergy["Stored Chemical Energy\nDelta E_chem = Integral (V_ocv * I dt)"]
    JouleLoss --> Heat["Battery Thermal Rise"]
```

### Energy Boundary Distinction:
1. **Delivered Terminal Electrical Energy ($E_{\text{terminal}}$):**
   $$E_{\text{terminal}} = \int_{t_0}^{t_1} |V_{\text{term}} \cdot I| \, dt$$
2. **Internal Joule Dissipation ($E_{\text{loss}}$):**
   $$E_{\text{loss}} = \int_{t_0}^{t_1} I^2 \cdot R_{\text{int}} \, dt$$
3. **Chemical Energy Stored ($\Delta E_{\text{chem}}$):**
   $$\Delta E_{\text{chem}} = E_{\text{terminal}} - E_{\text{loss}} = \int_{t_0}^{t_1} V_{\text{ocv}} \cdot |I| \, dt$$

The electrochemical charging efficiency is strictly bounded:
$$\eta_{\text{charge}} = \frac{\Delta E_{\text{chem}}}{E_{\text{terminal}}} \approx 0.967\text{ -- }0.995$$

---

## 5. Thermal Dynamics & State of Health (SOH)

### 5.1 Lumped Parameter Thermal Equations
- **Battery Temperature:**
  $$\frac{dT_{\text{bat}}}{dt} = \frac{I^2 \cdot R_{\text{int}} - h_{\text{bat}} \cdot A_{\text{bat}} \cdot (T_{\text{bat}} - T_{\text{ambient}})}{m_{\text{bat}} \cdot c_{p,\text{bat}}}$$
  - $h_{\text{bat}} = 25.0\text{ W}/(\text{m}^2\cdot\text{K})$ (cooling circuit convection coefficient)
  - $c_{p,\text{bat}} = 900.0\text{ J}/(\text{kg}\cdot\text{K})$ (specific heat capacity of cell pack)
- **Motor Temperature:**
  $$\frac{dT_{\text{motor}}}{dt} = \frac{P_{\text{loss,motor}} - h_{\text{motor}} \cdot A_{\text{motor}} \cdot (T_{\text{motor}} - T_{\text{ambient}})}{m_{\text{motor}} \cdot c_{p,\text{motor}}}$$
  - $P_{\text{loss,motor}} = |P_{\text{mech}}| \cdot (1 - \eta_{\text{motor}})$

### 5.2 Battery State of Health (SOH) Model
Because EVVERSE does not train an empirical black-box ML model for cell aging, SOH is governed by a physical **Ampere-hour throughput degradation model**:
$$\text{Throughput}_{\text{Ah}}(t) = \int \frac{|I(t)|}{3600} \, dt$$
$$\text{SOH}(t) = 100.0\% - \left(\frac{\text{Throughput}_{\text{Ah}}(t)}{2 \cdot C_{\text{nominal}} \cdot \text{CycleLife}_{\text{rated}}}\right) \cdot 20.0\%$$
- Rated cycle life to $80\%$ SOH ($20\%$ loss): $1500\text{ full equivalent cycles}$.
