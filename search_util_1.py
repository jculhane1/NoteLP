# -*- coding: utf-8 -*-
"""
Created on Sun Dec  4 18:45:22 2022

"""

import sys, os, csv, re, copy
program_path=r"C:/Users/johnc/Documents/note search/"

sys.path.append(program_path)

util_path=r"C:/Users/johnc/Documents/python util/"
sys.path.append(util_path)


import search_constants
from new_clean_text import *
from gen_util import read_list
from escape_MIMIC import escape_MIMIC_deidentified_data


#find longest word in string that does not contain any regex operator
#used to identify a word in a search pattern that must exist in the text to find a match
#speeds up assign_text

text_split_list=[
    r". ",
    r'\"',
    r'(',
    r')',
    r'.',
    r'*',
    r'-',
    r';',
    r" ",
    ]


pattern_split_list=[
    r"? ?",
    r"\b",
    r"}",
    r'\(',
    r'\)',
    r'\.',
    r'\*',
    r'\-',
    r';',
    r" ",
    ]


def list_split(source_list,divider):
    new_list=[]
    for word in source_list:
        word_list=word.split(divider)
        cleaned_word_list=[item for item in word_list if item!=" " and item!="" ]
        new_list.extend(cleaned_word_list)
    return new_list

def text_split(pattern,divider_list):
    new_list=[pattern]
    for divider in divider_list:
        new_list=list_split(new_list,divider)
    return new_list


#returns the longest non-regex word in a string
#omit last word so that partial matches of the last word will work.
#For example, if the pattern ends in a period.
def find_token(text_string,divider_list):
    low_text_string=text_string.lower()
    word_list=text_split(low_text_string,divider_list)
    longest_non_regex_word=""
    for word in word_list[:-1]:
        if(word!=re.escape(word)):
            continue
        if(len(word)>len(longest_non_regex_word)):
            longest_non_regex_word=word
    return longest_non_regex_word   


def write_search_file(search_file_name,comment_list,search_list,eliminate_unclassified):
    with open(search_file_name, "w") as rep_file:
        for line in comment_list:
            rep_file.write(line+"\n")
        last_status=""
        for line in search_list:
            status=line[0]
            if(eliminate_unclassified==True and status=="u"):
                continue
            if(status!=last_status):
                rep_file.write("\n")
                last_status=status
            if(len(line)==2):
                rep_file.write(line[0]+","+line[1]+"\n")
            else:
                rep_file.write(line)


#extracts the list of search terms from the search file
#used for raw data search when you have the search file but not the storage file
def get_header_info(filename,data_element):
    search_term_list=[]
    try:
        with open(filename, "r") as f:
            file_list= f.readlines()
    except:    
        print(f"get header info - File \"{filename}\" not found")
        return(search_term_list)
    for line in file_list:
        line=line.strip()
        line=line.rstrip("\n")
        if( line.startswith(data_element)):
            line_list=line.split(":",1)
            search_term=line_list[1]
            search_term_list.append(search_term)
    return(search_term_list)



#stores the frequency of matched context patterns; used for debugging
def record_assignment_history(pattern,status,assignment_history_dict):
    if pattern in assignment_history_dict:
        assignment_history_dict[pattern][0]+=1
    else:
        assignment_history_dict[pattern]=[1,status]


def write_assignment_history_dict(assignment_history_dict):
    with open("C:/Users/johnc/Documents/note search/assignment history/assignment history.txt", "w") as rep_file:
        ah_list=[]
        for key,val in assignment_history_dict.items():
            pattern=key
            frequency=val[0]
            status=val[1]
            sub_line=[status,frequency,pattern]
            ah_list.append(sub_line)
        ah_list.sort(reverse=True)
        last_status=""
        status_count=0
        for ind,line in enumerate(ah_list):
            status=line[0]
            frequency=line[1]
            pattern=line[2]
            if(status!=last_status and ind>0):
                rep_file.write(f"\nThe {last_status} count is {status_count}.\n\n\n")
                status_count=0
            status_count+=frequency
            last_status=status
            rep_file.write(status+"     "+str(frequency)+"     "+pattern+"\n")
        rep_file.write(f"\nThe {last_status} count is {status_count}.")

