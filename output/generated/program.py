# Programme genere par le compilateur StructSQL : TEST

# CREATE TABLE ETUDIANT
open("ETUDIANT.dat", "w").close()

# CREATE TABLE NOTES
open("NOTES.dat", "w").close()

# INSERT INTO ETUDIANT
with open("ETUDIANT.dat", "a") as f:
    f.write('1 ALI 20\n')

# INSERT INTO ETUDIANT
with open("ETUDIANT.dat", "a") as f:
    f.write('2 AHMED 22\n')

# INSERT INTO NOTES
with open("NOTES.dat", "a") as f:
    f.write('15.5 ORAN\n')

# INSERT INTO NOTES
with open("NOTES.dat", "a") as f:
    f.write('17.5 CHLEF\n')

# SELECT id, nom, age FROM ETUDIANT
print('id nom age')
with open("ETUDIANT.dat") as f:
    for line in f:
        v = line.split()
        print(v[0], v[1], v[2])

# SELECT moyenne, ville FROM NOTES
print('moyenne ville')
with open("NOTES.dat") as f:
    for line in f:
        v = line.split()
        print(v[0], v[1])

# SELECT id, nom, age FROM ETUDIANT
print('id nom age')
with open("ETUDIANT.dat") as f:
    for line in f:
        v = line.split()
        if int(v[2]) > 20:
            print(v[0], v[1], v[2])
