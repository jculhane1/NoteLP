
#makes substitutions to simplify the cleaned text
#compares with the lower case of text 
subst_dict={
    "history of":"hx",
    "pmh":"hx",
    "pmh:":"hx",
    "hx:":"hx",
    "h o":"hx",
    "w/h/o":"hx",
    "h/o":"hx",
    "w/hx":"hx",
    "pmh of":"hx",
    "evidence of":"",
    "evidence for":"",
    "e/o":"",
    "frank":"",
    "clear":"",
    "overt":"",
    "gross":"",
    "obvious":"",
    "witnessed":"",
    "observed":"",
    "documentation of":"",
    "suspicion of":"",
    "suspicion for":"",
    "signs of":"",
    "sign of":"",
    "s/s of":"",
    "symptom of":"",
    "symptoms of":"",
    "signs or symptoms of":"",
    "not":"no",
    "without":"no",
    "w/o":"no",
    "lacks":"no",
    "lacking":"no",
    "a":"",
    "did":"",
    "has":"",
    "had":"",
    "have":"",
    "an":"",
    "and":"",
    "the":"",
    "then":"",
    "also":"",
    "too":"",
    "includes":"",
    "do":"",
    "does":"",
    "his":"",
    "her":"",
    "your":"",
    "their":"",
    "any":"",
    "this":"",
    "that":"",
    "still":"",
    "very":"",
    "true":"",
    "would":"",
    "true":"",
    "for":"of",
    "unfortunately":"",
    "was noted to be":"",
    "to be":"",
    "noted to be":"",
    "of note":"",
    "was presumed to":"",
    "is known to have":"has",
    "could":"may",
    "might":"may",
    }




#if a phrase matches a term in more than one context category
#this is the default.
#status priorities can be redefined in the search file with the following syntax:
#   #$d,1,different meaning

status_priority_dict={
    "a":8,
    "b":9,
    "d":1,
    "p":3,
    "n":2,
    "h":7,
    "e":5,
    "i":4,
    "t":6,
    "u":20,
    }

note_description_dict={
"a":"acute condition confirmed present.",
"u":"acute condition present by default.",
"h":"past history of condition.",
"p":"condition present previously during current admission.",
"e":"ongoing evaluation of condition.",
"n":"negative evaluation of condition.",
"d":"different meaning of search term.",
"i":"inadvertently removed device.",
"t":"tried to remove device.",
}




