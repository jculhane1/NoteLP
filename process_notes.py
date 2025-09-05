
import sys, os, csv, re, shutil


#to be replaced with a space

space_chars=[
    "&",
    "@",
    "~",
    ":",
    "^",
    "#",
    ]
##    "-",
##    "(",
##    ")",
#    "\"",
#    r"\/",
#    r"\.",
#    r"\;",


#read in the original MIMIC free text notes from the D drive used for data storage
#perform processing apprpriate for every search
#so far just removing double spaces
#write to a processed note file on the solid state drive
def process_notes(processed_file_name,num_cases):
    note_id_dict={}
    with open(processed_file_name, "w") as processed_note_file:
        with open("D:/Documents/Documents/mimic/delirium_notes.csv") as note_file:
            for ind,row in enumerate(note_file):
                if( (ind%10000)==0):
                    print(ind)
                if(ind>num_cases):
                    break
                for rep_char in space_chars:
                    row=row.replace(rep_char," ")
                row=row.replace('\\',' ')
                while("  " in row):
                    row=row.replace("  "," ")                
                processed_note_file.write(row)


#process_notes(1000000,f"{data_path}processed_delirium_notes.csv")
#process_notes(r"C:/Users/johnc/Documents/mimic/processed_delirium_notes.csv",1000000)


#make a unique note identifier consisting of the patient ID, date, and numerical sequence of notes from a given date
#save it as the first variable of each case
def make_unique_note_id(num_cases,output_file):
    print("Making unique ID for each note")
    note_id_dict={}
    with open(output_file, "w") as rep_file:
        writer = csv.writer(rep_file,  delimiter=',', quotechar='"', lineterminator='\n')
        with open("C:/Users/johnc/Documents/mimic/processed_delirium_notes.csv") as csvfile:
            reader = csv.reader(csvfile, delimiter=',', quotechar='"')
            for counter,row in enumerate(reader):
                if( (counter%10000) ==0):
                    print(counter)
                if(counter>num_cases):
                    break
                note_day_key=row[0]+row[1]
                if(note_day_key in note_id_dict):
                    note_id_dict[note_day_key]+=1
                else:
                    note_id_dict[note_day_key]=0
                unique_note_id=note_day_key+"_"+str(note_id_dict[note_day_key])
                writer.writerow([unique_note_id]+row)

make_unique_note_id(1000000,r"C:/Users/johnc/Documents/mimic/processed_delirium_notes1.csv")




