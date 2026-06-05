import tkinter as tk
from tkinter import *
import os, cv2
import shutil
import csv
import numpy as np
from PIL import ImageTk, Image
import pandas as pd
import datetime
import time
import tkinter.ttk as tkk
import tkinter.font as font
from SpoofDetection.detect_spoof import SpoofRecog
import os
import sys
import time
import argparse
from typing import Union, Optional, Tuple

import cv2
import numpy as np
import imutils
from imutils.video import VideoStream, FileVideoStream, FPS
from tensorflow.keras.preprocessing.image import img_to_array

from SpoofDetection.model import generate_model

THEME = "#282c2e"
BUTTON_COLOR = "white"

haarcasecade_path = "L:\\MED\\PYTHON__Projects\\face-recog-7\\Attendance-Management-system-using-face-recognition\\haarcascade_frontalface_default.xml"
trainimagelabel_path = "L:\\MED\\PYTHON__Projects\\face-recog-7\\Attendance-Management-system-using-face-recognition\\TrainingImageLabel\\Trainner.yml"
trainimage_path = "L:\\MED\\PYTHON__Projects\\face-recog-7\\Attendance-Management-system-using-face-recognition\\TrainingImage"
studentdetail_path = "L:\\MED\\PYTHON__Projects\\face-recog-7\\Attendance-Management-system-using-face-recognition\\StudentDetails\\studentdetails.csv"
attendance_path = "L:\\MED\\PYTHON__Projects\\face-recog-7\\Attendance-Management-system-using-face-recognition\\Attendance"

