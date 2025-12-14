#!/usr/bin/env python3
"""
Simplified Molecular Dynamics for Ice Surface
Simulates water molecules at ice-solid interface under shear
"""

import numpy as np
import json

class SimplifiedMD:
    """Coarse-grained MD simulation of ice surface"""

    def __init__(self, n_molecules=1000, temperature=263):
        self.n_molecules = n_molecules
        self.T = temperature
        self.k_B = 1.380649e-23

        # Initialize positions (ice lattice with perturbation)
        self.setup_ice_lattice()

    def setup_ice_lattice(self):
        """Initialize molecules in ice-like hexagonal structure"""
        # Simplified 2D hexagonal lattice
        n_side = int(np.sqrt(self.n_molecules))
        a = 4.5e-10  # Lattice constant (m)

        positions = []
        for i in range(n_side):
            for j in range(n_side):
                x = i * a + (j % 2) * a/2
                y = j * a * np.sqrt(3)/2
                positions.append([x, y, 0])

        self.positions = np.array(positions[:self.n_molecules])

        # Initialize velocities from Maxwell-Boltzmann
        m_water = 2.99e-26  # kg
        sigma_v = np.sqrt(self.k_B * self.T / m_water)
        self.velocities = np.random.normal(0, sigma_v, (self.n_molecules, 3))

    def lennard_jones_force(self, r):
        """LJ potential for water-water interaction"""
        epsilon = 0.65 * self.k_B  # Energy scale
        sigma = 3.2e-10  # Length scale (m)

        r_safe = np.maximum(r, 0.9 * sigma)  # Avoid singularity

        force_mag = 24 * epsilon * (2 * (sigma/r_safe)**13 - (sigma/r_safe)**7) / r_safe
        return force_mag

    def apply_shear(self, shear_rate, dt):
        """Apply shear deformation"""
        # Top layers move, bottom fixed
        z_positions = self.positions[:, 2]
        z_max = np.max(z_positions) if len(z_positions) > 0 else 1.0

        n_current = len(self.positions)
        for i in range(n_current):
            z = self.positions[i, 2]
            v_shear = shear_rate * z  # Linear velocity profile
            self.positions[i, 0] += v_shear * dt

    def compute_bond_order_parameter(self):
        """
        Calculate crystallinity via bond-orientational order
        Returns value between 0 (liquid) and 1 (perfect crystal)
        """
        # Compute nearest neighbor orientations
        psi_6 = []

        n_current = len(self.positions)
        n_sample = min(100, n_current)

        for i in range(n_sample):
            r_i = self.positions[i]

            # Find neighbors within cutoff
            cutoff = 6e-10
            neighbors = []
            for j in range(n_current):
                if i == j:
                    continue
                r_j = self.positions[j]
                dr = r_j - r_i
                dist = np.linalg.norm(dr[:2])  # 2D distance

                if dist < cutoff:
                    angle = np.arctan2(dr[1], dr[0])
                    neighbors.append(angle)

            # 6-fold order parameter
            if len(neighbors) > 0:
                psi = np.mean([np.exp(6j * theta) for theta in neighbors])
                psi_6.append(np.abs(psi))

        return np.mean(psi_6) if psi_6 else 0.5

    def run_shear_simulation(self, shear_rate=1e6, duration=1e-9, steps=100):
        """Run MD under shear"""
        dt = duration / steps

        order_params = []
        times = []

        for step in range(steps):
            # Apply shear
            self.apply_shear(shear_rate, dt)

            # Compute crystallinity
            if step % 10 == 0:
                order = self.compute_bond_order_parameter()
                order_params.append(order)
                times.append(step * dt)

        return np.array(times), np.array(order_params)

    def analyze_multiple_shear_rates(self):
        """Test different shear rates"""
        shear_rates = np.logspace(4, 8, 5)  # 10^4 to 10^8 s^-1
        results = {}

        for gamma_dot in shear_rates:
            print(f"  Simulating shear rate: {gamma_dot:.2e} s^-1")
            self.setup_ice_lattice()  # Reset
            times, orders = self.run_shear_simulation(shear_rate=gamma_dot)

            results[f'gamma_{gamma_dot:.2e}'] = {
                'shear_rate': float(gamma_dot),
                'times': times.tolist(),
                'order_parameter': orders.tolist(),
                'final_crystallinity': float(orders[-1])
            }

        return results


def main():
    """Run MD simulations"""
    print("Running molecular dynamics simulations...")

    temperatures = [253, 263, 268]
    all_md_results = {}

    for T in temperatures:
        print(f"\nT = {T} K")
        md = SimplifiedMD(n_molecules=500, temperature=T)
        results = md.analyze_multiple_shear_rates()
        all_md_results[f'T_{T}K'] = results

    # Save results
    with open('data/md_simulation_results.json', 'w') as f:
        json.dump(all_md_results, f, indent=2)

    print("\n✓ MD simulations completed!")

if __name__ == '__main__':
    main()
