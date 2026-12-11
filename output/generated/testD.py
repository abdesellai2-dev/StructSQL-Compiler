# Programme genere par le compilateur StructSQL : COMPARISONTEST

# CREATE TABLE STUDENT
open("STUDENT.dat", "w").close()

# INSERT INTO STUDENT
with open("STUDENT.dat", "a") as f:
    f.write('1 ALI 20\n')

# INSERT INTO STUDENT
with open("STUDENT.dat", "a") as f:
    f.write('2 AHMED 22\n')

# INSERT INTO STUDENT
with open("STUDENT.dat", "a") as f:
    f.write('3 SARA 19\n')

# SELECT id, name, age FROM STUDENT
print('id name age')
with open("STUDENT.dat") as f:
    for line in f:
        v = line.split()
        if int(v[2]) == 20:
            print(v[0], v[1], v[2])

# SELECT id, name, age FROM STUDENT
print('id name age')
with open("STUDENT.dat") as f:
    for line in f:
        v = line.split()
        if int(v[2]) != 20:
            print(v[0], v[1], v[2])

# SELECT id, name, age FROM STUDENT
print('id name age')
with open("STUDENT.dat") as f:
    for line in f:
        v = line.split()
        if int(v[2]) < 20:
            print(v[0], v[1], v[2])

# SELECT id, name, age FROM STUDENT
print('id name age')
with open("STUDENT.dat") as f:
    for line in f:
        v = line.split()
        if int(v[2]) > 20:
            print(v[0], v[1], v[2])

# SELECT id, name, age FROM STUDENT
print('id name age')
with open("STUDENT.dat") as f:
    for line in f:
        v = line.split()
        if int(v[2]) <= 20:
            print(v[0], v[1], v[2])

# SELECT id, name, age FROM STUDENT
print('id name age')
with open("STUDENT.dat") as f:
    for line in f:
        v = line.split()
        if int(v[2]) >= 20:
            print(v[0], v[1], v[2])