# for choose subject and fill attendance
def subjectChoose(text_to_speech):
    def FillAttendance():
        sub = tx.get()
        now = time.time()
        future = now + 20
        print(now)
        print(future)
        no_of_predictions_as_real = 0
        if sub == "":
            t = "Please enter the subject name!!!"
            text_to_speech(t)
        else:
            try:
                recognizer = cv2.face.LBPHFaceRecognizer_create()
                # Load the Face detection model
                print("[INFO] loading face detector...")
                protoPath = os.path.sep.join(["./SpoofDetection/pretrain/detector", "deploy.prototxt"])
                modelPath = os.path.sep.join(["./SpoofDetection/pretrain/detector", "res10_300x300_ssd_iter_140000.caffemodel"])
                detector = cv2.dnn.readNetFromCaffe(protoPath, modelPath)

                # Load the face spoofing classifier
                print("[INFO] loading liveness detector...")
                spoof_resize = tuple([224, 224])
                classifier = generate_model("./SpoofDetection/pretrain/classifier/classifier.hdf5", shape=spoof_resize)
                # Threshold for face detection and classifier
                confidence_threshold = 0.5
                classifier_threshold = 0.5

                # INSTANTIATE the model
                model = SpoofRecog(detector, classifier, confidence_threshold, classifier_threshold,
                                   resize=spoof_resize)

                try:
                    recognizer.read(trainimagelabel_path)
                except:
                    e = "Model not found, please train the model"
                    Notifica.configure(
                        text=e,
                        bg="black",
                        fg="yellow",
                        width=33,
                        font=("times", 15, "bold"),
                    )
                    Notifica.place(x=20, y=250)
                    text_to_speech(e)
                    return
                facecasCade = cv2.CascadeClassifier(haarcasecade_path)
                df = pd.read_csv(studentdetail_path)
                cam = cv2.VideoCapture(0)
                desired_width = 900
                desired_height = 700
                desired_dimensions = (desired_width, desired_height)
                font = cv2.FONT_HERSHEY_SIMPLEX
                col_names = ["Enrollment", "Name"]
                attendance = pd.DataFrame(columns=col_names)
                while True:
                    ___, im = cam.read()
                    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
                    faces = facecasCade.detectMultiScale(gray, 1.2, 5)
                    for (x, y, w, h) in faces:
                        global Id

                        Id, conf = recognizer.predict(gray[y: y + h, x: x + w])
                        fram2, label2 = model._process_frame(im)
                        print("Conf",end="")
                        print(conf)
                        if conf < 55 and label2 == "Real":
                            no_of_predictions_as_real += 1
                            print(conf)
                            global Subject
                            global aa
                            global date
                            global timeStamp
                            Subject = tx.get()
                            ts = time.time()
                            date = datetime.datetime.fromtimestamp(ts).strftime(
                                "%Y-%m-%d"
                            )
                            timeStamp = datetime.datetime.fromtimestamp(ts).strftime(
                                "%H:%M:%S"
                            )
                            aa = df.loc[df["Enrollment"] == Id]["Name"].values
                            global tt
                            tt = str(Id) + "-" + aa + "Real"
                            attendance.loc[len(attendance)] = [
                                Id,
                                aa,
                            ]
                            text_color = (0, 255, 0)  # Green
                            cv2.rectangle(im, (x, y), (x + w, y + h), (0, 260, 0), 4)
                            if no_of_predictions_as_real>19:
                                print("NO OF PREDs",no_of_predictions_as_real)
                                # cv2.putText(
                                #     im, str(tt), (x + h, y), font, 1, (255, 255, 0,), 4
                                # )
                                cv2.putText(im, str(tt), (x, y - 10), font, 1, (0, 260, 0), 4)
                        else:
                            Id = "Unknown or Spoof"
                            tt = str(Id)
                            cv2.rectangle(im, (x, y), (x + w, y + h), (0, 25, 255), 7)
                            # cv2.putText(
                            #     im, str(tt), (x + h, y), font, 1, (0, 25, 255), 4
                            # )
                            cv2.putText(im, str(tt), (x, y - 10), font, 1, (0, 25, 255), 4)
                    if time.time() > future:
                        break

                    attendance = attendance.drop_duplicates(
                        ["Enrollment"], keep="first"
                    )
                    cv2.imshow("Filling Attendance...", im)
                    key = cv2.waitKey(30) & 0xFF
                    if key == 27:
                        break

                if no_of_predictions_as_real > 19:
                    ts = time.time()
                    attendance[date] = 1
                    date = datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
                    timeStamp = datetime.datetime.fromtimestamp(ts).strftime("%H:%M:%S")
                    Hour, Minute, Second = timeStamp.split(":")
                    path = os.path.join(attendance_path, Subject)
                    print("Printing the path:", path)
                    os.makedirs(path, exist_ok=True)
                    fileName = (
                        f"{path}/"
                        + Subject
                        + "_"
                        + date
                        + "_"
                        + Hour
                        + "-"
                        + Minute
                        + "-"
                        + Second
                        + ".csv"
                    )
                    attendance = attendance.drop_duplicates(["Enrollment"], keep="first")
                    print(attendance)
                    attendance.to_csv(fileName, index=False)

                    m = "Attendance Filled Successfully for " + Subject
                    Notifica.configure(
                        text=m,
                        bg=BUTTON_COLOR,
                        fg="black",
                        width=33,
                        relief=RIDGE,
                        bd=5,
                        font=("times", 15, "bold"),
                    )
                    text_to_speech(m)
                    Notifica.place(x=20, y=250)
                else:
                    m = ""
                    Notifica.configure(
                        text=m,
                        bg=BUTTON_COLOR,
                        fg="black",
                        width=33,
                        relief=RIDGE,
                        bd=5,
                        font=("times", 15, "bold"),
                    )
                    text_to_speech(m)
                    Notifica.place(x=20, y=250)

                cam.release()
                cv2.destroyAllWindows()

                import csv
                import tkinter

                root = tkinter.Tk()
                root.title("Attendance of " + Subject)
                root.configure(background=BUTTON_COLOR)
                cs = os.path.join(path, fileName)
                print(cs)
                with open(cs, newline="") as file:
                    reader = csv.reader(file)
                    r = 0

                    for col in reader:
                        c = 0
                        for row in col:

                            label = tkinter.Label(
                                root,
                                width=10,
                                height=1,
                                fg="black",
                                font=("times", 15, " bold "),
                                bg=BUTTON_COLOR,
                                text=row,
                                relief=tkinter.RIDGE,
                            )
                            label.grid(row=r, column=c)
                            c += 1
                        r += 1
                root.mainloop()
                print(attendance)
            except Exception as e:
                print(e)
                f = "No Face found for attendance"
                text_to_speech(f)
                cv2.destroyAllWindows()

    subject = Tk()
    subject.title("Subject...")
    subject.geometry("580x320")
    subject.resizable(0, 0)
    subject.configure(background=THEME)

    titl = tk.Label(
        subject,
        text="Enter the Subject Name",
        bg=THEME,
        fg="white",
        font=("arial", 25),
    )
    titl.place(x=160, y=12)
    Notifica = tk.Label(
        subject,
        text="Attendance filled Successfully",
        bg=THEME,
        fg="white",
        width=33,
        height=2,
        font=("times", 15, "bold"),
    )

    # Define tx here
    tx = tk.Entry(
        subject,
        width=20,
        bg="white",
        fg="black",
        font=("times", 25, "bold"),
    )
    tx.place(x=200, y=100)

    fill_a = tk.Button(
        subject,
        text="Fill Attendance",
        command=FillAttendance,
        fg="black",
        bg="white",
        width=20,
        height=2,
        activebackground="Red",
        font=("times", 15, "bold"),
    )
    fill_a.place(x=200, y=200)
    subject.mainloop()
