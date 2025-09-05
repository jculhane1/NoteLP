
import sys, os, csv, re, shutil, copy
from search_constants import *
##import search_util_1
from search_util_1 import read_storage_file_match_list
from search_util_2 import get_one_admission_subject_ids
from escape_MIMIC import escape_MIMIC_deidentified_data

data_path=r"C:/Users/johnc/Documents/mimic/"
program_path=r"C:/Users/johnc/Documents/note search/"
sys.path.append(program_path)


#make a dictionary of the original text context of the search terms for all storage file patients
#key is patient id
#val is set of original text strings
#used to list the note text context for ICD9/note discrepancies
def make_file_match_dict(file_match_list):
    file_match_dict={}
    for line in file_match_list:
        status=line["status"][0]
        subject_id=line["patient_number"]
        original_text=line["original_text"]
        if(subject_id not in file_match_dict):
            file_match_dict[subject_id]=set()
        file_match_dict[subject_id].add(status+"    "+original_text)
    return file_match_dict

#prints a report of the status and original text per patient in the storage file
#used to resolve status discrepancies
def make_status_report(storage_file,report_file):
    file_match_list=read_storage_file_match_list(storage_file,unclassified_only=False)
    file_match_dict=make_file_match_dict(file_match_list)

    with open(report_file, "w", newline='') as rep_file:
        for key,val in file_match_dict.items():
            rep_file.write(key+"\n")
            for line in val:
                rep_file.write(line+"\n")
            rep_file.write("\n\n\n")


#prints text in lines of length up to line_len
#lines end at word boundaries
def print_lines(txt,line_len,rep_file):
    text_list=txt.split()
    text_line=""
    for word in text_list:
        if( (len(text_line)+len(word)) > line_len):
            if(rep_file==None):
                print("   ",text_line)
            else:
                rep_file.write("   "+text_line+"\n")
            text_line=""
        text_line+=(word+" ")
    if(rep_file==None):
        print("   ",text_line)
    else:
        rep_file.write("   "+text_line+"\n")


#identify any elements of the specific search dict in the note
#use this to print the note highlighting the matches
#make a list of the indices of the matches so it can be sorted
#use the sorted list of indices to print the note highlighting the matches in the order found in the note
def search_note(note_text,specific_search_dict):
    match_ind_list=[]
    for key,value in specific_search_dict.items():
        status=value
        pattern=key
        #if the same expression matches more than one pattern, count it as one instance
        search_ind=0
        while(True):
            pattern_ind=note_text.find(pattern,search_ind)
            if(pattern_ind==-1):
                break
            match_ind_list.append([pattern_ind,status,pattern])
            search_ind=pattern_ind+len(pattern)
    match_ind_list.sort()
    no_overlap_match_ind_list=elim_overlap(match_ind_list)
    return no_overlap_match_ind_list



def write_note_header(row,rep_file,match_ind_list):
    status_dict = { key : 0 for key in note_description_dict }
    #write note header
    for word in row[:4]:
        rep_file.write(word+"\n")
    #write status of note based on presence of phrases with assigned status
    for line in match_ind_list:
        status= line[1]
        status_dict[status]=1
    for key,value in status_dict.items():
        if(value>0):
            try:
                rep_file.write(note_description_dict[key]+"\n")
            except:
                print(f"wrong key={key}")


#use match ind list to write the entire note separated by matched phrases
#write:
#text up to the first match
#status and match with stars to demarcate the phrase
#text between matches
#end of note text

def write_note(note_match_dict,row,rep_file):
    note_text=row[4]
    match_ind_list=search_note(note_text,note_match_dict) #search for matches in the note
    write_note_header(row,rep_file,match_ind_list)
    #write body of note text separated by search phrase matches with stars
    start_ind=0
    for line in match_ind_list:
        match_ind=line[0]
        status=line[1]
        match=line[2]
        print_lines(note_text[start_ind:match_ind],60,rep_file)
        rep_file.write(status+"  ****"+match+"***"+"\n")
        start_ind=match_ind+len(match)
    print_lines(note_text[start_ind:],60,rep_file)
    rep_file.write("\n\n")

#identify overlapping matches of search terms in the note text   
#if 2 search terms match the same phrase we do not want to count both of them
def check_overlap(search_ind,match_ind_list):
    for line in match_ind_list:
        match_ind=line[0]
        match=line[2]
        if(search_ind>=match_ind and search_ind<(match_ind+len(match))):
            return True
    return False    

