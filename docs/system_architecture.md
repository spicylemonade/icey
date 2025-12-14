# Ice Interfacial Friction Simulation Framework - System Architecture

**Version:** 1.0.0
**Date:** 2025-12-14
**Status:** Design Phase

## Executive Summary

This document defines the computational architecture for simulating ice interfacial friction at the molecular scale. The framework integrates molecular dynamics (MD) simulations with electrostatic field calculations, structural analysis, and friction coefficient computation to investigate the relationship between ice surface states and tribological properties.

---

## 1. System Overview

### 1.1 Purpose

The framework simulates ice-surface contact at the molecular level to:
- Model interfacial friction between ice and various substrate materials
- Calculate electrostatic interactions and dipole effects at the interface
- Detect liquid-like layer formation through structural order parameters
- Compute friction coefficients across varying shear rates and temperatures
- Analyze displacement-shear rate dependencies

### 1.2 Key Design Principles

- **Modularity**: Independent components with well-defined interfaces
- **Scalability**: Support for systems ranging from 10³ to 10⁷ atoms
- **Extensibility**: Plugin architecture for new interaction potentials and analysis methods
- **Reproducibility**: Deterministic simulations with version-controlled parameters
- **Performance**: Parallel computing support (CPU/GPU) for large-scale simulations

---

## 2. System Architecture

### 2.1 High-Level Architecture (C4 Context)

```
┌─────────────────────────────────────────────────────────────────┐
│                  Ice Friction Simulation Framework               │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   MD Engine  │→│  Electrostatic│→│   Structural  │          │
│  │   Component  │  │    Component  │  │    Analysis   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         ↓                  ↓                  ↓                   │
│  ┌──────────────────────────────────────────────────┐          │
│  │         Friction Coefficient Calculator          │          │
│  └──────────────────────────────────────────────────┘          │
│         ↓                                                        │
│  ┌──────────────────────────────────────────────────┐          │
│  │         Data Analysis & Visualization            │          │
│  └──────────────────────────────────────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
         ↑                                      ↓
    [Input Files]                        [Output Data]
```

### 2.2 Component Architecture (C4 Container)

```
┌────────────────────────────────────────────────────────────────┐
│                     Core Simulation Layer                       │
├────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────┐           ┌──────────────────┐           │
│  │  System Builder │           │  Force Field     │           │
│  │  - Ice lattice  │──────────→│  - TIP4P/Ice     │           │
│  │  - Substrate    │           │  - LJ potentials │           │
│  │  - Boundaries   │           │  - Custom forces │           │
│  └─────────────────┘           └──────────────────┘           │
│          ↓                              ↓                       │
│  ┌─────────────────────────────────────────────────┐          │
│  │         MD Integrator (Velocity Verlet)         │          │
│  │  - Time stepping                                │          │
│  │  - Thermostat (Nosé-Hoover/Langevin)          │          │
│  │  - Barostat (optional)                         │          │
│  └─────────────────────────────────────────────────┘          │
│          ↓                                                      │
│  ┌─────────────────────────────────────────────────┐          │
│  │         Neighbor List Manager                   │          │
│  │  - Cell-linked lists                           │          │
│  │  - Verlet lists                                │          │
│  └─────────────────────────────────────────────────┘          │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│                  Electrostatics Layer                           │
├────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────┐    ┌──────────────────┐                  │
│  │  Dipole Manager │    │  Ewald Summation │                  │
│  │  - Orientation  │───→│  - PME/PPPM      │                  │
│  │  - Magnitude    │    │  - k-space       │                  │
│  └─────────────────┘    └──────────────────┘                  │
│          ↓                       ↓                              │
│  ┌─────────────────────────────────────────────────┐          │
│  │      Electric Field Calculator                  │          │
│  │  - Local field intensity                       │          │
│  │  - Field gradients                             │          │
│  │  - Polarization effects                        │          │
│  └─────────────────────────────────────────────────┘          │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│                  Analysis Layer                                 │
├────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐                   │
│  │ Order Parameter  │  │ Friction Force   │                   │
│  │ Calculator       │  │ Analyzer         │                   │
│  │ - Tetrahedral Q4 │  │ - Lateral forces │                   │
│  │ - Hexagonal P6   │  │ - Normal forces  │                   │
│  │ - Density profile│  │ - Stick-slip     │                   │
│  └──────────────────┘  └──────────────────┘                   │
│          ↓                       ↓                              │
│  ┌─────────────────────────────────────────────────┐          │
│  │      Data Aggregation & Statistical Analysis    │          │
│  │  - Time averaging                               │          │
│  │  - Error estimation (block averaging)          │          │
│  │  - Correlation functions                       │          │
│  └─────────────────────────────────────────────────┘          │
└────────────────────────────────────────────────────────────────┘
```

---

## 3. Component Specifications

### 3.1 Molecular Dynamics Simulation Engine

#### 3.1.1 System Initialization

**Purpose**: Construct initial atomic configurations for ice-substrate systems.

**Key Functions**:
- `build_ice_lattice(crystal_type, dimensions, temperature)`: Generate ice crystal structures (Ih, Ic, etc.)
- `create_substrate(material, surface_orientation, dimensions)`: Build substrate atomic structure
- `apply_boundary_conditions(type, dimensions)`: Set periodic/fixed/shrink-wrapped boundaries
- `solvate_interface(water_molecules, temperature)`: Add liquid water layer if needed

**Data Structures**:
```python
class Atom:
    position: Vector3D       # Cartesian coordinates (Å)
    velocity: Vector3D       # Velocity components (Å/fs)
    force: Vector3D          # Force components (kcal/mol/Å)
    atom_type: int           # Atom type identifier
    charge: float            # Partial charge (e)
    mass: float              # Atomic mass (g/mol)

class System:
    atoms: List[Atom]
    box_dimensions: Vector3D
    boundary_conditions: BoundaryType
    temperature: float
    timestep: float
```

**Architecture Decision Record (ADR-001)**:
- **Decision**: Use explicit atom representation over coarse-grained models
- **Rationale**: Molecular-level detail required for accurate dipole interactions and liquid-like layer detection
- **Trade-offs**: Higher computational cost but necessary physical accuracy

#### 3.1.2 Force Field Implementation

**Water Model**: TIP4P/Ice (optimized for ice properties)
- 4-site rigid model with virtual site for electrostatics
- Parameters: q_O = 0, q_H = +0.5897e, q_M = -1.1794e
- LJ parameters: σ_OO = 3.1668 Å, ε_OO = 0.21084 kcal/mol
- Geometry: r_OH = 0.9572 Å, θ_HOH = 104.52°, r_OM = 0.1577 Å

