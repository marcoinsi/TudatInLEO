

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
from tudatpy.astro import time_conversion
from select_file import select_file
from get_variables import get_variables

folder_path = input('Enter the folder path: ')
folder_path = folder_path.replace("'", "")

file_paths = select_file(folder_path, 'GNI')
satlet = input('C or D?')
satlet = f'_{satlet}_'
for file_path in file_paths:
    if satlet in file_path:
        file_path = file_path

t_data, px, py, pz, vx, vy, vz = get_variables(file_path)

day, month, year = int(folder_path[-19:-17]), int(folder_path[-22:-20]), int(folder_path[-27:-23])

# Day month and year are read from the file and the time is always start and end at midngiht becuase each datafile goes from midnight to 23:59:59 of that day.
def tudat_sim(initial_state = np.array([px[0].value, py[0].value, pz[0].value, vx[0].value, vy[0].value, vz[0].value]), dy0 = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0])):

    # Load spice kernels
    spice.load_standard_kernels()


    # Set simulation start and end epochs (both the start and end epoch are included)
    simulation_start_epoch = DateTime(year, month, day, 00, 00, 00).epoch()
    simulation_end_epoch = DateTime(year, month, day+1, 00, 00, 00).epoch()

    # Define string names for bodies to be created from default.
    bodies_to_create = ["Sun", "Earth", "Moon"]

    # Use "Earth"/"J2000" as global frame origin and orientation.
    global_frame_origin = "Earth"
    global_frame_orientation = "J2000"

    # Create default body settings, usually from `spice`.
    body_settings = environment_setup.get_default_body_settings(
        bodies_to_create,
        global_frame_origin,
        global_frame_orientation)

    # Create empty body settings for the satellite
    body_settings.add_empty_settings("GRACE-C")

    # Create aerodynamic coefficient interface settings
    reference_area_drag = (
                                      3.12 * 1.94 * 2 + 3.12 * 0.72 * 2 + 1.94 * 0.72 * 2) / 4  # Average projection area of a Grace C
    drag_coefficient = 1.2
    aero_coefficient_settings = environment_setup.aerodynamic_coefficients.constant(
        reference_area_drag, [drag_coefficient, 0.0, 0.0]
    )

    # Add the aerodynamic interface to the body settings
    body_settings.get("GRACE-C").aerodynamic_coefficient_settings = aero_coefficient_settings

    # Create radiation pressure settings
    reference_area_radiation = (
                                           3.12 * 1.94 * 2 + 3.12 * 0.72 * 2 + 1.94 * 0.72 * 2) / 4  # Average projection area of Grace D
    radiation_pressure_coefficient = 1.2
    occulting_bodies_dict = dict()
    occulting_bodies_dict["Sun"] = ["Earth"]
    vehicle_target_settings = environment_setup.radiation_pressure.cannonball_radiation_target(
        reference_area_radiation, radiation_pressure_coefficient, occulting_bodies_dict)

    # Add the radiation pressure interface to the body settings
    body_settings.get("GRACE-C").radiation_pressure_target_settings = vehicle_target_settings

    bodies = environment_setup.create_system_of_bodies(body_settings)
    bodies.get("GRACE-C").mass = 600  # kg

    # Define bodies that are propagated
    bodies_to_propagate = ["GRACE-C"]

    # Define central bodies of propagation
    central_bodies = ["Earth"]

    # Define accelerations acting on GRACE-C by Sun and Earth.
    accelerations_settings_grace_c = dict(
        Sun=[
            propagation_setup.acceleration.radiation_pressure(),
            propagation_setup.acceleration.point_mass_gravity()
        ],
        Earth=[
            propagation_setup.acceleration.spherical_harmonic_gravity(5, 5),
            propagation_setup.acceleration.aerodynamic()
        ],
        Moon=[
            propagation_setup.acceleration.point_mass_gravity()
        ]
    )

    # Create global accelerations settings dictionary.
    acceleration_settings = {"GRACE-C": accelerations_settings_grace_c}

    # Create acceleration models.
    acceleration_models = propagation_setup.create_acceleration_models(
        bodies,
        acceleration_settings,
        bodies_to_propagate,
        central_bodies)


    # Define list of dependent variables to save
    dependent_variables_to_save = [
        propagation_setup.dependent_variable.total_acceleration("GRACE-C"),
        propagation_setup.dependent_variable.keplerian_state("GRACE-C", "Earth"),
        propagation_setup.dependent_variable.latitude("GRACE-C", "Earth"),
        propagation_setup.dependent_variable.longitude("GRACE-C", "Earth"),
        propagation_setup.dependent_variable.single_acceleration_norm(
            propagation_setup.acceleration.point_mass_gravity_type, "GRACE-C", "Sun"
        ),
        propagation_setup.dependent_variable.single_acceleration_norm(
            propagation_setup.acceleration.point_mass_gravity_type, "GRACE-C", "Moon"
        ),
        propagation_setup.dependent_variable.single_acceleration_norm(
            propagation_setup.acceleration.spherical_harmonic_gravity_type, "GRACE-C", "Earth"
        ),
        propagation_setup.dependent_variable.single_acceleration_norm(
            propagation_setup.acceleration.aerodynamic_type, "GRACE-C", "Earth"
        ),
        propagation_setup.dependent_variable.single_acceleration_norm(
            propagation_setup.acceleration.cannonball_radiation_pressure_type, "GRACE-C", "Sun"
        )
    ]

    # Create termination settings
    termination_condition = propagation_setup.propagator.time_termination(simulation_end_epoch)

    # Create numerical integrator settings
    fixed_step_size = 1.0
    integrator_settings = propagation_setup.integrator.runge_kutta_4(fixed_step_size)

    # Create propagation settings
    propagator_settings = propagation_setup.propagator.translational(
        central_bodies,
        acceleration_models,
        bodies_to_propagate,
        initial_state + dy0,
        simulation_start_epoch,
        integrator_settings,
        termination_condition,
        output_variables=dependent_variables_to_save
    )

    # Create simulation object and propagate the dynamics
    dynamics_simulator = numerical_simulation.create_dynamics_simulator(
        bodies, propagator_settings
    )

    # Extract the resulting state and dependent variable history and convert it to an ndarray
    states = dynamics_simulator.propagation_results.state_history
    states_array = result2array(states)
    dep_vars = dynamics_simulator.propagation_results.dependent_variable_history
    dep_vars_array = result2array(dep_vars)

    dep_vars_array = dep_vars_array[:-1, :]

    time_sec = dep_vars_array[:, 0]
    time_hours = dep_vars_array[:, 0] / 3600

    kepler_elements = dep_vars_array[:, 4:10]
    semi_major_axis = kepler_elements[:, 0] / 1e3
    eccentricity = kepler_elements[:, 1]
    inclination = np.rad2deg(kepler_elements[:, 2])
    argument_of_periapsis = np.rad2deg(kepler_elements[:, 3])
    raan = np.rad2deg(kepler_elements[:, 4])
    true_anomaly = np.rad2deg(kepler_elements[:, 5])

    return file_path, time_sec, time_hours, semi_major_axis, eccentricity, inclination, argument_of_periapsis, raan, true_anomaly





