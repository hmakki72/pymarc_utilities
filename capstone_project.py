#PyMARC API documentation https://pymarc.readthedocs.io/en/latest/#api-docs
#Remeber to activate your virtual environment before running this script: source myenv/bin/activate

#from tracemalloc import start

from pymarc import *
import pymarc_utilities 
import control_bib008
import control_auth008
import export_csv
#Non pypmarc imports
# Standard-library imports used to interpret structured tag/subfield input.
import ast
import csv
import os


# - Find all records in a MARC file with that have Arabic langugae code in the 008 
# - Select a subset of these records
# - Swap linked field 880 subfields with the corresponding subfields
# - Save the modified records to a new MARC file

#Class call to find and replace functions
findit = pymarc_utilities.FIND_AND_REPLACE

#Check that the file exists under bibfiles or authfiles directory
default_marcFilename = 'bibfiles/bib_small.mrc'
print("=============")
marc_filename = input(f"Enter full path and name of a MARC file: {default_marcFilename} ") or default_marcFilename

marc_file = pymarc_utilities.File(marc_filename)
print (f"File name is set to: {marc_file.marc_filename}")
print (f"Counting records in MARC file: {marc_filename}...")

#Counting records takes time wth bigger files
total_recs = marc_file.get_records_count()
print(f"Total number of records in the file is [{total_recs}] ")

#Find all records in a MARC file with that have Arabic langugae code in the 008
language_Code = input("Enter the language code (e.g., 'ara' for Arabic): ") or 'ara'
#records_with_language = [record for record in marc_file.get_records_start_count(1, total_recs) if record['008'] and record['008'].data[35:38] == language_Code]
#print(f"Total number of records with language code '{language_Code}' in the 008 field: {len(records_with_language)}")
records_with_language = []
for record in marc_file.get_records_start_count(1, total_recs):
    ct_fld = control_bib008.Field008(record['008'].data)
    if ct_fld.language == language_Code :
      if "880" in record:
        records_with_language.append(record)
        

print(f"Total number of records with language code '{language_Code}' in the 008 field: {len(records_with_language)}")

#Extract a subset of records from the records_with_language list
extract_rec_from = int(input("From record [1]: ") or 1)
extract_num_recs = int(input(f"Number of records to extract: {len(records_with_language)} ") or 100)

records_subset = records_with_language[extract_rec_from: extract_rec_from + extract_num_recs]
print (f"Total number of records in the list: {len(records_subset)}")

#Loop through the records_subset and swap linked field 880 subfields with the corresponding subfields
final_records = []
for record in records_subset:
    
    # Swap the subfields with the corresponding subfields in the linked field
    rec = findit.swap_bib_linked_fields(record)
    final_records.append(rec)
    print(" - Swaped record: ")
    print (record)
    print("================================")

#Savce the modified records to a new MARC file
extracted_marcFilename = 'bibfiles/tag880_swapped.mrc'
New_marc_filename = input(f"Enter full path and name of a MARC file: {extracted_marcFilename} ") or extracted_marcFilename
with open(New_marc_filename, "wb") as file:
    writer = MARCWriter(file)
    for record in final_records:
        writer.write(record)
    writer.close()

print(f"Modified records saved to new MARC file: {New_marc_filename}")