**Substrate Interactions**:
- Lennard-Jones 12-6 potential for non-bonded interactions
- Custom harmonic bonds for substrate structure
- Lorentz-Berthelot mixing rules for cross-interactions

**Force Calculation Pipeline**:
```
1. Update neighbor lists (every N steps)
2. Calculate bonded forces (bonds, angles, dihedrals)
3. Calculate non-bonded short-range forces (LJ)
4. Calculate long-range electrostatics (Ewald/PME)
5. Apply external forces (shear, confinement)
6. Accumulate total force per atom
```

**Performance Optimization**:
- Neighbor list cutoff: 12 Å with skin distance 2 Å
- PME grid spacing: ~1 Å for accuracy
- Force computation vectorization (SIMD)
- GPU acceleration for force kernels

#### 3.1.3 Integration Scheme

**Algorithm**: Velocity Verlet (2nd order symplectic)

```python
def velocity_verlet_step(dt):
    # Half-step velocity update
    for atom in system.atoms:
        atom.velocity += 0.5 * dt * atom.force / atom.mass

    # Full-step position update
    for atom in system.atoms:
        atom.position += dt * atom.velocity

    # Force recalculation
    compute_forces()

    # Half-step velocity update
    for atom in system.atoms:
        atom.velocity += 0.5 * dt * atom.force / atom.mass
```

**Timestep**: 1.0 fs (balance between accuracy and performance)

**Thermostat**: Nosé-Hoover chain (NHC) for canonical ensemble
- Chain length: 3 for better ergodicity
- Coupling constant: τ_T = 100 fs
- Applied to bulk ice region only (leave interface unconstrained)

**Shear Application**:
- Fix bottom substrate layer
- Apply constant velocity to top ice layer (sliding geometry)
- Or apply constant shear rate γ̇ = v/h across interface

---

### 3.2 Electrostatic Component

#### 3.2.1 Dipole Interaction Models

**Water Molecule Dipole**:
```python
class WaterDipole:
    def __init__(self, O_pos, H1_pos, H2_pos, M_pos):
        self.center = O_pos  # Oxygen as reference
        self.moment = self.calculate_dipole_moment(H1_pos, H2_pos, M_pos)
        self.orientation = self.moment / np.linalg.norm(self.moment)

    def calculate_dipole_moment(self, H1, H2, M):
        # Dipole moment vector (Debye)
        q_H = 0.5897  # e
        q_M = -1.1794  # e
        moment = q_H * (H1 - self.center) + q_H * (H2 - self.center) + \
                 q_M * (M - self.center)
        return moment * 4.8032  # Convert e·Å to Debye
```

**Dipole-Dipole Interaction Energy**:
```
U_dd(r) = (μ₁·μ₂)/r³ - 3(μ₁·r̂)(μ₂·r̂)/r³
```

**Dipole-Field Interaction**:
```
U_dE = -μ·E
F = ∇(μ·E)
τ = μ × E  (torque)
```

#### 3.2.2 Long-Range Electrostatics

**Method**: Particle-Mesh Ewald (PME)

**Algorithm Components**:
1. **Real-space sum** (r < r_cut):
   ```
   U_real = Σᵢⱼ qᵢqⱼ erfc(α·rᵢⱼ) / rᵢⱼ
   ```

2. **Reciprocal-space sum** (k-space):
   ```
   U_recip = (1/2πV) Σₖ |S(k)|² exp(-k²/4α²) / k²
   S(k) = Σᵢ qᵢ exp(ik·rᵢ)
   ```

3. **Self-energy correction**:
   ```
   U_self = -α/√π Σᵢ qᵢ²
   ```

**Parameters**:
- Ewald parameter α = 0.3 Å⁻¹
- Real-space cutoff: 12 Å
- FFT grid: 1 Å spacing (64×64×128 for typical system)
- Interpolation order: 4 (cubic spline)

**Implementation**:
```python
class PMECalculator:
    def __init__(self, box_size, alpha, grid_spacing, cutoff):
        self.alpha = alpha
        self.cutoff = cutoff
        self.grid = self.setup_fft_grid(box_size, grid_spacing)

    def compute_electrostatic_forces(self, atoms):
        # Real-space contribution
        forces_real = self.real_space_sum(atoms)

        # Reciprocal-space contribution
        charge_density = self.interpolate_charges_to_grid(atoms)
        potential_k = self.solve_poisson_fft(charge_density)
        forces_recip = self.interpolate_forces_from_grid(atoms, potential_k)

        # Combine
        return forces_real + forces_recip - self.self_energy_correction()
```

#### 3.2.3 Electric Field Calculation

**Local Electric Field**:
```python
def calculate_local_field(position, all_charges, all_positions):
    """Calculate electric field at given position"""
    E_field = np.zeros(3)

    for q, r in zip(all_charges, all_positions):
        r_vec = position - r
        r_mag = np.linalg.norm(r_vec)

        if r_mag > 0.1:  # Avoid singularity
            E_field += q * r_vec / r_mag**3

    # Convert to V/Å
    E_field *= 14.3996  # Conversion factor
    return E_field
```

**Field Gradient Tensor**:
```python
def calculate_field_gradient(position, charges, positions):
    """Calculate electric field gradient tensor"""
    gradient = np.zeros((3, 3))

    for q, r in zip(charges, positions):
        r_vec = position - r
        r_mag = np.linalg.norm(r_vec)

        if r_mag > 0.1:
            for i in range(3):
                for j in range(3):
                    gradient[i,j] += q * (3*r_vec[i]*r_vec[j]/r_mag**5 -
                                         (i==j)/r_mag**3)

    return gradient * 14.3996
```

**Interfacial Field Profile**:
- Sample electric field along surface normal (z-axis)
- Bin averaging: 0.5 Å bins
- Time averaging: over 10-100 ps windows
- Output: E(z) profile showing field variation across interface

---

### 3.3 Structural Analysis Component

#### 3.3.1 Order Parameter Definitions

**1. Tetrahedral Order Parameter (Q4)**

Measures local tetrahedral coordination (ideal for ice Ih):

