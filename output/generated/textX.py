# Programme genere par le compilateur StructSQL : REALTEST

# CREATE TABLE NOTES
open("NOTES.dat", "w").close()

# INSERT INTO NOTES
with open("NOTES.dat", "a") as f:
    f.write('1 14.0\n')

# INSERT INTO NOTES
with open("NOTES.dat", "a") as f:
    f.write('2 16.75\n')

# SELECT id, moyenne FROM NOTES
print('id moyenne')
with open("NOTES.dat") as f:
    for line in f:
        v = line.split()
        if float(v[1]) > 14:
            print(v[0], v[1])
