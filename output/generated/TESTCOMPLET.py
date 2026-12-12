#Programme: TESTCOMPLET

# CREATE TABLE ETUDIANT
open("ETUDIANT.dat", "w").close()

# INSERT INTO ETUDIANT
with open("ETUDIANT.dat", "a") as f:
    f.write('1 ALI 20 15.5\n')

# INSERT INTO ETUDIANT
with open("ETUDIANT.dat", "a") as f:
    f.write('2 AHMED 22 17.75\n')

# INSERT INTO ETUDIANT
with open("ETUDIANT.dat", "a") as f:
    f.write('3 SAMIR 19 12.0\n')

# SELECT id, nom, age, moyenne FROM ETUDIANT
print('id nom age moyenne')
with open("ETUDIANT.dat") as f:
    for line in f:
        v = line.split()
        print(v[0], v[1], v[2], v[3])

# SELECT nom, moyenne FROM ETUDIANT
print('nom moyenne')
with open("ETUDIANT.dat") as f:
    for line in f:
        v = line.split()
        print(v[1], v[3])

# SELECT nom, age FROM ETUDIANT
print('nom age')
with open("ETUDIANT.dat") as f:
    for line in f:
        v = line.split()
        if int(v[2]) >= 20:
            print(v[1], v[2])

# SELECT nom FROM ETUDIANT
print('nom')
with open("ETUDIANT.dat") as f:
    for line in f:
        v = line.split()
        if v[1] == 'ALI':
            print(v[1])
