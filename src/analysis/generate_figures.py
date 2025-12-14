#!/usr/bin/env python3
"""
Generate publication-quality figures for ice slipperiness research paper
"""

import numpy as np
import matplotlib.pyplot as plt
import json
from matplotlib import rcParams

# Set publication-quality parameters
rcParams['font.family'] = 'serif'
rcParams['font.size'] = 10
rcParams['axes.labelsize'] = 11
rcParams['axes.titlesize'] = 11
rcParams['xtick.labelsize'] = 9
rcParams['ytick.labelsize'] = 9
rcParams['legend.fontsize'] = 9
rcParams['figure.dpi'] = 300

def load_data():
    """Load simulation results"""
    with open('data/raw/temperature_sweep.json', 'r') as f:
        temp_data = json.load(f)

    with open('data/raw/velocity_sweep.json', 'r') as f:
        vel_data = json.load(f)

    with open('data/raw/pressure_sweep.json', 'r') as f:
        press_data = json.load(f)

    time_data = np.load('data/raw/time_evolution.npz')

    return temp_data, vel_data, press_data, time_data


def figure1_time_evolution(time_data):
    """
    Figure 1: Time evolution of interfacial layer under sliding contact
    """
    fig, axes = plt.subplots(2, 1, figsize=(7, 6), sharex=True)

    time_us = time_data['time'] * 1e6  # Convert to microseconds
    thickness_nm = time_data['thickness'] * 1e9  # Convert to nanometers

    # Panel A: Layer thickness evolution
    axes[0].plot(time_us, thickness_nm, 'b-', linewidth=1.5)
    axes[0].set_ylabel('Interfacial Layer\nThickness (nm)', fontsize=11)
    axes[0].grid(True, alpha=0.3)
    axes[0].text(0.02, 0.95, '(a)', transform=axes[0].transAxes,
                fontsize=12, fontweight='bold', va='top')
    axes[0].set_ylim([0, max(thickness_nm) * 1.1])

    # Panel B: Friction coefficient evolution
    axes[1].plot(time_us, time_data['friction'], 'r-', linewidth=1.5)
    axes[1].set_xlabel('Time (μs)', fontsize=11)
    axes[1].set_ylabel('Friction\nCoefficient μ', fontsize=11)
    axes[1].grid(True, alpha=0.3)
    axes[1].text(0.02, 0.95, '(b)', transform=axes[1].transAxes,
                fontsize=12, fontweight='bold', va='top')
    axes[1].set_ylim([0, 0.6])

    plt.tight_layout()
    plt.savefig('figures/figure1_time_evolution.pdf', bbox_inches='tight')
    plt.savefig('figures/figure1_time_evolution.png', bbox_inches='tight', dpi=300)
    print("Generated Figure 1: Time evolution")


def figure2_temperature_dependence(temp_data):
    """
    Figure 2: Temperature dependence of interfacial layer and friction
    """
    fig, axes = plt.subplots(1, 2, figsize=(7, 3))

    temps = np.array([d['temperature'] for d in temp_data])
    temps_C = temps - 273.15  # Convert to Celsius
    thickness = np.array([d['thickness_steady'] for d in temp_data]) * 1e9  # nm
    friction = np.array([d['friction_steady'] for d in temp_data])
    eq_thickness = np.array([d['equilibrium_thickness'] for d in temp_data]) * 1e9  # nm

    # Panel A: Layer thickness vs temperature
    axes[0].plot(temps_C, eq_thickness, 'k--', label='Equilibrium\n(premelting)', linewidth=1.5)
    axes[0].plot(temps_C, thickness, 'bo-', label='Non-equilibrium\n(with shear)', linewidth=1.5, markersize=5)
    axes[0].set_xlabel('Temperature (°C)', fontsize=11)
    axes[0].set_ylabel('Layer Thickness (nm)', fontsize=11)
    axes[0].legend(loc='upper left', framealpha=0.9)
    axes[0].grid(True, alpha=0.3)
    axes[0].text(0.02, 0.95, '(a)', transform=axes[0].transAxes,
                fontsize=12, fontweight='bold', va='top')
    axes[0].set_ylim([0, max(thickness) * 1.2])

    # Panel B: Friction vs temperature
    axes[1].plot(temps_C, friction, 'ro-', linewidth=1.5, markersize=5)
    axes[1].set_xlabel('Temperature (°C)', fontsize=11)
    axes[1].set_ylabel('Friction Coefficient μ', fontsize=11)
    axes[1].grid(True, alpha=0.3)
    axes[1].text(0.02, 0.95, '(b)', transform=axes[1].transAxes,
                fontsize=12, fontweight='bold', va='top')
    axes[1].set_ylim([0, 0.5])

    plt.tight_layout()
    plt.savefig('figures/figure2_temperature.pdf', bbox_inches='tight')
    plt.savefig('figures/figure2_temperature.png', bbox_inches='tight', dpi=300)
    print("Generated Figure 2: Temperature dependence")


