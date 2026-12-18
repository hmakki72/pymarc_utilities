#PyMARC API documentation https://pymarc.readthedocs.io/en/latest/#api-docs
#Remeber to activate your virtual environment before running this script: source myenv/bin/activate

from pymarc import *
import pymarc_utilities
import export_csv
#non pypmarc imports
import csv
import os 
import ast

#Check that the file exists under bibfiles or authfiles directory
default_marcFilename = 'bibfiles/bib_small.mrc'
print("=============")
marc_filename = input(f"Enter full path and name of a MARC file: {default_marcFilename} ") or default_marcFilename


marc_file = pymarc_utilities.File(marc_filename)
print (f"File name is set to: {marc_file.marc_filename}")

print (f"Counting records in MARC file: {marc_filename}...")
total_recs = marc_file.get_records_count()
print(f"Total number of records in the file is [{total_recs}] ")

extract_rec_from = int(input("From record [1]: ") or 1)
extract_num_recs = int(input(f"Number of records to extract: [100] ") or 100)

#records = marc_file.get_records(extract_rec_from,extract_num_recs)
records = marc_file.get_records_start_count(extract_rec_from, extract_num_recs)
print (f"Total number of records in the list: {len(records)}")


#Menu
print("=============")
print("What function would you like to test?")
print("1) Export Normalized Structure of records by list of tags")
print("2) Export Normalized Structure of records by list of tags and subfields")
print("3) Export Normalized Fields")
print("4) Export subfields")
print("5) DB Normalized Export")
print("6) Find Duplicate values in a list of records by tag and subfield")
print("=============")
user_input = input("Enter item number: ")

#CSV output file
default_csvFilename = 'test_export/output.csv'
print("=============")
fieldsto_csv = export_csv.EXPORT_CSV(input(f"Enter full path and name to create an output CSV file: {default_csvFilename} ") or default_csvFilename)
print("=============")
print("===RUNNING===")
print("=============")

if user_input == '1':
  tags = ["245", "300", "264"]

  tags = (input(f"Enter tags [{','.join(tags)}]: ") or ",".join(tags)).split(",")
  print(f"Tags to export: {tags}")
  #
  fieldsto_csv.normalized_fieldStructure_to_csv(records,tags)
  print(f"CSV file created: {fieldsto_csv.csv_filename}")
    #Output csv file contents:
    #Header:001,100,245,300
    #1st line: RecID,1,1,1
    #2nd line: RecID0,1,2

#2) Records structure by list of tags and subfields 
if user_input == '2':
  tags = ["001", {"020": ["a", "z"]}, {"260": ["a", "b", "c"]}]
  user_input = input(f"Enter tags and subfields [{tags}]: ")
  tags = ast.literal_eval(user_input) if user_input.strip() else tags
  print(f"Tags to export: {tags}")
  #
  fieldsto_csv.normalized_recordStructure_to_csv(records,tags)
  print(f"CSV file created: {fieldsto_csv.csv_filename}")


#3) Fields (join subfields) 
if user_input == '3':
  #CVS class calling
  #See above: fieldsto_csv = export_csv.EXPORT_CSV(default_csvFilename)
  print(fieldsto_csv.csv_filename)
   
  #normalized_fields_to_csv (records_list, tags_list)
  fieldsto_csv.normalized_fields_to_csv(records,['100','245','650'])

#4) Fields and subfields 
if user_input == '4':
 #Create 2d list
 thislist = [["245","a","b","z"], ["300","a"], ["264","a","c"]]
 #CVS class calling
 #See above: fieldsto_csv = export_csv.EXPORT_CSV(default_csvFilename)
 print(f"CSV File Name: {fieldsto_csv.csv_filename} ")

 fieldsto_csv.subfields_to_csv(records,thislist)
 #Output csv file contents:
 #Header:245a,245b,245z,300a,264a,264c
 #1st line: "TITLE1, ""Sd"":",from journeyman to master /,,,,
 #2nd line: TITLE'2 :,from journeyman to master /,,"Physical, 2a ",,

#5) Relational DB Normalized Export
if user_input == '5':
  
 #CVS class calling
 #See above: fieldsto_csv = export_csv.EXPORT_CSV(default_csvFilename)
 print(f"CSV File Name: {fieldsto_csv.csv_filename} ")
 
 fieldsto_csv.db_normalized_to_csv(records)
 print(f"CSV file created: {fieldsto_csv.csv_filename} ")

#6) Find Duplicate values in a list of records by tag and subfield
if user_input == '6':
  
 #CVS class calling
 #See above: fieldsto_csv = export_csv.EXPORT_CSV(default_csvFilename)
 print(f"CSV File Name: {fieldsto_csv.csv_filename}")
 
 #["001", {"020": ["a", "z"]}]
 tags = ["001", {"020": ["a", "z"]}, {"100": ["a"]}]
 user_input = input(f"Enter tags and subfields [{tags}]: ")
 tags = ast.literal_eval(user_input) if user_input.strip() else tags
 print(f"Tags to export: {tags}")
 fieldsto_csv.duplicate_values_to_csv(records, tags)

 print(f"CSV file created: {fieldsto_csv.csv_filename}")
    