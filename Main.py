import sys
def add(num1, num2):
    print(int(num1)+ int(num2))
def main():
    add(sys.argv[1], sys.argv[2])
if __name__=="__main__":
    main()

