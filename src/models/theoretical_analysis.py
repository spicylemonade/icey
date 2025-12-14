#!/usr/bin/env python3
"""
Theoretical analysis and parameter sensitivity studies for ice slipperiness model
"""

import numpy as np
import json

def calculate_deborah_number(shear_rate, relaxation_time):
    """
    Calculate Deborah number: ratio of material relaxation time to observation time
    De >> 1: solid-like behavior
    De << 1: liquid-like behavior
    """
    return shear_rate * relaxation_time

def calculate_stribeck_parameter(velocity, viscosity, normal_load, elastic_modulus):
    """
    Calculate Stribeck parameter for lubrication regime identification
    """
    # Simplified Stribeck parameter
    return (viscosity * velocity) / (normal_load / elastic_modulus**2)

def premelting_thermodynamics():
    """
    Calculate theoretical premelting layer thickness for various conditions
    """
    # Constants
    T_m = 273.15  # Melting point (K)
    gamma_sl = 0.033  # Solid-liquid interfacial energy (J/m^2)
    rho_ice = 917  # Ice density (kg/m^3)
    L_f = 334000  # Latent heat of fusion (J/kg)

    # Thermodynamic length scale
    ell_T = (3 * gamma_sl * T_m) / (rho_ice * L_f)

    print(f"Thermodynamic Analysis:")
    print(f"  Characteristic length scale: {ell_T*1e9:.3f} nm·K")
    print()

    temperatures = np.array([-40, -30, -20, -10, -5, -2, -1])
    results = []

    print("Equilibrium Premelting Predictions:")
    print("-" * 50)
    for T_C in temperatures:
        T = T_C + 273.15
        Delta_T = T_m - T
        h_eq = ell_T / Delta_T

        print(f"  T = {T_C:4.0f}°C: h_eq = {h_eq*1e9:6.2f} nm")
        results.append({
            'temperature_C': T_C,
            'temperature_K': T,
            'premelting_thickness_nm': h_eq * 1e9
        })

    return results

def pressure_melting_analysis():
    """
    Analyze pressure melting point depression
    """
    # Clausius-Clapeyron slope for ice
    dT_dP = -7.4e-8  # K/Pa

    pressures_MPa = np.array([0.01, 0.1, 0.5, 1.0, 5.0, 10.0])
    pressures_Pa = pressures_MPa * 1e6

    print("\nPressure Melting Analysis:")
    print("-" * 50)

    results = []
    for P_MPa, P in zip(pressures_MPa, pressures_Pa):
        Delta_T = abs(dT_dP * P)
        print(f"  P = {P_MPa:5.2f} MPa: ΔT_m = {Delta_T:.4f}°C")
        results.append({
            'pressure_MPa': P_MPa,
            'melting_point_depression_C': Delta_T
        })

    return results

def shear_rate_analysis():
    """
    Analyze shear rates for various sliding velocities and layer thicknesses
    """
    velocities = np.array([0.001, 0.01, 0.1, 1.0, 10.0])  # m/s
    layer_thickness = np.array([1, 5, 10]) * 1e-9  # nm to m

    print("\nShear Rate Analysis:")
    print("-" * 50)
    print("Velocity | Layer thickness | Shear rate | Deborah # (τ=1ns)")
    print("-" * 70)

    tau_relax = 1e-9  # relaxation time (s)

    results = []
    for v in velocities:
        for h in layer_thickness:
            gamma_dot = v / h
            De = calculate_deborah_number(gamma_dot, tau_relax)
            print(f"{v:6.3f} m/s | {h*1e9:4.0f} nm         | {gamma_dot:.2e} s⁻¹ | {De:.2e}")
            results.append({
                'velocity_ms': v,
                'thickness_nm': h * 1e9,
                'shear_rate': gamma_dot,
                'deborah_number': De
            })

    return results

