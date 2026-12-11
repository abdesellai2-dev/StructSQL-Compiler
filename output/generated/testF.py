# Programme genere par le compilateur StructSQL : STRINGTEST

# CREATE TABLE STUDENT
open("STUDENT.dat", "w").close()

# INSERT INTO STUDENT
with open("STUDENT.dat", "a") as f:
    f.write('1 ALI\n')

# INSERT INTO STUDENT
with open("STUDENT.dat", "a") as f:
    f.write('2 AHMED\n')

# SELECT id, name FROM STUDENT
print('id name')
with open("STUDENT.dat") as f:
    for line in f:
        v = line.split()
        print(v[0], v[1])