#compiles the regex patterns in the search list to run faster
def compile_search_list(search_list):
    print("Compiling search list...")
    regex_error_set=set()
    comp_search_list=[]
    for line in search_list:
        status=line[0]
        pattern=line[1]
        if("case_sens" in status[1:]): #specify case sensitive.  Default is case insensitive
            local_case_handling=0
        else:
            local_case_handling=re.IGNORECASE
        try:
            prog=re.compile(pattern,local_case_handling)
        except:
            regex_error_set.add(pattern)
            continue
        #longest non-regex word
        word_token=find_token(pattern,pattern_split_list)
        comp_search_list.append([status,prog,word_token])
    write_regex_errors(regex_error_set,"compile regex error report","Check compile regex error report.")
    return tuple(comp_search_list)


def search_original_line(file_line,search_line,regex_error_set):
    start_in_original_text=file_line["start_in_original_text"]
    testing_status=search_line[0]
    prog=search_line[1]
    try:
        line_search_list=list(prog.finditer(file_line["original_text"]))
    except:
        print(f"original text regex error {prog.pattern}")
        regex_error_set.add(prog.pattern)
        line_search_list=[]
    for search_obj in line_search_list: #a pattern may have several matches in the same line
        #make sure the pattern match falls within the context match.  Avoid blocking matches.
        if(start_in_original_text>=search_obj.start() and start_in_original_text<=search_obj.end()):
            file_line["status"]=testing_status
            file_line["context_pattern"]=prog.pattern
            file_line["context_group"]=search_obj.group()
            break
    return file_line["status"],prog.pattern


def search_cleaned_line(file_line,search_line,regex_error_set):
    start_in_original_text=file_line["start_in_original_text"]
    cleaning_record_list=file_line["cleaning_record_list"]
    testing_status=search_line[0]
    prog=search_line[1]
    try:
        line_search_list=list(prog.finditer(file_line["cleaned_text"]))
    except:
        print(f"cleaned text regex error {prog.pattern}")
        regex_error_set.add(prog.pattern)
        line_search_list=[]
    for search_obj in line_search_list: #context pattern found in either original or cleaned text
        start_ind=search_obj.start()
        end_ind=search_obj.end()
        adjusted_start_ind=get_original_index(start_ind,cleaning_record_list)
        adjusted_end_ind=get_original_index(end_ind,cleaning_record_list)
        if(start_in_original_text>=adjusted_start_ind and start_in_original_text<=adjusted_end_ind):
            file_line["status"]=testing_status
            file_line["context_pattern"]=prog.pattern
            file_line["context_group"]=file_line["original_text"][adjusted_start_ind:adjusted_end_ind]
            break
    return file_line["status"],prog.pattern




#assigns context status for the search term for each instance in the text
#if assigned status seems wrong, enter a phrase from the original text as debug_text
#to print the matching history
def assign_status(file_match_list,search_list,reset_all_status_codes):
    print("Assign status")
    regex_error_set=set()
    assignment_history_dict={}
    comp_search_list=compile_search_list(search_list)
    if(reset_all_status_codes==True):
        for file_line in file_match_list:
            file_line["context_pattern"]=file_line["search_pattern"]
            file_line["context_group"]=file_line["search_pattern"]
            file_line["status"]="u"
    #use this set to screen for patterns that are not in the text, avoiding a regex search
    print("    Making text sets...")
    for file_line in file_match_list:
        low_original_text=file_line["original_text"].lower()
        word_list=text_split(low_original_text,text_split_list)
        word_set=set(word_list)
        file_line["original_word_set"]=word_set
    #for each line in file_match_list
    #loop through search list to match phrases containing the search term
    #search list must be sorted by priority
    print("    Assigning status...")
    for counter,file_line in enumerate(file_match_list):
        if( (counter%(1000)) ==0):
            print(counter)
        if(file_line["status"][0]=="u"):
            for search_line in comp_search_list:
                prog=search_line[1]
                word_token=search_line[2]
                pattern=prog.pattern
                #if the longest non-regex word in the search pattern is not in the text, there cannot be a match
                #if all words contain regex operators, token will be ""
                if(word_token!="" and word_token not in file_line["original_word_set"]):
                     continue
                new_status,new_pattern=search_original_line(file_line,search_line,regex_error_set)
                #if the pattern is not found in the original text, search the cleaned text
                if(new_status=="u"):
                    new_status,new_pattern=search_cleaned_line(file_line,search_line,regex_error_set)
                if(new_status!="u"):
                    #stores the frequency of matched context patterns for debugging
                    record_assignment_history(new_pattern,new_status,assignment_history_dict)
                    break
    sort_fml(file_match_list,"status")
    write_regex_errors(regex_error_set,"assignment regex error report","Check assignment regex error report.")
    write_assignment_history_dict(assignment_history_dict)





