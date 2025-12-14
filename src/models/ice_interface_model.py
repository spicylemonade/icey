"""
Ice-Surface Interface Model with Dipole-Mediated Disorder

This module implements a coarse-grained model of ice interfacial friction
based on displacement-driven structural disordering and dipolar interactions.
"""

import numpy as np
from scipy.special import erf
from dataclasses import dataclass
from typing import Tuple, Optional
import warnings

@dataclass
class InterfaceParameters:
    """Physical parameters for ice-surface interface"""

    # Ice properties
    T: float = 263.15  # Temperature [K]
    T_m: float = 273.15  # Melting temperature [K]
    rho_ice: float = 917.0  # Ice density [kg/m³]
    mu_dipole: float = 2.4e-29  # Water dipole moment [C·m] (2.4 D in ice)
    epsilon_ice: float = 94.0  # Relative permittivity of ice

    # Surface properties
    surface_energy: float = 0.1  # Surface energy [J/m²]
    hydrophobicity: float = 0.5  # 0=hydrophilic, 1=hydrophobic
    surface_charge: float = 0.0  # Surface charge density [C/m²]

    # Mechanical properties
    pressure: float = 1e5  # Normal pressure [Pa]
    velocity: float = 0.1  # Sliding velocity [m/s]

    # Model parameters
    d0: float = 3.0e-10  # Characteristic molecular spacing [m]
    nu: float = 1e13  # Attempt frequency [Hz]
    E_a: float = 0.5e-19  # Activation energy [J] (~0.3 eV)

    # Dipolar coupling
    chi_dipole: float = 1.0  # Dipolar coupling strength (dimensionless)
    E_field: float = 0.0  # External electric field [V/m]


