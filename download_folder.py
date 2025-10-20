import os
from ftplib import FTP
from datetime import datetime, timedelta  

#Given the following user inputs, this code will download Level1A and Level 1B data of the Grace-fo mission (Level 1A data is only provided by JPL whilst Level 1B ddata is provided by JPL or GFZ)
  
#User inputs:
datatype = input("Please choose what data you want: Level1A-JPL, Level1B-GFZ, Level1B-JPL")
if datatype == "Level1B-GFZ":
    version = input("Please enter a version number: RL05 or RL06 or RL07")
sdate = input("Please specify a start date: dd-mm-yyyy")
fdate = input("Please specify an end date: dd-mm-yyyy")
ftp_password = input("Please enter your email")
local_directory = input("Please enter the path to your local directory")
local_directory= local_directory.replace("'", "")

date_format = "%d-%m-%Y"
date1 = datetime.strptime(sdate, date_format)
date2 = datetime.strptime(fdate, date_format)

sday, smonth, syear = date1.day, date1.month, date1.year
fday, fmonth, fyear = date2.day, date2.month, date2.year

ylist = list(range(syear, fyear+1))

# FTP server details
ftp_server = 'isdcftp.gfz-potsdam.de'    
ftp_user = 'anonymous'  
directories = []      
if datatype == "Level1A-JPL":
    for i in range(syear, fyear+1):
        directory = f'/grace-fo/Level-1A/JPL/INSTRUMENT/RL04/{i}' 
        directories.append(directory)

if datatype == "Level1B-GFZ":
    for i in range(syear, fyear+1):
        directory = f'/grace-fo/Level-1B/GFZ/AOD/{version}/{i}' 
        directories.append(directory)
        
if datatype == "Level1B-JPL":
    for i in range(syear, fyear+1):
        directory = f'/grace-fo/Level-1B/JPL/INSTRUMENT/RL04/{i}' 
        directories.append(directory)


filestodownload = []
#Filenames
current_date = date1
while current_date <= date2:
    if datatype == "Level1A-JPL": 
            datestr = str(current_date)
            file1 = f"gracefo_1A_{datestr[:10]}_RL04.ascii.LRI.tgz"
            file2 = f"gracefo_1A_{datestr[:10]}_RL04.ascii.noLRI.tgz"
            filestodownload.extend([file1, file2])
    
    if datatype == "Level1B-GFZ":
            datestr = str(current_date)
            file1 = f"AOD1B_{datestr[:10]}_X_{version[2:4]}.asc.gz"
            filestodownload.append(file1)
     
    if datatype == "Level1B-JPL": 
            datestr = str(current_date)
            file1 = f"gracefo_1B_{datestr[:10]}_RL04.ascii.ACX.tgz"
            file2 = f"gracefo_1B_{datestr[:10]}_RL04.ascii.LRI.tgz"
            file3 = f"gracefo_1B_{datestr[:10]}_RL04.ascii.noLRI.tgz"
            filestodownload.extend([file1, file2, file3])

    current_date += timedelta(days=1)

# Connect to the FTP server
ftp = FTP(ftp_server)
ftp.login(ftp_user, ftp_password)


#download files
for directory in directories:
    ftp.cwd(directory)
    for file in filestodownload:
        try:
            with open(os.path.join(local_directory, file), 'wb') as localfile:
                ftp.retrbinary(f'RETR {file}', localfile.write)
        except:
            continue 
        
        
ftp.quit()
    
    
    