#removes unwanted characters and words from original text in file_match_list
#saves the cleaned text and the map to the original text at the end of each line
def clean_file_match_list(file_match_list,subst_dict):
    print("Cleaning text")
    for counter,line in enumerate(file_match_list):
        if( (counter%10000) ==0):
            print(counter)
        cleaning_record_list,cleaned_text=generate_cleaned_text(line["original_text"],subst_dict)
        line["cleaned_text"]=cleaned_text
        line["cleaning_record_list"]=cleaning_record_list
    return file_match_list






#initial search for the condition of interest

#original text searched, not cleaned text of entire note
#make initial search term inclusive enough with regex or lists of terms

#uses re finditer for multiple matches in the same note
#records the index of the note and lines extracted from the note
#does not screen for d's (different meaning status)

#note subset file stores a copy of all the notes that contain the search pattern.
#used to speed up searches for phrases that need more text to assign status
def explore_term(term_list,prev_chars,post_chars,note_source_file,case_handling):
    print("Exploring data for search term")
    if(type(term_list)!=list): #can pass a string or a list of strings
        term_list=[term_list]
    prog_list=[]
    for search_term in term_list:
        try:
            re_pattern=re.compile(search_term,case_handling)
            prog_list.append(re_pattern)
        except:
            print(f"regex error for search term: {search_term}")
            continue
    file_match_list=[]
    with open(note_source_file) as csvfile:
        reader = csv.reader(csvfile, delimiter=',', quotechar='"')
        for counter,row in enumerate(reader):
            if(len(row)<5):
                continue
            if( (counter%10000) ==0):
                print(counter)
            unique_note_id=row[0]
            txt=row[4]
            for prog in prog_list:
                note_list=list(prog.finditer(txt))
                for search_obj in note_list:
                    start=search_obj.start()-prev_chars
                    if(start<0):
                        adjusted_prev_chars=search_obj.start()
                        start=0
                    else:
                        adjusted_prev_chars=prev_chars
                    if(txt[start]==" "):
                        start+=1
                    end=search_obj.end()+post_chars
                    if(end>len(txt)):
                        end=len(txt)
                    literal_match=search_obj.group() #may contain regex codes embedded in the note
                    original_txt=txt[start:end]
                    #save this in case there are multiple matches in the original text
                    start_in_original_text=search_obj.start()-start
                    cleaned_txt=copy.deepcopy(original_txt)
                    file_match_list.append(dict(status="u",
                                                regex_pattern=search_term,
                                                search_pattern=literal_match,
                                                start_in_note=search_obj.start(),
                                                start_in_original_text=start_in_original_text,
                                                patient_number=row[1],
                                                date=row[2],
                                                unique_note_id=row[0],
                                                context_pattern=literal_match,
                                                context_group=literal_match,
                                                original_text=original_txt,
                                                cleaned_text=cleaned_txt,
                                                cleaning_record_list=[]))
    return file_match_list


def write_regex_errors(regex_error_set,file,message):
    if(len(regex_error_set)>0):
        with open("C:/Users/johnc/Documents/note search/regex files/regex errors.txt", "w") as rep_file:
            print(message)
            for line in regex_error_set:
                rep_file.write(line)
                rep_file.write("\n\n")


#used as key for sort utility to sort file_match_list by status, then note and subnote numbers
#puts blank status last
def status_sort(x):
    status=x["status"]
    if(status=="u"):
        status="z"
    note_num=x["patient_number"].zfill(5)
    return(status+note_num)

#used as key for sort utility to sort file_match_list by note and subnote numbers
def note_sort(x):
    note_num=x["patient_number"].zfill(5)
    subnote_num=x["date"].zfill(3)
    return(note_num+subnote_num)

#used to sort file_match_list by either status or note and subnote numbers
def sort_fml(file_match_list,sort_type):
    if(sort_type=="note"):
        file_match_list.sort(key=note_sort)
    elif(sort_type=="status"):
        file_match_list.sort(key=status_sort)
                

#like re.escape without escaping the spaces
def re_escape_nospace(string):
    string_list=string.split()
    e_string_list=[]
    for word in string_list:
        e_word=re.escape(word)
        e_string_list.append(e_word)
    escaped_string=" ".join(e_string_list)
    return escaped_string


