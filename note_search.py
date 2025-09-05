import sys, os, csv, re

data_path=r"C:/Users/johnc/Documents/mimic/"
program_path=r"C:/Users/johnc/Documents/note search/"
sys.path.append(program_path)

from search_util_1 import *
from search_util_2 import *
from note_report import filter_file_match_list,make_note_subset,display_specific_note,display_note,file_match_to_report_dict,count_matches,make_note_report_dict
from search_constants import *


#files and paths for current search
class wd:
    project_path=""
    output_file_path=""
    storage_file_path=""
    search_file_path=""
    specific_search_file_path=""
    preset_search_file_path=""
    pattern_check_file_path=""
    note_subset_path=""
wdir=wd()

def set_working_file_path(project,search_theme,output_file,preset_search_file):
    wdir.project_path=f"C:/Users/johnc/Documents/{project}/"
    sys.path.append(wdir.project_path)
    wdir.output_file_path=f"C:/Users/johnc/Documents/{project}/{output_file}.txt"
    wdir.storage_file_path=f"C:/Users/johnc/Documents/{project}/{search_theme} storage results.txt"
    wdir.search_file_path=f"C:/Users/johnc/Documents/{project}/{search_theme} search list.txt"
    wdir.specific_search_file_path=f"C:/Users/johnc/Documents/{project}/{search_theme} specific search list.txt"
    wdir.pattern_check_file_path=f"C:/Users/johnc/Documents/{project}/pattern_check_report.txt"
    wdir.note_subset_path=f"C:/Users/johnc/Documents/{project}/note_subset.csv"
    if(preset_search_file=="" or preset_search_file==None):
        pass
    elif(preset_search_file.lower()=="event presets"):
        wdir.preset_search_file_path=f"C:/Users/johnc/Documents/note search/event presets.txt"
    else:
        wdir.preset_search_file_path=f"C:/Users/johnc/Documents/{project}/{preset_search_file}.txt"
    return wdir


#search the original notes for the full lines that contain a search pattern, Write to a file.
#use escape regex if you are searching with a literal term that happens to contain regex code characters
#does not use search file
def quick_initial_search(search_term,source_file,storage_file,prev_chars,post_chars):
    file_match_list=explore_term(term_list=search_term,prev_chars=prev_chars,post_chars=post_chars,
                                 note_source_file=source_file,case_handling=re.IGNORECASE)
    clean_file_match_list(file_match_list,subst_dict)
    write_storage_file_match_list(storage_file,file_match_list)
    return file_match_list


#search the match list for the lines that contain a search pattern, Write to a file.
#check original text.  If no match, check cleaned text
#does not use search file
def quick_refined_search(search_term):
    new_file_match_list=[]
    file_match_list=read_storage_file_match_list(wdir.storage_file_path,unclassified_only=False)
    for line in file_match_list:
        search_obj=re.search(search_term,line["original_text"],re.IGNORECASE)
        if(search_obj!=None):
            new_file_match_list.append(line)
            continue
        search_obj=re.search(search_term,line["cleaned_text"],re.IGNORECASE)
        if(search_obj!=None):
            new_file_match_list.append(line)
    make_review_list(new_file_match_list,wdir,"adnhept")




#same as set_up_search but it uses the current search file rather than creating a new one
#used when you modify the search file and want to search the original data

def raw_data_search(term_list,data_source_file,search_file,storage_file,prev_chars,post_chars):
    if(type(term_list)!=list): #can pass a string or a list of strings
        term_list=[term_list]
    print(f"\nExploring search pattern:\n")
    print(*term_list,sep="\n")
    print("\n")
    file_match_list=explore_term(term_list,prev_chars,post_chars,data_source_file,
                                 case_handling=re.IGNORECASE)
    file_match_list=clean_file_match_list(file_match_list,subst_dict)
    print(f"Loading search file: {wdir.search_file_path}")
    comment_list,search_list=read_search_file(search_file)
    write_search_file(search_file,comment_list,search_list,eliminate_unclassified=True)
    assign_status(file_match_list,search_list,reset_all_status_codes=True)
    write_storage_file_match_list(storage_file,file_match_list)
    return file_match_list


#if a pattern is deleted
#loop through file match list,
#if pattern with u in new items, reset status to u for items with matching regex pattern
def reset_deleted_patterns(new_item_search_list,file_match_list):
    for line in new_item_search_list:
        status=line[0]
        pattern=line[1]
        if(status=="u"):
            for row in file_match_list:
                if(row["regex_pattern"]==pattern):
                    row["status"]="u"