```python
def calculate_q4(atom_idx, neighbors, positions):
    """
    Calculate tetrahedral order parameter
    Q4 = 1 - (3/8) Σᵢ Σⱼ>ᵢ (cos(ψᵢⱼ) + 1/3)²
    where ψᵢⱼ is angle between bonds i and j
    Perfect tetrahedral: Q4 = 1.0
    Liquid-like: Q4 ≈ 0.5-0.7
    """
    if len(neighbors) < 4:
        return 0.0

    center = positions[atom_idx]
    vectors = [positions[n] - center for n in neighbors[:4]]

    # Normalize vectors
    vectors = [v / np.linalg.norm(v) for v in vectors]

    # Calculate all pairwise angles
    sum_term = 0.0
    for i in range(4):
        for j in range(i+1, 4):
            cos_angle = np.dot(vectors[i], vectors[j])
            sum_term += (cos_angle + 1.0/3.0)**2

    Q4 = 1.0 - (3.0/8.0) * sum_term
    return Q4
```

**2. Hexagonal Order Parameter (P6)**

Detects hexagonal ice structure (basal plane):

```python
def calculate_p6(atom_idx, neighbors, positions):
    """
    Calculate hexagonal order parameter
    P6 = |Σⱼ exp(6iθⱼ)| / N
    where θⱼ is angle in xy-plane
    Perfect hexagonal: P6 = 1.0
    Disordered: P6 ≈ 0
    """
    center = positions[atom_idx][:2]  # xy projection

    angles = []
    for n in neighbors:
        vec = positions[n][:2] - center
        theta = np.arctan2(vec[1], vec[0])
        angles.append(theta)

    # Calculate P6
    complex_sum = np.sum([np.exp(6j * theta) for theta in angles])
    P6 = np.abs(complex_sum) / len(neighbors)
    return P6
```

**3. Density Profile**

Layer-resolved density to identify liquid-like regions:

```python
def calculate_density_profile(positions, box_dims, n_bins=100):
    """
    Calculate density ρ(z) along surface normal
    Returns: z_bins, density_profile
    """
    z_coords = positions[:, 2]
    z_min, z_max = 0, box_dims[2]

    hist, bin_edges = np.histogram(z_coords, bins=n_bins,
                                    range=(z_min, z_max))

    # Convert to density (g/cm³)
    bin_width = (z_max - z_min) / n_bins
    volume = box_dims[0] * box_dims[1] * bin_width
    mass_water = 18.015  # g/mol
    density = (hist * mass_water) / (volume * 0.6022)  # Convert to g/cm³

    z_bins = (bin_edges[:-1] + bin_edges[1:]) / 2
    return z_bins, density
```

**4. Coordination Number**

Average number of neighbors within cutoff:

```python
def calculate_coordination_number(positions, cutoff=3.5):
    """
    Calculate coordination number using distance cutoff
    Ice: ~4 (tetrahedral)
    Liquid: ~4.5-5.0
    """
    from scipy.spatial import distance_matrix

    dist_matrix = distance_matrix(positions, positions)
    coordination = np.sum((dist_matrix > 0) & (dist_matrix < cutoff), axis=1)
    return coordination
```

#### 3.3.2 Liquid-Like Layer Detection

**Multi-Parameter Classification**:

```python
class LiquidLayerDetector:
    def __init__(self, q4_threshold=0.65, p6_threshold=0.4,
                 density_threshold=0.85):
        self.q4_thresh = q4_threshold
        self.p6_thresh = p6_threshold
        self.density_thresh = density_threshold  # Relative to bulk ice

    def classify_atom(self, atom_idx, q4, p6, local_density):
        """
        Classify atom as ice-like or liquid-like
        Returns: 'ice', 'liquid', or 'interface'
        """
        ice_score = 0

        # Tetrahedral order check
        if q4 > self.q4_thresh:
            ice_score += 1

        # Hexagonal order check
        if p6 > self.p6_thresh:
            ice_score += 1

        # Density check
        if local_density > self.density_thresh:
            ice_score += 1

        if ice_score >= 2:
            return 'ice'
        elif ice_score == 0:
            return 'liquid'
        else:
            return 'interface'

    def detect_liquid_layer_thickness(self, z_positions, classifications):
        """
        Estimate thickness of liquid-like layer at interface
        """
        liquid_atoms = z_positions[classifications == 'liquid']
        if len(liquid_atoms) == 0:
            return 0.0

        z_min = np.min(liquid_atoms)
        z_max = np.max(liquid_atoms)
        return z_max - z_min
```

**Temporal Averaging**:
```python
def time_averaged_order_parameters(trajectory, n_frames=100):
    """
    Calculate time-averaged order parameters
    trajectory: list of (positions, box) for each frame
    """
    q4_avg = []
    p6_avg = []

    for frame in trajectory[-n_frames:]:
        positions = frame[0]
        q4_values = [calculate_q4(i, neighbors, positions)
                     for i in range(len(positions))]
        p6_values = [calculate_p6(i, neighbors, positions)
                     for i in range(len(positions))]

        q4_avg.append(np.mean(q4_values))
        p6_avg.append(np.mean(p6_values))

    return np.mean(q4_avg), np.std(q4_avg), np.mean(p6_avg), np.std(p6_avg)
```

---

### 3.4 Friction Coefficient Calculation

#### 3.4.1 Friction Force Measurement

**Direct Force Method**:

```python
class FrictionForceAnalyzer:
    def __init__(self, interface_atoms, substrate_atoms):
        self.interface_atoms = interface_atoms
        self.substrate_atoms = substrate_atoms
        self.friction_force_history = []

    def calculate_lateral_force(self, forces):
        """
        Calculate total lateral (friction) force on interface
        F_friction = Σᵢ Fₓᵢ (for x-direction sliding)
        """
        interface_forces = forces[self.interface_atoms]
        F_lateral = np.sum(interface_forces[:, 0])  # x-component
        return F_lateral

    def calculate_normal_force(self, forces):
        """
        Calculate total normal force (load)
        F_normal = Σᵢ Fᵣᵢ (z-component)
        """
        interface_forces = forces[self.interface_atoms]
        F_normal = np.sum(np.abs(interface_forces[:, 2]))
        return F_normal

    def measure_friction_force(self, forces, time):
        """
        Measure friction force at current timestep
        """
        F_friction = self.calculate_lateral_force(forces)
        F_normal = self.calculate_normal_force(forces)

        self.friction_force_history.append({
            'time': time,
            'F_friction': F_friction,
            'F_normal': F_normal
        })

        return F_friction, F_normal
```

