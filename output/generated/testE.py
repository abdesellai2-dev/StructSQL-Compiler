# Programme genere par le compilateur StructSQL : REALTEST

# CREATE TABLE NOTES
open("NOTES.dat", "w").close()

# INSERT INTO NOTES
with open("NOTES.dat", "a") as f:
    f.write('1 14.5\n')

# INSERT INTO NOTES
with open("NOTES.dat", "a") as f:
    f.write('2 16.75\n')

# INSERT INTO NOTES
with open("NOTES.dat", "a") as f:
    f.write('3 11.25\n')

# SELECT id, moyenne FROM NOTES
print('id moyenne')
with open("NOTES.dat") as f:
    for line in f:
        v = line.split()
        print(v[0], v[1])
