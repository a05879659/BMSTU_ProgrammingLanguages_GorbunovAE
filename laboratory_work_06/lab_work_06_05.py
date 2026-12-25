import numpy as np

def MakeMatr(n, m, a=-5, b=5):
    Matr = a+(b-a)*np.random.random(size=(n, m))
    return Matr

tstMatr = MakeMatr(8, 8, -10, 10)
str_o = 'Resalt after initiation:'
fh_i = open("lab5_pd_in.txt", "wb")
np.savetxt(fh_i, tstMatr, fmt=' %8.3f',
           header=str_o)
fh_i.close()

fh_i = open("lab5_pd_in.txt", "rt")
MyMatr = np.loadtxt(fh_i, dtype=float, ndmin=2)
fh_i.close()
nRow, nCol = MyMatr.shape

found = []
for k in range(nRow):
    column = [MyMatr[i][k] for i in range(nRow)]
    if np.array_equal(MyMatr[k], column):
        found.append("k = {0}".format(k + 1))
if not found:
    found.append("k не найдено")

summa = 0
for i in range(nRow):
    if any(x < 0 for x in MyMatr[i]):
        summa += sum(MyMatr[i])

str_o = 'Исходная матрица:'
str_o1 = "\n".join(found)
str_o1 += "\nСумма строк с отрицательными элементами: {0:.3f}".format(summa)

fh_o = open("lab5_pd_ou.txt", "wt", encoding="cp1251")
np.savetxt(fh_o, MyMatr, fmt=' %8.3f',
           header=str_o, footer=str_o1)
fh_o.close()
