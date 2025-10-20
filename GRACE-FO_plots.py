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
from select_file import select_file
from read_file import read_file
from read_file import read_file
from get_variables import get_variables
from create_graphs import create_graphs

#This file is where the smaller functions come together to actually output the graphs
# (if KBR data it plots the KBR distance and the KBR distance rate against time).
# ( GNI or GNV data you can choose between plotting xyz position, xyz velocity or an orbital parameter of choice: sma, ecc, inc, lan, aop, ta)
# If an orbital parameter is chosen it take a while to run (runtime is about 5 minutes for each orbital parameter)

#When inputting the folder path remove the apostrophes from the string
def GRACEFO_plots():
    folder_path = input('Enter the path to the folder')
    folder_path = folder_path.replace("'", "")
    type = input('GNI, GNV or KBR?')
    file_paths = select_file(folder_path,type)
    if type == 'GNV' or type == 'GNI':
        satlett = input('C or D?')
        satlett = f'_{satlett}_'
        for file_path in file_paths:
            if satlett in file_path:
                file_path = file_path
    else:
        file_path = file_paths[0]

    create_graphs(file_path)

    return






GRACEFO_plots()