def elim_overlap(match_ind_list):
    new_list=[]
    for line in match_ind_list:
        start_ind=line[0]
        if(check_overlap(start_ind,new_list)==False):
            new_list.append(line)
    return new_list
        
   


#make a dictionary of all notes (identified by patient,date) with at least one match   
#the value is another dictionary whose key is the context group
#this sub-dictionary contains the status and compiled regex pattern for all matches found in that note
#used for making the whole note report
def make_note_report_dict(file_match_list):
    note_report_dict={}
    for line in file_match_list:
        report_key=line["unique_note_id"]
        if(report_key not in note_report_dict):
            note_report_dict[report_key]={}
        status_code=line["status"][0]
        context_group=line["context_group"]
        note_report_dict[report_key][context_group]=status_code
    return note_report_dict
        

def elim_d(file_match_list):
    filtered_file_match_list=[]
    for line in file_match_list:
        if(line["status"]!="d"):
            filtered_file_match_list.append(line)
    return filtered_file_match_list



#make a list of the matched phrases in the note with the 
#indices of the start of each match,
#the status of the match,
#and the matching pattern
#use this list to display the note with the match patterns highlighted
def display_note(wdir,file_match_list,source_file,show_d):
    #make sure search list is set up correctly
    print("Displaying notes with matches.")
    if(show_d==False):
        file_match_list=elim_d(file_match_list)
    note_report_dict=make_note_report_dict(file_match_list)
    with open(wdir.pattern_check_file_path, "w") as rep_file:
        with open(source_file) as csvfile:
            reader = csv.reader(csvfile)
            for ind,row in enumerate(reader):
                if(len(row)<5):
                    continue
                if( (ind%10000) ==0):
                    print(ind)
                report_key=row[0]
                if(report_key in note_report_dict):
                    print("writing note")
                    write_note(note_report_dict[report_key],row,rep_file) 


#display notes for specific patients and dates with no processing
def display_specific_note(output_file,specific_id,specific_charttime):
    with open(output_file, "w") as rep_file:
        with open(f"{data_path}processed_delirium_notes.csv") as csvfile:
            reader = csv.reader(csvfile)
            for ind,row in enumerate(reader):
                if(len(row)<5):
                    continue
                if( (ind%10000) ==0):
                    print(ind)
                patient_number=row[1]
                date=row[2]
                note_type=row[3]
                note_text=row[4]
                #only write the note if all notes are selected or if this specific note is selected
                if( (patient_number==specific_id) and  (specific_charttime=="all" or date.startswith(specific_charttime)) ):
                    rep_file.write(patient_number+" "+date+" "+note_type+"\n")
                    rep_file.write(note_text+"\n\n")



#test whether any patterns in the subset list match the subset pattern
#used to match subsets of search terms in count matches
#when the file match list was generated with a list of search terms
def check_subset_pattern(search_pattern,subset_list):
    for subset_pattern in subset_list:
        search_obj=re.search(subset_pattern,search_pattern,re.IGNORECASE)
        if(search_obj!=None):
            return search_obj
    return None        




#make a dictionary of each patient with a match of the search term
#used to count and report the number of matches
#will be used to loop through the whole database to flag patients positive for event or condition
#use subset pattern to match a subset of search terms in a file match list produced by a combined search

def file_match_to_report_dict(file_match_list,subset_pattern):
    if(type(subset_pattern)!=list):
        subset_pattern=[subset_pattern]
    print("Writing patient_status list.")
    report_dict={}
    status_dict = { key : 0 for key in note_description_dict }
    for line in file_match_list:
        if(subset_pattern[0]!="all"):
            search_obj=check_subset_pattern(line["search_pattern"],subset_pattern)
            if(search_obj==None):
                continue
        status=line["status"]
        status_code=status[0]
        identifier=line["patient_number"]
        if(identifier not in report_dict):
            report_dict[identifier]=copy.deepcopy(status_dict)
        report_dict[identifier][status_code]+=1
    return(report_dict)



#counts matched phrases for the series of notes, days, or patients in the report
#report list is phrase level report
#summary of phrase level report

def print_count_line(count_dict,key,value,level):
    for key,value in note_description_dict.items():
        num_events=count_dict[key]
        if(num_events==1):
            plural=""
        else:
            plural="s"
        print(f"{num_events} description{plural} of {level}{plural} with {value}")
    print("\n")
   

