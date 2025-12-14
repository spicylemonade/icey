#!/usr/bin/env python3
"""
Ice Surface Amorphization Simulation
Explores mechanically and electrostatically driven transitions at ice-solid interfaces
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import odeint
from scipy.optimize import curve_fit
import json

# Physical constants
k_B = 1.380649e-23  # Boltzmann constant (J/K)
e = 1.602176634e-19  # Elementary charge (C)
epsilon_0 = 8.854187817e-12  # Vacuum permittivity (F/m)
epsilon_ice = 3.15  # Relative permittivity of ice
rho_ice = 917  # Density of ice (kg/m^3)
rho_liquid = 1000  # Density of liquid water (kg/m^3)

class IceAmorphizationModel:
    """Model for surface amorphization driven by mechanical stress and electrostatics"""

    def __init__(self, temperature=263, pressure=1e5):
        self.T = temperature  # Kelvin
        self.P = pressure  # Pascal
        self.results = {}

    def classical_premelting_thickness(self, T):
        """
        Classical thermodynamic prediction for quasi-liquid layer (QLL) thickness
        Based on Wettlaufer & Dash models
        """
        T_m = 273.15  # Melting point (K)
        if T >= T_m:
            return np.inf

        # Intermolecular force model
        # QLL thickness scales as (T_m - T)^(-1/3) for van der Waals forces
        delta_T = T_m - T
        l_0 = 3e-10  # Characteristic length scale (m)
        alpha = 1/3  # Exponent for vdW forces

        # Below certain temperature, classical model predicts negligible QLL
        if delta_T > 15:  # More than 15K below melting
            return 1e-10  # Nearly zero QLL

        h_qll = l_0 * (1 / delta_T)**alpha
        return h_qll

    def mechanical_amorphization_threshold(self, shear_rate):
        """
        Calculate critical stress for mechanically-induced amorphization
        Based on plastic deformation and bond-breaking kinetics
        """
        # Activation energy for ice crystalline -> amorphous transition
        E_a = 0.6 * e  # ~0.6 eV per molecule

        # Attempt frequency (phonon frequency)
        nu_0 = 1e13  # Hz

        # Critical shear rate for amorphization
        gamma_dot_crit = nu_0 * np.exp(-E_a / (k_B * self.T))

        # Stress required scales with shear rate
        mu_ice = 3.5e9  # Shear modulus of ice (Pa)

        if shear_rate > gamma_dot_crit:
            # Above threshold: amorphization occurs
            amorphization_fraction = 1 - np.exp(-(shear_rate / gamma_dot_crit - 1))
        else:
            amorphization_fraction = 0

        return amorphization_fraction, gamma_dot_crit

    def electrostatic_surface_potential(self, surface_charge_density):
        """
        Calculate electrostatic potential at ice surface
        Charged surface can stabilize disordered layer
        """
        # Surface charge density (C/m^2)
        sigma = surface_charge_density

        # Electric field at surface
        E_surf = sigma / (epsilon_0 * epsilon_ice)

        # Potential drop across interfacial layer
        d_layer = 1e-9  # Characteristic thickness (nm)
        phi = E_surf * d_layer

        # Energy density from electrostatic field
        u_elec = 0.5 * epsilon_0 * epsilon_ice * E_surf**2

        return phi, u_elec, E_surf

    def disorder_order_parameter(self, time, shear_stress, E_field):
        """
        Evolution of disorder parameter under mechanical and electrostatic driving
        Order parameter: 0 = crystalline, 1 = fully amorphous/liquid-like
        """
        # Rate equation for disorder parameter psi
        # d(psi)/dt = k_disorder * (stress + field effects) - k_recryst * psi

        # Mechanical contribution
        tau_crit = 1e6  # Critical stress (Pa)
        k_mech = (shear_stress / tau_crit)**2 if shear_stress > tau_crit else 0

        # Electrostatic contribution (field-induced disorder)
        E_crit = 1e8  # Critical field (V/m)
        k_elec = (E_field / E_crit)**2 if E_field > E_crit else 0

        # Thermal recrystallization rate
        E_recryst = 0.8 * e  # Activation energy for recrystallization
        k_recryst = 1e10 * np.exp(-E_recryst / (k_B * self.T))

        return k_mech + k_elec, k_recryst

    def solve_amorphization_dynamics(self, shear_stress_func, E_field_func, t_max=1e-6):
        """
        Solve time-dependent disorder evolution
        """
        times = np.linspace(0, t_max, 1000)

        def dpsi_dt(psi, t):
            stress = shear_stress_func(t)
            field = E_field_func(t)
            k_d, k_r = self.disorder_order_parameter(t, stress, field)
            return k_d * (1 - psi) - k_r * psi

        psi_0 = 0.0  # Initially crystalline
        psi_evolution = odeint(dpsi_dt, psi_0, times)

        return times, psi_evolution.flatten()

    def friction_coefficient_model(self, disorder_param, normal_load):
        """
        Calculate friction coefficient based on disorder parameter
        More disorder -> lower friction (liquid-like response)
        """
        # Crystalline ice friction (high)
        mu_crystal = 0.4

        # Amorphous/liquid-like friction (low)
        mu_liquid = 0.02

        # Interpolate based on disorder
        mu = mu_crystal * (1 - disorder_param) + mu_liquid * disorder_param

        # Pressure dependence (minor correction)
        P_norm = normal_load / 1e6  # Normalize to MPa
        mu *= (1 + 0.01 * P_norm)

        return mu

    def run_comprehensive_simulation(self):
        """Run full simulation suite"""
        print("Running comprehensive ice friction simulations...")

        # Test 1: Temperature dependence of classical vs amorphization model
        temperatures = np.linspace(243, 273, 50)  # -30°C to 0°C
        qll_thickness = [self.classical_premelting_thickness(T) for T in temperatures]

        # Test 2: Shear rate dependence
        shear_rates = np.logspace(0, 8, 50)  # 1 to 10^8 s^-1
        amorphization_fractions = []
        for gamma_dot in shear_rates:
            frac, _ = self.mechanical_amorphization_threshold(gamma_dot)
            amorphization_fractions.append(frac)

        # Test 3: Electrostatic effects
        charge_densities = np.linspace(-1e-3, 1e-3, 50)  # C/m^2
        potentials = []
        energy_densities = []
        for sigma in charge_densities:
            phi, u_e, _ = self.electrostatic_surface_potential(sigma)
            potentials.append(phi)
            energy_densities.append(u_e)

        # Test 4: Time-dependent amorphization under constant stress
        def constant_stress(t):
            return 5e6  # 5 MPa shear stress

        def constant_field(t):
            return 1e9  # 1 GV/m electric field

        times, disorder = self.solve_amorphization_dynamics(
            constant_stress, constant_field, t_max=1e-6
        )

        # Test 5: Friction vs disorder
        disorder_values = np.linspace(0, 1, 50)
        friction_values = [self.friction_coefficient_model(d, 1e6) for d in disorder_values]

        # Store results
        self.results = {
            'temperature': {
                'T': temperatures.tolist(),
                'qll_thickness': [float(h) if np.isfinite(h) else 1e-8 for h in qll_thickness]
            },
            'shear_rate': {
                'gamma_dot': shear_rates.tolist(),
                'amorphization': amorphization_fractions
            },
            'electrostatic': {
                'charge_density': charge_densities.tolist(),
                'potential': potentials,
                'energy_density': energy_densities
            },
            'dynamics': {
                'time': times.tolist(),
                'disorder': disorder.tolist()
            },
            'friction': {
                'disorder': disorder_values.tolist(),
                'mu': friction_values
            }
        }

        return self.results

    def save_results(self, filename='data/simulation_results.json'):
        """Save simulation results to JSON"""
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"Results saved to {filename}")


def main():
    """Run simulations at multiple temperatures"""
    temperatures = [243, 253, 263, 268, 273]  # -30°C to 0°C
    all_results = {}

    for T in temperatures:
        print(f"\n=== Simulating at T = {T} K ({T-273:.1f}°C) ===")
        model = IceAmorphizationModel(temperature=T)
        results = model.run_comprehensive_simulation()
        all_results[f'T_{T}K'] = results
        model.save_results(f'data/simulation_T{T}K.json')

    # Save combined results
    with open('data/all_simulations.json', 'w') as f:
        json.dump(all_results, f, indent=2)

    print("\n✓ All simulations completed successfully!")
    print("Results saved to data/ directory")

if __name__ == '__main__':
    main()
