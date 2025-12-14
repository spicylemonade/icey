#!/usr/bin/env python3
"""
Unit tests for ice friction model
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../src/simulations'))

import numpy as np
# import pytest  # Not needed for standalone execution
from friction_model import IceFrictionModel

class TestIceFrictionModel:
    """Test suite for non-equilibrium ice friction model"""

    def setup_method(self):
        """Initialize model before each test"""
        self.model = IceFrictionModel()

    def test_relaxation_time_arrhenius(self):
        """Test that relaxation time follows Arrhenius behavior"""
        T1 = 250.0  # K
        T2 = 270.0  # K

        tau1 = self.model.relaxation_time(np.array([T1]))[0]
        tau2 = self.model.relaxation_time(np.array([T2]))[0]

        # Higher temperature should give shorter relaxation time
        assert tau2 < tau1

        # Check approximate activation energy
        k_B = 1.380649e-23
        E_a_measured = k_B * np.log(tau1 / tau2) / (1/T1 - 1/T2)
        E_a_expected = self.model.E_a

        # Within 10% tolerance
        assert abs(E_a_measured - E_a_expected) / E_a_expected < 0.1

    def test_equilibrium_order_premelting(self):
        """Test equilibrium order parameter shows premelting"""
        T_low = 230.0  # K
        T_high = 272.0  # K

        phi_low = self.model.equilibrium_order(np.array([T_low]))[0]
        phi_high = self.model.equilibrium_order(np.array([T_high]))[0]

        # Order should decrease near melting point
        assert phi_low > phi_high
        assert 0 <= phi_high < phi_low <= 1

    def test_deborah_number_scaling(self):
        """Test Deborah number scales correctly with velocity and temperature"""
        v1 = 0.1  # m/s
        v2 = 1.0  # m/s
        T = 260.0  # K

        D1 = self.model.deborah_number(np.array([v1]), np.array([T]))[0]
        D2 = self.model.deborah_number(np.array([v2]), np.array([T]))[0]

        # D should scale linearly with velocity
        assert abs(D2 / D1 - v2 / v1) < 0.01

    def test_friction_velocity_dependence(self):
        """Test friction decreases with increasing velocity"""
        velocities = np.array([0.01, 0.1, 1.0, 10.0])  # m/s
        T = 260.0

        T_array = np.full_like(velocities, T)
        mu = self.model.friction_coefficient(velocities, T_array)

        # Friction should decrease monotonically with velocity
        assert np.all(np.diff(mu) <= 0)

        # High velocity should approach liquid friction
        assert mu[-1] < 0.1

    def test_friction_temperature_dependence(self):
        """Test friction behavior at different temperatures"""
        v = 1.0  # m/s
        temperatures = np.array([240.0, 250.0, 260.0, 270.0])

        v_array = np.full_like(temperatures, v)
        mu = self.model.friction_coefficient(v_array, temperatures)

        # At fixed velocity, warmer ice should have lower friction
        assert np.all(np.diff(mu) <= 0)

    def test_critical_velocity_temperature_scaling(self):
        """Test critical velocity decreases exponentially with temperature"""
        T1 = 250.0
        T2 = 270.0

        v_c1 = self.model.critical_velocity(np.array([T1]))[0]
        v_c2 = self.model.critical_velocity(np.array([T2]))[0]

        # Critical velocity should decrease at higher temperature
        assert v_c2 < v_c1

        # Should follow exponential temperature dependence
        k_B = 1.380649e-23
        E_a_from_vc = k_B * np.log(v_c1 / v_c2) / (1/T1 - 1/T2)

        # Should match model activation energy (within 10%)
        assert abs(E_a_from_vc - self.model.E_a) / self.model.E_a < 0.1

    def test_mdiz_thickness_increases_with_velocity(self):
        """Test MDIZ thickness increases with sliding velocity"""
        velocities = np.array([0.1, 1.0, 10.0])
        T = 260.0

        T_array = np.full_like(velocities, T)
        h_mdiz = self.model.mdiz_thickness(velocities, T_array)

        # MDIZ should grow with velocity
        assert np.all(np.diff(h_mdiz) > 0)

    def test_low_temperature_lubrication(self):
        """Test model predicts lubrication at low temperature (key result)"""
        T_low = 240.0  # K (well below premelting regime)
        v_high = 5.0   # m/s (fast sliding)

        # Equilibrium premelting should be negligible
        phi_eq = self.model.equilibrium_order(np.array([T_low]))[0]
        assert phi_eq > 0.95  # Nearly crystalline in equilibrium

        # But under fast sliding, friction should be reduced
        mu = self.model.friction_coefficient(np.array([v_high]), np.array([T_low]))[0]
        assert mu < 0.2  # Significant reduction from ice-ice friction (~0.4)

        # This is the key prediction: non-equilibrium lubrication
        # where equilibrium premelting cannot explain it

    def test_physical_limits(self):
        """Test model respects physical bounds"""
        velocities = np.logspace(-3, 2, 20)
        temperatures = np.linspace(230, 275, 10)

        for T in temperatures:
            T_array = np.full_like(velocities, T)

            # Order parameter should be in [0, 1]
            phi = self.model.steady_state_order(velocities, T_array)
            assert np.all((phi >= 0) & (phi <= 1))

            # Friction should be in reasonable range
            mu = self.model.friction_coefficient(velocities, T_array)
            assert np.all((mu >= 0) & (mu <= 1))


if __name__ == '__main__':
    # Run tests
    print("Running ice friction model tests...")

    test_suite = TestIceFrictionModel()

    tests = [
        'test_relaxation_time_arrhenius',
        'test_equilibrium_order_premelting',
        'test_deborah_number_scaling',
        'test_friction_velocity_dependence',
        'test_friction_temperature_dependence',
        'test_critical_velocity_temperature_scaling',
        'test_mdiz_thickness_increases_with_velocity',
        'test_low_temperature_lubrication',
        'test_physical_limits'
    ]

    passed = 0
    failed = 0

    for test_name in tests:
        try:
            test_suite.setup_method()
            getattr(test_suite, test_name)()
            print(f"✓ {test_name}")
            passed += 1
        except AssertionError as e:
            print(f"✗ {test_name}: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test_name}: {e}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed")

    if failed == 0:
        print("All tests passed!")
    else:
        print(f"{failed} test(s) failed")
        sys.exit(1)
