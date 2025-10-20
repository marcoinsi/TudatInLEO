import os
from ftplib import FTP
import pandas as pd

#Returns a list containing the file path (for KBR) or paths (for GNI/GNV, C and D)
#Type is supposed to be 'KBR', 'GNI' or 'GNV'

def select_file(folder_path,type):
    file_paths = []
    if type=='KBR':
        for filename in os.listdir(folder_path):
            if type in filename and filename.endswith('.txt'):
                file_paths.append(os.path.join(folder_path, filename))

    else:
        for filename in os.listdir(folder_path):
            if type in filename and filename.endswith('.txt'):
                file_paths.append(os.path.join(folder_path, filename))

    return file_paths