**Stick-Slip Detection**:
```python
def detect_stick_slip_events(force_history, threshold=0.1):
    """
    Identify stick-slip transitions from force oscillations
    threshold: relative force change for event detection
    """
    forces = np.array([f['F_friction'] for f in force_history])

    # Calculate force gradient
    dF_dt = np.gradient(forces)

    # Detect sudden drops (slip events)
    mean_gradient = np.mean(np.abs(dF_dt))
    slip_events = np.where(dF_dt < -threshold * mean_gradient)[0]

    return slip_events
```

#### 3.4.2 Friction Coefficient Computation

**Amontons-Coulomb Law**:
```
μ = F_friction / F_normal
```

**Implementation**:
```python
def calculate_friction_coefficient(force_history, equilibration_time=10.0):
    """
    Calculate time-averaged friction coefficient
    Exclude initial equilibration period
    """
    # Filter equilibrated data
    equilibrated = [f for f in force_history if f['time'] > equilibration_time]

    if len(equilibrated) == 0:
        return None, None

    # Extract forces
    F_friction = np.array([f['F_friction'] for f in equilibrated])
    F_normal = np.array([f['F_normal'] for f in equilibrated])

    # Time-averaged values
    F_friction_avg = np.mean(F_friction)
    F_normal_avg = np.mean(F_normal)

    # Friction coefficient
    mu = F_friction_avg / F_normal_avg

    # Error estimation (block averaging)
    mu_error = block_average_error(F_friction / F_normal)

    return mu, mu_error
```

**Block Averaging for Error Estimation**:
```python
def block_average_error(data, n_blocks=5):
    """
    Estimate statistical error using block averaging
    Accounts for temporal correlations
    """
    block_size = len(data) // n_blocks
    block_averages = []

    for i in range(n_blocks):
        block = data[i*block_size:(i+1)*block_size]
        block_averages.append(np.mean(block))

    # Standard error of block averages
    sem = np.std(block_averages) / np.sqrt(n_blocks)
    return sem
```

#### 3.4.3 Shear Rate Dependence

**Velocity-Dependent Friction**:

```python
class ShearRateAnalyzer:
    def __init__(self, shear_rates):
        self.shear_rates = shear_rates  # List of γ̇ values (s⁻¹)
        self.results = []

    def run_shear_rate_series(self, system, simulation_time=100.0):
        """
        Run simulations at different shear rates
        """
        for gamma_dot in self.shear_rates:
            # Set sliding velocity
            v_slide = gamma_dot * system.interface_height

            # Run simulation
            friction_forces = run_md_simulation(
                system,
                sliding_velocity=v_slide,
                duration=simulation_time
            )

            # Calculate friction coefficient
            mu, mu_err = calculate_friction_coefficient(friction_forces)

            # Store results
            self.results.append({
                'shear_rate': gamma_dot,
                'velocity': v_slide,
                'friction_coeff': mu,
                'error': mu_err
            })

    def fit_velocity_dependence(self):
        """
        Fit friction vs velocity relationship
        Common models:
        - Linear: μ = μ₀ + β·v
        - Logarithmic: μ = μ₀ + α·log(v)
        - Rate-state: μ = μ₀ + (μₛ - μ₀)·exp(-v/v*)
        """
        from scipy.optimize import curve_fit

        velocities = np.array([r['velocity'] for r in self.results])
        mu_values = np.array([r['friction_coeff'] for r in self.results])

        # Linear fit
        def linear_model(v, mu0, beta):
            return mu0 + beta * v

        popt, pcov = curve_fit(linear_model, velocities, mu_values)
        mu0, beta = popt

        return {
            'model': 'linear',
            'mu0': mu0,
            'beta': beta,
            'covariance': pcov
        }
```

**Temperature Dependence**:
```python
def analyze_temperature_dependence(temperatures, shear_rate):
    """
    Study friction coefficient as function of temperature
    Reveals liquid-like layer formation threshold
    """
    results = []

    for T in temperatures:
        # Run simulation at temperature T
        system = initialize_system(temperature=T)
        friction_forces = run_md_simulation(system, shear_rate=shear_rate)

        mu, mu_err = calculate_friction_coefficient(friction_forces)

        # Also measure liquid layer thickness
        liquid_thickness = detect_liquid_layer_thickness(system)

        results.append({
            'temperature': T,
            'friction_coeff': mu,
            'error': mu_err,
            'liquid_thickness': liquid_thickness
        })

    return results
```

---

### 3.5 Data Analysis Pipeline

#### 3.5.1 Displacement Analysis

**Center-of-Mass Displacement**:

```python
def calculate_displacement(trajectory, reference_frame=0):
    """
    Calculate displacement of sliding layer over time
    trajectory: list of positions for each frame
    """
    ref_com = np.mean(trajectory[reference_frame], axis=0)

    displacements = []
    for frame in trajectory:
        current_com = np.mean(frame, axis=0)
        displacement = current_com - ref_com
        displacements.append(displacement)

    return np.array(displacements)
```

**Mean Squared Displacement (MSD)**:
```python
def calculate_msd(positions, max_lag=1000):
    """
    Calculate mean squared displacement
    MSD(τ) = ⟨|r(t+τ) - r(t)|²⟩
    """
    n_frames = len(positions)
    msd = []

    for lag in range(1, min(max_lag, n_frames)):
        displacements = positions[lag:] - positions[:-lag]
        msd_value = np.mean(np.sum(displacements**2, axis=1))
        msd.append(msd_value)

    return np.array(msd)
```

**Velocity Autocorrelation**:
```python
def velocity_autocorrelation(velocities, max_lag=500):
    """
    Calculate velocity autocorrelation function
    VACF(τ) = ⟨v(t)·v(t+τ)⟩
    """
    n_frames = len(velocities)
    vacf = []

    for lag in range(max_lag):
        if lag >= n_frames:
            break

        v1 = velocities[:-lag if lag > 0 else None]
        v2 = velocities[lag:]

        correlation = np.mean(np.sum(v1 * v2, axis=1))
        vacf.append(correlation)

    return np.array(vacf)
```

#### 3.5.2 Displacement vs Shear Rate Analysis

