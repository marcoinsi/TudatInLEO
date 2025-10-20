import numpy as np
from matplotlib import pyplot as plt
from tudatpy.interface import spice
from tudatpy import numerical_simulation
from tudatpy.numerical_simulation import environment
from tudatpy.numerical_simulation import environment_setup, propagation_setup
from tudatpy.astro import element_conversion
from tudatpy import constants
from tudatpy.util import result2array
from tudatpy.astro.time_conversion import DateTime
from tudatsimul import tudat_sim
from scipy.optimize import minimize

from orbit_par import orbit_par
from get_variables import get_variables
from select_file import select_file
from astropy import time
from tudatsimul import tudat_sim, px, py, pz, vx, vy, vz, t_data


# Takes a bit to run

params = orbit_par(t_data, px, py, pz, vx, vy, vz)
t_data = t_data.value
sma_data = params['sma'].to_numpy()
ecc_data = params['ecc'].to_numpy()
inc_data = params['inc'].to_numpy()
lan_data = params['LAN'].to_numpy()
aop_data = params['AOP'].to_numpy()
ta_data = params['TA'].to_numpy()

def calculate_orbital_differences():

    file_path, time_sec, time_hours, semi_major_axis, eccentricity, inclination, argument_of_periapsis, lan, true_anomaly = tudat_sim()

    time_diff = t_data - time_sec
    sma_diff = sma_data - semi_major_axis
    ecc_diff = ecc_data - eccentricity
    inc_diff = inc_data - inclination
    aop_diff = aop_data - argument_of_periapsis
    lan_diff = lan_data - lan
    ta_diff = ta_data - true_anomaly

    return time_diff, sma_diff, ecc_diff, inc_diff, aop_diff, lan_diff, ta_diff,


def objective_function(dy0):
    # Calculate differences based on the state vector `x`
    O_vec = calculate_orbital_differences()
    rms_values = []
    for diff in O_vec:
        rms = np.sqrt(np.mean(diff ** 2))
        rms_values.append(rms)

    return np.sum(rms_values)


initial_guess = np.array([px[0].value, py[0].value, pz[0].value, vx[0].value, vy[0].value, vz[0].value])
result = minimize(objective_function, initial_guess, method='Nelder-Mead')

print("Optimization Successful:", result.success)
print("Optimal Initial State Vector:", result.x)
print("Final Objective Function Value:", result.fun)