"""
Comprehensive Ice Friction Study

This script runs the complete set of simulations to test the hypothesis that
dipole-mediated, displacement-driven interfacial disorder can explain ice's
low friction coefficient.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from pathlib import Path
import json
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.ice_interface_model import (
    IceInterfaceModel,
    InterfaceParameters,
    compare_hydrophobic_hydrophilic
)

# Set publication-quality plotting defaults
mpl.rcParams['font.size'] = 10
mpl.rcParams['font.family'] = 'serif'
mpl.rcParams['axes.linewidth'] = 1.0
mpl.rcParams['xtick.major.width'] = 1.0
mpl.rcParams['ytick.major.width'] = 1.0
mpl.rcParams['figure.dpi'] = 150


class IceFrictionStudy:
    """Orchestrates all simulations and analysis for ice friction study."""

    def __init__(self, output_dir: str = 'docs/figures'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.results = {}

    def study_1_displacement_dependence(self):
        """
        Study 1: Test if friction depends on accumulated displacement rather than
        instantaneous shear rate.
        """
        print("Study 1: Displacement vs Shear Rate Dependence")
        print("=" * 60)

        # Create reference model at T = -10°C
        params = InterfaceParameters(
            T=263.15,
            velocity=0.1,
            pressure=1e5,
            chi_dipole=1.0
        )
        model = IceInterfaceModel(params)

        # Test 1a: Friction evolution with displacement (constant velocity)
        print("  1a: Friction vs displacement at constant velocity...")
        results_disp = model.transient_friction_evolution(
            max_displacement=1e-4,  # 100 μm
            n_points=500
        )

        # Test 1b: Friction vs velocity at different accumulated displacements
        print("  1b: Friction vs velocity at different displacements...")
        displacements = [1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4]  # 1 nm to 100 μm
        velocities = np.logspace(-3, 1, 100)  # 1 mm/s to 10 m/s

        friction_vs_velocity = {}
        for d in displacements:
            result = model.velocity_dependence(d, velocities)
            friction_vs_velocity[d] = result['friction']

        # Test 1c: Compare same total displacement at different velocities
        print("  1c: Same displacement, different velocities...")
        total_displacement = 1e-5  # 10 μm
        test_velocities = [0.01, 0.1, 1.0, 10.0]  # m/s

        friction_same_disp = {}
        for v in test_velocities:
            params_v = InterfaceParameters(
                T=263.15,
                velocity=v,
                pressure=1e5,
                chi_dipole=1.0
            )
            model_v = IceInterfaceModel(params_v)
            mu, diag = model_v.friction_coefficient(total_displacement, velocity=v)
            friction_same_disp[v] = {
                'mu': mu,
                'phi': diag['phi'],
                'shear_rate': diag['gamma_dot']
            }

        self.results['study_1'] = {
            'displacement_evolution': results_disp,
            'velocity_dependence': {
                'velocities': velocities,
                'displacements': displacements,
                'friction': friction_vs_velocity
            },
            'same_displacement': friction_same_disp
        }

        print("  ✓ Study 1 complete\n")

    def study_2_dipolar_effects(self):
        """
        Study 2: Investigate role of dipolar interactions in promoting interfacial
        disorder.
        """
        print("Study 2: Dipolar Interaction Effects")
        print("=" * 60)

        # Test varying dipolar coupling strength
        print("  2a: Varying dipolar coupling strength...")
        chi_values = [0.0, 0.5, 1.0, 1.5, 2.0]

        results_chi = {}
        for chi in chi_values:
            params = InterfaceParameters(
                T=263.15,
                velocity=0.1,
                pressure=1e5,
                chi_dipole=chi
            )
            model = IceInterfaceModel(params)
            results = model.transient_friction_evolution(max_displacement=1e-4)
            results_chi[chi] = results

        # Test external electric field effects
        print("  2b: External electric field effects...")
        E_fields = [0.0, 1e6, 5e6, 1e7, 5e7]  # V/m

        results_field = {}
        for E in E_fields:
            params = InterfaceParameters(
                T=263.15,
                velocity=0.1,
                pressure=1e5,
                chi_dipole=1.0,
                E_field=E
            )
            model = IceInterfaceModel(params)
            results = model.transient_friction_evolution(max_displacement=1e-4)
            results_field[E] = results

        # Test surface charge effects
        print("  2c: Surface charge density effects...")
        surface_charges = [-1e-3, -1e-4, 0.0, 1e-4, 1e-3]  # C/m²

        results_charge = {}
        for q in surface_charges:
            params = InterfaceParameters(
                T=263.15,
                velocity=0.1,
                pressure=1e5,
                chi_dipole=1.0,
                surface_charge=q
            )
            model = IceInterfaceModel(params)
            results = model.transient_friction_evolution(max_displacement=1e-4)
            results_charge[q] = results

        self.results['study_2'] = {
            'dipolar_coupling': results_chi,
            'electric_field': results_field,
            'surface_charge': results_charge
        }

        print("  ✓ Study 2 complete\n")

    def study_3_surface_chemistry(self):
        """
        Study 3: Compare hydrophobic vs hydrophilic counterfaces.
        """
        print("Study 3: Surface Chemistry Effects")
        print("=" * 60)

        # Test range of hydrophobicity
        print("  3a: Hydrophobicity spectrum...")
        hydrophobicity_values = np.linspace(0.0, 1.0, 11)

        results_hydrophob = {}
        for h in hydrophobicity_values:
            params = InterfaceParameters(
                T=263.15,
                velocity=0.1,
                pressure=1e5,
                hydrophobicity=h,
                chi_dipole=1.0
            )
            model = IceInterfaceModel(params)
            results = model.transient_friction_evolution(max_displacement=1e-4)
            results_hydrophob[h] = results

        # Detailed comparison: hydrophobic vs hydrophilic
        print("  3b: Detailed hydrophobic vs hydrophilic comparison...")
        comparison = compare_hydrophobic_hydrophilic(
            T=263.15,
            pressure=1e5,
            velocity=0.1
        )

        self.results['study_3'] = {
            'hydrophobicity_spectrum': results_hydrophob,
            'detailed_comparison': comparison
        }

        print("  ✓ Study 3 complete\n")

    def study_4_parameter_space(self):
        """
        Study 4: Map conditions for low friction (μ ≲ 0.05).
        """
        print("Study 4: Low-Friction Parameter Space")
        print("=" * 60)

        # 2D parameter sweep: Temperature vs Pressure
        print("  4a: Temperature-Pressure phase diagram...")
        temperatures = np.linspace(233.15, 273.15, 20)  # -40°C to 0°C
        pressures = np.logspace(4, 7, 20)  # 10 kPa to 10 MPa

        mu_steady_state = np.zeros((len(temperatures), len(pressures)))

        for i, T in enumerate(temperatures):
            for j, P in enumerate(pressures):
                params = InterfaceParameters(
                    T=T,
                    velocity=0.1,
                    pressure=P,
                    chi_dipole=1.0,
                    hydrophobicity=0.5
                )
                model = IceInterfaceModel(params)
                mu_ss = model.steady_state_friction()
                mu_steady_state[i, j] = mu_ss

        # 2D parameter sweep: Velocity vs Hydrophobicity
        print("  4b: Velocity-Hydrophobicity phase diagram...")
        velocities = np.logspace(-3, 1, 20)  # 1 mm/s to 10 m/s
        hydrophobicities = np.linspace(0, 1, 20)

        mu_vel_hydro = np.zeros((len(velocities), len(hydrophobicities)))

        for i, v in enumerate(velocities):
            for j, h in enumerate(hydrophobicities):
                params = InterfaceParameters(
                    T=263.15,
                    velocity=v,
                    pressure=1e5,
                    chi_dipole=1.0,
                    hydrophobicity=h
                )
                model = IceInterfaceModel(params)
                mu_ss = model.steady_state_friction()
                mu_vel_hydro[i, j] = mu_ss

        # Determine critical conditions for μ < 0.05
        print("  4c: Identifying low-friction regime (μ < 0.05)...")
        low_friction_mask_TP = mu_steady_state < 0.05
        low_friction_mask_VH = mu_vel_hydro < 0.05

        self.results['study_4'] = {
            'temperature_pressure': {
                'temperatures': temperatures,
                'pressures': pressures,
                'friction': mu_steady_state,
                'low_friction_mask': low_friction_mask_TP
            },
            'velocity_hydrophobicity': {
                'velocities': velocities,
                'hydrophobicities': hydrophobicities,
                'friction': mu_vel_hydro,
                'low_friction_mask': low_friction_mask_VH
            }
        }

        print("  ✓ Study 4 complete\n")

    def study_5_mechanism_validation(self):
        """
        Study 5: Direct validation of displacement-driven disorder mechanism.
        """
        print("Study 5: Mechanism Validation")
        print("=" * 60)

        # Test critical displacement prediction
        print("  5a: Critical displacement vs temperature...")
        temperatures = np.linspace(233.15, 273.15, 50)

        d_critical = []
        for T in temperatures:
            params = InterfaceParameters(T=T, chi_dipole=1.0)
            model = IceInterfaceModel(params)
            d_c = model.critical_displacement()
            d_critical.append(d_c)

        # Test disorder order parameter evolution
        print("  5b: Disorder parameter evolution...")
        displacements = np.logspace(-10, -4, 200)

        disorder_evolution = {}
        temp_test = [243.15, 253.15, 263.15, 268.15]  # -30, -20, -10, -5°C

        for T in temp_test:
            params = InterfaceParameters(T=T, chi_dipole=1.0)
            model = IceInterfaceModel(params)
            phi_values = [model.disorder_order_parameter(d) for d in displacements]
            disorder_evolution[T] = phi_values

        # Test interfacial thickness vs disorder
        print("  5c: Interfacial layer thickness...")
        phi_range = np.linspace(0, 1, 100)

        thickness_vs_disorder = {}
        for T in temp_test:
            params = InterfaceParameters(T=T, chi_dipole=1.0)
            model = IceInterfaceModel(params)
            delta_values = [model.interfacial_thickness(phi) for phi in phi_range]
            thickness_vs_disorder[T] = delta_values

        self.results['study_5'] = {
            'critical_displacement': {
                'temperatures': temperatures,
                'd_critical': d_critical
            },
            'disorder_evolution': {
                'displacements': displacements,
                'disorder': disorder_evolution,
                'temperatures': temp_test
            },
            'thickness': {
                'phi': phi_range,
                'thickness': thickness_vs_disorder,
                'temperatures': temp_test
            }
        }

        print("  ✓ Study 5 complete\n")

    def run_all_studies(self):
        """Execute all computational studies."""
        print("\n" + "="*60)
        print("ICE FRICTION COMPUTATIONAL STUDY")
        print("Dipole-Mediated Displacement-Driven Disorder Mechanism")
        print("="*60 + "\n")

        self.study_1_displacement_dependence()
        self.study_2_dipolar_effects()
        self.study_3_surface_chemistry()
        self.study_4_parameter_space()
        self.study_5_mechanism_validation()

        print("="*60)
        print("ALL STUDIES COMPLETE")
        print("="*60 + "\n")

        # Save results
        self.save_results()

    def save_results(self):
        """Save numerical results to JSON."""
        print("Saving results to JSON...")

        # Convert numpy arrays to lists for JSON serialization
        def convert_for_json(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_for_json(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [convert_for_json(item) for item in obj]
            elif isinstance(obj, (np.integer, np.floating)):
                return float(obj)
            elif hasattr(obj, '__dict__'):
                # Handle dataclass objects
                return obj.__dict__
            else:
                return obj

        results_json = convert_for_json(self.results)

        output_file = self.output_dir / 'simulation_results.json'
        with open(output_file, 'w') as f:
            json.dump(results_json, f, indent=2)

        print(f"  ✓ Results saved to {output_file}\n")


def main():
    """Main execution function."""
    study = IceFrictionStudy()
    study.run_all_studies()
    print("Simulation complete! Results saved to docs/figures/")


if __name__ == '__main__':
    main()
