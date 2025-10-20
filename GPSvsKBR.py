from get_variables import get_variables
import numpy as np
import matplotlib.pyplot as plt
from select_file import select_file
from numpy import gradient
from astropy import units as u
from scipy.integrate import cumulative_trapezoid



#Compute distance between satellite C and D using GPS coordinates (this will then be compared with distance obtained from KBR data)
#The input (file_path) of this function is a list containing the file paths of GNI or GNV data for satellites C and D

def gps_distance_rate(file_paths):
    for file in file_paths:
        t, px, py, pz, vx, vy, vz = get_variables(file)
        if 'C' in file:
            rC = np.column_stack((px, py, pz))
            vC = np.column_stack((vx, vy, vz))
            rC = rC[::5]
            vC = vC[::5]
        else:
            rD = np.column_stack((px, py, pz))
            vD = np.column_stack((vx, vy, vz))
            rD = rD[::5]
            vD = vD[::5]


    gps_dist = np.linalg.norm(rC - rD, axis=1)
    gps_range_vec = rC - rD

    proj_vc = np.einsum('ij,ij->i', vC, gps_range_vec)
    proj_vd = np.einsum('ij,ij->i', vD, gps_range_vec)

    range_mag_squared = np.einsum('ij,ij->i', gps_range_vec, gps_range_vec)

    proj_vc = (proj_vc / range_mag_squared)[:, None] * gps_range_vec
    proj_vd = (proj_vd / range_mag_squared)[:, None] * gps_range_vec

    gps_range_rate = np.linalg.norm(proj_vc - proj_vd, axis=1)


    t = t[::5]

    return t, gps_dist, gps_range_rate




folder_path = input('Enter the folder path: ')
folder_path = folder_path.replace("'", "")

file_paths = select_file(folder_path,'GNI')
gps_t, gps_dist, gps_range_rate = gps_distance_rate(file_paths)
gps_range_rate = gps_range_rate/100

file_path = select_file(folder_path,'KBR')
KBR_t, corr_biased_range, KBR_range_rate = get_variables(file_path[0])

# Finding true range KBR
print(len(corr_biased_range))
if len(corr_biased_range) > 17280:
    mid_start = (len(corr_biased_range) - 17280)//2
    mid_end = mid_start + 17280
    mid_val_corr_biased_range = corr_biased_range[mid_start:mid_end]
    print(mid_val_corr_biased_range)
    biases = mid_val_corr_biased_range - gps_dist

else:
    des_len = len(corr_biased_range)
    mid_start = (len(gps_dist) - des_len) // 2
    mid_end = mid_start + des_len
    mid_val_gps_dist = gps_dist[mid_start:mid_end]
    biases = corr_biased_range - mid_val_gps_dist

ave_bias = np.average(biases)
true_range = corr_biased_range - ave_bias

# Finding the derivative of the GPS range
d_gps_dist = gradient(gps_dist)
d_gps_t = gradient(gps_t)
der_gps_dist = d_gps_dist/d_gps_t

# Finding the derivative of the KBR true range
d_true_range = gradient(true_range)
d_KBR_t = gradient(KBR_t)
der_true_range = d_true_range/d_KBR_t

# Integrating the GPS range rate
ic = gps_dist[0].value
int_gps_range_rate = cumulative_trapezoid(gps_range_rate, gps_t, initial=0)
int_gps_range_rate = int_gps_range_rate + ic
print(gps_range_rate)

# Adjust the kbr range rate data
cost = KBR_range_rate - der_true_range
avshift = np.mean(cost)
KBR_range_rate_corr = KBR_range_rate - avshift

# Integrating the KBR range rate
ic = true_range[0].value
int_kbr_range_rate = cumulative_trapezoid(KBR_range_rate_corr, KBR_t, initial=0)
int_kbr_range_rate = int_kbr_range_rate + ic



fig, ax = plt.subplots(figsize=(10, 8))

ax.plot(gps_t, gps_dist, color='blue', label='GPS Distance')
ax.plot(KBR_t, true_range, color='red', label='KBR Distance')
ax.plot(gps_t, int_gps_range_rate, color='pink', label='GPS Distance (From integration of GPS range rate)')
ax.plot(KBR_t, int_kbr_range_rate, color='yellow', label='KBR Distance (From integration of KBR range rate)')
ax.set_xlabel('Time [s]')
ax.set_ylabel('Distance [m]')
ax.set_title('Comparison of GPS Distance and KBR Distance')
ax.legend()
ax.grid(True)

plt.show()


plt.figure(figsize=(10, 8))
plt.plot(gps_t, gps_range_rate, color='blue', label='GPS Range Rate')
plt.plot(KBR_t, KBR_range_rate, color='red', label='KBR Range Rate')
plt.plot(gps_t, der_gps_dist, color='purple', label='GPS Range Rate (Derivative)')
plt.plot(KBR_t, der_true_range, color='green', label='KBR Range Rate (Derivative)')
plt.plot(KBR_t, KBR_range_rate_corr, color='yellow', label='KBR Range Rate (Corrected')
plt.xlabel('Time[s]')
plt.ylabel('Range rate [m/s]')
plt.title('Comparison of GPS Range Rate and KBR Range Rate')
plt.legend()
plt.grid(True)

plt.show()