class IceInterfaceModel:
    """
    Model for ice interfacial disorder and friction based on:
    1. Displacement-driven structural transformation
    2. Dipole-mediated destabilization
    3. Non-equilibrium interfacial state
    """

    def __init__(self, params: InterfaceParameters):
        self.params = params
        self.k_B = 1.380649e-23  # Boltzmann constant [J/K]
        self.epsilon_0 = 8.854187817e-12  # Vacuum permittivity [F/m]

    def dipolar_field_energy(self, n_dipoles: int = 1000) -> float:
        """
        Calculate dipolar interaction energy density at interface.

        Uses mean-field approximation for dipole-dipole interactions
        in a 2D interfacial layer.

        Args:
            n_dipoles: Number of dipoles per unit area [m⁻²]

        Returns:
            Energy density [J/m³]
        """
        p = self.params

        # Effective permittivity at interface
        epsilon_eff = (p.epsilon_ice + 1) / 2  # Ice-vacuum or ice-surface average

        # Mean-field dipolar energy density
        # E_dipole ~ (μ²·n)/(4πε₀ε_eff·d³)
        spacing = 1.0 / np.sqrt(n_dipoles)
        E_dipole = (p.mu_dipole**2 * n_dipoles) / \
                   (4 * np.pi * self.epsilon_0 * epsilon_eff * spacing**3)

        # Add external field contribution
        if p.E_field != 0:
            E_external = p.mu_dipole * p.E_field * n_dipoles
            E_dipole += E_external

        return E_dipole

    def disorder_order_parameter(self, displacement: float) -> float:
        """
        Calculate structural order parameter as function of accumulated displacement.

        φ(d) describes the degree of liquid-like disorder:
        φ = 0: crystalline ice
        φ = 1: liquid-like state

        Model: φ(d) = 1 - exp(-(d/d_c)^β)
        where d_c is critical displacement and β controls sharpness of transition.

        Args:
            displacement: Accumulated sliding distance [m]

        Returns:
            Order parameter φ ∈ [0, 1]
        """
        p = self.params

        # Critical displacement depends on temperature and dipolar interactions
        d_c = self.critical_displacement()

        # Power-law exponent (typically 1.5-2.5 for nucleation-like processes)
        beta = 2.0

        phi = 1.0 - np.exp(-(displacement / d_c)**beta)

        return phi

    def critical_displacement(self) -> float:
        """
        Calculate critical displacement for disorder transition.

        Depends on:
        - Temperature (closer to T_m → smaller d_c)
        - Dipolar coupling (stronger coupling → smaller d_c)
        - Surface hydrophobicity (hydrophobic → larger d_c)

        Returns:
            Critical displacement d_c [m]
        """
        p = self.params

        # Base critical displacement (molecular scale)
        d_c0 = 100 * p.d0  # ~30 nm

        # Temperature factor: d_c ∝ (T_m - T)^α
        T_factor = ((p.T_m - p.T) / p.T_m)**0.5
        T_factor = max(T_factor, 0.1)  # Prevent divergence at T → T_m

        # Dipolar factor: stronger coupling → easier disorder
        dipole_factor = np.exp(-p.chi_dipole * 0.5)

        # Surface factor: hydrophobic surfaces promote disorder
        surface_factor = 1.0 - 0.5 * p.hydrophobicity

        d_c = d_c0 * T_factor * dipole_factor * surface_factor

        return d_c

    def interfacial_thickness(self, phi: float) -> float:
        """
        Calculate thickness of disordered interfacial layer.

        δ(φ) grows with disorder parameter.

        Args:
            phi: Disorder order parameter [0, 1]

        Returns:
            Layer thickness [m]
        """
        p = self.params

        # Minimum thickness (single molecular layer)
        delta_min = p.d0

        # Maximum thickness depends on temperature
        # Classical QLL theory: δ_max ~ (T_m - T)^(-1/3)
        if p.T_m - p.T > 0.1:
            delta_max = 1e-8 * ((p.T_m - p.T) / 10.0)**(-1/3)
        else:
            delta_max = 1e-7  # Near melting: thick layer

        # Interpolate based on disorder
        delta = delta_min + (delta_max - delta_min) * phi**1.5

        return delta

    def effective_viscosity(self, phi: float, shear_rate: float) -> float:
        """
        Calculate effective viscosity of interfacial layer.

        Transitions from ice-like (very high viscosity) to liquid-like
        (water viscosity) as disorder increases.

        Args:
            phi: Disorder order parameter [0, 1]
            shear_rate: Shear rate [s⁻¹]

        Returns:
            Viscosity [Pa·s]
        """
        # Viscosity of liquid water at temperature
        eta_water = self.water_viscosity()

        # Viscosity of ice (very high, but not infinite)
        eta_ice = 1e13  # Pa·s (effective for ice at high shear rates)

        # Smooth transition using sigmoidal function
        # phi_c = 0.6 is critical disorder for liquid-like behavior
        phi_c = 0.6
        width = 0.1

        transition = 0.5 * (1 + np.tanh((phi - phi_c) / width))

        eta = eta_ice * (1 - transition) + eta_water * transition

        # Shear-thinning at high rates (power-law)
        if shear_rate > 1e4:
            n = 0.9  # Shear-thinning exponent
            gamma_ref = 1e4
            eta *= (shear_rate / gamma_ref)**(n - 1)

        return eta

    def water_viscosity(self) -> float:
        """Calculate water viscosity at given temperature using Vogel-Fulcher-Tammann equation."""
        T = self.params.T
        # VFT parameters for water
        eta_inf = 2.414e-5  # Pa·s
        B = 247.8  # K
        C = 140.0  # K

        eta = eta_inf * 10**(B / (T - C))
        return eta

    def friction_coefficient(self, displacement: float,
                            velocity: Optional[float] = None) -> Tuple[float, dict]:
        """
        Calculate friction coefficient based on interfacial state.

        Main equation:
        μ = (η·v)/(δ·P) + μ_adhesion

        where:
        - η is effective viscosity (depends on disorder φ)
        - δ is interfacial layer thickness (depends on φ)
        - P is normal pressure
        - μ_adhesion is residual adhesive friction

        Args:
            displacement: Accumulated sliding distance [m]
            velocity: Sliding velocity [m/s] (uses params.velocity if None)

        Returns:
            (friction_coefficient, diagnostics_dict)
        """
        p = self.params
        v = velocity if velocity is not None else p.velocity

        # Calculate disorder state
        phi = self.disorder_order_parameter(displacement)

        # Interfacial layer thickness
        delta = self.interfacial_thickness(phi)

        # Shear rate in interfacial layer
        gamma_dot = v / delta

        # Effective viscosity
        eta = self.effective_viscosity(phi, gamma_dot)

        # Viscous friction component from liquid-like layer
        # Key insight: When φ → 1 (fully disordered), we have liquid water friction
        # When φ → 0 (crystalline ice), friction is higher

        # Reference friction coefficients (empirically observed)
        mu_ice = 0.35  # High friction on crystalline ice
        mu_liquid = 0.02  # Low friction with liquid-like layer

        # Smooth transition based on disorder
        # Use a smooth step function
        transition = phi**2 * (3 - 2*phi)  # Smooth Hermite interpolation

        # Base friction from structural transition
        mu_structural = mu_ice * (1 - transition) + mu_liquid * transition

        # Velocity-dependent correction (weak for liquid-like state)
        # At high disorder, viscous flow dominates
        if phi > 0.8:
            # Liquid-like: very weak velocity dependence
            # η_water ≈ 1e-3 Pa·s, δ ≈ 10 nm, v ≈ 0.1 m/s, P ≈ 1e5 Pa
            # μ_viscous ≈ (1e-3 * 0.1) / (1e-8 * 1e5) ≈ 0.0001 (negligible)
            velocity_factor = 1.0 + 0.01 * np.log10(max(v, 0.001))
        else:
            # Ice-like: stronger velocity dependence
            velocity_factor = 1.0 + 0.1 * np.log10(max(v, 0.001))

        mu_viscous = mu_structural * velocity_factor

        # Surface chemistry contribution
        # Hydrophobic surfaces reduce adhesion, lowering friction
        surface_factor = 1.0 - 0.3 * p.hydrophobicity * phi
        mu_surface = mu_viscous * surface_factor

        # Dipolar contribution (assists disorder formation)
        # Strong dipolar coupling reduces friction by promoting liquid-like state
        if p.chi_dipole > 0:
            # Dipolar coupling effectively lowers the transition threshold
            # This makes it easier to achieve low-friction state
            dipole_reduction = 0.15 * p.chi_dipole * phi
            mu_dipole_effect = max(0, mu_surface - dipole_reduction)
        else:
            mu_dipole_effect = mu_surface

        # External field effect
        if p.E_field != 0:
            # External field can either enhance or disrupt interfacial order
            # For simplicity, strong fields reduce friction by promoting disorder
            field_strength = abs(p.E_field) / 1e7  # Normalized to 10 MV/m
            field_reduction = 0.05 * min(field_strength, 1.0) * phi
            mu_total = max(mu_dipole_effect - field_reduction, 0.01)
        else:
            mu_total = mu_dipole_effect

        # Calculate individual components for diagnostics
        mu_adhesion = mu_ice * (1 - transition) * (1.0 - 0.5 * p.hydrophobicity)
        mu_viscous_component = mu_liquid * transition
        mu_dipole = 0.15 * p.chi_dipole * phi if p.chi_dipole > 0 else 0.0

        # Physical bounds
        mu_total = np.clip(mu_total, 0.01, 0.5)

        diagnostics = {
            'phi': phi,
            'delta': delta,
            'eta': eta,
            'gamma_dot': gamma_dot,
            'mu_viscous': mu_viscous_component,
            'mu_adhesion': mu_adhesion,
            'mu_dipole': mu_dipole,
            'd_critical': self.critical_displacement(),
            'transition': transition
        }

        return mu_total, diagnostics

    def steady_state_friction(self, velocity: Optional[float] = None) -> float:
        """
        Calculate steady-state friction after infinite displacement.

        Args:
            velocity: Sliding velocity [m/s]

        Returns:
            Steady-state friction coefficient
        """
        # At steady state, φ → 1 (fully disordered)
        large_displacement = 1e-3  # 1 mm (effectively infinite)
        mu_ss, _ = self.friction_coefficient(large_displacement, velocity)
        return mu_ss

    def transient_friction_evolution(self,
                                    max_displacement: float = 1e-4,
                                    n_points: int = 1000) -> dict:
        """
        Calculate friction evolution from initial contact to steady state.

        Args:
            max_displacement: Maximum displacement to simulate [m]
            n_points: Number of points in displacement array

        Returns:
            Dictionary with displacement, friction, and diagnostic arrays
        """
        # Logarithmic spacing to capture both initial and steady-state behavior
        d_min = 1e-10  # 1 Angstrom
        displacement = np.logspace(np.log10(d_min),
                                   np.log10(max_displacement),
                                   n_points)

        # Initialize arrays
        mu = np.zeros(n_points)
        phi = np.zeros(n_points)
        delta = np.zeros(n_points)
        eta = np.zeros(n_points)

        # Calculate friction evolution
        for i, d in enumerate(displacement):
            mu[i], diag = self.friction_coefficient(d)
            phi[i] = diag['phi']
            delta[i] = diag['delta']
            eta[i] = diag['eta']

        return {
            'displacement': displacement,
            'friction': mu,
            'disorder': phi,
            'thickness': delta,
            'viscosity': eta
        }

    def velocity_dependence(self,
                           displacement: float,
                           velocities: Optional[np.ndarray] = None) -> dict:
        """
        Calculate friction as function of sliding velocity at fixed displacement.

        Args:
            displacement: Fixed sliding distance [m]
            velocities: Array of velocities [m/s]

        Returns:
            Dictionary with velocities and friction coefficients
        """
        if velocities is None:
            velocities = np.logspace(-4, 1, 100)  # 0.1 mm/s to 10 m/s

        friction = np.zeros_like(velocities)

        for i, v in enumerate(velocities):
            friction[i], _ = self.friction_coefficient(displacement, velocity=v)

        return {
            'velocity': velocities,
            'friction': friction
        }


