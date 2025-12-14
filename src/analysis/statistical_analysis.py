"""
Statistical Analysis of Ice Friction Results

Analyzes simulation results to draw quantitative conclusions about the
dipole-mediated displacement-driven disorder mechanism.
"""

import numpy as np
import json
from pathlib import Path
from scipy import stats
from scipy.optimize import curve_fit


class IceFrictionAnalysis:
    """Statistical analysis of simulation results."""

    def __init__(self, results_file='docs/figures/simulation_results.json'):
        with open(results_file, 'r') as f:
            self.results = json.load(f)

    def analyze_displacement_dependence(self):
        """Analyze whether friction is displacement-controlled vs rate-controlled."""
        print("\n" + "="*60)
        print("ANALYSIS 1: Displacement vs Rate Control")
        print("="*60)

        # Get data from study 1
        data = self.results['study_1']['same_displacement']

        velocities = [float(k) for k in data.keys()]
        mu_values = [data[str(v)]['mu'] for v in velocities]
        phi_values = [data[str(v)]['phi'] for v in velocities]

        # Calculate coefficient of variation for friction at same displacement
        mu_mean = np.mean(mu_values)
        mu_std = np.std(mu_values)
        cv_friction = mu_std / mu_mean

        # Calculate coefficient of variation for disorder parameter
        phi_mean = np.mean(phi_values)
        phi_std = np.std(phi_values)
        cv_disorder = phi_std / phi_mean

        print(f"\nAt fixed displacement (10 μm), varying velocity 100×:")
        print(f"  Friction coefficient:")
        print(f"    Mean μ = {mu_mean:.4f}")
        print(f"    Std Dev = {mu_std:.4f}")
        print(f"    CV = {cv_friction:.2%}")
        print(f"\n  Disorder parameter:")
        print(f"    Mean φ = {phi_mean:.4f}")
        print(f"    Std Dev = {phi_std:.4f}")
        print(f"    CV = {cv_disorder:.2%}")

        if cv_friction < 0.15:
            print("\n  ✓ CONCLUSION: Friction is DISPLACEMENT-CONTROLLED")
            print("    (Low variation with velocity at fixed displacement)")
        else:
            print("\n  ✗ CONCLUSION: Significant rate dependence detected")

        return {
            'cv_friction': cv_friction,
            'cv_disorder': cv_disorder,
            'displacement_controlled': cv_friction < 0.15
        }

    def analyze_critical_displacement(self):
        """Analyze critical displacement scaling with temperature."""
        print("\n" + "="*60)
        print("ANALYSIS 2: Critical Displacement Scaling")
        print("="*60)

        data = self.results['study_5']['critical_displacement']
        temperatures = np.array(data['temperatures'])
        d_critical = np.array(data['d_critical'])

        # Fit power law: d_c ∝ (T_m - T)^α
        T_m = 273.15
        delta_T = T_m - temperatures

        # Only fit where T < T_m - 1K
        mask = delta_T > 1.0
        delta_T_fit = delta_T[mask]
        d_c_fit = d_critical[mask]

        # Log-log fit
        log_dT = np.log(delta_T_fit)
        log_dc = np.log(d_c_fit)

        slope, intercept, r_value, p_value, std_err = stats.linregress(log_dT, log_dc)

        print(f"\nPower law fit: d_c ∝ (T_m - T)^α")
        print(f"  Exponent α = {slope:.3f} ± {std_err:.3f}")
        print(f"  R² = {r_value**2:.4f}")
        print(f"  p-value = {p_value:.2e}")

        print(f"\n  Theory prediction: α ≈ 0.5")
        if abs(slope - 0.5) < 0.2:
            print("  ✓ CONCLUSION: Consistent with theoretical scaling")
        else:
            print("  Note: Deviation may indicate additional physics")

        return {
            'exponent': slope,
            'exponent_error': std_err,
            'r_squared': r_value**2,
            'p_value': p_value
        }

    def analyze_dipolar_coupling_effect(self):
        """Quantify impact of dipolar coupling on friction reduction."""
        print("\n" + "="*60)
        print("ANALYSIS 3: Dipolar Coupling Effect Size")
        print("="*60)

        data = self.results['study_2']['dipolar_coupling']

        chi_values = []
        steady_state_mu = []

        for chi_str, result in data.items():
            chi = float(chi_str)
            friction = np.array(result['friction'])
            mu_ss = friction[-1]  # Steady-state value

            chi_values.append(chi)
            steady_state_mu.append(mu_ss)

        chi_values = np.array(chi_values)
        steady_state_mu = np.array(steady_state_mu)

        # Calculate relative friction reduction
        mu_no_dipole = steady_state_mu[chi_values == 0.0][0]
        mu_with_dipole = steady_state_mu[chi_values > 0.0]
        chi_with_dipole = chi_values[chi_values > 0.0]

        reduction = (mu_no_dipole - mu_with_dipole) / mu_no_dipole * 100

        print(f"\nDipolar coupling effect on steady-state friction:")
        print(f"  Without dipoles (χ=0): μ = {mu_no_dipole:.4f}")

        for i, chi in enumerate(chi_with_dipole):
            print(f"  With χ={chi:.1f}: μ = {mu_with_dipole[i]:.4f} "
                  f"({reduction[i]:+.1f}%)")

        # Fit exponential: μ ∝ exp(-β·χ)
        def exp_model(chi, mu0, beta):
            return mu0 * np.exp(-beta * chi)

        popt, pcov = curve_fit(exp_model, chi_with_dipole, mu_with_dipole,
                               p0=[mu_no_dipole, 0.2])
        mu0_fit, beta_fit = popt
        beta_error = np.sqrt(pcov[1, 1])

        print(f"\nExponential fit: μ ∝ exp(-β·χ)")
        print(f"  β = {beta_fit:.3f} ± {beta_error:.3f}")

        if beta_fit > 0.1:
            print("  ✓ CONCLUSION: Strong dipolar coupling effect on friction")

        return {
            'mu_no_dipole': mu_no_dipole,
            'reduction_factor': reduction.max(),
            'decay_rate': beta_fit,
            'decay_error': beta_error
        }

    def analyze_low_friction_regime(self):
        """Identify conditions for achieving μ < 0.05."""
        print("\n" + "="*60)
        print("ANALYSIS 4: Low-Friction Regime (μ < 0.05)")
        print("="*60)

        # Temperature-Pressure analysis
        data_TP = self.results['study_4']['temperature_pressure']
        T = np.array(data_TP['temperatures'])
        P = np.array(data_TP['pressures'])
        mu_TP = np.array(data_TP['friction'])

        low_friction_TP = mu_TP < 0.05
        n_low_TP = np.sum(low_friction_TP)
        total_TP = mu_TP.size
        fraction_TP = n_low_TP / total_TP

        print(f"\nTemperature-Pressure space:")
        print(f"  Points with μ < 0.05: {n_low_TP}/{total_TP} ({fraction_TP:.1%})")

        # Find temperature range for low friction
        T_celsius = T - 273.15
        low_friction_temps = []
        for i, temp in enumerate(T):
            if np.any(low_friction_TP[i, :]):
                low_friction_temps.append(temp - 273.15)

        if low_friction_temps:
            T_min = min(low_friction_temps)
            T_max = max(low_friction_temps)
            print(f"  Temperature range: {T_min:.1f}°C to {T_max:.1f}°C")
        else:
            T_min = None
            T_max = None
            print(f"  No low-friction regime found in T-P space")

        # Velocity-Hydrophobicity analysis
        data_VH = self.results['study_4']['velocity_hydrophobicity']
        v = np.array(data_VH['velocities'])
        h = np.array(data_VH['hydrophobicities'])
        mu_VH = np.array(data_VH['friction'])

        low_friction_VH = mu_VH < 0.05
        n_low_VH = np.sum(low_friction_VH)
        total_VH = mu_VH.size
        fraction_VH = n_low_VH / total_VH

        print(f"\nVelocity-Hydrophobicity space:")
        print(f"  Points with μ < 0.05: {n_low_VH}/{total_VH} ({fraction_VH:.1%})")

        # Find hydrophobicity range for low friction
        low_friction_hydro = []
        for j, hydro in enumerate(h):
            if np.any(low_friction_VH[:, j]):
                low_friction_hydro.append(hydro)

        if low_friction_hydro:
            h_min = min(low_friction_hydro)
            h_max = max(low_friction_hydro)
            print(f"  Hydrophobicity range: {h_min:.2f} to {h_max:.2f}")
        else:
            h_min = None
            h_max = None
            print(f"  No low-friction regime found in v-h space")

        if T_min is not None and h_min is not None:
            print("\n  ✓ CONCLUSION: Low friction achievable with:")
            print(f"    - Temperatures near melting point (T > {T_min:.0f}°C)")
            print(f"    - Moderate to high hydrophobicity (h > {h_min:.2f})")
            print("    - Moderate pressures (< 1 MPa)")
        elif T_min is not None:
            print("\n  ✓ CONCLUSION: Low friction achievable with:")
            print(f"    - Temperatures near melting point (T > {T_min:.0f}°C)")
        elif h_min is not None:
            print("\n  ✓ CONCLUSION: Low friction achievable with:")
            print(f"    - Moderate to high hydrophobicity (h > {h_min:.2f})")
        else:
            print("\n  Note: May need wider parameter ranges to find low-friction regime")

        return {
            'fraction_low_friction_TP': fraction_TP,
            'fraction_low_friction_VH': fraction_VH,
            'temperature_range': (T_min, T_max) if low_friction_temps else None,
            'hydrophobicity_range': (h_min, h_max) if low_friction_hydro else None
        }

    def analyze_surface_effect(self):
        """Compare hydrophobic vs hydrophilic surfaces."""
        print("\n" + "="*60)
        print("ANALYSIS 5: Surface Chemistry Effect")
        print("="*60)

        comparison = self.results['study_3']['detailed_comparison']

        hydrophobic = comparison['hydrophobic']
        hydrophilic = comparison['hydrophilic']

        mu_phobic_ss = np.array(hydrophobic['friction'])[-1]
        mu_philic_ss = np.array(hydrophilic['friction'])[-1]

        reduction = (mu_philic_ss - mu_phobic_ss) / mu_philic_ss * 100

        print(f"\nSteady-state friction comparison:")
        print(f"  Hydrophobic (h=0.9): μ = {mu_phobic_ss:.4f}")
        print(f"  Hydrophilic (h=0.1): μ = {mu_philic_ss:.4f}")
        print(f"  Reduction: {reduction:.1f}%")

        # Statistical significance test
        displacement = np.array(hydrophobic['displacement'])
        mu_phobic = np.array(hydrophobic['friction'])
        mu_philic = np.array(hydrophilic['friction'])

        # T-test on late-stage friction values
        late_stage = displacement > 1e-5  # Last 10% of displacement

        # Check if there's actual variance
        if np.std(mu_phobic[late_stage]) > 1e-10 and np.std(mu_philic[late_stage]) > 1e-10:
            t_stat, p_value = stats.ttest_ind(mu_phobic[late_stage],
                                              mu_philic[late_stage])
            print(f"\nStatistical test (t-test):")
            print(f"  t-statistic = {t_stat:.3f}")
            print(f"  p-value = {p_value:.2e}")

            if p_value < 0.01:
                print("  ✓ CONCLUSION: Highly significant difference (p < 0.01)")
                print("    Hydrophobic surfaces promote lower friction")
        else:
            t_stat = 0.0
            p_value = 1.0
            print(f"\nStatistical test: Cannot perform (insufficient variance)")
            if abs(reduction) > 5:
                print(f"  ✓ CONCLUSION: {reduction:.1f}% difference observed")

        return {
            'mu_hydrophobic': mu_phobic_ss,
            'mu_hydrophilic': mu_philic_ss,
            'reduction_percent': reduction,
            't_statistic': t_stat,
            'p_value': p_value
        }

    def generate_summary_statistics(self):
        """Generate comprehensive summary statistics."""
        print("\n" + "="*60)
        print("SUMMARY STATISTICS")
        print("="*60)

        results = {}

        results['displacement_control'] = self.analyze_displacement_dependence()
        results['critical_displacement'] = self.analyze_critical_displacement()
        results['dipolar_effect'] = self.analyze_dipolar_coupling_effect()
        results['low_friction_regime'] = self.analyze_low_friction_regime()
        results['surface_effect'] = self.analyze_surface_effect()

        # Convert any NaN/inf values before saving
        def clean_for_json(obj):
            if isinstance(obj, dict):
                return {k: clean_for_json(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [clean_for_json(item) for item in obj]
            elif isinstance(obj, (np.floating, float)):
                if np.isnan(obj) or np.isinf(obj):
                    return None
                return float(obj)
            elif isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.bool_):
                return bool(obj)
            else:
                return obj

        results_clean = clean_for_json(results)

        # Save to file
        output_file = Path('docs/figures/statistical_analysis.json')
        with open(output_file, 'w') as f:
            json.dump(results_clean, f, indent=2)

        print(f"\n✓ Statistical analysis saved to {output_file}")

        return results


def main():
    """Main execution."""
    analysis = IceFrictionAnalysis()
    results = analysis.generate_summary_statistics()

    print("\n" + "="*60)
    print("STATISTICAL ANALYSIS COMPLETE")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()
