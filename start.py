import time, uvicorn, subprocess, sys
from datetime import datetime

def slow_print(data: str, delay: int = 0.01):
    for char in data:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)

class c:
    HEADER    = '\033[95m'
    OKBLUE    = '\033[94m'
    OKGREEN   = '\033[92m'
    WARNING   = '\033[93m'
    FAIL      = '\033[91m'
    ENDC      = '\033[0m'
    BOLD      = '\033[1m'
    UNDERLINE = '\033[4m'


def clear_screen():
    print("\033c", end="")

def show_time():
    t = datetime.now().strftime("%d-%m-%Y   %H:%M:%S")
    time = f"{c.OKGREEN}{c.BOLD}Time:{c.ENDC} {t} {c.ENDC}"
    return time

INFO = f"{c.OKGREEN}INFO{c.ENDC}:       "


def cli():
    welcome = f'''{INFO}Welcome to {c.BOLD}AsuraX command terminal{c.ENDC}.\n{INFO}We hope you're the admin i:e {c.BOLD}Adhyansh Verma.{c.ENDC}\n'''
    slow_print(welcome)
    
    while True:
        a = str(input(f"""{INFO}Choose one of the following.\n{c.BOLD}(1)Run server.\n(0)Exit\n{c.ENDC}\n{c.OKBLUE}[INPUT]{c.ENDC}Choose: """))
        if a=="1":
            slow_print(f'\n{INFO}Running the server.....')
            print('\n')
            clear_screen()
            time.sleep(1)
            clear_screen()
            uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
            slow_print(f"{c.WARNING}File:{c.ENDC} {c.BOLD}app/main.py{c.ENDC}")
            print('\n')
            slow_print({show_time()})
            
        elif a=="0":
            slow_print("Exitting...")
            print('\n')
            slow_print(show_time())
            break
        
        elif a=="clear":
            clear_screen()
            continue
        
        else:
            slow_print(f"{c.FAIL}No such options...{c.ENDC}")
            clear_screen()
            continue
    
if __name__ == "__main__": 
    cli()
