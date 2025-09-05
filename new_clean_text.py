import copy, re

##original_str="this is a super good example of the test of the replacement function for the extra program "
##
##original_note=r"""Admission Date: [**2175-9-28**] Discharge Date: 
##[**2175-10-2**] Date of Birth: [**2092-8-24**] Sex: F 
##Service: MEDICINE Allergies: Penicillins / Lisinopril / 
##Shellfish Derived Attending:[**First Name3 (LF) 12131**] 
##Chief Complaint: Abdominal pain Major Surgical or Invasive 
##Procedure: none History of Present Illness: 83 year old 
##female with stage IV gastric adenocarcinoma with recent PE 
##diagnosis who presents with shortness of breath and 
##decreased abdominal Pleurx drainage. . She was recently 
##admitted [**2175-9-11**] to [**2175-9-14**] with atrial 
##flutter and shortness of breath. She was treated for atrial 
##flutter with a diltiazem drip and then oral diltiazem. She 
##also was initially heparinized for her PE but per the 
##discharge summary frequent blood draws or injections would 
##not be consistent with her goals of care and anticoagulation 
##was discontinued. She also had a Pleurx abdominal catheter 
##placed for palliation due to recurrent ascites. . She 
##reports having intermittent abdominal pain around the site 
##of the Pleurx since discharge. She then had progressive 
##shortness of breath over the last 2-3 days which worsened 
##this AM and prompted her to present to the ED. She also 
##reports that her VNA went to drain her Pleurx today which 
##didn't drain as much as usual and this worried her. She does 
##report pleuritic left sided chest pain with deep inspiration 
##but no baseline chest pain. She has felt weak for the last 
##several weeks. She has felt dizzy too. 20 lb weight loss since [**Month (only) 
##116**]. Denies current abdominal pain nausea vomiting or 
##change in BM. Does report frequent burping. Also has the the a new 
##bedsore.""".replace("\n","")
##
##
##
##
##subst_dict={
##    "a":"",
##    "of":"",
##    "the":"",
##    "also":"",
##    "left":"",
##    "sided":"",
##    "current":"",
##    "she has felt":"",
##    }


##subst_dict={
##    "a":"",
##    "of":"",
##    "the":"",
##    }



#combines phrases (words separated by spaces) with underscore
#so it will be treated as one word by the cleaning utilities
def combine_phrases(original_note,subst_dict):
    processed_dict={}
    copy_of_original=copy.deepcopy(original_note)
    for key,val in subst_dict.items():
        new_key=key.replace(" ","_")
        if(" " in key):
            copy_of_original=re.subn(r'(?i)'+key, new_key, copy_of_original)[0]
        processed_dict[new_key]=val
    return copy_of_original,processed_dict



#print(processed_dict,"\n")  
#print(copy_of_original)

#utilities used to map a string from a body of cleaned text back to the original text

#tracks all the substitutions performed when cleaning text
#splits original text into separate words or phrases
#makes a list of each word with a corresponding substitution from subst_dict
def make_cleaning_record(original_text,subst_dict):
    cleaning_record_list=[]
    o_list=original_text.split()
    for word in o_list:
        sub_list=[word,word]
        low_word=word.lower()
        if(low_word in subst_dict):
            sub_list[1]=subst_dict[low_word]
        cleaning_record_list.append(sub_list)
    return cleaning_record_list
                  

#generates a string of cleaned text from the cleaning record
def generate_cleaned_text(original_note,subst_dict):
    copy_of_original,processed_dict=combine_phrases(original_note,subst_dict)
    cleaning_record_list=make_cleaning_record(copy_of_original,processed_dict)
    cleaned_text=""
    for row in cleaning_record_list:
        subst=row[1]
        cleaned_text+=subst
        if(subst!=""):
            cleaned_text+=" "
    return cleaning_record_list,cleaned_text


#converts an index into the cleaned text back to the corresponding location in the original text
def get_original_index(cleaned_start,cleaning_record_list):
    original_ind=0
    cleaned_ind=0
    for row in cleaning_record_list:
        pattern=row[0]
        subst=row[1]
        #when cleaned_ind falls within subst, for instance (fall
        if(cleaned_start>cleaned_ind and cleaned_start<cleaned_ind+len(subst)):
            word_offset=cleaned_start-cleaned_ind
            original_ind+=word_offset
            break
        if(cleaned_ind>=cleaned_start and subst!=""):
            break
        if(subst!=""):
            cleaned_ind+= (len(subst)+1)
        original_ind+= (len(pattern)+1)
    return original_ind
    
#converts an index into the original text to the corresponding location in the cleaned text
def get_cleaned_index(original_start,cleaning_record_list):
    original_ind=0
    cleaned_ind=0
    for row in cleaning_record_list:
        pattern=row[0]
        subst=row[1]
        #when cleaned_ind falls within subst, for instance (fall
        if(original_start>original_ind and original_start<original_ind+len(pattern)):
            word_offset=original_start-original_ind
            cleaned_ind+=word_offset
            break
        if(original_ind>=original_start and subst!=""):
            break
        if(subst!=""):
            cleaned_ind+= (len(subst)+1)
        original_ind+= (len(pattern)+1)
    return cleaned_ind
    



##cleaning_record_list,cleaned_text=generate_cleaned_text(original_note,subst_dict)



##search_obj=re.search("frequent burping",cleaned_text,re.IGNORECASE)
##if(search_obj!=None):
##    cleaned_start=search_obj.start()
##    cleaned_end=search_obj.end()
##    original_start=get_original_index(cleaned_start,cleaning_record_list)
##    original_end=get_original_index(cleaned_end,cleaning_record_list)
##    print(original_note[original_start:original_end])

##search_obj=re.search("frequent burping",original_note,re.IGNORECASE)
##if(search_obj!=None):
##    original_start=search_obj.start()
##    original_end=search_obj.end()
##    cleaned_start=get_cleaned_index(original_start,cleaning_record_list)
##    cleaned_end=get_cleaned_index(original_end,cleaning_record_list)
##    print(cleaned_text[cleaned_start:cleaned_end])






