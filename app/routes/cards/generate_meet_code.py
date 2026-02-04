import random
import string

def generate_meet_code():
    return ''.join(random.choices(string.ascii_lowercase, k=3)) + '-' + \
           ''.join(random.choices(string.ascii_lowercase, k=4)) + '-' + \
           ''.join(random.choices(string.ascii_lowercase, k=3))
