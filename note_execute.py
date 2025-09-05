import sys
data_path=r"C:/Users/johnc/Documents/mimic/"
program_path=r"C:/Users/johnc/Documents/note search/"
sys.path.append(program_path)

from note_search import set_working_file_path, refine_search, check_word_matches, make_review_file, raw_data_search
from note_search import count_match_file
from search_util_1 import read_storage_file_match_list

#copy_history()

#long_text_search("u",200,200,wdir.note_subset_path,"C:/Users/johnc/Documents/ICU fall/mechan storage.txt")
#shrink_long_text("C:/Users/johnc/Documents/ICU fall/mechan storage.txt")

##make_note_subset(term_list=[r"\bf(a|e)ll(en|s|ing)?"],num_cases=1000000,num_pateints=1000000,
##                 one_admission_only=False,
##                 output_file="C:/Users/johnc/Documents/ICU fall/note_subset.csv")

#select_review_list(wdir,"report","report_selection","hdnep")


##file_match_list=quick_initial_search([r"alarm"],
##                     "C:/Users/johnc/Documents/mimic/processed_delirium_notes.csv",
##                     "C:/Users/johnc/Documents/new/test_subset.csv",
##                     "C:/Users/johnc/Documents/new/test storage.txt",
##                     100000,100,100)
##
##wdir.storage_file_path="C:/Users/johnc/Documents/ICU fall/test storage.txt"
##check_word_matches(wdir,10,10,"h",convert_to_lower=True,use_cleaned=True,suffix_stem="synco",file_match_list=file_match_list)


#display_specific_note(wdir,1000000,"24708","all")


#first arguments: search term, substitute for wildcard in preset file

#project determines what directory the files are stored in
#search theme determines the name of the search and storage files
##wdir=set_working_file_path(project="new",search_theme="comfort care",output_file="report",
##                           preset_search_file="")
##
##file_match_list=set_up_search(r"family",None,1000000,100,100)

#long_text_search(r"f(a|e)ll[^\s]* on (him|her)",10000,500,500)


#set_up_search(action_list,device_list,1000000,100,100)
wdir=set_working_file_path(project="decub",search_theme="decub",output_file="report",preset_search_file="event presets")

count_match_file("all")

#file_match_list=refine_search(wdir.search_file_path,changed_lines_only=False,reset_all_status_codes=True)

#file_match_list=raw_data_search(r"d\wcub\w*",1000000,100,100)
#check_word_matches(wdir,5,5,"a",convert_to_lower=True,use_cleaned=True,suffix_stem=r"decub[^\s]*",file_match_list=None)

##file_match_list=read_storage_file_match_list(r"C:/Users/johnc/Documents/decub/decub storage results.txt",unclassified_only=False)
##make_review_file(wdir,"")


##quick_initial_search([r"ulcer none/decubitus/sacral/heel"],
##                     "C:/Users/johnc/Documents/decub/note_subset.csv",
##                     "C:/Users/johnc/Documents/decub/test_subset.csv",
##                     "C:/Users/johnc/Documents/decub/test storage.txt",
##                     100000,100,100)




#quick_refined_search(r"f(a|e)ll[^\s]* withdr")

#make_specific_search_file()

#make trim suffix stem accept a list
#maybe support prefixes

##comment_list,search_list=read_search_file(r"C:/Users/johnc/Documents/ICU fall/fall search list.txt")
##write_search_file(r"C:/Users/johnc/Documents/ICU fall/fall search list.txt",
##                  comment_list,current_search_list,eliminate_unclassified=True)

##file_match_list=read_storage_file_match_list(r"C:/Users/johnc/Documents/ICU fall/test.txt",unclassified_only=False)
###print(file_match_list)
##file_match_list=clean_file_match_list(file_match_list,subst_dict)
##assign_status(wdir,file_match_list,search_list,reset_all_status_codes=True)
##write_storage_file_match_list(r"C:/Users/johnc/Documents/ICU fall/test1.txt",file_match_list)



#report_dict=count_match_file(gtube_names)
#report_dict=count_match_file(r"\bg.?tube\b")
#report_dict=count_match_file(r"all")
#print(*list(report_dict.items())[0:10],sep="\n")


#better word proximity
#localize to HPI
#better word form, had etc,
#*** fall. fall in ***




#finish making presets
#all search patterns have to have a device to track them for reports

#make utility to record which search terms are not used
#duplicate meanings
#put them into a set or dictionary as part of assign status

#make separate utility to clean up search list
#sort by which patterns match most within status
#run again in order of most frequent use to see which patterns are not used

#sort by phrase, see which patterns match the same phrase
#review file, original text, matching patterns on next lines, skip line
