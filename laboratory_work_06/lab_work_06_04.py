fi = open("lab4_pb_in.txt", "rt", encoding="cp1251")
fo = open("lab4_pb_ou.txt", "wt", encoding="cp1251")

line = fi.readline()
line = fi.readline()

mas = []
for line in fi:
    if line == "\n":
        continue
    for x in line.split():
        mas.append(int(x))

maxa = mas.index(max(mas))
z = [i for i, x in enumerate(mas) if x == 0]
if len(z) >= 2:
    mul = 1
    for i in range(z[0] + 1, z[1]):
        mul *= mas[i]
else:
    mul = "Недостаточное количество нулей"

fo.write("Исходный массив: {0}\n".format(mas))

nechet = mas[::2]
chet = mas[1::2]
mas = nechet + chet

fo.write("Номер максимального элемента массива: {0}\n".format(maxa))
fo.write("Произведение элементов массива между двумя первыми нулями: {0}\n"
         .format(mul))
fo.write("Преобразованный массив: {0}\n".format(mas))

fi.close()
fo.close()