def figure3_velocity_dependence(vel_data):
    """
    Figure 3: Velocity dependence showing non-equilibrium enhancement
    """
    fig, axes = plt.subplots(1, 2, figsize=(7, 3))

    velocities = np.array([d['velocity'] for d in vel_data])
    thickness = np.array([d['thickness_steady'] for d in vel_data]) * 1e9  # nm
    friction = np.array([d['friction_steady'] for d in vel_data])

    # Panel A: Layer thickness vs velocity
    axes[0].semilogx(velocities * 1000, thickness, 'bo-', linewidth=1.5, markersize=5)
    axes[0].set_xlabel('Sliding Velocity (mm/s)', fontsize=11)
    axes[0].set_ylabel('Layer Thickness (nm)', fontsize=11)
    axes[0].grid(True, alpha=0.3, which='both')
    axes[0].text(0.02, 0.95, '(a)', transform=axes[0].transAxes,
                fontsize=12, fontweight='bold', va='top')

    # Panel B: Friction vs velocity (Stribeck-like curve)
    axes[1].loglog(velocities * 1000, friction, 'ro-', linewidth=1.5, markersize=5)
    axes[1].set_xlabel('Sliding Velocity (mm/s)', fontsize=11)
    axes[1].set_ylabel('Friction Coefficient μ', fontsize=11)
    axes[1].grid(True, alpha=0.3, which='both')
    axes[1].text(0.02, 0.95, '(b)', transform=axes[1].transAxes,
                fontsize=12, fontweight='bold', va='top')

    plt.tight_layout()
    plt.savefig('figures/figure3_velocity.pdf', bbox_inches='tight')
    plt.savefig('figures/figure3_velocity.png', bbox_inches='tight', dpi=300)
    print("Generated Figure 3: Velocity dependence")


def figure4_pressure_dependence(press_data):
    """
    Figure 4: Contact pressure effects on interfacial layer
    """
    fig, axes = plt.subplots(1, 2, figsize=(7, 3))

    pressures = np.array([d['pressure'] for d in press_data]) / 1e6  # Convert to MPa
    thickness = np.array([d['thickness_steady'] for d in press_data]) * 1e9  # nm
    friction = np.array([d['friction_steady'] for d in press_data])

    # Panel A: Layer thickness vs pressure
    axes[0].semilogx(pressures, thickness, 'bo-', linewidth=1.5, markersize=5)
    axes[0].set_xlabel('Contact Pressure (MPa)', fontsize=11)
    axes[0].set_ylabel('Layer Thickness (nm)', fontsize=11)
    axes[0].grid(True, alpha=0.3, which='both')
    axes[0].text(0.02, 0.95, '(a)', transform=axes[0].transAxes,
                fontsize=12, fontweight='bold', va='top')

    # Panel B: Friction vs pressure
    axes[1].semilogx(pressures, friction, 'ro-', linewidth=1.5, markersize=5)
    axes[1].set_xlabel('Contact Pressure (MPa)', fontsize=11)
    axes[1].set_ylabel('Friction Coefficient μ', fontsize=11)
    axes[1].grid(True, alpha=0.3, which='both')
    axes[1].text(0.02, 0.95, '(b)', transform=axes[1].transAxes,
                fontsize=12, fontweight='bold', va='top')

    plt.tight_layout()
    plt.savefig('figures/figure4_pressure.pdf', bbox_inches='tight')
    plt.savefig('figures/figure4_pressure.png', bbox_inches='tight', dpi=300)
    print("Generated Figure 4: Pressure dependence")


def figure5_mechanism_schematic():
    """
    Figure 5: Schematic of proposed mechanism
    """
    fig, ax = plt.subplots(1, 1, figsize=(7, 4))

    # This would ideally be a hand-drawn schematic, but we'll create a simple representation
    # Showing ice surface, interfacial layer, and sliding solid

    ax.text(0.5, 0.9, 'Proposed Mechanism: Shear-Induced Non-Equilibrium Layer',
           ha='center', va='top', fontsize=12, fontweight='bold',
           transform=ax.transAxes)

    # Ice substrate
    ax.add_patch(plt.Rectangle((0.1, 0.1), 0.8, 0.2,
                               facecolor='lightblue', edgecolor='black', linewidth=2))
    ax.text(0.5, 0.2, 'Crystalline Ice (Ih)', ha='center', va='center', fontsize=10)

    # Interfacial layer
    ax.add_patch(plt.Rectangle((0.1, 0.3), 0.8, 0.08,
                               facecolor='lightcyan', edgecolor='blue', linewidth=1.5, linestyle='--'))
    ax.text(0.5, 0.34, 'Non-equilibrium Disordered Layer', ha='center', va='center', fontsize=9, style='italic')

    # Slider
    ax.add_patch(plt.Rectangle((0.1, 0.38), 0.8, 0.15,
                               facecolor='gray', edgecolor='black', linewidth=2))
    ax.text(0.5, 0.455, 'Sliding Solid', ha='center', va='center', fontsize=10, color='white')

    # Arrows showing motion
    ax.arrow(0.15, 0.65, 0.15, 0, head_width=0.03, head_length=0.03, fc='red', ec='red', linewidth=2)
    ax.text(0.3, 0.7, 'Sliding Direction', fontsize=9, color='red')

    # Annotations
    ax.annotate('Shear-induced\ndisordering', xy=(0.85, 0.34), xytext=(0.92, 0.5),
               fontsize=8, arrowprops=dict(arrowstyle='->', lw=1.5))
    ax.annotate('Frictional\nheating', xy=(0.15, 0.34), xytext=(0.02, 0.5),
               fontsize=8, arrowprops=dict(arrowstyle='->', lw=1.5))

    ax.set_xlim([0, 1])
    ax.set_ylim([0, 0.8])
    ax.axis('off')

    plt.tight_layout()
    plt.savefig('figures/figure5_mechanism.pdf', bbox_inches='tight')
    plt.savefig('figures/figure5_mechanism.png', bbox_inches='tight', dpi=300)
    print("Generated Figure 5: Mechanism schematic")


if __name__ == "__main__":
    print("Generating figures for research paper...")

    # Load all data
    temp_data, vel_data, press_data, time_data = load_data()

    # Generate all figures
    figure1_time_evolution(time_data)
    figure2_temperature_dependence(temp_data)
    figure3_velocity_dependence(vel_data)
    figure4_pressure_dependence(press_data)
    figure5_mechanism_schematic()

    print("\nAll figures generated successfully!")
    print("Figures saved to figures/ directory in PDF and PNG formats")
