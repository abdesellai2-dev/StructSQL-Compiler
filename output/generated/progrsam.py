# Programme genere par le compilateur StructSQL : Universite

# CREATE TABLE Etudiant
open("Etudiant.dat", "w").close()

# INSERT INTO Etudiant
with open("Etudiant.dat", "a") as f:
    f.write('1 benali 21 14.5\n')

# INSERT INTO Etudiant
with open("Etudiant.dat", "a") as f:
    f.write('2 hadjmoussa 22 16.0\n')

# INSERT INTO Etudiant
with open("Etudiant.dat", "a") as f:
    f.write('3 brahmi 20 11.5\n')

# SELECT id, nom, age, moyenne FROM Etudiant
print('id nom age moyenne')
with open("Etudiant.dat") as f:
    for line in f:
        v = line.split()
        print(v[0], v[1], v[2], v[3])

# SELECT id, moyenne FROM Etudiant
print('id moyenne')
with open("Etudiant.dat") as f:
    for line in f:
        v = line.split()
        print(v[0], v[3])

# SELECT id, nom, age, moyenne FROM Etudiant
print('id nom age moyenne')
with open("Etudiant.dat") as f:
    for line in f:
        v = line.split()
        if int(v[2]) > 20:
            print(v[0], v[1], v[2], v[3])
