from note_report import display_note
from note_report import filter_file_match_list
from note_search import wd
from note_search import set_working_file_path
from search_util_1 import read_storage_file_match_list

wdir=wd()
wdir=set_working_file_path(project="decub",search_theme="decub",output_file="report",preset_search_file="event presets")

#makes a file containing the notes that match a pattern
def check_pattern(wdir,num_cases,pattern):
    file_match_list=read_storage_file_match_list(wdir.storage_file_path,unclassified_only=False)
    filtered_file_match_list=filter_file_match_list(file_match_list,pattern)
    display_note(wdir,filtered_file_match_list,num_cases,wdir.note_subset_path,show_d=True)


check_pattern(wdir,1000000,r'uti or ugi bleed or decub')
