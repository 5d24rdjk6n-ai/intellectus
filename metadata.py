import os
from datetime import datetime, timezone
import sys
import stat

#Metadata Generator
def metadata_generator(path):
    if sys.platform == "win32":                     #File creation time for Windows
        file_creation_date_time = datetime.fromtimestamp(os.stat(path).st_ctime).strftime("%Y:%m:%d %H:%M:%S%z")
    elif hasattr(os.stat(path), "st_birthtime"):    #File Creation Time for MacOS
        file_creation_date_time = datetime.fromtimestamp(os.stat(path).st_birthtime).strftime("%Y:%m:%d %H:%M:%S%z")
    else:
        file_creation_date_time = None              #Linus doesnt reliably store file creation time in the metadata of files

    meta_data = {
        "Entry_Type": "metadata",
        "File_Name": path.name,
        "Directory": str(path.parent),
        "File_Size": os.path.getsize(path),
        "File_Modification_Date/Time": datetime.fromtimestamp(os.stat(path).st_mtime).strftime("%Y:%m:%d %H:%M:%S%z"),
        "File_Access_Date/Time": datetime.fromtimestamp(os.stat(path).st_atime).strftime("%Y:%m:%d %H:%M:%S%z"),
        "File_Creation_Date/Time": file_creation_date_time,
        "File_Permissions": stat.filemode(os.stat(path).st_mode),
        "File_Type": os.path.splitext(path)[1].lstrip(".").upper(),
        "File_Type_Extension ": os.path.splitext(path)[1].lstrip(".").lower(),
    }
    return meta_data