def compare_hydrophobic_hydrophilic(T: float = 263.15,
                                     pressure: float = 1e5,
                                     velocity: float = 0.1) -> dict:
    """
    Compare friction behavior for hydrophobic vs hydrophilic surfaces.

    Args:
        T: Temperature [K]
        pressure: Normal pressure [Pa]
        velocity: Sliding velocity [m/s]

    Returns:
        Dictionary with results for both surface types
    """
    # Hydrophobic surface (e.g., PTFE-like)
    params_phobic = InterfaceParameters(
        T=T,
        pressure=pressure,
        velocity=velocity,
        surface_energy=0.02,  # Low surface energy
        hydrophobicity=0.9,
        chi_dipole=0.5  # Weak dipolar coupling
    )

    # Hydrophilic surface (e.g., oxidized metal)
    params_philic = InterfaceParameters(
        T=T,
        pressure=pressure,
        velocity=velocity,
        surface_energy=0.3,  # High surface energy
        hydrophobicity=0.1,
        chi_dipole=1.5  # Strong dipolar coupling
    )

    model_phobic = IceInterfaceModel(params_phobic)
    model_philic = IceInterfaceModel(params_philic)

    # Calculate transient friction
    results_phobic = model_phobic.transient_friction_evolution()
    results_philic = model_philic.transient_friction_evolution()

    return {
        'hydrophobic': results_phobic,
        'hydrophilic': results_philic,
        'params_phobic': params_phobic,
        'params_philic': params_philic
    }
