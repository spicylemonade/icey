#!/usr/bin/env python3
"""
Generate all figures for the ice slipperiness paper
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

# Set publication-quality parameters
plt.rcParams['font.size'] = 10
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Computer Modern Roman']
plt.rcParams['text.usetex'] = False  # Set to True if LaTeX is available
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['axes.linewidth'] = 1.0

# Load data
data = np.loadtxt('docs/ice_slipperiness/data/thermodynamic_properties.dat')
T = data[:, 0]
qll_thickness = data[:, 1]
delta_gamma = data[:, 2]
diffusion = data[:, 3]
hb_disorder = data[:, 4]
mobility = data[:, 5]

# Figure 1: QLL thickness vs temperature with regime annotations
fig1, ax1 = plt.subplots(figsize=(7, 5))

ax1.plot(T, qll_thickness, 'b-', linewidth=2, label='QLL Thickness')
ax1.axhline(y=0.37, color='gray', linestyle='--', alpha=0.5, label='Monolayer')
ax1.axvline(x=180, color='red', linestyle=':', alpha=0.5)
ax1.axvline(x=250, color='orange', linestyle=':', alpha=0.5)

# Annotate regimes
ax1.text(150, 15, 'Amorphous\nIce Layer', fontsize=9, ha='center',
         bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
ax1.text(215, 20, 'Quasi-Liquid\nLayer', fontsize=9, ha='center',
         bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))
ax1.text(261, 25, 'Pre-melting\nDominant', fontsize=9, ha='center',
         bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.5))

ax1.set_xlabel('Temperature (K)', fontsize=12)
ax1.set_ylabel('QLL Thickness (nm)', fontsize=12)
ax1.set_title('Quasi-Liquid Layer Thickness vs Temperature', fontsize=13, fontweight='bold')
ax1.grid(True, alpha=0.3)
ax1.legend(loc='upper left', fontsize=10)
ax1.set_xlim(120, 273)
ax1.set_ylim(0, 30)

plt.tight_layout()
plt.savefig('docs/ice_slipperiness/figures/qll_thickness.pdf', bbox_inches='tight')
plt.savefig('docs/ice_slipperiness/figures/qll_thickness.png', bbox_inches='tight')
print("Figure 1 saved: QLL thickness vs temperature")

# Figure 2: Multi-panel showing thermodynamic properties
fig2 = plt.figure(figsize=(10, 8))
gs = GridSpec(2, 2, figure=fig2, hspace=0.3, wspace=0.3)

# Panel A: Surface free energy reduction
ax2a = fig2.add_subplot(gs[0, 0])
ax2a.plot(T, delta_gamma * 1000, 'r-', linewidth=2)
ax2a.axhline(y=0, color='black', linestyle='-', alpha=0.3)
ax2a.set_xlabel('Temperature (K)', fontsize=10)
ax2a.set_ylabel(r'$\Delta\gamma$ (mJ/m²)', fontsize=10)
ax2a.set_title('(a) Surface Free Energy Reduction', fontsize=11, fontweight='bold')
ax2a.grid(True, alpha=0.3)
ax2a.text(0.05, 0.95, 'Driving force\nfor premelting', transform=ax2a.transAxes,
         fontsize=8, va='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

# Panel B: Diffusion coefficient
ax2b = fig2.add_subplot(gs[0, 1])
ax2b.semilogy(T, diffusion * 1e9, 'g-', linewidth=2)
ax2b.set_xlabel('Temperature (K)', fontsize=10)
ax2b.set_ylabel(r'Diffusion Coefficient (nm²/s)', fontsize=10)
ax2b.set_title('(b) Surface Molecular Diffusivity', fontsize=11, fontweight='bold')
ax2b.grid(True, alpha=0.3, which='both')

# Panel C: Hydrogen bond disorder
ax2c = fig2.add_subplot(gs[1, 0])
ax2c.plot(T, hb_disorder * 100, 'purple', linewidth=2)
ax2c.set_xlabel('Temperature (K)', fontsize=10)
ax2c.set_ylabel('H-Bond Disorder (%)', fontsize=10)
ax2c.set_title('(c) Hydrogen Bond Network Disorder', fontsize=11, fontweight='bold')
ax2c.grid(True, alpha=0.3)
ax2c.axhline(y=50, color='red', linestyle='--', alpha=0.5, label='50% threshold')
ax2c.legend(loc='upper left', fontsize=8)

# Panel D: Mobility parameter
ax2d = fig2.add_subplot(gs[1, 1])
ax2d.semilogy(T, mobility, 'orange', linewidth=2)
ax2d.set_xlabel('Temperature (K)', fontsize=10)
ax2d.set_ylabel('Mobility Parameter', fontsize=10)
ax2d.set_title('(d) Surface Molecule Mobility', fontsize=11, fontweight='bold')
ax2d.grid(True, alpha=0.3, which='both')

plt.suptitle('Thermodynamic and Dynamic Properties of Ice Surface',
             fontsize=14, fontweight='bold', y=0.995)
plt.savefig('docs/ice_slipperiness/figures/thermodynamic_properties.pdf', bbox_inches='tight')
plt.savefig('docs/ice_slipperiness/figures/thermodynamic_properties.png', bbox_inches='tight')
print("Figure 2 saved: Thermodynamic properties multi-panel")

# Figure 3: Molecular structure schematic
fig3, (ax3a, ax3b, ax3c) = plt.subplots(1, 3, figsize=(12, 4))

def draw_ice_structure(ax, disorder_level, title):
    """Draw schematic of ice surface with varying disorder"""
    np.random.seed(42 + int(disorder_level * 100))

    # Ice lattice (hexagonal)
    for i in range(5):
        for j in range(5):
            x = i + 0.5 * (j % 2)
            y = j * 0.866

            # Add disorder
            if y > 2.5:  # Surface layers
                x += disorder_level * np.random.randn() * 0.2
                y += disorder_level * np.random.randn() * 0.2

            # Draw molecule
            if y < 2.5:
                color = 'blue'
                alpha = 0.8
                size = 300
            else:
                color = 'cyan'
                alpha = 0.5 + 0.5 * (1 - disorder_level)
                size = 250

            ax.scatter(x, y, s=size, c=color, alpha=alpha, edgecolors='black', linewidths=0.5)

            # Draw hydrogen bonds (reduced for disordered regions)
            if i < 4 and np.random.rand() > disorder_level * 0.7:
                ax.plot([x, x+1], [y, y], 'k--', alpha=0.3, linewidth=1)
            if j < 4 and np.random.rand() > disorder_level * 0.7:
                ax.plot([x, x+0.5], [y, y+0.866], 'k--', alpha=0.3, linewidth=1)

    # Surface boundary
    ax.axhline(y=2.5, color='red', linestyle='-', linewidth=2, alpha=0.7)
    ax.text(2.5, 2.3, 'Surface', ha='center', fontsize=9, color='red', fontweight='bold')

    ax.set_xlim(-0.5, 5)
    ax.set_ylim(-0.5, 4.5)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title(title, fontsize=11, fontweight='bold')

draw_ice_structure(ax3a, 0.0, '(a) T = 120 K\nOrdered Surface')
draw_ice_structure(ax3b, 0.5, '(b) T = 200 K\nPartial Disorder')
draw_ice_structure(ax3c, 0.9, '(c) T = 263 K\nQuasi-Liquid Layer')

plt.suptitle('Molecular Structure Evolution at Ice Surface', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('docs/ice_slipperiness/figures/molecular_structure.pdf', bbox_inches='tight')
plt.savefig('docs/ice_slipperiness/figures/molecular_structure.png', bbox_inches='tight')
print("Figure 3 saved: Molecular structure schematic")

# Figure 4: Friction coefficient correlation
fig4, ax4 = plt.subplots(figsize=(7, 5))

# Synthesize friction coefficient data based on mobility and QLL thickness
friction_coeff = 0.3 * np.exp(-mobility * qll_thickness / 5)
friction_coeff[T < 150] = 0.3  # High friction at very low T

ax4.plot(T, friction_coeff, 'b-', linewidth=2.5, label='Friction Coefficient')
ax4.axhline(y=0.05, color='green', linestyle='--', alpha=0.5, label='Slippery threshold')
ax4.fill_between(T, 0, friction_coeff, alpha=0.3)

ax4.set_xlabel('Temperature (K)', fontsize=12)
ax4.set_ylabel('Friction Coefficient', fontsize=12)
ax4.set_title('Friction Coefficient vs Temperature', fontsize=13, fontweight='bold')
ax4.grid(True, alpha=0.3)
ax4.legend(loc='upper right', fontsize=10)
ax4.set_xlim(120, 273)
ax4.set_ylim(0, 0.35)

# Add annotation
ax4.annotate('Slipperiness onset\n(QLL formation)', xy=(200, 0.15), xytext=(160, 0.25),
            arrowprops=dict(arrowstyle='->', color='red', lw=2),
            fontsize=10, ha='center',
            bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))

plt.tight_layout()
plt.savefig('docs/ice_slipperiness/figures/friction_coefficient.pdf', bbox_inches='tight')
plt.savefig('docs/ice_slipperiness/figures/friction_coefficient.png', bbox_inches='tight')
print("Figure 4 saved: Friction coefficient correlation")

# Figure 5: Phase diagram of ice surface states
fig5, ax5 = plt.subplots(figsize=(8, 6))

# Define regions
T_range = np.linspace(100, 280, 500)

# Region boundaries (simplified for illustration)
ordered_surface = np.ones_like(T_range) * 100
amorphous_ice = 180 * np.ones_like(T_range)
qll_onset = 200 * np.ones_like(T_range)
premelting = 250 * np.ones_like(T_range)
melting = 273.15 * np.ones_like(T_range)

# Pressure axis (kPa) - simplified
P_range = np.linspace(0, 500, 500)

# Create meshgrid for contour
T_mesh, P_mesh = np.meshgrid(T_range, P_range)

# Phase function (simplified)
phase = np.zeros_like(T_mesh)
phase[(T_mesh < 180)] = 1  # Ordered
phase[(T_mesh >= 180) & (T_mesh < 200)] = 2  # Amorphous
phase[(T_mesh >= 200) & (T_mesh < 250)] = 3  # QLL
phase[(T_mesh >= 250) & (T_mesh < 273.15)] = 4  # Pre-melting
phase[(T_mesh >= 273.15)] = 5  # Melted

# Add pressure melting effect
phase[P_mesh > 200] = np.minimum(phase[P_mesh > 200] + 0.5, 5)

# Plot
contour = ax5.contourf(T_mesh, P_mesh, phase, levels=[0.5, 1.5, 2.5, 3.5, 4.5, 5.5],
                       colors=['navy', 'blue', 'cyan', 'lightblue', 'white'],
                       alpha=0.6)

# Add boundary lines
ax5.axvline(x=180, color='black', linestyle='--', alpha=0.7, linewidth=1.5)
ax5.axvline(x=200, color='black', linestyle='--', alpha=0.7, linewidth=1.5)
ax5.axvline(x=250, color='black', linestyle='--', alpha=0.7, linewidth=1.5)
ax5.axvline(x=273.15, color='red', linestyle='-', alpha=0.9, linewidth=2)

# Labels for regions
ax5.text(140, 250, 'Ordered\nSurface', fontsize=11, ha='center', fontweight='bold')
ax5.text(190, 250, 'AIL', fontsize=11, ha='center', fontweight='bold')
ax5.text(225, 250, 'QLL', fontsize=11, ha='center', fontweight='bold')
ax5.text(262, 250, 'Pre-\nmelting', fontsize=11, ha='center', fontweight='bold')
ax5.text(277, 250, 'Liquid', fontsize=11, ha='center', fontweight='bold', color='red')

ax5.set_xlabel('Temperature (K)', fontsize=12)
ax5.set_ylabel('Pressure (kPa)', fontsize=12)
ax5.set_title('Surface Phase Diagram of Ice Ih', fontsize=13, fontweight='bold')
ax5.set_xlim(100, 280)
ax5.set_ylim(0, 500)
ax5.grid(True, alpha=0.2)

# Add legend
legend_elements = [
    mpatches.Patch(color='navy', alpha=0.6, label='Ordered Surface'),
    mpatches.Patch(color='blue', alpha=0.6, label='Amorphous Ice Layer (AIL)'),
    mpatches.Patch(color='cyan', alpha=0.6, label='Quasi-Liquid Layer (QLL)'),
    mpatches.Patch(color='lightblue', alpha=0.6, label='Pre-melting Dominant'),
    mpatches.Patch(color='white', alpha=0.6, label='Liquid')
]
ax5.legend(handles=legend_elements, loc='upper left', fontsize=9)

plt.tight_layout()
plt.savefig('docs/ice_slipperiness/figures/phase_diagram.pdf', bbox_inches='tight')
plt.savefig('docs/ice_slipperiness/figures/phase_diagram.png', bbox_inches='tight')
print("Figure 5 saved: Phase diagram")

print("\nAll figures generated successfully!")
print("Figures saved in docs/ice_slipperiness/figures/")