**Data Collection**:
```python
class DisplacementAnalyzer:
    def __init__(self):
        self.displacement_data = {}

    def analyze_displacement_vs_shear(self, shear_rates, trajectories):
        """
        Analyze displacement behavior at different shear rates
        """
        for gamma_dot, traj in zip(shear_rates, trajectories):
            # Calculate displacement
            displacement = self.calculate_displacement(traj)

            # Extract x-component (sliding direction)
            x_displacement = displacement[:, 0]

            # Calculate effective velocity
            times = np.arange(len(x_displacement)) * timestep
            v_eff = np.gradient(x_displacement, times)

            self.displacement_data[gamma_dot] = {
                'displacement': x_displacement,
                'velocity': v_eff,
                'time': times
            }

    def fit_displacement_curves(self):
        """
        Fit displacement vs time curves
        Models:
        - Linear sliding: x(t) = v·t
        - Stick-slip: x(t) = v·t + A·sin(ωt)
        - Creep: x(t) = v·t + A·(1 - exp(-t/τ))
        """
        results = {}

        for gamma_dot, data in self.displacement_data.items():
            x = data['displacement']
            t = data['time']

            # Linear fit
            from scipy.optimize import curve_fit

            def linear(t, v):
                return v * t

            popt, _ = curve_fit(linear, t, x)
            v_fitted = popt[0]

            # Calculate residuals for stick-slip detection
            residuals = x - linear(t, v_fitted)

            results[gamma_dot] = {
                'velocity': v_fitted,
                'residuals': residuals,
                'rms_deviation': np.sqrt(np.mean(residuals**2))
            }

        return results
```

**Rheological Analysis**:
```python
def calculate_effective_viscosity(shear_stress, shear_rate):
    """
    Calculate effective viscosity from friction data
    η_eff = σ / γ̇
    where σ = F_friction / A (shear stress)
    """
    eta_eff = shear_stress / shear_rate
    return eta_eff

def analyze_shear_thinning(shear_rates, viscosities):
    """
    Detect shear-thinning behavior
    Power-law model: η = K·γ̇^(n-1)
    """
    from scipy.optimize import curve_fit

    def power_law(gamma_dot, K, n):
        return K * gamma_dot**(n - 1)

    popt, pcov = curve_fit(power_law, shear_rates, viscosities)
    K, n = popt

    if n < 1:
        behavior = "shear-thinning"
    elif n > 1:
        behavior = "shear-thickening"
    else:
        behavior = "Newtonian"

    return {
        'consistency': K,
        'flow_index': n,
        'behavior': behavior
    }
```

#### 3.5.3 Statistical Analysis

**Correlation Analysis**:
```python
def correlate_friction_with_structure(friction_coeffs, order_parameters):
    """
    Analyze correlation between friction and structural order
    """
    from scipy.stats import pearsonr, spearmanr

    # Pearson correlation (linear)
    r_pearson, p_pearson = pearsonr(friction_coeffs, order_parameters)

    # Spearman correlation (monotonic)
    r_spearman, p_spearman = spearmanr(friction_coeffs, order_parameters)

    return {
        'pearson_r': r_pearson,
        'pearson_p': p_pearson,
        'spearman_r': r_spearman,
        'spearman_p': p_spearman
    }
```

**Bootstrap Error Estimation**:
```python
def bootstrap_confidence_interval(data, statistic_func, n_bootstrap=1000,
                                   confidence=0.95):
    """
    Calculate confidence intervals using bootstrap resampling
    """
    bootstrap_stats = []
    n_samples = len(data)

    for _ in range(n_bootstrap):
        # Resample with replacement
        resampled = np.random.choice(data, size=n_samples, replace=True)
        stat = statistic_func(resampled)
        bootstrap_stats.append(stat)

    # Calculate percentiles
    alpha = 1 - confidence
    lower = np.percentile(bootstrap_stats, 100 * alpha/2)
    upper = np.percentile(bootstrap_stats, 100 * (1 - alpha/2))

    return lower, upper
```

---

## 4. Data Flow Architecture

### 4.1 Simulation Workflow

```
┌────────────────────────────────────────────────────────────┐
│                    INITIALIZATION PHASE                     │
├────────────────────────────────────────────────────────────┤
│                                                              │
│  Input Files                                                │
│  ├─ system_config.yaml    (box size, temperature, etc.)    │
│  ├─ force_field.xml       (TIP4P/Ice parameters)           │
│  └─ substrate.pdb         (substrate atomic structure)      │
│                 ↓                                            │
│  System Builder                                             │
│  ├─ Generate ice lattice                                   │
│  ├─ Place substrate                                         │
│  ├─ Set boundary conditions                                │
│  └─ Assign initial velocities                              │
│                 ↓                                            │
│  Output: initial_structure.pdb                             │
│                                                              │
└────────────────────────────────────────────────────────────┘
                        ↓
┌────────────────────────────────────────────────────────────┐
│                  EQUILIBRATION PHASE                        │
├────────────────────────────────────────────────────────────┤
│                                                              │
│  MD Simulation (NVT ensemble, 50-100 ps)                   │
│  ├─ Thermostat: Nosé-Hoover                               │
│  ├─ No shear applied                                        │
│  └─ Monitor: temperature, energy, density                  │
│                 ↓                                            │
│  Equilibrium Check                                          │
│  ├─ Temperature fluctuations < 2%                          │
│  ├─ Energy drift < 0.1%                                    │
│  └─ Structural stability (Q4, density)                     │
│                 ↓                                            │
│  Output: equilibrated_structure.pdb                        │
│                                                              │
└────────────────────────────────────────────────────────────┘
                        ↓
┌────────────────────────────────────────────────────────────┐
│                    PRODUCTION PHASE                         │
├────────────────────────────────────────────────────────────┤
│                                                              │
│  MD Simulation (NVT, 100-500 ps)                           │
│  ├─ Apply shear (constant velocity or rate)                │
│  ├─ Thermostat on bulk ice only                           │
│  └─ Save trajectory every 100 steps (0.1 ps)               │
│                 ↓                                            │
│  Concurrent Analysis Streams                                │
│  ├─────────────────┬──────────────┬──────────────┐        │
│  ↓                 ↓              ↓              ↓         │
│  Force            Electrostatics  Structure    Trajectory  │
│  Calculation      Analysis        Analysis     Recording   │
│  ├─ F_friction    ├─ Dipoles      ├─ Q4        ├─ Coords  │
│  ├─ F_normal      ├─ E-field      ├─ P6        ├─ Veloc.  │
│  └─ μ(t)          └─ Potential    └─ Density   └─ Forces  │
│                 ↓                                            │
│  Outputs:                                                   │
│  ├─ friction_forces.dat                                    │
│  ├─ order_parameters.dat                                   │
│  ├─ electric_field_profile.dat                             │
│  └─ trajectory.dcd                                          │
│                                                              │
└────────────────────────────────────────────────────────────┘
                        ↓
┌────────────────────────────────────────────────────────────┐
│                   POST-PROCESSING PHASE                     │
├────────────────────────────────────────────────────────────┤
│                                                              │
│  Data Aggregation                                           │
│  ├─ Time averaging                                          │
│  ├─ Statistical analysis                                   │
│  └─ Error estimation                                        │
│                 ↓                                            │
│  Analysis Modules                                           │
│  ├─ Displacement vs shear rate                             │
│  ├─ Friction coefficient calculation                       │
│  ├─ Liquid layer detection                                 │
│  └─ Structure-friction correlation                         │
│                 ↓                                            │
│  Visualization                                              │
│  ├─ Friction vs velocity plots                             │
│  ├─ Order parameter profiles                               │
│  ├─ Electric field maps                                    │
│  └─ Trajectory rendering                                   │
│                 ↓                                            │
│  Final Outputs:                                             │
│  ├─ results_summary.json                                   │
│  ├─ figures/ (PNG/PDF plots)                               │
│  └─ analysis_report.md                                      │
│                                                              │
└────────────────────────────────────────────────────────────┘
```

