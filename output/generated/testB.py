# Programme genere par le compilateur StructSQL : TEST

# CREATE TABLE STUDENT
open("STUDENT.dat", "w").close()

# INSERT INTO STUDENT
with open("STUDENT.dat", "a") as f:
    f.write('1 ALI 20\n')

# INSERT INTO STUDENT
with open("STUDENT.dat", "a") as f:
    f.write('2 AHMED 22\n')

# SELECT name, age FROM STUDENT
print('name age')
with open("STUDENT.dat") as f:
    for line in f:
        v = line.split()
        print(v[1], v[2])