#make a list of all the literal matches of phrases containing the seach term
def make_specific_search_list(file_match_list,output_file,convert_to_lower):
    print("Writing specific search list")
    specific_search_dict={}
    for line in file_match_list:
        if(line["status"][0]=="u"): #status unspecified
            continue
        context_group=re_escape_nospace(line["context_group"])
        specific_search_dict[context_group]=line["status"]
    specific_search_list=[[v,k] for k,v in specific_search_dict.items()]
    specific_search_list.sort()
    if(output_file!=None):
        with open(output_file, "w") as rep_file:
            writer = csv.writer(rep_file,  delimiter=',', quotechar='"')
            for line in specific_search_list:
                writer.writerow(line)
    return specific_search_list




#write the list of text strings where the search term was found
#only contains status, note identifiers, indices of matches in original text, and matched text
#output of explore term and assign status
#used to save the time of running these programs over and over
def write_storage_file_match_list(file,file_match_list):
    print(f"Writing storage file match list: {file}")
    with open(file, "w") as rep_file:
        for fcounter,line in enumerate(file_match_list):
            if( (fcounter%10000)==0):
                print(fcounter)
            for i,(k,v) in enumerate(line.items()):
                if(k=="original_text" or k=="cleaned_text"):
                        rep_file.write("\n"+v)
                elif(k=="cleaning_record_list"):
                        continue
                elif(k=="original_word_set"):
                        continue
                else:
                    if(i>0):
                        rep_file.write("||")
                    rep_file.write(str(v))
            rep_file.write("\n\n")
            
#to avoid altering regex codes such as (\S+\s+){0,2}
def to_lower_except_escape(string):
    last_char=""
    new_str=""
    for char in string:
        if(last_char!='\\'):
            char=char.lower()
        new_str=new_str+char
        last_char=char
    return new_str


#new status priority dictionary can be defined in the preset and search files
def revise_priority_dict(text_row):
    row=text_row.split(",") #3 elements in this type of line
    status_code=row[0][2]
    status_priority=int(row[1])
    search_constants.status_priority_dict[status_code]=status_priority


#sorts the search list by override status, status priority, then length of the pattern
#used when you want to see the shortest and simplest expressions first
def len_sort_func(line):
    status=line[0]
    status_code=status[0]
    pattern=line[1]
    if("override" in status):
        override="1"
    else:
        override="2"
    try:
        priority=search_constants.status_priority_dict[status_code]
    except:
        print("priority error:",line)
        priority=20
    return[override,priority,status,len(pattern)]


#get comments from search file list
#revise assignment priorities as specified in search file header comments
def get_comment_list(search_file_list):
    comment_list=[]
    for text_row in search_file_list:
        #redefine priority dictionary
        if(text_row.startswith(r"#$")):
            revise_priority_dict(text_row)
        if(text_row.startswith(r"#")):
            comment_list.append(text_row)
    return comment_list


#process and sort the search list
def sort_search_list(search_file_list):
    search_dict={}
    for text_row in search_file_list:
        status=text_row[0]
        pattern=text_row[1]
        first_char=status[0]
        if(first_char not in search_constants.status_priority_dict.keys()):
            print(f"status code not in dictionary for row: {text_row}")
        if("case_sens" not in status):
            pattern=to_lower_except_escape(pattern)
        while("  " in pattern):
            pattern=pattern.replace("  "," ")
        pattern=pattern.strip()
        #for regex patterns that make words optional, make the space between the words optional also
        pattern=pattern.replace(")? ?",")? ")
        pattern=pattern.replace(")? ",")? ?")
        pattern=escape_MIMIC_deidentified_data("[**","**]",pattern)
        if(pattern in search_dict and status!="u"):
            print(f"duplicate status for pattern: {pattern}")
        search_dict[pattern]=status
    search_list=[[v,k] for k,v in search_dict.items()]
    search_list.sort(key=len_sort_func)
    return search_list


#interprets commands in comment section
#condenses and sorts list
def process_search_list(search_file_list):
    comment_list=[]
    search_list=[]
    for text_row in search_file_list:
        text_row=text_row.rstrip("\n")
        text_row=text_row.rstrip()
        if( len(text_row)==0): #filter out blank rows
            continue
##        if(text_row.startswith(r"###")): #use to test subset of search phrases
##            break
        #redefine priority dictionary
        if(text_row.startswith(r"#$")):
            revise_priority_dict(text_row)
        if(text_row.startswith(r"#")):
            comment_list.append(text_row)
            continue
        row_list=text_row.split(",",1) #2 elements in this type of line; might be comma in regex pattern
        if(len(row_list)!=2): #screen out rows with incorrect format
            continue
        if(len(row_list[1])==0): #screen out status with no search term
            continue
        search_list.append(row_list)
    search_list=sort_search_list(search_list)
    return comment_list,search_list



