
def is_path (whatever, valid_extensions):
    if isinstance(whatever,str):
        if "." in whatever:
            _type="."+whatever.split(".")[1]
            return(_type in valid_extensions)
        return(False)
    return(False)

def table_name_to_name(table_name, title=True):
        name = table_name.replace("_"," ")[:len(table_name)-1]
        if title : return (name.title())
        else : return (name)
