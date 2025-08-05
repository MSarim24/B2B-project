import re
def is_email_valid(email):
    if re.match(r'^[\w\.-]+@\w+(\.\w+)+$',email):
        return True
    else:
        return False

    