def energy_balance_analysis():
    """
    Analyze energy balance: frictional heating vs heat dissipation
    """
    # Parameters
    k_ice = 2.2  # Thermal conductivity (W/m·K)
    rho_ice = 917  # Density (kg/m^3)
    c_ice = 2000  # Specific heat (J/kg·K)

    mu = 0.1  # Friction coefficient
    v = 1.0  # Velocity (m/s)
    P = 1e5  # Contact pressure (Pa)

    # Frictional heating rate per unit area
    Q_friction = mu * P * v

    # Heat dissipation (simplified steady-state)
    L_thermal = 0.001  # Thermal length scale (m)
    Delta_T = 10  # Temperature difference (K)
    Q_dissipation = k_ice * Delta_T / L_thermal

    print("\nEnergy Balance Analysis:")
    print("-" * 50)
    print(f"  Frictional heating: {Q_friction:.0f} W/m²")
    print(f"  Heat dissipation:   {Q_dissipation:.0f} W/m²")
    print(f"  Net heating:        {Q_friction - Q_dissipation:.0f} W/m²")

    # Temperature rise
    contact_area = 1e-6  # Typical contact area (m^2)
    contact_volume = contact_area * L_thermal
    mass = rho_ice * contact_volume

    Delta_T_friction = (Q_friction - Q_dissipation) / (rho_ice * c_ice * 0.01)
    print(f"  Estimated ΔT:       {Delta_T_friction:.2f}°C")

    return {
        'friction_heating_W_m2': Q_friction,
        'heat_dissipation_W_m2': Q_dissipation,
        'temperature_rise_C': Delta_T_friction
    }

def dimensionless_analysis():
    """
    Dimensionless groups controlling ice slipperiness
    """
    print("\nDimensionless Analysis:")
    print("-" * 50)

    # Peclet number: advection vs diffusion
    v = 1.0  # m/s
    L = 1e-3  # characteristic length (m)
    alpha = 1.15e-6  # thermal diffusivity of ice (m^2/s)
    Pe = v * L / alpha
    print(f"  Péclet number (thermal): Pe = {Pe:.1f}")

    # Reynolds number (for liquid layer)
    eta = 1.79e-3  # viscosity (Pa·s)
    rho = 1000  # density (kg/m^3)
    h = 5e-9  # layer thickness (m)
    Re = rho * v * h / eta
    print(f"  Reynolds number: Re = {Re:.2e} (laminar flow)")

    # Capillary number
    gamma = 0.073  # surface tension (N/m)
    Ca = eta * v / gamma
    print(f"  Capillary number: Ca = {Ca:.2e}")

    # Hersey number (lubrication parameter)
    P = 1e5  # pressure (Pa)
    He = eta * v / (P * h)
    print(f"  Hersey number: He = {He:.2e}")

    return {
        'peclet_number': Pe,
        'reynolds_number': Re,
        'capillary_number': Ca,
        'hersey_number': He
    }

def generate_summary_report():
    """
    Generate comprehensive theoretical analysis summary
    """
    print("=" * 70)
    print("THEORETICAL ANALYSIS: ICE SLIPPERINESS MECHANISMS")
    print("=" * 70)
    print()

    premelting = premelting_thermodynamics()
    pressure = pressure_melting_analysis()
    shear = shear_rate_analysis()
    energy = energy_balance_analysis()
    dimensionless = dimensionless_analysis()

    # Save to file (convert numpy types to native Python types)
    def convert_to_native(obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, dict):
            return {key: convert_to_native(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [convert_to_native(item) for item in obj]
        return obj

    summary = {
        'premelting_analysis': convert_to_native(premelting),
        'pressure_melting_analysis': convert_to_native(pressure),
        'shear_rate_analysis': convert_to_native(shear),
        'energy_balance': convert_to_native(energy),
        'dimensionless_groups': convert_to_native(dimensionless)
    }

    with open('data/processed/theoretical_analysis.json', 'w') as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 70)
    print("Summary saved to: data/processed/theoretical_analysis.json")
    print("=" * 70)

if __name__ == "__main__":
    generate_summary_report()
