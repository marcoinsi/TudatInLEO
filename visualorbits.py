#This file is used to output the 3D orbit plot and ground track of the Grace-FO C or D satellites.
# The orbit on different days can be plotted on the same graph to compare how the orbit changes over time (because of j2 effect and other gravitational drifts).
import matplotlib.pyplot as plt
from select_file import select_file
from get_variables import get_variables
import numpy as np
import re

folder_paths = []
stop = False
while stop == False:
    folder_path = input('Enter the Level 1B noLRI folder path of the satellite you want to plot. If you dont want to add any more satellites to the plot enter Stop')
    if folder_path == 'Stop':
        stop = True
    else:
        folder_path = folder_path.replace("'", "")
        folder_paths.append(folder_path)

sat_letter = input("Enter Satellite Letter: C or D")
tit = sat_letter
sat_letter = f'_{sat_letter}_'

file_paths_gen = []
for folder_path in folder_paths:
    file_path = select_file(folder_path,'GNI')
    for file_path in file_path:
        file_paths_gen.append(file_path)




file_paths = []
for file_path in file_paths_gen:
    if sat_letter in file_path:
        file_paths.append(file_path)



def threeD_plots(file_paths):
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')
    ax.set_title(f'Orbit of GRACE-FO {tit}')
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    colors = plt.cm.jet(np.linspace(0, 1, len(file_paths)))

    for file, color in zip(file_paths, colors):
        if sat_letter in file:
            date_pattern = r"\d{4}-\d{2}-\d{2}"
            match = re.search(date_pattern, file)
            if match:
                date = match.group()
            t, px, py, pz, vx, vy, vz = get_variables(file)
            ax.plot(px, py, pz, label=f'{date}', color=color)
            ax.legend()


    plt.show()


threeD_plots(file_paths)
