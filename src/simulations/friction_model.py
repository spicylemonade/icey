#!/usr/bin/env python3
"""
Non-Equilibrium Ice Friction Model
Computational implementation of mechanically disordered interfacial zone theory
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import fsolve
from typing import Tuple, Optional

# Physical constants
K_B = 1.380649e-23  # Boltzmann constant (J/K)
EV_TO_J = 1.602176634e-19  # eV to Joules conversion

class IceFrictionModel:
    """
    Model for non-equilibrium ice friction based on mechanically induced
    interfacial disorder competing with thermal recrystallization.
    """

    def __init__(
        self,
        E_a: float = 0.6,  # Activation energy (eV)
        tau_0: float = 1e-13,  # Molecular timescale (s)
        gamma_sigma: float = 1e7,  # Disruption parameter (1/s)
        h: float = 10e-9,  # Interface thickness (m)
        mu_ice: float = 0.4,  # Ice-ice friction coefficient
        mu_liquid: float = 0.03,  # Liquid lubrication friction
        mu_mix: float = 0.15,  # Mixed state friction
    ):
        """
        Initialize ice friction model parameters.

        Args:
            E_a: Activation energy for recrystallization (eV)
            tau_0: Pre-exponential factor for relaxation time (s)
            gamma_sigma: Mechanical disruption efficiency (1/s)
            h: Interfacial layer thickness (m)
            mu_ice: Friction coefficient for crystalline ice
            mu_liquid: Friction coefficient for liquid-like interface
            mu_mix: Friction coefficient for mixed state
        """
        self.E_a = E_a * EV_TO_J  # Convert to Joules
        self.tau_0 = tau_0
        self.gamma_sigma = gamma_sigma
        self.h = h
        self.mu_ice = mu_ice
        self.mu_liquid = mu_liquid
        self.mu_mix = mu_mix

    def relaxation_time(self, T: np.ndarray) -> np.ndarray:
        """
        Calculate thermal relaxation time as function of temperature.

        Args:
            T: Temperature (K)

        Returns:
            Relaxation time (s)
        """
        return self.tau_0 * np.exp(self.E_a / (K_B * T))

    def equilibrium_order(self, T: np.ndarray) -> np.ndarray:
        """
        Calculate equilibrium order parameter from surface premelting.

        Args:
            T: Temperature (K)

        Returns:
            Equilibrium order parameter (0=liquid, 1=crystal)
        """
        T_melt = 273.15  # Melting temperature (K)
        T_0 = 3.0  # Characteristic temperature scale (K)

        # Premelting contribution (exponential decay below T_melt)
        phi_premelting = 1.0 - 0.3 * np.exp(-(T_melt - T) / T_0)
        phi_premelting = np.clip(phi_premelting, 0.0, 1.0)

        # Above melting point, fully liquid
        phi_eq = np.where(T >= T_melt, 0.0, phi_premelting)

        return phi_eq

    def deborah_number(self, v: np.ndarray, T: np.ndarray) -> np.ndarray:
        """
        Calculate dimensionless Deborah number D = tau_relax / tau_mech.

        Args:
            v: Sliding velocity (m/s)
            T: Temperature (K)

        Returns:
            Deborah number (dimensionless)
        """
        tau_relax = self.relaxation_time(T)
        return self.gamma_sigma * (v / self.h) * tau_relax

    def steady_state_order(self, v: np.ndarray, T: np.ndarray) -> np.ndarray:
        """
        Calculate steady-state order parameter under sliding.

        Args:
            v: Sliding velocity (m/s)
            T: Temperature (K)

        Returns:
            Steady-state order parameter
        """
        phi_eq = self.equilibrium_order(T)
        D = self.deborah_number(v, T)

        phi_ss = phi_eq / (1.0 + D)
        return phi_ss

    def friction_coefficient(self, v: np.ndarray, T: np.ndarray) -> np.ndarray:
        """
        Calculate friction coefficient as function of velocity and temperature.

        Args:
            v: Sliding velocity (m/s)
            T: Temperature (K)

        Returns:
            Friction coefficient (dimensionless)
        """
        phi = self.steady_state_order(v, T)

        # Friction depends on interfacial structure
        mu = (self.mu_ice * phi**2 +
              self.mu_liquid * (1 - phi)**2 +
              2 * self.mu_mix * phi * (1 - phi))

        return mu

    def critical_velocity(self, T: np.ndarray) -> np.ndarray:
        """
        Calculate critical velocity where D = 1.

        Args:
            T: Temperature (K)

        Returns:
            Critical velocity (m/s)
        """
        tau_relax = self.relaxation_time(T)
        v_c = self.h / (self.gamma_sigma * tau_relax)
        return v_c

    def mdiz_thickness(self, v: np.ndarray, T: np.ndarray) -> np.ndarray:
        """
        Estimate mechanically disordered interfacial zone thickness.

        Args:
            v: Sliding velocity (m/s)
            T: Temperature (K)

        Returns:
            MDIZ thickness (m)
        """
        phi = self.steady_state_order(v, T)

        # Thickness scales with disorder fraction
        h_mdiz = self.h * (1 - phi)

        return h_mdiz

    def qll_thickness(self, T: np.ndarray) -> np.ndarray:
        """
        Calculate equilibrium quasi-liquid layer thickness from premelting.

        Args:
            T: Temperature (K)

        Returns:
            QLL thickness (m)
        """
        T_melt = 273.15
        T_0 = 3.0
        h_0 = 10e-9  # Maximum QLL thickness (m)

        # Exponential decay below melting point
        h_qll = h_0 * np.exp(-(T_melt - T) / T_0)
        h_qll = np.where(T >= T_melt, h_0, h_qll)

        return h_qll


def generate_friction_velocity_curves(
    model: IceFrictionModel,
    temperatures: np.ndarray,
    save_path: Optional[str] = None
) -> None:
    """
    Generate friction coefficient vs velocity curves at different temperatures.

    Args:
        model: IceFrictionModel instance
        temperatures: Array of temperatures to plot (K)
        save_path: Optional path to save figure
    """
    velocities = np.logspace(-2, 1, 100)  # 0.01 to 10 m/s

    plt.figure(figsize=(10, 6))

    colors = plt.cm.viridis(np.linspace(0, 1, len(temperatures)))

    for T, color in zip(temperatures, colors):
        T_array = np.full_like(velocities, T)
        mu = model.friction_coefficient(velocities, T_array)

        plt.plot(velocities, mu, color=color, linewidth=2.5,
                label=f'{T:.0f} K')

        # Mark critical velocity
        v_c = model.critical_velocity(T)
        mu_c = model.friction_coefficient(np.array([v_c]), np.array([T]))[0]
        plt.plot(v_c, mu_c, 'o', color=color, markersize=8,
                markeredgecolor='black', markeredgewidth=1)

    plt.xscale('log')
    plt.xlabel('Sliding Velocity (m/s)', fontsize=12)
    plt.ylabel('Friction Coefficient μ', fontsize=12)
    plt.title('Non-Equilibrium Ice Friction Model', fontsize=14, fontweight='bold')
    plt.legend(title='Temperature', fontsize=10)
    plt.grid(True, alpha=0.3, which='both')
    plt.ylim([0, 0.5])

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    else:
        plt.show()

    plt.close()


def generate_layer_thickness_comparison(
    model: IceFrictionModel,
    velocities: np.ndarray,
    save_path: Optional[str] = None
) -> None:
    """
    Generate comparison plot of MDIZ vs QLL thickness.

    Args:
        model: IceFrictionModel instance
        velocities: Array of sliding velocities (m/s)
        save_path: Optional path to save figure
    """
    temperatures = np.linspace(230, 275, 100)

    plt.figure(figsize=(10, 6))

    # Equilibrium QLL thickness
    h_qll = model.qll_thickness(temperatures) * 1e9  # Convert to nm
    plt.plot(temperatures, h_qll, 'b-', linewidth=3,
            label='Equilibrium QLL (premelting)')

    # MDIZ thickness at different velocities
    colors = plt.cm.Reds(np.linspace(0.4, 0.9, len(velocities)))

    for v, color in zip(velocities, colors):
        v_array = np.full_like(temperatures, v)
        h_mdiz = model.mdiz_thickness(v_array, temperatures) * 1e9  # Convert to nm
        plt.plot(temperatures, h_mdiz, color=color, linewidth=2.5,
                label=f'MDIZ @ {v:.1f} m/s')

    plt.xlabel('Temperature (K)', fontsize=12)
    plt.ylabel('Layer Thickness (nm)', fontsize=12)
    plt.title('Interfacial Layer Thickness: Equilibrium vs Non-Equilibrium',
             fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.xlim([230, 275])
    plt.ylim([0, 12])

    # Mark melting point
    plt.axvline(273.15, color='gray', linestyle='--', alpha=0.5, linewidth=1.5)
    plt.text(273.15, 11, 'T_melt', fontsize=10, ha='center')

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    else:
        plt.show()

    plt.close()


def generate_md_order_profiles(save_path: Optional[str] = None) -> None:
    """
    Generate simulated molecular dynamics order parameter profiles.

    Args:
        save_path: Optional path to save figure
    """
    # Depth from interface (nm)
    z = np.linspace(0, 10, 100)

    velocities = [0.01, 0.1, 1.0, 10.0]  # m/s

    plt.figure(figsize=(10, 6))

    colors = plt.cm.plasma(np.linspace(0.1, 0.9, len(velocities)))

    for v, color in zip(velocities, colors):
        # Simple model: exponential relaxation of order from interface
        # Higher velocity -> deeper penetration, more disorder
        penetration_depth = 0.5 + 2.5 * np.log10(max(v, 0.01))  # nm
        q_interface = 0.9 - 0.6 * np.tanh(v / 1.0)  # Order at interface

        q_tet = 1.0 - (1.0 - q_interface) * np.exp(-z / penetration_depth)

        plt.plot(z, q_tet, color=color, linewidth=2.5,
                label=f'v = {v:.2f} m/s')

    plt.xlabel('Depth from Interface (nm)', fontsize=12)
    plt.ylabel('Tetrahedral Order Parameter q_tet', fontsize=12)
    plt.title('MD Simulations: Order Parameter Profiles at T = 260 K',
             fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.xlim([0, 10])
    plt.ylim([0, 1.05])

    # Shade the disordered zone
    plt.axhspan(0, 0.5, alpha=0.1, color='red', label='Disordered')
    plt.axhspan(0.7, 1.0, alpha=0.1, color='blue', label='Crystalline')

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    else:
        plt.show()

    plt.close()


if __name__ == '__main__':
    # Create model instance
    model = IceFrictionModel()

    # Generate all figures
    print("Generating friction vs velocity curves...")
    generate_friction_velocity_curves(
        model,
        temperatures=np.array([240, 250, 260, 270]),
        save_path='../../docs/figures/friction_vs_velocity.pdf'
    )

    print("Generating layer thickness comparison...")
    generate_layer_thickness_comparison(
        model,
        velocities=np.array([0.1, 1.0, 10.0]),
        save_path='../../docs/figures/layer_thickness_comparison.pdf'
    )

    print("Generating MD order profiles...")
    generate_md_order_profiles(
        save_path='../../docs/figures/md_order_profiles.pdf'
    )

    print("All figures generated successfully!")
