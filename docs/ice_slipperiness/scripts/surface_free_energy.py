#!/usr/bin/env python3
"""
Surface Free Energy Calculations for Ice Ih Surface Premelting
Calculates the thermodynamic driving force for quasi-liquid layer formation
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.constants import k as k_B, N_A

# Physical constants
R = 8.314  # J/(mol·K)
k_B_eV = 8.617e-5  # eV/K

# Ice properties
rho_ice = 917  # kg/m³
rho_water = 1000  # kg/m³
M_water = 18.015e-3  # kg/mol
gamma_iv = 0.109  # J/m² (ice-vapor surface tension at 273 K)
gamma_lv = 0.076  # J/m² (liquid-vapor surface tension at 273 K)
gamma_il = 0.033  # J/m² (ice-liquid interfacial tension)
L_f = 6.01e3  # J/mol (latent heat of fusion at 273 K)
T_m = 273.15  # K (melting point)

def surface_free_energy_reduction(T):
    """
    Calculate the reduction in surface free energy due to premelting
    ΔG_surf = γ_iv - (γ_il + γ_lv)
    """
    # Temperature-dependent surface tensions (simplified linear model)
    gamma_iv_T = gamma_iv * (1 + 0.0002 * (T - T_m))
    gamma_lv_T = gamma_lv * (1 + 0.0002 * (T - T_m))
    gamma_il_T = gamma_il * (1 + 0.0001 * (T - T_m))

    return gamma_iv_T - (gamma_il_T + gamma_lv_T)

def qll_thickness(T):
    """
    Calculate quasi-liquid layer thickness using thermodynamic model
    Based on: d³ = (3·γ_iv·Δ_T·T) / (ρ_ice·L_f·Δ_T/T_m)
    """
    if T >= T_m:
        return np.inf

    Delta_T = T_m - T
    Delta_gamma = surface_free_energy_reduction(T)

    # Molecular-scale cutoff
    if Delta_gamma <= 0:
        return 0

    # Thermodynamic thickness (nm)
    d_cubed = (3 * Delta_gamma * T_m * M_water) / (rho_ice * L_f * Delta_T)
    d = d_cubed ** (1/3) * 1e9  # Convert to nm

    # Apply molecular cutoff (minimum 1 monolayer = 0.37 nm)
    return max(0.37, min(d, 50))  # Cap at 50 nm

def diffusion_coefficient(T, d):
    """
    Calculate effective diffusion coefficient in QLL
    Incorporates confinement effects and temperature dependence
    """
    # Bulk water diffusivity at T
    D_bulk = 2.3e-9 * np.exp(-1800 / (R * T))  # m²/s

    # Confinement factor (reduces mobility in thin layers)
    d_nm = d * 1e-9 if d > 0 else 0
    confinement = 1 / (1 + np.exp(-10 * (d_nm - 1e-9)))

    return D_bulk * confinement

def hydrogen_bond_disorder(T):
    """
    Calculate hydrogen bond network disorder parameter
    Based on Boltzmann statistics of hydrogen bond breaking
    """
    E_HB = 0.23  # eV (hydrogen bond energy)

    # Fraction of broken hydrogen bonds
    f_broken = 1 / (1 + np.exp(E_HB / (k_B_eV * T)))

    return f_broken

def mobility_parameter(T):
    """
    Calculate surface molecule mobility parameter
    Based on activation energy for surface diffusion
    """
    E_act = 0.45  # eV (activation energy for surface rolling motion)

    # Arrhenius form
    mu = np.exp(-E_act / (k_B_eV * T))

    return mu

# Generate data for paper
temperatures = np.linspace(120, 273, 200)  # K

# Calculate properties
qll_thicknesses = np.array([qll_thickness(T) for T in temperatures])
delta_gamma = np.array([surface_free_energy_reduction(T) for T in temperatures])
diffusion = np.array([diffusion_coefficient(T, qll_thickness(T)) for T in temperatures])
hb_disorder = np.array([hydrogen_bond_disorder(T) for T in temperatures])
mobility = np.array([mobility_parameter(T) for T in temperatures])

# Save data
data = np.column_stack([temperatures, qll_thicknesses, delta_gamma,
                        diffusion, hb_disorder, mobility])
np.savetxt('docs/ice_slipperiness/data/thermodynamic_properties.dat', data,
           header='T(K) QLL_thickness(nm) Delta_gamma(J/m²) D(m²/s) HB_disorder Mobility',
           fmt='%.6e')

print("Thermodynamic calculations completed")
print(f"QLL thickness at 263 K: {qll_thickness(263):.2f} nm")
print(f"QLL thickness at 253 K: {qll_thickness(253):.2f} nm")
print(f"Surface free energy reduction at 263 K: {surface_free_energy_reduction(263):.6f} J/m²")
print(f"H-bond disorder at 263 K: {hydrogen_bond_disorder(263):.4f}")
print(f"Mobility parameter at 263 K: {mobility_parameter(263):.6e}")
