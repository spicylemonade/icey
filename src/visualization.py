#!/usr/bin/env python3
"""
Generate publication-quality figures for research paper
"""

import numpy as np
import matplotlib.pyplot as plt
import json
import os

# Set publication style
plt.style.use('seaborn-v0_8-paper')
plt.rcParams['font.size'] = 10
plt.rcParams['font.family'] = 'serif'
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9
plt.rcParams['legend.fontsize'] = 9
plt.rcParams['figure.dpi'] = 300

def load_simulation_data():
    """Load all simulation results"""
    with open('data/all_simulations.json', 'r') as f:
        return json.load(f)

def load_md_data():
    """Load MD simulation results"""
    try:
        with open('data/md_simulation_results.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return None

def figure1_classical_vs_amorphization():
    """
    Figure 1: Classical QLL model vs temperature
    Shows inadequacy of classical premelting at low temperatures
    """
    data = load_simulation_data()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 3))

    # Panel A: QLL thickness vs temperature
    T_data = data['T_263K']['temperature']
    temps_celsius = [T - 273.15 for T in T_data['T']]
    qll_nm = [h * 1e9 for h in T_data['qll_thickness']]

    ax1.semilogy(temps_celsius, qll_nm, 'b-', linewidth=2, label='Classical thermodynamic model')
    ax1.axhline(y=0.3, color='r', linestyle='--', linewidth=1.5, label='Experimental observation')
    ax1.fill_between(temps_celsius, 0.1, 0.5, alpha=0.2, color='red')
    ax1.set_xlabel('Temperature (°C)')
    ax1.set_ylabel('QLL Thickness (nm)')
    ax1.set_title('(a) Classical Premelting Model')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim([0.01, 10])

    # Panel B: Shear-induced amorphization
    shear_data = data['T_263K']['shear_rate']
    gamma_dot = [g / 1e6 for g in shear_data['gamma_dot']]  # Convert to MHz
    amorphization = shear_data['amorphization']

    ax2.semilogx(gamma_dot, amorphization, 'g-', linewidth=2)
    ax2.axvline(x=1e1, color='orange', linestyle='--', linewidth=1.5,
                label='Skating threshold (~10⁷ s⁻¹)')
    ax2.set_xlabel('Shear Rate (MHz)')
    ax2.set_ylabel('Amorphization Fraction')
    ax2.set_title('(b) Mechanical Amorphization')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim([0, 1.05])

    plt.tight_layout()
    plt.savefig('figures/figure1_classical_vs_amorphization.pdf', bbox_inches='tight')
    plt.savefig('figures/figure1_classical_vs_amorphization.png', bbox_inches='tight', dpi=300)
    print("✓ Figure 1 saved")

def figure2_electrostatic_effects():
    """
    Figure 2: Electrostatic contributions to surface disorder
    """
    data = load_simulation_data()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 3))

    # Panel A: Surface potential
    elec_data = data['T_263K']['electrostatic']
    sigma = [s * 1e3 for s in elec_data['charge_density']]  # mC/m^2
    phi = elec_data['potential']

    ax1.plot(sigma, phi, 'b-', linewidth=2)
    ax1.axhline(y=0, color='k', linestyle='-', linewidth=0.5, alpha=0.5)
    ax1.set_xlabel('Surface Charge Density (mC/m²)')
    ax1.set_ylabel('Electrostatic Potential (V)')
    ax1.set_title('(a) Interfacial Potential')
    ax1.grid(True, alpha=0.3)

    # Panel B: Energy density
    u_density = [u / 1e6 for u in elec_data['energy_density']]  # MJ/m^3

    ax2.plot(sigma, u_density, 'r-', linewidth=2)
    ax2.axhline(y=0, color='k', linestyle='-', linewidth=0.5, alpha=0.5)
    ax2.set_xlabel('Surface Charge Density (mC/m²)')
    ax2.set_ylabel('Electrostatic Energy Density (MJ/m³)')
    ax2.set_title('(b) Energy Stabilization')
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('figures/figure2_electrostatic.pdf', bbox_inches='tight')
    plt.savefig('figures/figure2_electrostatic.png', bbox_inches='tight', dpi=300)
    print("✓ Figure 2 saved")

