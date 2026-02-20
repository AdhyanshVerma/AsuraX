import time

def line_rm(data: str):
    data = data.replace('\n', '')
    data = data.replace('    ', '')
    return data

def cli(file1, file2):
    with open(file2, 'w') as f:
        f.write('')
        
    with open(file1, 'w') as f:
        f.write('')
        
    time.sleep(5)
    
    with open(file1, 'r') as f:
        data = f.read()
        
    data = line_rm(data)

    with open(file2, 'w') as f:
        f.write(data)
        f.close()

    print("Done!")
    

if __name__ == "__main__":
    cli('input.txt', 'output.txt')