''''file_path, time_sec, time_hours, semi_major_axis, eccentricity, inclination, argument_of_periapsis, raan, true_anomaly = tudat_sim()



# Plot Kepler elements as a function of time
fig, ((ax1, ax2), (ax3, ax4), (ax5, ax6)) = plt.subplots(3, 2, figsize=(9, 12))
fig.suptitle('Evolution of Kepler elements over the course of the propagation.')

# Semi-major Axis
ax1.plot(time_hours, semi_major_axis)
ax1.set_ylabel('Semi-major axis [km]')

# Eccentricity
ax2.plot(time_hours, eccentricity)
ax2.set_ylabel('Eccentricity [-]')

# Inclination
ax3.plot(time_hours, inclination)
ax3.set_ylabel('Inclination [deg]')

# Argument of Periapsis
ax4.plot(time_hours, argument_of_periapsis)
ax4.set_ylabel('Argument of Periapsis [deg]')

# Right Ascension of the Ascending Node
ax5.plot(time_hours, raan)
ax5.set_ylabel('RAAN [deg]')

# True Anomaly
ax6.scatter(time_hours, true_anomaly, s=1)
ax6.set_ylabel('True Anomaly [deg]')
ax6.set_yticks(np.arange(0, 361, step=60))

for ax in fig.get_axes():
    ax.set_xlabel('Time [hr]')
    ax.set_xlim([min(time_hours), max(time_hours)])
    ax.grid()
plt.tight_layout()

plt.show()'''''




