"""Photoresist removal by dissolved ozone.

Two things happen one after the other at the resist: ozone crosses the water next to it, and then it
reacts. In steady state both pass on the same flux N, in mol/(m2 s):

    N = k_L (c_bulk - c_s) = k_s c_s,        so        N = c_bulk / (1 / k_L + 1 / k_s)

    c_bulk  ozone in the bulk of the film, mol/m3
    c_s     ozone at the surface of the resist, mol/m3
    k_L     transfer coefficient of the film, m/s: how fast ozone crosses the water
    k_s     rate constant of the reaction at the surface, m/s: how fast the resist takes ozone

The strip rate is the resist volume removed per mole of ozone (the yield) times N. The Damköhler
number Da = k_s / k_L says which step sets the pace. Far above 1 the reaction is instant beside the
transport (c_s goes to 0): thinner films and faster spin help. Far below 1 the reaction is the slow
step (c_s goes to c_bulk): spin does nothing and temperature does a lot.

The default is the instant reaction. Work on ozonated-water stripping reports that the rate rises
with ozone concentration, with spin speed and with megasonic agitation (Gottschalk and Schweckendiek
2004, MICRO; Chen 2002, MSc thesis, National Chiao Tung University; Dussault, Fittkau and Gottschalk
2014), which points to transport. Against it stands the activation energy: Lee, Park and Lim (2008),
J. Ind. Eng. Chem. 14, 100-104, report 11.59 kcal/mol (48.5 kJ/mol) for aqueous ozone and an i-line
resist (from the abstract). Diffusion of ozone in water has 15.8 kJ/mol (Johnson and Davis 1996), so
a strip that only waited for transport would react far less to temperature. No source found gives k_s
itself. So a finite k_s stays an option, with an example in calibration.slow_example, until a coupon
test measures it.

The yield depends on the resist (i-line resists strip faster than KrF, and ArF resists, which lack
phenol, slowest: Abe et al. 2003, IEEE Trans. Semicond. Manuf. 16, 401) and must be calibrated.
"""
import math
from dataclasses import dataclass

from .properties import R, M_O3

EA_REACTION = 48.5e3    # J/mol, aqueous ozone and i-line resist: 11.59 kcal/mol, Lee, Park and Lim (2008)


@dataclass
class Resist:
    name: str = 'i-line resist, default calibration'
    yield_m3_per_mol: float = M_O3 / 1200.0   # 1 g of ozone per g of resist at 1200 kg/m3 (see calibration.py)
    density: float = 1200.0                   # kg/m3, used only to express the ozone demand
    k_wall_ref: float = math.inf         # k_s at T_ref, m/s; inf: instant reaction, 0: no reaction (bare wafer)
    Ea_wall: float = 0.0                 # activation energy of k_s, J/mol
    T_ref: float = 293.15

    def k_wall(self, T):
        """k_s at the temperature T, m/s, by the Arrhenius law."""
        if math.isinf(self.k_wall_ref) or self.k_wall_ref == 0:
            return self.k_wall_ref
        return self.k_wall_ref * math.exp(-self.Ea_wall / R * (1.0 / T - 1.0 / self.T_ref))

    def ozone_demand(self):
        """Grams of ozone used per gram of resist removed."""
        return M_O3 / (self.yield_m3_per_mol * self.density)


def two_steps(c_bulk, k_L, k_s):
    """Transport and reaction one after the other: the flux into the resist, mol/(m2 s), and the ozone
    at its surface, mol/m3."""
    if math.isinf(k_s):
        return k_L * c_bulk, 0.0
    c_s = k_L * c_bulk / (k_L + k_s)
    return k_s * c_s, c_s


def damkohler(k_s, k_L):
    """Da = k_s / k_L: the speed of the reaction over the speed of the transport."""
    return k_s / k_L


def levich(omega, D, nu):
    """k_L (m/s) of a small disc that turns in a bath of ozone water, for coupon tests: the Levich equation
    k_L = 0.620 D^(2/3) nu^(-1/6) omega^(1/2), with D the diffusivity and nu the kinematic viscosity (m2/s)
    and omega the angular speed (rad/s). The constant follows from the flow over a spinning disc (see the
    tests). It rises with the root of the speed, so an instant reaction strips sqrt(20) = 4.5 times faster
    at 2000 than at 100 rpm, and a very slow one just as fast."""
    return 0.620 * D ** (2.0 / 3.0) * nu ** (-1.0 / 6.0) * math.sqrt(omega)