### 4.2 Data File Formats

**Trajectory Format** (DCD/XTC):
- Binary format for efficient storage
- Contains: positions, velocities (optional), forces (optional)
- Frame interval: 100-1000 timesteps

**Analysis Data Format** (HDF5):
```python
# HDF5 structure
simulation_results.h5
├── /metadata
│   ├── temperature
│   ├── timestep
│   ├── n_atoms
│   └── simulation_time
├── /forces
│   ├── friction_force [time_series]
│   ├── normal_force [time_series]
│   └── friction_coefficient [scalar]
├── /structure
│   ├── q4_values [n_atoms × n_frames]
│   ├── p6_values [n_atoms × n_frames]
│   ├── density_profile [n_bins × n_frames]
│   └── liquid_layer_thickness [time_series]
├── /electrostatics
│   ├── dipole_moments [n_molecules × n_frames × 3]
│   ├── electric_field_profile [n_bins × 3]
│   └── field_intensity [n_bins]
└── /trajectory
    ├── positions [n_atoms × n_frames × 3]
    ├── velocities [n_atoms × n_frames × 3]
    └── box_dimensions [n_frames × 3]
```

**Configuration Format** (YAML):
```yaml
system:
  ice_crystal: Ih
  dimensions: [50, 50, 100]  # Å
  temperature: 263.15  # K
  substrate:
    material: graphene
    surface: [0, 0, 1]

simulation:
  timestep: 1.0  # fs
  equilibration_steps: 100000
  production_steps: 500000
  output_frequency: 100

forces:
  water_model: TIP4P/Ice
  cutoff: 12.0  # Å
  pme_grid_spacing: 1.0  # Å
  ewald_alpha: 0.3  # Å⁻¹

shear:
  type: constant_velocity
  velocities: [0.1, 0.5, 1.0, 5.0, 10.0]  # Å/ps
  direction: [1, 0, 0]

analysis:
  order_parameters: [Q4, P6]
  q4_threshold: 0.65
  p6_threshold: 0.4
  density_bins: 100
  electric_field_bins: 50
```

---

## 5. Architecture Decision Records (ADRs)

### ADR-001: Explicit Atomistic Model vs Coarse-Grained

**Context**: Need to capture molecular-level phenomena at ice interface

**Decision**: Use explicit atomistic representation with TIP4P/Ice water model

**Rationale**:
- Liquid-like layer formation requires molecular detail
- Dipole interactions need explicit charge distribution
- Hydrogen bonding networks critical for ice structure
- TIP4P/Ice proven accurate for ice properties (melting point, density)

**Consequences**:
- Positive: Accurate electrostatics and structure
- Negative: Limited to ~100 ns timescales, expensive computation
- Mitigation: GPU acceleration, efficient algorithms (PME, neighbor lists)

**Alternatives Considered**:
- United-atom models: Insufficient for hydrogen bonding
- Coarse-grained: Cannot capture liquid-like layer
- Continuum models: No molecular detail

---

### ADR-002: PME for Long-Range Electrostatics

**Context**: Need efficient and accurate electrostatic calculations

**Decision**: Implement Particle-Mesh Ewald (PME) method

**Rationale**:
- O(N log N) scaling vs O(N²) for direct summation
- High accuracy with proper parameters (α, grid spacing)
- Well-established in MD community (GROMACS, LAMMPS)
- Efficient GPU implementations available

**Consequences**:
- Positive: Scalable to large systems (>100k atoms)
- Negative: Added complexity, FFT library dependency
- Mitigation: Use established libraries (FFTW, cuFFT)

**Parameters**:
- Ewald α = 0.3 Å⁻¹ (balance real/reciprocal work)
- Grid spacing = 1.0 Å (>0.01 kcal/mol accuracy)
- Interpolation order = 4 (cubic spline)

---

### ADR-003: Multi-Parameter Structure Analysis

**Context**: Single order parameter insufficient for liquid detection

**Decision**: Use ensemble of Q4, P6, density, coordination number

**Rationale**:
- Q4 captures tetrahedral order (bulk ice)
- P6 detects hexagonal symmetry (basal plane)
- Density profile locates interface position
- Coordination number identifies melting
- Ensemble approach more robust than single metric

**Consequences**:
- Positive: Reliable liquid-like layer detection
- Negative: More computation, parameter tuning
- Mitigation: Optimize neighbor search, cache results

**Classification Rule**:
- Ice: Q4 > 0.65 AND P6 > 0.4 AND ρ_rel > 0.85
- Liquid: Q4 < 0.6 AND P6 < 0.3 AND ρ_rel < 0.75
- Interface: Otherwise

---

### ADR-004: Velocity Verlet Integration Scheme

**Context**: Need stable, accurate time integration

**Decision**: Use Velocity Verlet algorithm with 1.0 fs timestep

**Rationale**:
- Symplectic (energy-conserving for Hamiltonian systems)
- Time-reversible (important for equilibrium)
- Second-order accurate in positions and velocities
- Same force evaluation cost as basic Verlet

**Consequences**:
- Positive: Stable long simulations, good energy conservation
- Negative: Timestep limited by fastest motion (O-H bonds)
- Mitigation: Constrain bonds (SHAKE/RATTLE) to enable 2 fs

