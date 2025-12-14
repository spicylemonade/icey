#!/usr/bin/env python3
"""
Generate temperature-velocity phase diagram for ice friction
Demonstrates regions of high vs low friction
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm
from friction_model import IceFrictionModel

def generate_phase_diagram(save_path=None):
    """
    Create a 2D phase diagram showing friction coefficient in (T, v) space.

    Args:
        save_path: Optional path to save figure
    """
    model = IceFrictionModel()

    # Create temperature and velocity grids
    temperatures = np.linspace(230, 273, 100)
    velocities = np.logspace(-2, 1.5, 100)  # 0.01 to ~30 m/s

    T_grid, V_grid = np.meshgrid(temperatures, velocities)

    # Compute friction coefficient at each point
    mu_grid = np.zeros_like(T_grid)
    for i in range(len(velocities)):
        for j in range(len(temperatures)):
            mu = model.friction_coefficient(
                np.array([velocities[i]]),
                np.array([temperatures[j]])
            )
            mu_grid[i, j] = mu[0]

    # Create figure
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Panel 1: Friction coefficient heatmap
    im1 = ax1.contourf(T_grid, V_grid, mu_grid, levels=20, cmap='RdYlGn_r')
    ax1.set_xlabel('Temperature (K)', fontsize=12)
    ax1.set_ylabel('Sliding Velocity (m/s)', fontsize=12)
    ax1.set_yscale('log')
    ax1.set_title('Friction Coefficient Phase Diagram', fontsize=14, fontweight='bold')

    # Add critical velocity curve
    v_c = model.critical_velocity(temperatures)
    ax1.plot(temperatures, v_c, 'k--', linewidth=3, label=r'Critical velocity $v_c(T)$')
    ax1.legend(fontsize=10)

    # Colorbar
    cbar1 = plt.colorbar(im1, ax=ax1)
    cbar1.set_label('Friction Coefficient μ', fontsize=11)

    # Mark melting point
    ax1.axvline(273.15, color='blue', linestyle=':', alpha=0.7, linewidth=2)
    ax1.text(273.15, 20, 'T_melt', fontsize=10, ha='center', color='blue')

    # Panel 2: Deborah number heatmap
    D_grid = np.zeros_like(T_grid)
    for i in range(len(velocities)):
        for j in range(len(temperatures)):
            D = model.deborah_number(
                np.array([velocities[i]]),
                np.array([temperatures[j]])
            )
            D_grid[i, j] = D[0]

    # Use log scale for Deborah number
    im2 = ax2.contourf(T_grid, V_grid, np.log10(D_grid), levels=20, cmap='plasma')
    ax2.set_xlabel('Temperature (K)', fontsize=12)
    ax2.set_ylabel('Sliding Velocity (m/s)', fontsize=12)
    ax2.set_yscale('log')
    ax2.set_title('Deborah Number Phase Diagram', fontsize=14, fontweight='bold')

    # Add D=1 contour
    ax2.contour(T_grid, V_grid, D_grid, levels=[1], colors='white',
                linewidths=3, linestyles='--')
    ax2.text(260, 0.5, 'D = 1', fontsize=12, color='white', fontweight='bold')

    # Colorbar
    cbar2 = plt.colorbar(im2, ax=ax2)
    cbar2.set_label(r'$\log_{10}(\mathcal{D})$', fontsize=11)

    # Mark melting point
    ax2.axvline(273.15, color='cyan', linestyle=':', alpha=0.7, linewidth=2)

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Phase diagram saved to {save_path}")
    else:
        plt.show()

    plt.close()


def analyze_phase_boundaries(save_path=None):
    """
    Analyze and plot phase boundaries between different friction regimes.

    Args:
        save_path: Optional path to save figure
    """
    model = IceFrictionModel()
    temperatures = np.linspace(230, 273, 100)

    # Critical velocity (D = 1)
    v_c = model.critical_velocity(temperatures)

    # Velocities for different D values
    D_values = [0.1, 1.0, 10.0, 100.0]

    plt.figure(figsize=(10, 7))

    colors = plt.cm.viridis(np.linspace(0.2, 0.9, len(D_values)))

    for D, color in zip(D_values, colors):
        v_boundary = v_c * D
        plt.plot(temperatures, v_boundary, color=color, linewidth=2.5,
                label=rf'$\mathcal{{D}} = {D}$')

    plt.yscale('log')
    plt.xlabel('Temperature (K)', fontsize=12)
    plt.ylabel('Velocity (m/s)', fontsize=12)
    plt.title('Phase Boundaries: Constant Deborah Number Contours',
             fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3, which='both')

    # Mark melting point
    plt.axvline(273.15, color='red', linestyle='--', alpha=0.5, linewidth=2)
    plt.text(273.15, 0.02, 'T_melt', fontsize=10, ha='center')

    # Shade different regimes
    plt.fill_between(temperatures, 1e-3, v_c * 0.1,
                     alpha=0.2, color='red', label='High friction (D < 0.1)')
    plt.fill_between(temperatures, v_c * 10, 50,
                     alpha=0.2, color='green', label='Low friction (D > 10)')

    plt.xlim([230, 273])
    plt.ylim([0.01, 50])

    # Add annotations
    plt.text(245, 10, 'Low Friction\n(Liquid-like)', fontsize=11,
            ha='center', style='italic')
    plt.text(245, 0.03, 'High Friction\n(Crystalline)', fontsize=11,
            ha='center', style='italic')

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Phase boundaries saved to {save_path}")
    else:
        plt.show()

    plt.close()


def compare_mechanisms(save_path=None):
    """
    Compare MDIZ mechanism with classical theories across temperature range.

    Args:
        save_path: Optional path to save figure
    """
    model = IceFrictionModel()
    temperatures = np.linspace(230, 273, 100)
    velocity = 1.0  # m/s - typical skating speed

    # MDIZ prediction
    v_array = np.full_like(temperatures, velocity)
    mu_mdiz = model.friction_coefficient(v_array, temperatures)

    # Equilibrium premelting (classical)
    phi_eq = model.equilibrium_order(temperatures)
    mu_premelting = (model.mu_ice * phi_eq**2 +
                     model.mu_liquid * (1 - phi_eq)**2)

    # Pressure melting (simplified - constant below T_melt)
    mu_pressure = np.where(temperatures < 273.15, 0.35, 0.03)

    # Frictional heating (simplified - decreases with T)
    mu_heating = 0.05 + 0.25 * (273.15 - temperatures) / 43.15

    plt.figure(figsize=(10, 7))

    plt.plot(temperatures, mu_mdiz, 'r-', linewidth=3,
            label='MDIZ (this work)', zorder=5)
    plt.plot(temperatures, mu_premelting, 'b--', linewidth=2.5,
            label='Equilibrium premelting')
    plt.plot(temperatures, mu_pressure, 'g-.', linewidth=2.5,
            label='Pressure melting')
    plt.plot(temperatures, mu_heating, 'm:', linewidth=2.5,
            label='Frictional heating')

    plt.xlabel('Temperature (K)', fontsize=12)
    plt.ylabel('Friction Coefficient μ', fontsize=12)
    plt.title(f'Comparison of Friction Mechanisms (v = {velocity} m/s)',
             fontsize=14, fontweight='bold')
    plt.legend(fontsize=11, loc='upper right')
    plt.grid(True, alpha=0.3)

    # Shade region where classical theories fail
    plt.axvspan(230, 255, alpha=0.2, color='yellow')
    plt.text(242.5, 0.35, 'Classical theories\nfail to explain\nlow friction',
            fontsize=10, ha='center', va='center',
            bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.5))

    # Mark melting point
    plt.axvline(273.15, color='gray', linestyle='--', alpha=0.5)
    plt.text(273.15, 0.42, 'T_melt', fontsize=10, ha='center')

    plt.xlim([230, 273])
    plt.ylim([0, 0.45])

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Mechanism comparison saved to {save_path}")
    else:
        plt.show()

    plt.close()


if __name__ == '__main__':
    print("Generating phase diagrams and analysis...")

    generate_phase_diagram('../../docs/figures/phase_diagram.pdf')
    analyze_phase_boundaries('../../docs/figures/phase_boundaries.pdf')
    compare_mechanisms('../../docs/figures/mechanism_comparison.pdf')

    print("All phase diagram analysis complete!")
