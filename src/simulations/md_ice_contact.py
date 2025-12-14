#!/usr/bin/env python3
"""
Molecular Dynamics Simulation of Ice-Solid Contact
Investigates non-equilibrium interfacial layer formation
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import odeint
from scipy.optimize import curve_fit
import json

class IceContactSimulation:
    """
    Simulate ice-solid contact using simplified molecular dynamics
    with focus on interfacial layer dynamics
    """

    def __init__(self, temperature, velocity, contact_pressure):
        """
        Parameters:
        -----------
        temperature : float
            Temperature in Kelvin (e.g., 253K = -20°C)
        velocity : float
            Sliding velocity in m/s
        contact_pressure : float
            Normal contact pressure in Pa
        """
        self.T = temperature
        self.v = velocity
        self.P = contact_pressure

        # Physical constants
        self.k_B = 1.380649e-23  # Boltzmann constant (J/K)
        self.T_m = 273.15  # Melting temperature (K)
        self.rho_ice = 917  # Ice density (kg/m³)
        self.gamma_sl = 0.033  # Surface energy (J/m²)

        # Model parameters
        self.eta = 1.79e-3  # Viscosity of quasi-liquid layer (Pa·s)
        self.d_0 = 3.0e-10  # Molecular diameter (m)
        self.tau_relax = 1e-9  # Relaxation time (s)

    def premelting_thickness(self):
        """
        Calculate equilibrium premelting layer thickness
        using Gibbs-Thomson relation
        """
        if self.T >= self.T_m:
            return np.inf

        # Modified Gibbs-Thomson with pressure correction
        Delta_T = self.T_m - self.T
        alpha = 3.0e-9  # Premelting coefficient (m·K)

        # Pressure melting point depression
        P_dep = 7.4e-8  # K/Pa
        T_eff = self.T + self.P * P_dep
        Delta_T_eff = self.T_m - T_eff

        if Delta_T_eff <= 0:
            return 100 * self.d_0

        h_eq = alpha / Delta_T_eff
        return max(h_eq, self.d_0)

    def friction_induced_disorder(self, t, h, h_eq):
        """
        Non-equilibrium interfacial layer dynamics
        Accounts for shear-induced structural modifications

        Parameters:
        -----------
        t : float
            Time (s)
        h : float
            Current layer thickness (m)
        h_eq : float
            Equilibrium thickness (m)
        """
        # Shear rate in the interface
        if h > 0:
            gamma_dot = self.v / h
        else:
            gamma_dot = 0

        # Frictional heating rate per unit area
        Q_friction = self.P * self.v * 0.15  # Assuming friction coefficient ~0.15

        # Heat dissipation (simplified)
        k_ice = 2.2  # Thermal conductivity (W/m·K)
        Q_dissipation = k_ice * (self.T_m - self.T) / (0.001)  # Assume 1mm thermal length scale

        # Net heating
        Q_net = Q_friction - Q_dissipation

        # Temperature rise in contact
        Delta_T_friction = Q_net / (self.rho_ice * 2000 * 0.001)  # Specific heat ~2000 J/kg·K

        # Non-equilibrium layer growth rate
        # Combines thermodynamic driving force with mechanical shear effects

        # Thermodynamic term
        dh_thermal = (h_eq - h) / self.tau_relax

        # Shear-induced disordering term
        # Higher shear rates promote structural disorder
        gamma_c = 1e6  # Critical shear rate (1/s)
        shear_enhancement = 1 + (gamma_dot / gamma_c)**0.5

        # Frictional heating term
        heating_factor = 1 + Delta_T_friction / (self.T_m - self.T + 1e-6)

        # Combined growth rate
        dh_dt = dh_thermal * shear_enhancement * heating_factor

        # Mechanical shearing limit - layer cannot grow indefinitely
        h_max = 50 * self.d_0  # Maximum disorder layer thickness
        if h > h_max:
            dh_dt = -abs(dh_dt)

        return dh_dt

    def run_simulation(self, duration=1e-6, dt=1e-9):
        """
        Run time-dependent simulation of interfacial layer evolution

        Parameters:
        -----------
        duration : float
            Simulation duration (s)
        dt : float
            Time step (s)
        """
        h_eq = self.premelting_thickness()

        # Initial condition: start from equilibrium premelting
        h_0 = h_eq

        # Time array
        t = np.arange(0, duration, dt)

        # Solve ODE
        def dhdt(h, t):
            return self.friction_induced_disorder(t, h, h_eq)

        h = odeint(dhdt, h_0, t)
        h = h.flatten()

        # Calculate friction coefficient
        mu = self.calculate_friction_coefficient(h)

        # Calculate shear rate
        gamma_dot = np.where(h > 0, self.v / h, 0)

        return {
            'time': t,
            'thickness': h,
            'friction': mu,
            'shear_rate': gamma_dot,
            'equilibrium_thickness': h_eq,
            'temperature': self.T,
            'velocity': self.v,
            'pressure': self.P
        }

    def calculate_friction_coefficient(self, h):
        """
        Calculate friction coefficient based on interfacial layer thickness

        Thin layer: high friction (solid-like contact)
        Thick layer: low friction (liquid-like lubrication)
        """
        # Normalized thickness
        h_norm = h / self.d_0

        # Friction coefficient transition
        mu_solid = 0.5  # Dry ice-on-solid friction
        mu_liquid = 0.02  # Lubricated friction

        # Smooth transition using hyperbolic tangent
        transition_width = 5  # Molecular layers
        mu = mu_liquid + (mu_solid - mu_liquid) / (1 + np.exp((h_norm - transition_width) / 2))

        return mu


def run_temperature_sweep():
    """
    Simulate ice contact across range of temperatures
    """
    temperatures = np.linspace(233, 273, 9)  # -40°C to 0°C
    velocity = 1.0  # m/s
    pressure = 1e5  # 100 kPa

    results = []

    for T in temperatures:
        sim = IceContactSimulation(T, velocity, pressure)
        data = sim.run_simulation(duration=1e-6)

        # Extract steady-state values (last 10% of simulation)
        idx = int(0.9 * len(data['time']))

        results.append({
            'temperature': T,
            'thickness_steady': np.mean(data['thickness'][idx:]),
            'friction_steady': np.mean(data['friction'][idx:]),
            'equilibrium_thickness': data['equilibrium_thickness']
        })

    return results


def run_velocity_sweep():
    """
    Simulate effect of sliding velocity on interfacial layer
    """
    velocities = np.logspace(-4, 2, 13)  # 0.1 mm/s to 100 m/s
    temperature = 253  # -20°C
    pressure = 1e5  # 100 kPa

    results = []

    for v in velocities:
        sim = IceContactSimulation(temperature, v, pressure)
        data = sim.run_simulation(duration=1e-5)

        # Extract steady-state values
        idx = int(0.9 * len(data['time']))

        results.append({
            'velocity': v,
            'thickness_steady': np.mean(data['thickness'][idx:]),
            'friction_steady': np.mean(data['friction'][idx:])
        })

    return results


def run_pressure_sweep():
    """
    Simulate effect of contact pressure on interfacial layer
    """
    pressures = np.logspace(4, 7, 10)  # 10 kPa to 10 MPa
    temperature = 253  # -20°C
    velocity = 1.0  # m/s

    results = []

    for P in pressures:
        sim = IceContactSimulation(temperature, velocity, P)
        data = sim.run_simulation(duration=1e-6)

        # Extract steady-state values
        idx = int(0.9 * len(data['time']))

        results.append({
            'pressure': P,
            'thickness_steady': np.mean(data['thickness'][idx:]),
            'friction_steady': np.mean(data['friction'][idx:])
        })

    return results


if __name__ == "__main__":
    print("Running ice-contact simulations...")

    # Temperature sweep
    print("Temperature sweep...")
    temp_results = run_temperature_sweep()
    with open('data/raw/temperature_sweep.json', 'w') as f:
        json.dump(temp_results, f, indent=2)

    # Velocity sweep
    print("Velocity sweep...")
    vel_results = run_velocity_sweep()
    with open('data/raw/velocity_sweep.json', 'w') as f:
        json.dump(vel_results, f, indent=2)

    # Pressure sweep
    print("Pressure sweep...")
    press_results = run_pressure_sweep()
    with open('data/raw/pressure_sweep.json', 'w') as f:
        json.dump(press_results, f, indent=2)

    # Single detailed simulation for time evolution
    print("Detailed time evolution...")
    sim = IceContactSimulation(253, 1.0, 1e5)
    detailed = sim.run_simulation(duration=1e-5, dt=1e-10)

    # Save as numpy arrays
    np.savez('data/raw/time_evolution.npz',
             time=detailed['time'],
             thickness=detailed['thickness'],
             friction=detailed['friction'],
             shear_rate=detailed['shear_rate'])

    print("Simulations complete! Data saved to data/raw/")
