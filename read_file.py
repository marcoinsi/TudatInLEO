import pandas as pd
import yaml
from io import StringIO

#This reads the relevant datafile to return a dictionary containing the information of the header and a pandas dataframe containing the data

def read_file(file_path):

    with open(file_path, 'r') as file:
        lines = file.readlines()
        header_lines = lines[lines.index('header:\n'):lines.index('# End of YAML header\n')]
        data_lines = lines[lines.index('# End of YAML header\n') + 1:]

        header = yaml.safe_load(''.join(header_lines))

        column_names = [list(var.keys())[0] for var in header['header']['variables']]
        data_str = ''.join(data_lines)
        data = pd.read_csv(StringIO(data_str), header=None, sep='\s+')
        data.columns = column_names

    return header, data