#report the number of instances of each status
#instance can be event or patient
def count_matches(report_dict):
    event_count_dict = { key : 0 for key in note_description_dict }
    patient_count_dict = { key : 0 for key in note_description_dict }
    for key,value in report_dict.items():
        for k in value:
            if(value[k]>0):
                patient_count_dict[k]+=1
            event_count_dict[k]+=value[k]
    print("\nEvent report.  May be multiple events per patient.\n")
    print_count_line(event_count_dict,key,value,"event")
    print("\nPatient report.  Any instance of event or condition per patient.\n")
    print_count_line(patient_count_dict,key,value,"patient")

       


#makes a subset of the raw notes
#consisting of only the notes containing a match for the project
#used to make display_note faster
def make_note_subset(term_list,max_notes,max_screened_patients,max_positive_patients,one_admission_only,output_file):
    print("Exploring data for note subset")
    if(one_admission_only==True):
        print("Building one-admission set")
        one_admission_set=get_one_admission_subject_ids(dx_list=None)
    screened_subject_id_set=set()
    positive_subject_id_set=set()
    subject_id_set=set()
    if(type(term_list)!=list): #can pass a string or a list of strings
        term_list=[term_list]
    prog_list=[]
    #regex compile search terms
    for search_term in term_list:
        try:
            re_pattern=re.compile(search_term,re.IGNORECASE)
            prog_list.append(re_pattern)
        except:
            print(f"regex error for search term: {search_term}")
            continue
    with open(output_file, "w") as rep_file:
        writer = csv.writer(rep_file,  delimiter=',', quotechar='"', lineterminator='\n')
        with open("C:/Users/johnc/Documents/mimic/processed_delirium_notes.csv") as csvfile:
            reader = csv.reader(csvfile, delimiter=',', quotechar='"')
            for counter,row in enumerate(reader):
                #blank lines
                if(len(row)<5):
                    continue
                if( (counter%10000) ==0):
                    print(counter)
                subject_id=row[1]
                if( (one_admission_only==True) and (subject_id not in one_admission_set) ):
                    continue
                #if the search reaches max screened or max positive patients, stop screening
                if( (len(screened_subject_id_set)<max_screened_patients) and (len(positive_subject_id_set)<max_positive_patients) ):
                    screened_subject_id_set.add(subject_id)
                if(subject_id not in screened_subject_id_set):
                    continue
                if(counter>max_notes):
                    break
                txt=row[4]
                for prog in prog_list:
                    search_obj=prog.search(txt)
                    if(search_obj!=None):
                        if(len(positive_subject_id_set)<max_positive_patients):
                            positive_subject_id_set.add(subject_id)
                        if(subject_id in positive_subject_id_set):
                            writer.writerow(row)
                            writer.writerow(["\n\n\n\n\n"])
                        break
    #save screened patients to look for false negative note findings, for example ICD9 search
    screened_id_filename=output_file.split(".")[0]+"_screened.csv"
    with open(screened_id_filename, 'w', newline='\n') as csvfile:
        writer = csv.writer(csvfile, delimiter=',',quotechar='"', quoting=csv.QUOTE_MINIMAL)
        for subject_id in screened_subject_id_set:
            writer.writerow([subject_id])

#returns a subset of file match list
#with lines containing the specified pattern in the original or cleaned text
def filter_file_match_list(file_match_list,pattern):
    pattern=escape_MIMIC_deidentified_data("[**","**]",pattern)
    filtered_list=[]
    for line in file_match_list:
        search_obj=re.search(pattern,line["original_text"],re.IGNORECASE)
        if(search_obj!=None):
            filtered_list.append(line)
        else:
            search_obj=re.search(pattern,line["cleaned_text"],re.IGNORECASE)
            if(search_obj!=None):
                filtered_list.append(line)
    return(filtered_list)        
        


#sort search list in reverse order of length 
#return startind and status from check search list

#note level list
#subject_id,date_time (note identified by date_time),number of phrases of each status, overall status of note

#day level list
#subject_id,date (eventually day of admission),number of notes of each status, overall status of day

#admission level list
#subject_id,date,number of days of each status, overall status of admission

#patient level list (equivalent to having a history of the condition)
#subject_id, number of admissions with each status 





