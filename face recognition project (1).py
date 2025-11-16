import mysql.connector
import face_recognition
import cv2
import numpy as np
import os
mydb = mysql.connector.connect(
  host="localhost",
  user="root",
  password="123456",
  database="attendance"
)

mycursor = mydb.cursor()

u_id=1
kn_encodings=[]
kn_face_name =[]
present=[]
cont=0
mycursor.execute("SELECT * FROM STUDENTS")
p=mycursor.fetchall()
print(p)
d={}
for i in p:
  d[i[1]]=i[0]

print(d)

mycursor.execute("TRUNCATE ATTENDANCE")
mydb.commit()
print("emptied table")

video_capture = cv2.VideoCapture(0)

for i in p:
    if i[1].lower()!="unknown":
        person_image=face_recognition.load_image_file(i[2])
        en=face_recognition.face_encodings(person_image)[0]
        kn_encodings.append(en)
        kn_face_name .append(i[1])
    else:
        pass

print(kn_face_name )




face_loc = []
face_enco = []
face_names = []
process_this_frame = True

while True:

    ret, frame = video_capture.read()

    if process_this_frame:
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)


        rgb_small_frame = np.ascontiguousarray(small_frame[:, :, ::-1])


        face_loc = face_recognition.face_locations(rgb_small_frame)
        face_enco = face_recognition.face_encodings(rgb_small_frame, face_loc)

        face_names = []
        for face_encoding in face_enco:

            matches = face_recognition.compare_faces(kn_encodings, face_encoding)
            name = "Unknown"




            face_dist = face_recognition.face_distance(kn_encodings, face_encoding)
            best_match_index = np.argmin(face_dist)
            if matches[best_match_index]:
                name = kn_face_name[best_match_index]

            face_names.append(name)
            if name not in present and name.lower() !="unknown":
                present.append(name)
                k="'"+name.upper()+"'"
                com="INSERT INTO ATTENDANCE(ID,NAME,DATE_TIME,PATH) VALUES({},{},NOW(),NULL)".format(d[name.upper()],k)
                mycursor.execute(com)
                mydb.commit()
                cont=0
                print(com)
            elif name.lower()=="unknown" and cont==0:
                n="unknown_{}.jpg".format(u_id)
                path = "'"+str(os.getcwd()) + "\\" + n+"'"
                ty="'"+name.upper()+"_"+str(u_id)+"'"
                path=path.replace("\\","/")
                print(path,ty,n)
                u_id+=1
                cont+=1
                com = "INSERT INTO ATTENDANCE(ID,NAME,DATE_TIME,PATH) VALUES({},{},NOW(),{})".format(d[name.upper()], ty, path)
                mycursor.execute(com)
                mydb.commit()
                print(com)
                cv2.imwrite(n,frame)

    process_this_frame = not process_this_frame



    for (up, s1, down, s2), name in zip(face_loc, face_names):
        up *= 4
        s1 *= 4
        down *= 4
        s2 *= 4

        cv2.rectangle(frame, (s2, up), (s1, down), (255, 255, 255), 2)
        cv2.rectangle(frame, (s2, up - 35), (s1, up), (255, 255, 255), cv2.FILLED)
        cv2.putText(frame, name, (s2 + 6, up - 6), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)

    cv2.imshow('Video', frame)



    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


video_capture.release()
cv2.destroyAllWindows()




