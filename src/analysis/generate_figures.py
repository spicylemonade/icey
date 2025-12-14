"""
Generate all publication-quality figures for ice friction paper.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.gridspec import GridSpec
from pathlib import Path
import json
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.ice_interface_model import IceInterfaceModel, InterfaceParameters

# Publication-quality settings
mpl.rcParams['font.size'] = 9
mpl.rcParams['font.family'] = 'serif'
mpl.rcParams['axes.linewidth'] = 0.8
mpl.rcParams['xtick.major.width'] = 0.8
mpl.rcParams['ytick.major.width'] = 0.8
mpl.rcParams['figure.dpi'] = 300


class FigureGenerator:
    """Generate all figures for publication."""

    def __init__(self, results_file: str = 'docs/figures/simulation_results.json',
                 output_dir: str = 'docs/figures'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Load results
        with open(results_file, 'r') as f:
            self.results = json.load(f)

    def figure_1_displacement_dependence(self):
        """
        Figure 1: Friction evolution with accumulated displacement.
        Demonstrates displacement-driven (not rate-driven) mechanism.
        """
        print("Generating Figure 1: Displacement Dependence...")

        fig = plt.figure(figsize=(7, 5))
        gs = GridSpec(2, 2, figure=fig, hspace=0.35, wspace=0.35)

        # Panel A: Friction vs displacement
        ax1 = fig.add_subplot(gs[0, :])
        data = self.results['study_1']['displacement_evolution']
        displacement = np.array(data['displacement']) * 1e6  # Convert to μm
        friction = np.array(data['friction'])

        ax1.semilogx(displacement, friction, 'b-', linewidth=2)
        ax1.axhline(0.05, color='r', linestyle='--', linewidth=1,
                    label='Low friction threshold')
        ax1.set_xlabel('Accumulated Displacement (μm)', fontsize=10)
        ax1.set_ylabel('Friction Coefficient μ', fontsize=10)
        ax1.set_title('(a) Friction Evolution with Sliding Distance',
                      fontsize=10, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.legend(fontsize=8)
        ax1.set_ylim([0, 0.4])

        # Panel B: Disorder parameter vs displacement
        ax2 = fig.add_subplot(gs[1, 0])
        phi = np.array(data['disorder'])
        ax2.semilogx(displacement, phi, 'g-', linewidth=2)
        ax2.set_xlabel('Displacement (μm)', fontsize=9)
        ax2.set_ylabel('Disorder Parameter φ', fontsize=9)
        ax2.set_title('(b) Interfacial Disorder', fontsize=9, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim([0, 1.05])

        # Panel C: Interfacial thickness vs displacement
        ax3 = fig.add_subplot(gs[1, 1])
        thickness = np.array(data['thickness']) * 1e9  # Convert to nm
        ax3.semilogx(displacement, thickness, 'orange', linewidth=2)
        ax3.set_xlabel('Displacement (μm)', fontsize=9)
        ax3.set_ylabel('Layer Thickness δ (nm)', fontsize=9)
        ax3.set_title('(c) Liquid-like Layer Growth', fontsize=9, fontweight='bold')
        ax3.grid(True, alpha=0.3)

        plt.savefig(self.output_dir / 'figure1_displacement_dependence.pdf',
                    bbox_inches='tight', dpi=300)
        plt.savefig(self.output_dir / 'figure1_displacement_dependence.png',
                    bbox_inches='tight', dpi=300)
        plt.close()

        print("  ✓ Figure 1 saved\n")

    def figure_2_dipolar_effects(self):
        """
        Figure 2: Role of dipolar interactions in promoting disorder.
        """
        print("Generating Figure 2: Dipolar Effects...")

        fig, axes = plt.subplots(1, 2, figsize=(7, 3))

        # Panel A: Effect of dipolar coupling strength
        ax1 = axes[0]
        data = self.results['study_2']['dipolar_coupling']

        colors = plt.cm.viridis(np.linspace(0, 1, len(data)))
        for idx, (chi, result) in enumerate(data.items()):
            displacement = np.array(result['displacement']) * 1e6
            friction = np.array(result['friction'])
            ax1.semilogx(displacement, friction, color=colors[idx],
                        linewidth=2, label=f'χ = {chi}')

        ax1.axhline(0.05, color='r', linestyle='--', linewidth=1, alpha=0.5)
        ax1.set_xlabel('Displacement (μm)', fontsize=9)
        ax1.set_ylabel('Friction Coefficient μ', fontsize=9)
        ax1.set_title('(a) Dipolar Coupling Strength', fontsize=9, fontweight='bold')
        ax1.legend(fontsize=7, loc='upper right')
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim([0, 0.35])

        # Panel B: Effect of external electric field
        ax2 = axes[1]
        data = self.results['study_2']['electric_field']

        E_values = [float(k) for k in data.keys()]
        colors = plt.cm.plasma(np.linspace(0, 1, len(E_values)))

        for idx, (E, result) in enumerate(data.items()):
            displacement = np.array(result['displacement']) * 1e6
            friction = np.array(result['friction'])
            E_MV = float(E) / 1e6  # Convert to MV/m
            ax2.semilogx(displacement, friction, color=colors[idx],
                        linewidth=2, label=f'E = {E_MV:.1f} MV/m')

        ax2.axhline(0.05, color='r', linestyle='--', linewidth=1, alpha=0.5)
        ax2.set_xlabel('Displacement (μm)', fontsize=9)
        ax2.set_ylabel('Friction Coefficient μ', fontsize=9)
        ax2.set_title('(b) External Electric Field', fontsize=9, fontweight='bold')
        ax2.legend(fontsize=7, loc='upper right')
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim([0, 0.35])

        plt.tight_layout()
        plt.savefig(self.output_dir / 'figure2_dipolar_effects.pdf',
                    bbox_inches='tight', dpi=300)
        plt.savefig(self.output_dir / 'figure2_dipolar_effects.png',
                    bbox_inches='tight', dpi=300)
        plt.close()

        print("  ✓ Figure 2 saved\n")

    def figure_3_surface_chemistry(self):
        """
        Figure 3: Hydrophobic vs hydrophilic surfaces.
        """
        print("Generating Figure 3: Surface Chemistry Effects...")

        fig = plt.figure(figsize=(7, 5))
        gs = GridSpec(2, 2, figure=fig, hspace=0.35, wspace=0.35)

        # Panel A: Hydrophobic vs hydrophilic comparison
        ax1 = fig.add_subplot(gs[0, :])
        comparison = self.results['study_3']['detailed_comparison']

        hydrophobic = comparison['hydrophobic']
        hydrophilic = comparison['hydrophilic']

        disp_phobic = np.array(hydrophobic['displacement']) * 1e6
        disp_philic = np.array(hydrophilic['displacement']) * 1e6

        ax1.semilogx(disp_phobic, hydrophobic['friction'], 'b-',
                    linewidth=2.5, label='Hydrophobic (h=0.9)')
        ax1.semilogx(disp_philic, hydrophilic['friction'], 'r-',
                    linewidth=2.5, label='Hydrophilic (h=0.1)')
        ax1.axhline(0.05, color='gray', linestyle='--', linewidth=1, alpha=0.5)

        ax1.set_xlabel('Accumulated Displacement (μm)', fontsize=10)
        ax1.set_ylabel('Friction Coefficient μ', fontsize=10)
        ax1.set_title('(a) Hydrophobic vs Hydrophilic Surfaces',
                      fontsize=10, fontweight='bold')
        ax1.legend(fontsize=9, loc='upper right')
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim([0, 0.4])

        # Panel B: Disorder parameter comparison
        ax2 = fig.add_subplot(gs[1, 0])
        ax2.semilogx(disp_phobic, hydrophobic['disorder'], 'b-',
                    linewidth=2, label='Hydrophobic')
        ax2.semilogx(disp_philic, hydrophilic['disorder'], 'r-',
                    linewidth=2, label='Hydrophilic')
        ax2.set_xlabel('Displacement (μm)', fontsize=9)
        ax2.set_ylabel('Disorder Parameter φ', fontsize=9)
        ax2.set_title('(b) Disorder Evolution', fontsize=9, fontweight='bold')
        ax2.legend(fontsize=8)
        ax2.grid(True, alpha=0.3)

        # Panel C: Steady-state friction vs hydrophobicity
        ax3 = fig.add_subplot(gs[1, 1])
        data = self.results['study_3']['hydrophobicity_spectrum']

        h_values = []
        mu_ss = []
        for h, result in data.items():
            h_values.append(float(h))
            friction = np.array(result['friction'])
            mu_ss.append(friction[-1])  # Steady-state value

        h_values = np.array(h_values)
        mu_ss = np.array(mu_ss)

        ax3.plot(h_values, mu_ss, 'ko-', linewidth=2, markersize=6)
        ax3.axhline(0.05, color='r', linestyle='--', linewidth=1, alpha=0.5,
                   label='Low friction threshold')
        ax3.set_xlabel('Hydrophobicity h', fontsize=9)
        ax3.set_ylabel('Steady-State μ', fontsize=9)
        ax3.set_title('(c) Friction vs Surface Character', fontsize=9, fontweight='bold')
        ax3.legend(fontsize=7)
        ax3.grid(True, alpha=0.3)
        ax3.set_xlim([0, 1])

        plt.savefig(self.output_dir / 'figure3_surface_chemistry.pdf',
                    bbox_inches='tight', dpi=300)
        plt.savefig(self.output_dir / 'figure3_surface_chemistry.png',
                    bbox_inches='tight', dpi=300)
        plt.close()

        print("  ✓ Figure 3 saved\n")

    def figure_4_phase_diagrams(self):
        """
        Figure 4: Phase diagrams showing low-friction regime.
        """
        print("Generating Figure 4: Phase Diagrams...")

        fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.5))

        # Panel A: Temperature-Pressure phase diagram
        ax1 = axes[0]
        data = self.results['study_4']['temperature_pressure']

        T = np.array(data['temperatures']) - 273.15  # Convert to Celsius
        P = np.array(data['pressures']) / 1e5  # Convert to bar
        mu = np.array(data['friction'])

        levels = [0.02, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35]
        cs1 = ax1.contourf(T, P, mu.T, levels=levels, cmap='RdYlGn_r')
        cs1_lines = ax1.contour(T, P, mu.T, levels=[0.05], colors='blue',
                               linewidths=2.5, linestyles='-')
        ax1.clabel(cs1_lines, inline=True, fontsize=8, fmt='μ=%.2f')

        cbar1 = plt.colorbar(cs1, ax=ax1)
        cbar1.set_label('Friction Coefficient μ', fontsize=9)

        ax1.set_xlabel('Temperature (°C)', fontsize=9)
        ax1.set_ylabel('Pressure (bar)', fontsize=9)
        ax1.set_yscale('log')
        ax1.set_title('(a) Temperature-Pressure Map', fontsize=9, fontweight='bold')
        ax1.grid(True, alpha=0.3, which='both')

        # Panel B: Velocity-Hydrophobicity phase diagram
        ax2 = axes[1]
        data = self.results['study_4']['velocity_hydrophobicity']

        v = np.array(data['velocities']) * 1000  # Convert to mm/s
        h = np.array(data['hydrophobicities'])
        mu_vh = np.array(data['friction'])

        cs2 = ax2.contourf(h, v, mu_vh, levels=levels, cmap='RdYlGn_r')
        cs2_lines = ax2.contour(h, v, mu_vh, levels=[0.05], colors='blue',
                               linewidths=2.5, linestyles='-')
        ax2.clabel(cs2_lines, inline=True, fontsize=8, fmt='μ=%.2f')

        cbar2 = plt.colorbar(cs2, ax=ax2)
        cbar2.set_label('Friction Coefficient μ', fontsize=9)

        ax2.set_xlabel('Hydrophobicity h', fontsize=9)
        ax2.set_ylabel('Velocity (mm/s)', fontsize=9)
        ax2.set_yscale('log')
        ax2.set_title('(b) Velocity-Hydrophobicity Map', fontsize=9, fontweight='bold')
        ax2.grid(True, alpha=0.3, which='both')

        plt.tight_layout()
        plt.savefig(self.output_dir / 'figure4_phase_diagrams.pdf',
                    bbox_inches='tight', dpi=300)
        plt.savefig(self.output_dir / 'figure4_phase_diagrams.png',
                    bbox_inches='tight', dpi=300)
        plt.close()

        print("  ✓ Figure 4 saved\n")

    def figure_5_mechanism_validation(self):
        """
        Figure 5: Direct validation of mechanism predictions.
        """
        print("Generating Figure 5: Mechanism Validation...")

        fig = plt.figure(figsize=(7, 5))
        gs = GridSpec(2, 2, figure=fig, hspace=0.35, wspace=0.35)

        # Panel A: Critical displacement vs temperature
        ax1 = fig.add_subplot(gs[0, 0])
        data = self.results['study_5']['critical_displacement']
        T = np.array(data['temperatures']) - 273.15
        d_c = np.array(data['d_critical']) * 1e6  # Convert to μm

        ax1.semilogy(T, d_c, 'bo-', linewidth=2, markersize=5)
        ax1.set_xlabel('Temperature (°C)', fontsize=9)
        ax1.set_ylabel('Critical Displacement $d_c$ (μm)', fontsize=9)
        ax1.set_title('(a) Critical Displacement', fontsize=9, fontweight='bold')
        ax1.grid(True, alpha=0.3)

        # Panel B: Disorder evolution at different temperatures
        ax2 = fig.add_subplot(gs[0, 1])
        data = self.results['study_5']['disorder_evolution']
        displacement = np.array(data['displacements']) * 1e6

        colors = plt.cm.coolwarm(np.linspace(0, 1, len(data['temperatures'])))
        for idx, T in enumerate(data['temperatures']):
            phi = np.array(data['disorder'][str(T)])
            T_label = T - 273.15
            ax2.semilogx(displacement, phi, color=colors[idx],
                        linewidth=2, label=f'{T_label:.0f}°C')

        ax2.set_xlabel('Displacement (μm)', fontsize=9)
        ax2.set_ylabel('Disorder Parameter φ', fontsize=9)
        ax2.set_title('(b) Temperature-Dependent Disorder', fontsize=9, fontweight='bold')
        ax2.legend(fontsize=7, loc='lower right')
        ax2.grid(True, alpha=0.3)

        # Panel C: Interfacial thickness vs disorder
        ax3 = fig.add_subplot(gs[1, :])
        data = self.results['study_5']['thickness']
        phi = np.array(data['phi'])

        for idx, T in enumerate(data['temperatures']):
            thickness = np.array(data['thickness'][str(T)]) * 1e9  # nm
            T_label = T - 273.15
            ax3.plot(phi, thickness, color=colors[idx],
                    linewidth=2.5, label=f'{T_label:.0f}°C')

        ax3.set_xlabel('Disorder Parameter φ', fontsize=10)
        ax3.set_ylabel('Layer Thickness δ (nm)', fontsize=10)
        ax3.set_title('(c) Interfacial Layer Thickness vs Disorder',
                      fontsize=10, fontweight='bold')
        ax3.legend(fontsize=8, ncol=2, loc='upper left')
        ax3.grid(True, alpha=0.3)

        plt.savefig(self.output_dir / 'figure5_mechanism_validation.pdf',
                    bbox_inches='tight', dpi=300)
        plt.savefig(self.output_dir / 'figure5_mechanism_validation.png',
                    bbox_inches='tight', dpi=300)
        plt.close()

        print("  ✓ Figure 5 saved\n")

    def generate_all_figures(self):
        """Generate all publication figures."""
        print("\n" + "="*60)
        print("GENERATING PUBLICATION-QUALITY FIGURES")
        print("="*60 + "\n")

        self.figure_1_displacement_dependence()
        self.figure_2_dipolar_effects()
        self.figure_3_surface_chemistry()
        self.figure_4_phase_diagrams()
        self.figure_5_mechanism_validation()

        print("="*60)
        print("ALL FIGURES GENERATED")
        print(f"Output directory: {self.output_dir}")
        print("="*60 + "\n")


def main():
    """Main execution."""
    generator = FigureGenerator()
    generator.generate_all_figures()


if __name__ == '__main__':
    main()
