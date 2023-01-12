import sys
def add(num1, num2):
    print(int(num1)+ int(num2))
def main():
    add(sys.argv[2], sys.argv[3])
    name = sys.argv[1]
    print("hello " + name)
if __name__=="__main__":
    main()