#read a list of phrases that may contain the search term.
#used to assign the context status
#can write to a file to customize for current search

def read_search_file(filename):
    try:
        with open(filename) as f:
            search_file_list= f.readlines()
    except:
        print(f"Search file {filename} not found.")
        return [],[]
    print(f"Loading search list from {filename}.")
    comment_list,search_list=process_search_list(search_file_list)
    #write processed version back to the disk
    #write_search_file(filename,comment_list,search_list,eliminate_unclassified=True)
    return comment_list,search_list





#read search file of common status contexts
#replaces the wildcard *** in the preset list with the search term
def make_preset_search_list(preset_file,term_list):
    if(type(term_list)!=list): #can pass a string or a list of strings
        term_list=[term_list]
    try:
        with open(preset_file) as f:
            preset_file_list= f.readlines()
    except:
        print("No preset file.")
        return []
    print(f"\n\nCreating presets.")
    search_dict={}
    for search_term in term_list:
        for text_row in preset_file_list:
            if(len(text_row)==0): #skip blank lines
                continue
            if(text_row[0]=="#"): #skip comments
                continue
            text_row=text_row.rstrip("\n")
            row=text_row.split(",",1) #2 elements in this type of line; might be comma in regex
            if(len(row)!=2): #screen out rows with incorrect format
                continue
            if(len(row[1])==0): #screen out status with no search term
                continue
            modified_phrase=row[1].replace("***",search_term) #insert search term for preset file
            search_dict[modified_phrase]=row[0]
    search_list=[[v,k] for k,v in search_dict.items()]
    search_list.sort(key=len_sort_func)
    return search_list


#make a new search list with a standard header and presets if present
def create_new_search_list_file(new_search_filename,preset_search_list,term_list,preset_search_file,storage_file):
    with open(new_search_filename, "w") as new_search_file:
        print(f"Creating new search file named: {new_search_filename}")
        with open("C:/Users/johnc/Documents/note search/search file header.txt") as search_file_header:
            new_search_file.write("#\n")
            for term in term_list:
                new_search_file.write("#search term:" + term + "\n")
            new_search_file.write("#\n")
            new_search_file.write(f"#Preset search file:{preset_search_file}\n")
            new_search_file.write("#\n")
            new_search_file.write(f"#storage_file:{storage_file}\n")
            new_search_file.write("#\n")
            header_file_list= search_file_header.readlines()
            for row in header_file_list:
                new_search_file.write(row)
            new_search_file.write("\n")
        for row in preset_search_list:
            new_search_file.write(row[0]+","+row[1]+"\n")
        new_search_file.write("\n")


#fields in the first of three lines comprising a note match
#the next two lines are the original and cleaned text
first_line_fields=[
    "status",
    "regex_pattern",
    "search_pattern",
    "start_in_note",
    "start_in_original_text",
    "patient_number",
    "date",
    "unique_note_id",
    "context_pattern",
    "context_group",
    ]

#reads a previously saved list of matched text strings
#generates the cleaned text and map of cleaned to original text
#plan to write and read list of fields as first line
def read_storage_file_match_list(filename,unclassified_only):
    file_match_list=[]
    try:
        with open(filename) as f:
            match_list= f.readlines()
    except:
        print(f"{filename} not found")
        return []
    if(len(match_list)==0):
        print("No cases in file match list")
        return []
    for counter,row in enumerate(match_list):
        note_block_line_ind=counter%4
        row=row.rstrip("\n")
        if(note_block_line_ind==0): #note header line
            row_dict={}
            row_list=row.split("||")
            status=row_list[0]
            status_code=status[0]
            row_dict = { k:v for (k,v) in zip(first_line_fields, row_list)}
            row_dict["start_in_note"]=int(row_dict["start_in_note"])
            row_dict["start_in_original_text"]=int(row_dict["start_in_original_text"])
        if(note_block_line_ind==1): #original text
            row_dict["original_text"]=row
        elif(note_block_line_ind==2): #cleaned text
            row_dict["cleaned_text"]=row
        #add the line to the list if it is unclassified or if we specified that we want both classified and unclassified records
        elif(note_block_line_ind==3 and (unclassified_only==False or status_code=="u")): 
            file_match_list.append(row_dict)
    return file_match_list


#make report
#clean note
#generate character map
#use character map to display note with matched phrases