#applies the current search list to the saved list of matches (file_match_list)
#used as you expand the search list to classify all matches
def refine_search(search_file,storage_file,changed_lines_only,reset_all_status_codes,
                  root_pattern_list,root_replacement):
    comment_list,current_search_list=read_search_file(search_file)
    file_match_list=read_storage_file_match_list(storage_file,unclassified_only=False)
    if(root_pattern_list!=None):
        current_search_list=root_restore(current_search_list,file_match_list,root_pattern_list,root_replacement)
    if(changed_lines_only==True):
        working_search_list=get_new_search_items(current_search_list,"C:/Users/johnc/Documents/note search/temp files/previous_search_file.txt")
        reset_deleted_patterns(working_search_list,file_match_list)
    else:
        working_search_list=current_search_list
    write_search_file(search_file,comment_list,current_search_list,eliminate_unclassified=True)
    write_search_file("C:/Users/johnc/Documents/note search/temp files/previous_search_file.txt",
                      comment_list,current_search_list,eliminate_unclassified=True)
    file_match_list=clean_file_match_list(file_match_list,subst_dict)
    assign_status(file_match_list,working_search_list,reset_all_status_codes=reset_all_status_codes)
    write_storage_file_match_list(storage_file,file_match_list)
    return file_match_list


def write_search_list(search_list):
    with open(wdir.output_file_path, "w") as rep_file:
        for line in search_list:
            rep_file.write(",".join(line))
            rep_file.write("\n")


#same as refine search except the preset file is used to create the search list
#used when you change the preset search file
#rarely used; needs revision
def refine_search_preset(reset_all_status_codes,preset_list,search_term_list):
    storage_file_name=get_header_info(wdir.search_file_path,r"#storage_file:")[0]
    file_match_list=read_storage_file_match_list(storage_file_name,unclassified_only=False)
    #create search list from presets
    preset_search_list=make_preset_search_list(wdir.preset_search_file_path,preset_list)
    write_search_list(preset_search_list)
    #have to assign status with presets as a separate step to identify the presets found in the search
    assign_status(file_match_list,preset_search_list,reset_all_status_codes=True)
    #get the presets found in the search
    specific_preset_search_list=make_specific_search_list(file_match_list,None,convert_to_lower=True)
    #load existing search list if present
    comment_list,existing_search_list=read_search_file(wdir.search_file_path)
    #combine preset and existing search lists
    search_list=existing_search_list+specific_preset_search_list
    assign_status(file_match_list,search_list,reset_all_status_codes=reset_all_status_codes)
    write_storage_file_match_list(storage_file_name,file_match_list)
    create_new_search_list_file(wdir.search_file_path,search_list,search_term_list,wdir.preset_search_file_path,wdir.storage_file_path)
    return file_match_list



#make a list of the beginning of the text string, 5 spaces, the literal match,
#5 more spaces, then the end of the string
def make_review_file(storage_file,report_file,status):
    file_match_list=read_storage_file_match_list(storage_file,unclassified_only=False)
    make_review_list(file_match_list,report_file,status)

#make a list of all the literal context matches in the search
#write to file
def make_specific_search_file():
    file_match_list=read_storage_file_match_list(wdir.storage_file_path,unclassified_only=False)
    make_specific_search_list(file_match_list,wdir.specific_search_file_path,convert_to_lower=False)
   
#use the specific search list stored to a file
#display all the literal context matches in the original notes
def display_note_file(specific_id,specific_charttime,show_d):
    file_match_list=read_storage_file_match_list(wdir.storage_file_path,unclassified_only=False)
    note_report_dict=make_note_report_dict(file_match_list)
    display_note(wdir,note_report_dict,specific_id,specific_charttime,show_d)

#count the instances of matches in each context category
def count_match_file(subset_pattern):
    file_match_list=read_storage_file_match_list(wdir.storage_file_path,unclassified_only=False)
    report_dict=file_match_to_report_dict(file_match_list,subset_pattern)
    count_matches(report_dict)
    return report_dict


#converts a list into a regex union
def make_union(ulist):
    ustring="|".join(ulist)
    re_union="("+ustring+")"
    return re_union

