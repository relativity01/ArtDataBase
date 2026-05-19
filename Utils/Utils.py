
def is_path (whatever, valid_extensions):
    if isinstance(whatever,str):
        if "." in whatever:
            _type="."+whatever.split(".")[1]
            return(_type in valid_extensions)
        return(False)
    return(False)

