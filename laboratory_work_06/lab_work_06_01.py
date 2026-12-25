from math import *

def f1(a):
    y = (cos((3/8*pi)-a/4))**2-(cos((11/8*pi)+a/4))**2
    return y

def f2(a):
    y = sqrt(2)/2*sin(a/2)
    return y

fi = open("lab1_pb_in.txt", "rt", encoding="cp1251")
fo = open("lab1_pb_ou.txt", "wt", encoding="cp1251")

line = fi.readline()
line = fi.readline()

fo.write("+========+=========+=========+\n")
fo.write("I    A   I    Z1   I    Z2   I\n")
fo.write("+========+=========+=========+\n")

for line in fi:
    if line == "\n":
        continue
    a = float(line)

    fo.write("I {0: 6.2f} I {1: 7.2f} I {2: 7.2f} I\n"
             .format(a, f1(a), f2(a)))
    fo.write("+--------+---------+---------+\n")

fi.close()
fo.close()