#groups the notes and patterns in file match list for easier review
def copy_sort(line):
    return[line["unique_note_id"],line["status"]]


#find all notes that contain a search pattern classified as history
#set all unclassified patterns within that note as h_copy by changing the status in file match list
#add the original text of the h_copies to the search list
#used to distinguish between acute instance and history.  If the history of a condition is described in the note
#further mention of the condition usually refers to history
def copy_history():
    note_with_h_dict={}
    added_search_lines=[]
    file_match_list=read_storage_file_match_list(wdir.storage_file_path,unclassified_only=False)
    for line in file_match_list:
        unique_note_id=line["unique_note_id"]
        status=line["status"]
        status_code=status[0]
        if(status_code=="h" and "copy" not in status):
            note_with_h_dict[unique_note_id]="h_copy"
    for line in file_match_list:
        unique_note_id=line["unique_note_id"]
        status_code=line["status"][0]
        if(status_code=="u" and unique_note_id in note_with_h_dict):
            line["status"]="h_copy"
            #escape regex characters in added lines
            added_pattern=re_escape_nospace(line["original_text"])
            added_search_lines.append("h_copy,"+added_pattern)
    file_match_list.sort(key=copy_sort)
    write_storage_file_match_list(wdir.storage_file_path,file_match_list)
    comment_list,search_list=read_search_file(wdir.search_file_path)
    search_list+=added_search_lines
    write_search_file(wdir.search_file_path,comment_list,search_list,eliminate_unclassified=True)




#get new (generally longer) original text strings for an established search
#normally uses the note subset file
#uses the existing file match list
#used to generate search results with long extracted text strings
#to identify context that is difficult to classify

def long_text_search(default_status,prev_chars,post_chars,note_source_file,storage_file):
    extracted_text_set=set()
    file_match_list=read_storage_file_match_list(storage_file,unclassified_only=True)
    note_report_dict={}
    for line in file_match_list:
        unique_note_id=line["unique_note_id"]
        note_report_dict[unique_note_id]=line
    with open(wdir.project_path+"long_text.txt", "w") as long_text_file:
        with open(note_source_file) as csvfile:
            reader = csv.reader(csvfile)
            for ind,row in enumerate(reader):
                if(len(row)<5):
                    continue
                if( (ind%10000) ==0):
                    print(ind)
                unique_note_id=row[0]
                note_text=row[4]
                if(unique_note_id in note_report_dict):
                    line=note_report_dict[unique_note_id]
                    start_in_note=line["start_in_note"]
                    start_extracted_text=start_in_note-prev_chars
                    if(start_extracted_text<0):
                        start_extracted_text=0
                    end_extracted_text=start_in_note+post_chars
                    long_extracted_text=note_text[start_extracted_text:end_extracted_text]
                    if(long_extracted_text not in extracted_text_set):
                        unique_file_match_id=unique_note_id+"_"+str(start_in_note)
                        long_text_file.write(default_status+","+unique_file_match_id+","+long_extracted_text+"\n\n")
                    extracted_text_set.add(long_extracted_text)


#shrinks the text line results of long text search
#by extracting the corresponding original text from the file match list
#length of search lines has to be <= file match lines, or they will not match
def shrink_long_text(storage_file):
    print("Shrinking long text")
    with open(wdir.project_path+"long_text.txt", "r") as f:
        long_text_list= f.readlines()
        long_text_list.sort()
    file_match_list=read_storage_file_match_list(storage_file,unclassified_only=True)
    unclassified_dict={}
    for line in file_match_list:
        unique_note_id=line["unique_note_id"]
        start_in_note=line["start_in_note"]
        original_text=line["original_text"]
        unique_file_match_id=unique_note_id+"_"+str(start_in_note)
        unclassified_dict[unique_file_match_id]=original_text
    with open(wdir.project_path+"shortened_text.txt", "w") as long_text_file:
        original_dict={}
        for line in long_text_list:
            line_list=line.split(",")[:2]
            if(len(line_list)<2):
                continue
            status=line_list[0]
            if(status=="u"):
                continue
            unique_file_match_id=line_list[1]
            if(unique_file_match_id in unclassified_dict):
                original_text=unclassified_dict[unique_file_match_id]
                original_text=re_escape_nospace(original_text)
                original_dict[original_text]=status
        for k,v in original_dict.items():
            original_text=k
            status=v
            long_text_file.write(status+","+original_text+"\n")







