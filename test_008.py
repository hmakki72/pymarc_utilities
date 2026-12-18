#PyMARC API documentation https://pymarc.readthedocs.io/en/latest/#api-docs
#Remeber to activate your virtual environment before running this script: source myenv/bin/activate

from pymarc import *
import pymarc_utilities 
import control_bib008
import control_auth008


test_bib008 = True
test_auth008 = not test_bib008

#Menu
print("=============")
print("What function would you like to test?")
print("1) Test control_bib008 class for bib records 008 field")
print("2) Test control_auth008 class for auth records 008 field")
print("=============")
user_input = input("Enter item number: ")

if user_input == '1':
   test_bib008 = True
   test_auth008 = False
   #Check that the file exists under bibfiles or authfiles directory
   default_marcFilename = 'bibfiles/bib_small.mrc'
   print("=============")
   input_marcfile = input(f"Enter full path and name of a MARC file: {default_marcFilename} ") or default_marcFilename

elif user_input == '2':
   test_bib008 = False
   test_auth008 = True  
   #Check that the file exists under bibfiles or authfiles directory
   default_marcFilename = 'authfiles/auth_small.mrc'
   print("=============")
   input_marcfile = input(f"Enter full path and name of a MARC file: {default_marcFilename} ") or default_marcFilename

#Setup MARC filename and open MARC file
marc_file = pymarc_utilities.File(input_marcfile)
print (f"File name is set to: {marc_file.marc_filename}")
#Get the total number of records in the MARC file
print (f"Counting records in MARC file: {input_marcfile}...")
total_recs = marc_file.get_records_count()
print(f"Total number of records in the file is [{total_recs}] ")
#Extarct a set of records from the MARC file
extract_rec_from = int(input("From record [1]: ") or 1)
extract_num_recs = int(input(f"Number of records to extract: [100] ") or 100)

#records = marc_file.get_records(extract_rec_from,extract_num_recs) # this method is uses start and end record numbers (5000 to 5999)
# and is not efficient for large files
records = marc_file.get_records_start_count(extract_rec_from, extract_num_recs)
print (f"Total number of records in the list: {len(records)}")


#Loop on records and test control_bib008 or control_auth008 classes
recnum = 0 #record counter
for record in records:
  recnum += 1 #record count
  if test_bib008:
      #Bibliographic records 008 data   
      print(f"Bib Field:=>{record['008'].data}<=")   
      ct_fld = control_bib008.Field008(record['008'].data)
      print(f"==Record {recnum}/{len(records)}==")
      print (f"Length: {len(str(ct_fld))}")
      print (f"Date entered:=>{ct_fld.date_entered}<= Date Type:=>{ct_fld.date_type}<=")
      print (f"Date1:=>{ct_fld.date1}<= Date2:=>{ct_fld.date2}<=")
      print (f"Pub. Place:=>{ct_fld.publication_place}<= Language:=>{ct_fld.language}<=")
      print (f"Modified record:=>{ct_fld.modified_record}=Cat. source:=>{ct_fld.cataloging_source}<=")
      print (f"=============================================")
      #Change values
      ct_fld.date1 = '??uu'
      ct_fld.date2 = '19??'
      #Add modified data to records 008
      record['008'].data = ct_fld
      #Print modifications
      print(f"==Modified 008 {recnum}/{len(records)}==")
      print (f"New Date1:=>{ct_fld.date1}<= New Date2:=>{ct_fld.date2}<=")
      print(f"Modified Field:=>{record['008'].data}<=") 
      user_input = input("Processed record? Yes/No [Yes]: ") or "Yes"
      if user_input.lower() == 'no':
         break
      print("=============================================")
  elif test_auth008:
      #Authority records 008 data
      print(f"Auth Field: {record['008'].data}")      
      fld = record['008']
      ct_fld = control_auth008.Field008(record['008'].data)
      print(f"==Record {recnum}/{len(records)}==")
      print (f"Field length: {len(str(ct_fld))}")
      print (f"Date entered: {ct_fld.date_entered}")
      #Change values
      ct_fld.date_entered = '123456'
      print (f"New Date entered{ct_fld.date_entered}")
      user_input = input("Processed record? Yes/No [Yes]: ") or "Yes"
      if user_input.lower() == 'no':
         break 
      print("=============END of=============")


#Deprecated code for testing control_bib008 and control_auth008 classes
#Open MARC file
# with open(input_marcfile, 'rb') as fh:
#     recnum = 0
#     extractednum = 0
#     reader = MARCReader(fh)
#     for record in reader:
#       recnum += 1 #record count
      
#       if test_bib008:
#         #Bibliographic records 008 data   
#         print(f"Bib Field:=>{record['008'].data}<=")   
#         ct_fld = control_bib008.Field008(record['008'].data)

#         print (f"Length: {len(str(ct_fld))}")
#         print (f"Date entered:=>{ct_fld.date_entered}<= Date Type:=>{ct_fld.date_type}<=")
#         print (f"Date1:=>{ct_fld.date1}<= Date2:=>{ct_fld.date2}<=")
#         print (f"Pub. Place:=>{ct_fld.publication_place}<= Language:=>{ct_fld.language}<=")
#         print (f"Modified record:=>{ct_fld.modified_record}=Cat. source:=>{ct_fld.cataloging_source}<=")
#         #Change values
#         ct_fld.date1 = '??uu'
#         ct_fld.date2 = '????'
#         #Add modified data to records 008
#         record['008'].data = ct_fld
#         #Print modifications
#         print("=============================================")
#         print (f"New Date1:=>{ct_fld.date1}<= New Date2:=>{ct_fld.date2}<=")
#         print(f"Modified Field:=>{record['008'].data}<=") 
#         user_input = input("Press any key to continue ")
#         print("=============================================")
        
        
#       if test_auth008:
#         #Authority records 008 data
#         print(f"Auth Field: {record['008'].data}")      
#         fld = record['008']
#         ct_fld = control_auth008.Field008(record['008'].data)
#         print (f"Field length: {len(str(ct_fld))}")
#         print (f"Date entered: {ct_fld.date_entered}")
#         #Change values
#         ct_fld.date_entered = '123456'
#         print (f"New Date entered{ct_fld.date_entered}")
#         user_input = input("Press any key to continue ")