def figure3_dynamics_and_friction():
    """
    Figure 3: Time-dependent amorphization and friction
    """
    data = load_simulation_data()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 3))

    # Panel A: Disorder evolution
    dynamics_data = data['T_263K']['dynamics']
    times_ns = [t * 1e9 for t in dynamics_data['time']]  # Convert to ns
    disorder = dynamics_data['disorder']

    ax1.plot(times_ns, disorder, 'purple', linewidth=2)
    ax1.axhline(y=0.5, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    ax1.set_xlabel('Time (ns)')
    ax1.set_ylabel('Disorder Parameter ψ')
    ax1.set_title('(a) Amorphization Dynamics')
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim([0, 1.05])
    ax1.text(0.5, 0.55, 'Liquid-like threshold', fontsize=8, alpha=0.7)

    # Panel B: Friction coefficient
    friction_data = data['T_263K']['friction']
    disorder_vals = friction_data['disorder']
    mu_vals = friction_data['mu']

    ax2.plot(disorder_vals, mu_vals, 'darkblue', linewidth=2)
    ax2.axhline(y=0.02, color='green', linestyle='--', linewidth=1.5,
                label='Liquid-like (μ ≈ 0.02)')
    ax2.axhline(y=0.4, color='red', linestyle='--', linewidth=1.5,
                label='Crystalline (μ ≈ 0.4)')
    ax2.set_xlabel('Disorder Parameter ψ')
    ax2.set_ylabel('Friction Coefficient μ')
    ax2.set_title('(b) Friction vs. Surface State')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim([0, 0.45])

    plt.tight_layout()
    plt.savefig('figures/figure3_dynamics_friction.pdf', bbox_inches='tight')
    plt.savefig('figures/figure3_dynamics_friction.png', bbox_inches='tight', dpi=300)
    print("✓ Figure 3 saved")

def figure4_temperature_comparison():
    """
    Figure 4: Multi-temperature comparison
    """
    data = load_simulation_data()

    fig, ax = plt.subplots(1, 1, figsize=(5, 4))

    temperatures = [243, 253, 263, 268, 273]
    colors = plt.cm.coolwarm(np.linspace(0.2, 0.8, len(temperatures)))

    for i, T in enumerate(temperatures):
        key = f'T_{T}K'
        if key in data:
            shear_data = data[key]['shear_rate']
            gamma_dot = [g / 1e6 for g in shear_data['gamma_dot']]
            amorphization = shear_data['amorphization']

            label = f'{T-273:.0f}°C'
            ax.semilogx(gamma_dot, amorphization, linewidth=2,
                       color=colors[i], label=label)

    ax.set_xlabel('Shear Rate (MHz)')
    ax.set_ylabel('Amorphization Fraction')
    ax.set_title('Temperature Dependence of Mechanically-Driven Amorphization')
    ax.legend(title='Temperature', loc='lower right')
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 1.05])

    plt.tight_layout()
    plt.savefig('figures/figure4_temperature_comparison.pdf', bbox_inches='tight')
    plt.savefig('figures/figure4_temperature_comparison.png', bbox_inches='tight', dpi=300)
    print("✓ Figure 4 saved")

def figure5_md_crystallinity():
    """
    Figure 5: MD simulation results showing crystallinity loss
    """
    md_data = load_md_data()
    if md_data is None:
        print("! MD data not found, skipping Figure 5")
        return

    fig, ax = plt.subplots(1, 1, figsize=(5, 4))

    T_key = 'T_263K'
    if T_key in md_data:
        for key, result in md_data[T_key].items():
            gamma = result['shear_rate']
            times_ns = [t * 1e9 for t in result['times']]
            order = result['order_parameter']

            label = f'{gamma:.1e} s⁻¹'
            ax.plot(times_ns, order, linewidth=2, label=label)

    ax.set_xlabel('Time (ns)')
    ax.set_ylabel('Bond-Orientational Order Parameter')
    ax.set_title('MD Simulation: Crystallinity Under Shear')
    ax.legend(title='Shear Rate', fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 1.05])

    plt.tight_layout()
    plt.savefig('figures/figure5_md_crystallinity.pdf', bbox_inches='tight')
    plt.savefig('figures/figure5_md_crystallinity.png', bbox_inches='tight', dpi=300)
    print("✓ Figure 5 saved")

def main():
    """Generate all figures"""
    print("Generating publication figures...")

    os.makedirs('figures', exist_ok=True)

    figure1_classical_vs_amorphization()
    figure2_electrostatic_effects()
    figure3_dynamics_and_friction()
    figure4_temperature_comparison()
    figure5_md_crystallinity()

    print("\n✓ All figures generated successfully!")
    print("Figures saved to figures/ directory")

if __name__ == '__main__':
    main()