**Alternatives Considered**:
- Leapfrog: Velocities off-grid (inconvenient for thermostats)
- Runge-Kutta: Higher order but not symplectic
- Multiple timestep: Complex, marginal benefit for our system

---

### ADR-005: HDF5 for Analysis Data Storage

**Context**: Need efficient storage for large multidimensional datasets

**Decision**: Use HDF5 format for analysis outputs

**Rationale**:
- Hierarchical structure for organized data
- Compression support (gzip, lzf)
- Fast random access to subsets
- Language-agnostic (Python, C++, Julia)
- Metadata embedding

**Consequences**:
- Positive: 5-10× smaller files, fast I/O
- Negative: Binary format (not human-readable)
- Mitigation: Provide JSON metadata sidecar file

**File Size Estimates**:
- Trajectory (10⁵ atoms, 10⁴ frames): ~40 GB (uncompressed)
- With compression: ~8 GB
- Analysis data: ~500 MB

---

## 6. Performance Considerations

### 6.1 Computational Complexity

**Per-Timestep Operations**:

| Component | Complexity | Cost (ms/step) |
|-----------|-----------|---------------|
| Neighbor list | O(N) | 0.1 |
| Bonded forces | O(N) | 0.2 |
| LJ forces | O(N·n_neigh) | 5.0 |
| PME real-space | O(N·n_neigh) | 3.0 |
| PME k-space | O(N log N) | 2.0 |
| Integration | O(N) | 0.3 |
| Thermostat | O(N) | 0.1 |
| **Total** | **O(N log N)** | **~10.7** |

*For system with N=50,000 atoms, 50 neighbors/atom, CPU*

### 6.2 Scalability

**Weak Scaling** (constant atoms/processor):
- Target: 80% efficiency on 1-64 nodes
- Bottleneck: PME global communication
- Mitigation: Slab decomposition for PME

**Strong Scaling** (fixed problem size):
- Target: 60% efficiency on 1-32 nodes
- Bottleneck: Load imbalance at high core counts
- Mitigation: Dynamic load balancing

### 6.3 GPU Acceleration

**GPU-Suitable Operations**:
- Force calculations (10-20× speedup)
- PME FFT (5-10× speedup)
- Order parameter calculations (5× speedup)

**Expected Performance**:
- CPU-only: ~10 ns/day (48 cores)
- Single GPU: ~100 ns/day (NVIDIA A100)
- Multi-GPU: ~500 ns/day (4× A100)

### 6.4 Memory Requirements

**Per-Atom Data**:
- Positions: 24 bytes (3× double)
- Velocities: 24 bytes
- Forces: 24 bytes
- Charges: 8 bytes
- Types: 4 bytes
- **Total**: ~84 bytes/atom

**System Memory** (N=50,000 atoms):
- Atom data: 4.2 MB
- Neighbor lists: ~50 MB
- PME grid: ~16 MB
- Trajectory buffer: ~200 MB
- **Total**: ~270 MB (minimal)

**Trajectory Storage**:
- 10⁵ atoms, 10⁴ frames, positions only: 24 GB
- With compression (HDF5): ~5 GB
- Recommendation: Store every 100-1000 frames

---

## 7. Implementation Roadmap

### Phase 1: Core MD Engine (Weeks 1-3)
- [ ] System builder (ice lattice, substrate)
- [ ] Force field implementation (TIP4P/Ice, LJ)
- [ ] Velocity Verlet integrator
- [ ] Neighbor list management
- [ ] Basic PME implementation
- [ ] Unit tests for each component

### Phase 2: Electrostatics & Thermostats (Weeks 4-5)
- [ ] Full PME with FFT
- [ ] Dipole moment calculation
- [ ] Electric field calculator
- [ ] Nosé-Hoover thermostat
- [ ] Langevin thermostat
- [ ] Validation against reference data

### Phase 3: Structural Analysis (Weeks 6-7)
- [ ] Order parameter calculators (Q4, P6)
- [ ] Density profile analyzer
- [ ] Coordination number
- [ ] Liquid layer detector
- [ ] Visualization tools

### Phase 4: Friction Analysis (Weeks 8-9)
- [ ] Force measurement module
- [ ] Friction coefficient calculator
- [ ] Stick-slip detector
- [ ] Shear rate analyzer
- [ ] Displacement tracking

### Phase 5: Data Pipeline & Integration (Weeks 10-11)
- [ ] HDF5 I/O implementation
- [ ] Trajectory writer/reader
- [ ] Data aggregation tools
- [ ] Statistical analysis module
- [ ] Automated plotting scripts

### Phase 6: Optimization & Validation (Weeks 12-14)
- [ ] Performance profiling
- [ ] GPU acceleration (optional)
- [ ] Parallel scaling tests
- [ ] Validation simulations
- [ ] Documentation completion

### Phase 7: Scientific Applications (Weeks 15-16)
- [ ] Temperature-dependent friction study
- [ ] Shear rate dependence analysis
- [ ] Substrate comparison
- [ ] Liquid layer characterization
- [ ] Publication-ready results

---

## 8. Validation & Testing Strategy

### 8.1 Unit Tests

**Force Field Validation**:
- Test TIP4P/Ice against literature properties (density, energy)
- Verify LJ potential implementation (energy, forces)
- Check PME convergence with analytical solutions

**Integration Tests**:
- Energy conservation in NVE ensemble (< 0.01% drift)
- Temperature stability in NVT ensemble (< 2% fluctuation)
- Pressure control in NPT ensemble

**Structure Tests**:
- Ice Ih lattice stability at 250 K
- Melting point of TIP4P/Ice (272.2 K)
- Density profile matches bulk ice (0.92 g/cm³)

### 8.2 Benchmark Systems

**System 1: Bulk Ice**
- Pure ice Ih crystal (10,000 atoms)
- Verify: density, lattice parameters, Q4/P6 values
- Expected: ρ=0.92 g/cm³, Q4>0.9, P6>0.8

**System 2: Ice-Vacuum Interface**
- Ice slab with free surfaces
- Verify: liquid-like layer formation above -10°C
- Expected: 1-2 nm quasi-liquid layer

**System 3: Ice-Substrate Friction**
- Ice on graphene (simple, well-studied)
- Verify: friction coefficient vs literature
- Expected: μ ≈ 0.01-0.05 (low friction)

### 8.3 Physical Validation

**Thermodynamic Properties**:
- [ ] Heat capacity matches experiment
- [ ] Thermal expansion coefficient
- [ ] Dielectric constant

