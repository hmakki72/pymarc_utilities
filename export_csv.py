# This file is part of pymarc. It is subject to the license terms in the
# LICENSE file found in the top-level directory of this distribution and at
# https://opensource.org/licenses/BSD-2-Clause. pymarc may be copied, modified,
# propagated, or distributed according to the terms contained in the LICENSE
# file.
#Must install PyMARC 
#PyMARC API documentation https://pymarc.readthedocs.io/en/latest/#api-docs
#

import csv
import uuid
import os


from pymarc import *

class EXPORT_CSV:
 """Export MARC record data and structure to CSV files.

 Create an instance with the destination CSV filename, then call an export
 method with the records and tags or subfields to include. Export methods
 overwrite the configured output file.

 Available exports:
     - ``normalized_fields_to_csv`` writes selected fields as columns.
     - ``subfields_to_csv`` writes selected subfield values as columns.
     - ``duplicate_values_to_csv`` writes values that occur more than once.
     - ``db_normalized_to_csv`` writes a row-oriented record representation.
     - ``normalized_fieldStructure_to_csv`` counts selected fields per record.
     - ``normalized_recordStructure_to_csv`` lists selected subfield occurrences
       and their repetition numbers.

 The ``csv_filename`` property exposes the configured output filename.
 """

 def __init__(self, value: str) -> None:
    """Initialize the exporter with the destination CSV filename.

    Args:
        value: Path where export methods will write their CSV output.
    """
    self._csv_filename = value
           
 @property
 def csv_filename(self) -> str:
    """Return the configured destination CSV filename."""
    return self._csv_filename

 @csv_filename.setter
 def csv_filename(self, value: str) -> None:
    """Set the destination filename if the given path already exists.

    Args:
        value: Existing path to use as the CSV destination.
    """
    if self.is_file_found (value):
           self._csv_filename = value
 
 #Functions
 def is_file_found(self, value: str) -> bool:
    """Return whether a filesystem path exists.

    Args:
        value: Path to check.
    """
    if os.path.exists(value):
        return (True)
    else:
        return (False)

 def normalized_fields_to_csv (self, records_list, tags_list):
  """Write formatted field text for the selected tags to CSV columns.

  Args:
      records_list: MARC records to export.
      tags_list: Field tags to use as CSV column headers.
  """
  fieldnames=[]
  with open(self._csv_filename, 'w', newline='') as csvfile:
    d = {} #Empty dictionary

    #Create CSV column headers
    for header in tags_list:
     fieldnames.append (header)
     
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader() 
    #loop on records and fields
    for rec in records_list:
     for fld in rec:
      #Check if the tag is in the list of tags
      if fld.tag in tags_list:
       #format_field() strips all subfield codes
       if fld.tag in d:
        #update value if the key exists
        d.update({fld.tag:fld.format_field()}) 
        #format_field() is a pymarc function that strips all subfield codes
       else:
        #add dictionary key and value 
        d[fld.tag] = fld.format_field()
     #print (d)
     writer.writerow(d)
      
 def subfields_to_csv (self, records_list, tags_subfields_list):
  """Write selected subfield values to tag-and-code CSV columns.

  Args:
      records_list: MARC records to export.
      tags_subfields_list: Lists whose first item is a tag and remaining
          items are subfield codes, e.g. ``[["245", "a", "b"], ["300", "a"]]``.
  """
  fieldnames=[]
  with open(self._csv_filename, 'w', newline='') as csvfile:
    d = {} #Empty dictionary
    
    #Create CSV column headers
    for tag in tags_subfields_list:
     for subfld_code in tag:
      if subfld_code!=tag[0]:
       fieldnames.append (tag[0]+subfld_code)
    #    
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader() 
    
    #Create CSV data
    #loop on records
    for rec in records_list:
     #Loop on tags
     for tag in tags_subfields_list:     
       
       for fld in rec.get_fields(tag[0]):
         #loop on subfields
         for subfld_code in tag:
         #
             
           if subfld_code!=tag[0]:
            for sbfld in fld.get_subfields(subfld_code):
              #print (f"header: {tag[0]+subfld_code} - value: {sbfld}") 
              d[tag[0]+subfld_code] = rec[tag[0]][subfld_code]
     #print (d)  
     writer.writerow(d)

 def duplicate_values_to_csv(self, records_or_filename, fields_to_check):
  """Write duplicate MARC values and their record IDs to the CSV file.

  Values are compared separately for each tag and subfield. The CSV contains
  one row for each record occurrence of a value that appears more than once.

  Args:
      records_or_filename: MARC records, or the path to a MARC file.
      fields_to_check: A control-field tag, a mapping from a data-field tag
          to subfield codes, or a list combining these forms. For example:
          ``["001", {"020": ["a", "z"]}]``.

  Raises:
      TypeError: If the input records or field specifications have an
          unsupported type.
      ValueError: If a tag or subfield specification is invalid, or a record
          lacks control field 001.
      OSError: If the MARC input file cannot be opened.
  """
  if isinstance(fields_to_check, str):
   field_specs = [fields_to_check]
  elif isinstance(fields_to_check, dict):
   field_specs = [{tag: codes} for tag, codes in fields_to_check.items()]
  elif isinstance(fields_to_check, (list, tuple)):
   field_specs = list(fields_to_check)
  else:
   raise TypeError("fields_to_check must be a tag, mapping, or list of field specs")

  normalized_specs = []
  for spec in field_specs:
   if isinstance(spec, str):
    tag = spec
    subfield_codes = [None]
   elif isinstance(spec, dict) and len(spec) == 1:
    tag, codes = next(iter(spec.items()))
    if not isinstance(codes, (list, tuple)) or not codes:
     raise ValueError(f"Data field {tag} requires a non-empty list of subfield codes")
    subfield_codes = list(codes)
   else:
    raise ValueError(
     "Each field spec must be a control-field tag or a one-tag mapping "
     "to subfield codes"
    )

   if not isinstance(tag, str) or len(tag) != 3 or not tag.isdigit():
    raise ValueError(f"Invalid MARC tag: {tag!r}")
   is_control_tag = tag.startswith("00")
   if is_control_tag and subfield_codes != [None]:
    raise ValueError(f"Control field {tag} does not have subfields")
   if not is_control_tag and subfield_codes == [None]:
    raise ValueError(f"Data field {tag} requires subfield codes")

   for subfield_code in subfield_codes:
    if subfield_code is not None and (
     not isinstance(subfield_code, str) or len(subfield_code) != 1
    ):
     raise ValueError(
      f"Invalid subfield code {subfield_code!r} for field {tag}"
     )
    field_spec = (tag, subfield_code)
    if field_spec not in normalized_specs:
     normalized_specs.append(field_spec)

  if not normalized_specs:
   raise ValueError("At least one field must be specified")

  if isinstance(records_or_filename, (str, os.PathLike)):
   input_filename = os.fspath(records_or_filename)
   if os.path.abspath(input_filename) == os.path.abspath(self._csv_filename):
    raise ValueError("The MARC input file and CSV output file must be different")
   try:
    fh = open(input_filename, "rb")
   except OSError as exc:
    raise OSError(f"Unable to open MARC file {input_filename!r}: {exc}") from exc
   with fh:
    occurrences = self._collect_duplicate_occurrences(
     MARCReader(fh), normalized_specs
    )
  elif isinstance(records_or_filename, list):
   occurrences = self._collect_duplicate_occurrences(
    records_or_filename, normalized_specs
   )
  else:
   raise TypeError("records_or_filename must be a list of records or a filename")

  with open(self._csv_filename, "w", newline="", encoding="utf-8") as csvfile:
   writer = csv.writer(csvfile)
   writer.writerow(["control_field001", "tag", "subfield", "value"])
   for (tag, subfield_code, value), control_numbers in occurrences.items():
    if len(control_numbers) > 1:
     for control_number in control_numbers:
      writer.writerow([control_number, tag, subfield_code or "", value])
  
 def _collect_duplicate_occurrences(self, records, normalized_specs):
  """Group selected field values by tag and subfield.

  Args:
      records: Iterable of MARC records to inspect.
      normalized_specs: ``(tag, subfield_code)`` pairs; ``None`` denotes a
          control field.

  Returns:
      A mapping from each selected value to the control numbers of records
      containing it.
  """
  occurrences = {}
  for record_number, record in enumerate(records, start=1):
   if record is None:
    continue
   control_fields = record.get_fields("001")
   if not control_fields or control_fields[0].data is None:
    raise ValueError(f"Record {record_number} is missing control field 001")
   control_number = control_fields[0].data

   for tag, subfield_code in normalized_specs:
    for field in record.get_fields(tag):
     if subfield_code is None:
      if not field.is_control_field():
       raise ValueError(f"Field {tag} is not a control field")
      values = [field.data] if field.data is not None else []
     else:
      if field.is_control_field():
       raise ValueError(f"Field {tag} is a control field and has no subfields")
      values = field.get_subfields(subfield_code)

     for value in values:
      key = (tag, subfield_code, value)
      occurrences.setdefault(key, []).append(control_number)

  return occurrences

      
 def db_normalized_to_csv (self, records_list):
  """Write records as sequenced rows linked by generated primary keys.

  Each record's leader, fields, and subfields are written as rows with the
  record's control number from field 001. Tag and subfield order is retained.

  Args:
      records_list: MARC records to export.
  """
  fieldnames=[]
  with open(self._csv_filename, 'w', newline='') as csvfile:
    d = {} #Empty dictionary
    
    #Create CSV column headers
    fieldnames=["PK","001","Tag_Sequence","Tag",
                "Ind1","Ind2", "Subfield_Squence",
                "Subfield_code","Field_Value"] 
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader() 
    
    #Loop on records in records list
    for rec in records_list:
     PK = uuid.uuid4().hex #Create a unique PK for the record
     tag001=rec['001'].data #Get record control number
    
     tag =""
     tag_Sequence=0
     ind1=""
     ind2=""
     subfield_code=""
     subfield_Squence=0
     field_Value=""
       
     #add record leader to dictionary key and value
     d['PK']=PK #Primary Key for the record
     d['001']= tag001    
     d['Tag_Sequence'] = tag_Sequence
     d['Tag'] = "LDR"
     d['Field_Value']=str(rec.leader)
     writer.writerow(d) #Write row to the csv file
     #Loop on fields in a record
     for fld in rec:
      tag = fld.tag
      
      if fld.tag !='001': #Do not add a row for 001 field
        tag_Sequence += 1
        subfield_Squence=0
        #add dictionary key and value
        d['PK']=PK
        d['001']= tag001  
        d['Tag'] = fld.tag       
        d['Tag_Sequence'] = tag_Sequence
        if fld.is_control_field():
           field_Value= rec[fld.tag].data 
           #
           d['Field_Value']=field_Value
           writer.writerow(d)
        else: #Not a control field 00X
           #Add subfields           
           for subfld in fld:
               subfield_Squence +=1
               subfield_code = subfld[0]
               field_Value = subfld[1]
               #
               d['Ind1'] = fld.indicators[0]
               d['Ind2'] = fld.indicators[1]
               d['Subfield_code']= subfld[0]
               d['Field_Value']= subfld[1]
               d['Subfield_Squence']= subfield_Squence
               writer.writerow(d)     




 #The following function is similar to normalized_fields_to_csv but it counts the number of fields in a record for each tag in tags_list,
 #and saves the field into a csv file.
 def normalized_fieldStructure_to_csv(self, records_list, tags_list):
  """Write a per-record count for each selected field tag.

  The output includes the record's 001 value and one count column per tag.
  This method prepends ``"001"`` to ``tags_list`` and therefore mutates it.

  Args:
      records_list: MARC records to export.
      tags_list: Field tags to count.
  """
  fieldnames=[]
  tags_list.insert(0, "001") #Add 001 to the header's list

  with open(self._csv_filename, 'w', newline='') as csvfile:
    d = {} #Empty dictionary

    #Create CSV column headers
    for header in tags_list:
     fieldnames.append (header)
     
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader() 

    #loop on records and fields
    for rec in records_list:
     for headertag in tags_list:
      if headertag=='001':
        d[headertag] = rec['001'].data #Get record control number #001 is always one field in a record
      else:
        d[headertag] = len(rec.get_fields(headertag))
     
     #print (d)
     writer.writerow(d)

 def normalized_recordStructure_to_csv(self, records_list, tags_subfields_list):
  """Write one row per selected subfield occurrence.

  Each row contains the record's 001 value, tag, subfield code, and that
  subfield's repetition number within the record.

  Args:
      records_list: MARC records to export.
      tags_subfields_list: ``"001"`` and mappings of tags to selected
          subfield codes, e.g. ``["001", {"020": ["a", "z"]}]``.

  Raises:
      ValueError: If a field specification is invalid or a record lacks 001.
  """
  selected_codes = {}
  for field_spec in tags_subfields_list:
   if field_spec == "001":
    continue
   if not isinstance(field_spec, dict) or len(field_spec) != 1:
    raise ValueError(
     "Each field spec must be '001' or a one-tag mapping to subfield codes"
    )

   tag, subfield_codes = next(iter(field_spec.items()))
   if not isinstance(tag, str) or len(tag) != 3 or not tag.isdigit():
    raise ValueError(f"Invalid MARC tag: {tag!r}")
   if tag.startswith("00"):
    raise ValueError(f"Control field {tag} cannot have subfield codes")
   if not isinstance(subfield_codes, (list, tuple)) or not subfield_codes:
    raise ValueError(f"Data field {tag} requires subfield codes")
   if any(
    not isinstance(code, str) or len(code) != 1
    for code in subfield_codes
   ):
    raise ValueError(f"Invalid subfield code for field {tag}")

   selected_codes.setdefault(tag, [])
   for code in subfield_codes:
    if code not in selected_codes[tag]:
     selected_codes[tag].append(code)

  with open(self._csv_filename, "w", newline="", encoding="utf-8") as csvfile:
   writer = csv.writer(csvfile)
   writer.writerow([
    "RecordID001",
    "tag",
    "subfield_code",
    "subfiede_code_repeatition",
   ])

   for record_number, record in enumerate(records_list, start=1):
    control_fields = record.get_fields("001")
    if not control_fields or control_fields[0].data is None:
     raise ValueError(f"Record {record_number} is missing control field 001")
    record_id = control_fields[0].data
    repetitions = {}

    for tag, subfield_codes in selected_codes.items():
     for field in record.get_fields(tag):
      for subfield in field:
       subfield_code = subfield[0]
       if subfield_code in subfield_codes:
        key = (tag, subfield_code)
        repetitions[key] = repetitions.get(key, 0) + 1
        writer.writerow([
         record_id,
         tag,
         subfield_code,
         repetitions[key],
        ])


