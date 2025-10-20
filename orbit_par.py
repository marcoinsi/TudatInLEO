import numpy as np
import pandas as pd
from io import StringIO
import matplotlib.pyplot as plt
from astropy import units as u
from astropy.coordinates import EarthLocation, CartesianRepresentation
from astropy.time import Time
from astropy import constants as const
from poliastro.twobody import Orbit
from poliastro.bodies import Earth




#Define function that returns orbital parameters (time semi-major axis, eccentricity, inclination, longitude ascending node, argument of periapsis, true anomaly)
def orbit_par(t, px, py, pz, vx, vy, vz):
    time = Time('2000-01-01 11:59:47') + t

    params = []

    for it, pxi, pyi, pzi, vxi, vyi, vzi in zip(time, px, py, pz, vx, vy, vz):
        orbit = Orbit.from_vectors(Earth, r = [pxi.value, pyi.value, pzi.value] * u.m, v = [vxi.value, vyi.value, vzi.value] * u.m/u.s, epoch = it)
        params.append({
            'time': it.iso,
            'sma': orbit.a.to(u.km).value,
            'ecc': orbit.ecc.value,
            'inc': orbit.inc.to(u.deg).value,
            'LAN': orbit.raan.to(u.deg).value,
            'AOP': orbit.argp.to(u.deg).value,
            'TA': orbit.nu.to(u.deg).value
        })

    return pd.DataFrame(params)

