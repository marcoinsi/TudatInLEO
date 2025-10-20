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
from astropy.table import Table
from orbit_par import orbit_par
from read_file import read_file

#This function returns numpy arrays with units associated to each quantity
# For KBR this returns time, corrected biased range and range rate
# For GNI or GPS this returns time, xyz position and xyz velocity
#For KBR we must apply corrections to the biased range to obtain an accurate reading of the corrected biased range between satellites using the KBR (this is not the true range)
def get_variables(file_path):
    header, data = read_file(file_path)
    if 'KBR' in file_path:
        df = data.iloc[:, [0, 1, 2, 3, 5, 6, 8, 9]]
        t = df.iloc[:, [0]]
        biased_range = df.iloc[:, [1]]
        biased_rate = df.iloc[:, [2]]
        lighttime_corr = df.iloc[:, [3]]
        lighttime_rate = df.iloc[:, [4]]
        ant_centr_corr = df.iloc[:, [5]]
        ant_centr_rate = df.iloc[:, [6]]

        # Here we convert from pandas dataframe to numpy array (we also add units), time is in seconds past 01-Jan-2000 11:59:47 UTC
        t = t.to_numpy().flatten() * u.s
        biased_range = biased_range.to_numpy().flatten() * u.m
        biased_rate = biased_rate.to_numpy().flatten() * u.m / u.s
        lighttime_corr = lighttime_corr.to_numpy().flatten() * u.m
        lighttime_rate = lighttime_rate.to_numpy().flatten() * u.m / u.s
        ant_centr_corr = ant_centr_corr.to_numpy().flatten() * u.m
        ant_centr_rate = ant_centr_rate.to_numpy().flatten() * u.m / u.s

        #Apply corrections
        corr_biased_range = biased_range + lighttime_corr + ant_centr_corr
        range_rate = biased_rate + lighttime_rate + ant_centr_rate

        return t, corr_biased_range, range_rate


    else:
        df = data.iloc[:, [0, 3, 4, 5, 9, 10, 11]]
        t = df.iloc[:,[0]]
        px = df.iloc[:,[1]]
        py = df.iloc[:,[2]]
        pz = df.iloc[:,[3]]
        vx = df.iloc[:,[4]]
        vy = df.iloc[:,[5]]
        vz = df.iloc[:,[6]]

        #Here we convert from pandas dataframe to numpy array (we also add units), time is in seconds past 01-Jan-2000 11:59:47 UTC
        t = t.to_numpy().flatten() * u.s
        px = px.to_numpy().flatten() * u.m
        py = py.to_numpy().flatten() * u.m
        pz = pz.to_numpy().flatten() * u.m
        vx = vx.to_numpy().flatten() * u.m/u.s
        vy = vy.to_numpy().flatten() * u.m/u.s
        vz = vz.to_numpy().flatten() * u.m/u.s

        return t, px, py, pz, vx, vy, vz















