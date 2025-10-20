from matplotlib import pyplot as plt
from numba.np.arrayobj import vararg_to_tuple
from orbit_par import orbit_par
from get_variables import get_variables


#This function will plot how KBR data changes over time (if KBR) or plot the orbital parameters over time and xyz position and velocity (if GNI or GNV)

def create_graphs(file_path):
    if 'KBR' in file_path:
        t, intersat_range, range_rate = get_variables(file_path)
        var_to_plot = [intersat_range.value, range_rate.value]
        ylabels = ['intersatellite range [m]', 'range rate [m/s]']
        for var, lable in zip(var_to_plot, ylabels):
            plt.figure()
            plt.plot(t, var)
            plt.xlabel('Time[s]')
            plt.ylabel(lable)
            plt.show()

    else:
        if '_C_' in file_path:
            head = 'GRACE-FO C'
        if '_D_' in file_path:
            head = 'GRACE-FO D'

        orbit_info = input('position, velocity or orbital parameters?')
        t, px, py, pz, vx, vy, vz = get_variables(file_path)

        if orbit_info == 'position':
            var_to_plot = [px, py, pz]
            ylabels = ['x position[m]', 'y position[m]', 'z position[m]']
        elif orbit_info == 'velocity':
            var_to_plot = [vx, vy, vz]
            ylabels = ['x velocity[m/s]', 'y velocity[m/s]','z velocity[m/s]']

        elif orbit_info == 'orbital parameters':
            param = input('sma, ecc, inc, LAN, AOP, TA?')
            if param == 'sma':
                ylabels = ['semi major axis[km]']
            elif param == 'ecc':
                ylabels = ['eccentricity']
            elif param == 'inc':
                ylabels = ['inclination[deg]']
            elif param == 'LAN':
                ylabels = ['longitude ascending node[deg]']
            elif param == 'AOP':
                ylabels = ['argument of perigee [deg]']
            elif param == 'TA':
                ylabels = ['true anomaly[deg]']
            params = orbit_par(t, px, py, pz, vx, vy, vz)
            param = params[param].to_numpy()
            var_to_plot = [param]
            t = params['time'].to_numpy()

        fig, axes = plt.subplots(len(var_to_plot), 1, figsize=(8, 4 * len(var_to_plot)))
        if len(var_to_plot) == 1:
            axes = [axes]
        for ax, var, lable in zip(axes, var_to_plot, ylabels):
            ax.plot(t, var)
            ax.set_title(head)
            ax.set_xlabel('Time[s]')
            ax.set_ylabel(lable)

        plt.tight_layout()
        plt.show()


    return