**Structural Properties**:
- [ ] Radial distribution function g(r)
- [ ] Angular distribution function
- [ ] Ice Ih crystal structure

**Dynamic Properties**:
- [ ] Self-diffusion coefficient (bulk water)
- [ ] Viscosity (shear rate → 0 limit)
- [ ] Relaxation times

---

## 9. Technology Stack

### 9.1 Core Dependencies

**Programming Languages**:
- C++17 (core simulation engine)
- Python 3.9+ (analysis, visualization)
- Optional: Julia 1.6+ (high-performance analysis)

**Libraries**:
- Linear algebra: Eigen (C++), NumPy (Python)
- FFT: FFTW3, cuFFT (GPU)
- I/O: HDF5, NetCDF
- Visualization: Matplotlib, PyVista, VMD
- Molecular graphics: PyMOL, Chimera
- Optimization: SciPy, Optuna

**Optional Frameworks**:
- Existing MD engines: LAMMPS, GROMACS, OpenMM
- Machine learning: PyTorch (for neural network potentials)
- Workflow: Snakemake, Prefect

### 9.2 Development Tools

- Version control: Git
- Build system: CMake
- Testing: Google Test (C++), pytest (Python)
- Documentation: Sphinx, Doxygen
- CI/CD: GitHub Actions
- Profiling: perf, nvprof, Intel VTune

### 9.3 Compute Infrastructure

**Minimum Requirements**:
- 16 CPU cores
- 32 GB RAM
- 500 GB storage

**Recommended**:
- 48-96 CPU cores
- 128 GB RAM
- 2-4 TB NVMe storage
- 1-2 GPUs (NVIDIA A100/H100)

**HPC Clusters**:
- Job scheduler: SLURM, PBS
- MPI: OpenMPI, Intel MPI
- Compiler: GCC 11+, Intel oneAPI

---

## 10. Risk Analysis & Mitigation

### 10.1 Technical Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| PME implementation bugs | Medium | High | Extensive validation, use FFTW |
| Poor parallel scaling | Medium | Medium | Profile early, optimize communication |
| Insufficient sampling | High | High | Run longer simulations, use replicas |
| GPU memory limits | Low | Medium | Stream data, use mixed precision |
| Numerical instability | Low | High | Validate energy conservation, tune parameters |

### 10.2 Scientific Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Force field inadequacy | Medium | High | Compare multiple models (TIP4P/Ice, TIP5P) |
| System size effects | High | Medium | Run size scaling studies |
| Time scale limitations | High | Medium | Use enhanced sampling if needed |
| Liquid layer detection ambiguity | Medium | Medium | Multiple order parameters, visual inspection |

### 10.3 Project Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Scope creep | High | Medium | Strict phase boundaries, MVP focus |
| Resource constraints | Medium | High | Cloud computing, HPC allocations |
| Timeline delays | Medium | Medium | Agile approach, weekly reviews |
| Knowledge gaps | Low | Medium | Literature review, expert consultation |

---

## 11. Future Extensions

### 11.1 Short-Term (6 months)

- **Machine learning potentials**: Train neural network forces for speedup
- **Adaptive shear**: Implement strain rate-dependent control
- **Multi-substrate**: Expand to metals, polymers, ceramics
- **Temperature gradients**: Non-uniform temperature fields

### 11.2 Medium-Term (1 year)

- **Quantum effects**: Path integral MD for nuclear quantum effects
- **Chemical reactions**: ReaxFF for bond breaking/formation
- **Multiscale coupling**: Link MD to continuum mechanics
- **Real-time visualization**: Interactive 3D trajectory viewer

### 11.3 Long-Term (2+ years)

- **Heterogeneous interfaces**: Mixed substrates, defects
- **Biological surfaces**: Ice-protein interactions
- **Atmospheric ice**: Cloud physics applications
- **Cryopreservation**: Ice formation in biological systems

---

## 12. Glossary

**Ewald Summation**: Method for calculating long-range electrostatic interactions in periodic systems by splitting into real-space and reciprocal-space contributions.

**Friction Coefficient (μ)**: Ratio of lateral (friction) force to normal (load) force, dimensionless.

**Hexagonal Order Parameter (P6)**: Measure of 6-fold symmetry in molecular arrangements, ranges 0-1.

**Liquid-Like Layer**: Thin disordered region at ice surface with reduced structural order, often precursor to melting.

**Particle-Mesh Ewald (PME)**: Fast O(N log N) algorithm for Ewald summation using FFT on interpolated charge grid.

**Shear Rate (γ̇)**: Velocity gradient perpendicular to flow direction, units s⁻¹.

**Stick-Slip**: Alternating static and kinetic friction behavior causing oscillating motion.

**Tetrahedral Order Parameter (Q4)**: Measure of tetrahedral coordination geometry, ranges 0-1, ideal tetrahedral = 1.

**TIP4P/Ice**: 4-site rigid water model optimized for ice properties (melting point, density).

**Velocity Verlet**: Time integration algorithm for MD that is symplectic and time-reversible.

---

## 13. References

### Key Papers

1. **TIP4P/Ice Water Model**:
   - Abascal, J. L. F., & Vega, C. (2005). *A general purpose model for the condensed phases of water: TIP4P/2005*. J. Chem. Phys., 123(23), 234505.

2. **Ice Friction Fundamentals**:
   - Rosenberg, R. (2005). *Why is ice slippery?*. Physics Today, 58(12), 50-55.
   - Weber, B., et al. (2018). *Molecular insight into the slipperiness of ice*. J. Phys. Chem. Lett., 9(11), 2838-2842.

3. **Order Parameters**:
   - Errington, J. R., & Debenedetti, P. G. (2001). *Relationship between structural order and the anomalies of liquid water*. Nature, 409(6818), 318-321.

4. **PME Algorithm**:
   - Essmann, U., et al. (1995). *A smooth particle mesh Ewald method*. J. Chem. Phys., 103(19), 8577-8593.

5. **MD Best Practices**:
   - Braun, E., et al. (2019). *Best practices for foundations in molecular simulations*. Living J. Comp. Mol. Sci., 1(1), 5957.

### Software Documentation

- LAMMPS: https://lammps.sandia.gov
- GROMACS: https://www.gromacs.org
- OpenMM: http://openmm.org
- MDAnalysis: https://www.mdanalysis.org

---

## Document History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2025-12-14 | System Architect | Initial architecture design |

---

**End of Document**
