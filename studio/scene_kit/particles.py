"""studio/scene_kit/particles.py: Environmental Physics & Weather Particle Systems.

Implements discrete particle physics and volumetric parameters for:
1. Mediterranean morning mist & sun-shaft scattering.
2. Parabolic roof rainwater drip & splash contact dynamics.
3. Airborne botanical pollen/dust turbulence.
Deterministic, seed-based, units in metres/seconds.
"""
import math
import random


class WeatherParticleSystem:
    """Deterministic, seed-controlled environmental particle generator."""

    def __init__(self, seed=42):
        self.seed = seed
        self.rng = random.Random(seed)

    def generate_roof_drip_particles(self, roof_span_x=45.0, roof_eaves_y=4.5,
                                     eave_z=3.6, drops_per_metre=16):
        """Generates falling rain drips along the twin 45x9m parabolic roof eaves."""
        drops = []
        count = int(roof_span_x * drops_per_metre)
        for i in range(count):
            x = (self.rng.random() - 0.5) * roof_span_x
            y = roof_eaves_y if self.rng.random() > 0.5 else -roof_eaves_y
            z = eave_z
            # Slight horizontal jitter due to wind
            vx = self.rng.uniform(-0.06, 0.06)
            vy = self.rng.uniform(-0.08, 0.08)
            vz = self.rng.uniform(-4.8, -3.4)

            # Impact calculations: t = sqrt(2z/g)
            fall_time = math.sqrt(2.0 * z / 9.80665)
            impact_x = x + vx * fall_time
            impact_y = y + vy * fall_time
            splash_radius = self.rng.uniform(0.05, 0.14)

            drops.append({
                'origin': (round(x, 3), round(y, 3), round(z, 3)),
                'velocity': (round(vx, 3), round(vy, 3), round(vz, 3)),
                'fall_time_s': round(fall_time, 3),
                'impact_pos': (round(impact_x, 3), round(impact_y, 3), 0.0),
                'splash_radius_m': round(splash_radius, 3),
                'mass_mg': round(self.rng.uniform(35.0, 75.0), 1)
            })
        return {
            'system': 'parabolic_roof_drips',
            'drop_count': len(drops),
            'eave_length_m': roof_span_x * 2.0,
            'drops': drops
        }

    def generate_atmospheric_mist(self, bounds=((-40, -40, 0), (40, 40, 6.0)),
                                  voxel_count=120):
        """Generates ground-layer atmospheric mist voxels for aerial perspective."""
        (min_x, min_y, min_z), (max_x, max_y, max_z) = bounds
        voxels = []
        for _ in range(voxel_count):
            x = self.rng.uniform(min_x, max_x)
            y = self.rng.uniform(min_y, max_y)
            # Higher density near ground and planted gardens
            z = min_z + (self.rng.random() ** 1.6) * (max_z - min_z)
            radius = self.rng.uniform(2.5, 6.5)
            # Density attenuates with height
            density = self.rng.uniform(0.02, 0.07) * (1.0 - z / max_z)
            voxels.append({
                'position': (round(x, 2), round(y, 2), round(z, 2)),
                'radius_m': round(radius, 2),
                'density': round(density, 4)
            })
        return {
            'system': 'atmospheric_mist',
            'voxel_count': len(voxels),
            'bounds': bounds,
            'voxels': voxels
        }

    def generate_botanical_pollen(self, garden_centres, particle_count=200):
        """Generates wind-drift pollen/botanical particulate near gardens."""
        particles = []
        for _ in range(particle_count):
            gx, gy, gz = self.rng.choice(garden_centres)
            radius = self.rng.uniform(0.5, 5.0)
            angle = self.rng.uniform(0, math.tau)
            px = gx + radius * math.cos(angle)
            py = gy + radius * math.sin(angle)
            pz = gz + self.rng.uniform(0.4, 3.2)
            # Drift direction: prevailing southwest Barcelona sea breeze (+X, +Y)
            vx = self.rng.uniform(0.15, 0.45)
            vy = self.rng.uniform(0.10, 0.35)
            vz = self.rng.uniform(-0.02, 0.08)
            particles.append({
                'pos': (round(px, 2), round(py, 2), round(pz, 2)),
                'vel': (round(vx, 3), round(vy, 3), round(vz, 3)),
                'size_mm': round(self.rng.uniform(0.8, 2.5), 2)
            })
        return {
            'system': 'botanical_pollen',
            'particle_count': len(particles),
            'particles': particles
        }
