from flask import Flask, render_template
app = Flask(__name__)

@app.route('/')
def index():
  return render_template('indexnew.html')

@app.route('/my-link/')
def my_link():
  import numpy as np
  import cv2
  from collections import deque

  # default called trackbar function
  def setValues(x):
    print("")

  # Creating the trackbars needed for
  # adjusting the marker colour These
  # trackbars will be used for setting
  # the upper and lower ranges of the
  # HSV required for particular colour
  cv2.namedWindow("Color detectors")
  cv2.createTrackbar("Upper Hue", "Color detectors",
                     153, 180, setValues)
  cv2.createTrackbar("Upper Saturation", "Color detectors",
                     255, 255, setValues)
  cv2.createTrackbar("Upper Value", "Color detectors",
                     255, 255, setValues)
  cv2.createTrackbar("Lower Hue", "Color detectors",
                     64, 180, setValues)
  cv2.createTrackbar("Lower Saturation", "Color detectors",
                     72, 255, setValues)
  cv2.createTrackbar("Lower Value", "Color detectors",
                     49, 255, setValues)

  # Giving different arrays to handle colour
  # points of different colour These arrays
  # will hold the points of a particular colour
  # in the array which will further be used
  # to draw on canvas
  bpoints = [deque(maxlen=1024)]
  gpoints = [deque(maxlen=1024)]
  rpoints = [deque(maxlen=1024)]
  ypoints = [deque(maxlen=1024)]

  # These indexes will be used to mark position
  # of pointers in colour array
  blue_index = 0
  green_index = 0
  red_index = 0
  yellow_index = 0

  # The kernel to be used for dilation purpose
  kernel = np.ones((5, 5), np.uint8)

  # The colours which will be used as ink for
  # the drawing purpose
  colors = [(255, 0, 0), (0, 255, 0),
            (0, 0, 255), (0, 255, 255)]
  colorIndex = 0

  # Here is code for Canvas setup
  paintWindow = np.zeros((471, 636, 3)) + 255

  cv2.namedWindow('Paint', cv2.WINDOW_AUTOSIZE)

  # Loading the default webcam of PC.
  cap = cv2.VideoCapture(0)

  # Keep looping
  while True:

    # Reading the frame from the camera
    ret, frame = cap.read()

    # Flipping the frame to see same side of yours
    frame = cv2.flip(frame, 1)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Getting the updated positions of the trackbar
    # and setting the HSV values
    u_hue = cv2.getTrackbarPos("Upper Hue",
                               "Color detectors")
    u_saturation = cv2.getTrackbarPos("Upper Saturation",
                                      "Color detectors")
    u_value = cv2.getTrackbarPos("Upper Value",
                                 "Color detectors")
    l_hue = cv2.getTrackbarPos("Lower Hue",
                               "Color detectors")
    l_saturation = cv2.getTrackbarPos("Lower Saturation",
                                      "Color detectors")
    l_value = cv2.getTrackbarPos("Lower Value",
                                 "Color detectors")
    Upper_hsv = np.array([u_hue, u_saturation, u_value])
    Lower_hsv = np.array([l_hue, l_saturation, l_value])

    # Adding the colour buttons to the live frame
    # for colour access
    frame = cv2.rectangle(frame, (40, 1), (140, 65),
                          (122, 122, 122), -1)
    frame = cv2.rectangle(frame, (160, 1), (255, 65),
                          colors[0], -1)
    frame = cv2.rectangle(frame, (275, 1), (370, 65),
                          colors[1], -1)
    frame = cv2.rectangle(frame, (390, 1), (485, 65),
                          colors[2], -1)
    frame = cv2.rectangle(frame, (505, 1), (600, 65),
                          colors[3], -1)

    cv2.putText(frame, "CLEAR ALL", (49, 33),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                (255, 255, 255), 2, cv2.LINE_AA)

    cv2.putText(frame, "BLUE", (185, 33),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                (255, 255, 255), 2, cv2.LINE_AA)

    cv2.putText(frame, "GREEN", (298, 33),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                (255, 255, 255), 2, cv2.LINE_AA)

    cv2.putText(frame, "RED", (420, 33),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                (255, 255, 255), 2, cv2.LINE_AA)

    cv2.putText(frame, "YELLOW", (520, 33),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                (150, 150, 150), 2, cv2.LINE_AA)

    # Identifying the pointer by making its
    # mask
    Mask = cv2.inRange(hsv, Lower_hsv, Upper_hsv)
    Mask = cv2.erode(Mask, kernel, iterations=1)
    Mask = cv2.morphologyEx(Mask, cv2.MORPH_OPEN, kernel)
    Mask = cv2.dilate(Mask, kernel, iterations=1)

    # Find contours for the pointer after
    # idetifying it
    cnts, _ = cv2.findContours(Mask.copy(), cv2.RETR_EXTERNAL,
                               cv2.CHAIN_APPROX_SIMPLE)
    center = None

    # Ifthe contours are formed
    if len(cnts) > 0:

      # sorting the contours to find biggest
      cnt = sorted(cnts, key=cv2.contourArea, reverse=True)[0]

      # Get the radius of the enclosing circle
      # around the found contour
      ((x, y), radius) = cv2.minEnclosingCircle(cnt)

      # Draw the circle around the contour
      cv2.circle(frame, (int(x), int(y)), int(radius), (0, 255, 255), 2)

      # Calculating the center of the detected contour
      M = cv2.moments(cnt)
      center = (int(M['m10'] / M['m00']), int(M['m01'] / M['m00']))

      # Now checking if the user wants to click on
      # any button above the screen
      if center[1] <= 65:

        # Clear Button
        if 40 <= center[0] <= 140:
          bpoints = [deque(maxlen=512)]
          gpoints = [deque(maxlen=512)]
          rpoints = [deque(maxlen=512)]
          ypoints = [deque(maxlen=512)]

          blue_index = 0
          green_index = 0
          red_index = 0
          yellow_index = 0

          paintWindow[67:, :, :] = 255
        elif 160 <= center[0] <= 255:
          colorIndex = 0  # Blue
        elif 275 <= center[0] <= 370:
          colorIndex = 1  # Green
        elif 390 <= center[0] <= 485:
          colorIndex = 2  # Red
        elif 505 <= center[0] <= 600:
          colorIndex = 3  # Yellow
      else:
        if colorIndex == 0:
          bpoints[blue_index].appendleft(center)
        elif colorIndex == 1:
          gpoints[green_index].appendleft(center)
        elif colorIndex == 2:
          rpoints[red_index].appendleft(center)
        elif colorIndex == 3:
          ypoints[yellow_index].appendleft(center)

    # Append the next deques when nothing is
    # detected to avois messing up
    else:
      bpoints.append(deque(maxlen=512))
      blue_index += 1
      gpoints.append(deque(maxlen=512))
      green_index += 1
      rpoints.append(deque(maxlen=512))
      red_index += 1
      ypoints.append(deque(maxlen=512))
      yellow_index += 1

    # Draw lines of all the colors on the
    # canvas and frame
    points = [bpoints, gpoints, rpoints, ypoints]
    for i in range(len(points)):

      for j in range(len(points[i])):

        for k in range(1, len(points[i][j])):

          if points[i][j][k - 1] is None or points[i][j][k] is None:
            continue

          cv2.line(frame, points[i][j][k - 1], points[i][j][k], colors[i], 2)
          cv2.line(paintWindow, points[i][j][k - 1], points[i][j][k], colors[i], 2)

    # Show all the windows
    cv2.imshow("Tracking", frame)
    cv2.imshow("Paint", paintWindow)
    cv2.imshow("mask", Mask)

    # If the 'q' key is pressed then stop the application
    if cv2.waitKey(1) & 0xFF == ord("q"):
      break

  # Release the camera and all resources
  cap.release()
  cv2.destroyAllWindows()

#############################################################
@app.route('/vk-link/')
def vk_link():
  import numpy as np
  import cv2
  #from playsound import playsound
  import os
  
  xs={}
  prev="He"
  
  #Blue
  lower_b = np.array([100,120,100])
  upper_b = np.array([150,255,255])
  """
  #red
  lower_b = np.array([0, 50, 50])
  upper_b = np.array([50, 255, 255])
  # Green
  lower_b= np.array([50,80,80])
  upper_b= np.array([100,255,255])
  """
  # Keyboard Settings
  keyboard = np.zeros((450,800,4),np.uint8)
  
  keys_set3={ 0:"0",1:"1",2:"2",3:"3",4:"4",5:"5",6:"6",7:"7",8:"8",9:"9",
              10:"Q",11:"W",12:"E",13:"R",14:"T",15:"Y",16:"U",17:"I",18:"O",19:"P",
               20:"A",21:"S",22:"D",23:"F",24:"G",25:"H",26:"J",27:"K",28:"L",
               29:"Z",30:"X",31:"C",32:"V",33:"B",34:"N",35:"M",36:"<-",37:"$",38:"cl",39:"         "
          }
  
  kernelOpen = np.ones((4,4))
  kernelClose = np.ones((18,18))
  sent=""
  def letter(letter_index,text):
  
      # Keys
      y=int(letter_index/10)
      x=(letter_index%10)
  
      if y==3 and letter_index>37:
          y=4
          x=letter_index%38
      if y==3 and letter_index<=37:
          x+=1
      if y ==2 and letter_index==29:
          y=3
          x=0
  
      #print(y,x)
      width=75
      height=75
      if y==4 and x==1:
          x=(4)*75
          width=150
      elif y==4 and x==0:
          x=(2)*75
          width=150
      else:
          x=x*75
      y=y*75
  
      #x=x+int(y/4)
      th= 3 #thickness
      cv2.rectangle(img, (x+th,y+th), (x+width-th,y+height-th),(100,255,255),th)
  
      # Text-settings
      font_scale=4
      font_th =3
      font_letter =  cv2.FONT_HERSHEY_PLAIN
      text_size =cv2.getTextSize(text,font_letter,font_scale,font_th)[0]
      width_text, height_text = text_size[0],text_size[1]
  
      text_x= int((width-width_text)/2) +x
      text_y = int((height+height_text)/2) +y
  
      cv2.putText(img,text,(text_x,text_y),font_letter,font_scale,(100,255,255),font_th)
  
  cam = cv2.VideoCapture(0)
  frame_count=0
  pos=0
  while True:
      _,img = cam.read()
      img= cv2.resize(img,(800,600))
      img = cv2.flip( img, 1)
  
      # Letters
      for i in range(40):
         letter(i,keys_set3[i])
  
      imgHsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
      mask = cv2.inRange(imgHsv,lower_b,upper_b)
  
      #   Morphology
      maskOpen =cv2.morphologyEx(mask, cv2.MORPH_OPEN,kernelOpen)
      maskClose =cv2.morphologyEx(maskOpen, cv2.MORPH_CLOSE,kernelClose)
  
      res = cv2.findContours(maskClose.copy(),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
      conts,h = res if len(res) == 2 else res[1:3]
  
      if(len(conts)==1):
          cv2.drawContours(img,conts,-1,(255,0,0),3)
          x1,y1,w1,h1 = cv2.boundingRect(conts[0])
  
          cv2.rectangle(img,(x1,y1),(x1+w1,y1+h1),(255,0,0),2)
          height,width=75,75
          th= 3 #thickness
  
          if int(x1/width)<=9 and int(y1/height) <4 and not((int(y1/height) ==2 or int(y1/height)==3) and int(x1/width)>8):
              indX = int(x1/width)
              indY = int(y1/width)
  
              if indY==3:
                  indX-=1
  
              curr=keys_set3[indX+indY*10]
              cv2.rectangle(img, (int(x1/width)*75+th,int(y1/height)*75+th), (int(x1/width)*75+width-th,int(y1/height)*75+height-th),(0,0,255),th)
  
              if frame_count ==12:
                  cv2.rectangle(img, (int(x1/width)*75+th,int(y1/height)*75+th), (int(x1/width)*75+width-th,int(y1/height)*75+height-th),(-1),th)
                  #playsound('sound.wav')
                  frame_count=0
  
                  if curr =="<-":
                      keyboard = np.zeros((450,800,4),np.uint8)
                      pos=0
                      sent= sent[:-1]
                      for _ in sent:
                          cv2.putText(keyboard, _ , (pos,100),  cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255),3, 2)
                          if _ =="I":
                              pos+=15
                          else:
                              pos+=25
  
                  elif curr=='I':
                      sent+=curr
                      cv2.putText(keyboard,curr, (pos,100),  cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255),3, 2)
                      pos+=15
  
                  elif curr=="$":
                      fl=open("lol.html","w")
                      temp="Your Text is:<br><h1 style='color:red;border: 5px solid blue;'>"+sent+"</h1>"
                      fl.write(temp)
                      fl.close()
                      os.system("start lol.html")
  
                  else:
                      sent+=curr
                      cv2.putText(keyboard,curr, (pos,100),  cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255),3, 2)
                      pos+=25
              if(curr!=prev):
  
                  frame_count=0
                  prev=curr
              else:
                  frame_count+=1
          elif int(x1/width)>=2 and int(x1/width)<4 and int(y1/height)==4:
              curr="cl"
              print(curr)
              height=75
              width=150
              cv2.rectangle(img,(150+th,int(y1/height)*75+th), (300-th,int(y1/height)*75+height-th),(0,0,255),th)
              if frame_count ==12:
                  cv2.rectangle(img, (int(x1/width)*75+th,int(y1/height)*75+th), (int(x1/width)*75+width-th,int(y1/height)*75+height-th),(-1),th)
                  #playsound('sound.wav')
                  frame_count=0
                  keyboard = np.zeros((450,800,4),np.uint8)
                  pos=0
                  sent=""
              if(curr!=prev):
                  frame_count=0
                  prev=curr
              else:
                  frame_count+=1
          elif int(x1/width)>=4 and int(x1/width)<6 and int(y1/height)==4:
              curr=" "
              print(curr)
              height=75
              width=150
              cv2.rectangle(img, (300+th,int(y1/height)*75+th), (450-th,int(y1/height)*75+height-th),(0,0,255),th)
  
              if frame_count ==12:
                  sent+=curr
                  cv2.rectangle(img, (int(x1/width)*75+th,int(y1/height)*75+th), (int(x1/width)*75+width-th,int(y1/height)*75+height-th),(-1),th)
                  #playsound('sound.wav')
                  frame_count=0
                  cv2.putText(keyboard,curr, (pos,100),  cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255),3, 2)
                  pos+=25
  
  
              if(curr!=prev):
                  frame_count=0
                  prev=curr
              else:
                  frame_count+=1
  
          else:
              prev="He"
  
  
      cv2.imshow('virtual', img)
      cv2.imshow('board',keyboard)
  
  
      key=cv2.waitKey(1)
      if key==27:
          break
  
  cam.release()
  cv2.destroyAllWindows()

  ###################################################
@app.route('/gk-link/')
def gk_link():

  import cv2
  import numpy as np
  import dlib
  from math import hypot
  import pyglet
  import time
  
  
  cap = cv2.VideoCapture(0)
  board = np.zeros((300, 1400), np.uint8)
  board[:] = 255
  
  detector = dlib.get_frontal_face_detector()
  predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
  
  # Keyboard settings
  
  keyboard = np.zeros((600, 750, 3), np.uint8)
  keys_set_1 = {0: "1", 1: "2", 2: "3", 3: "4", 4: "5",
                5: "Q", 6: "W", 7: "E", 8: "R", 9: "T",
                10: "A", 11: "S", 12: "D", 13: "F", 14: "G",
                15: "Z", 16: "X", 17: "C", 18: "V", 19: "<"}
  keys_set_2 = {0: "6", 1: "7", 2: "8", 3: "9", 4: "0",
                5: "Y", 6: "U", 7: "I", 8: "O", 9: "P",
                10: "H", 11: "J", 12: "K", 13: "L", 14: "/",
                15: "B", 16: "N", 17: "M", 18: "_", 19: "<"}
  
  
  def draw_letters(letter_index, text, letter_light):
  
      # Keys for 1st line
      if letter_index == 0:
          x = 0
          y = 0
      elif letter_index == 1:
          x = 150
          y = 0
      elif letter_index == 2:
          x = 300
          y = 0
      elif letter_index == 3:
          x = 450
          y = 0
      elif letter_index == 4:
          x = 600
          y = 0
  
      # Keys for 2nd line
      elif letter_index == 5:
          x = 0
          y = 150
      elif letter_index == 6:
          x = 150
          y = 150
      elif letter_index == 7:
          x = 300
          y = 150
      elif letter_index == 8:
          x = 450
          y = 150
      elif letter_index == 9:
          x = 600
          y = 150
  
      # Keys for 3rd line
      elif letter_index == 10:
          x = 0
          y = 300
      elif letter_index == 11:
          x = 150
          y = 300
      elif letter_index == 12:
          x = 300
          y = 300
      elif letter_index == 13:
          x = 450
          y = 300
      elif letter_index == 14:
          x = 600
          y = 300
      elif letter_index == 15:
          x = 0
          y = 450
      elif letter_index == 16:
          x = 150
          y = 450
      elif letter_index == 17:
          x = 300
          y = 450
      elif letter_index == 18:
          x = 450
          y = 450
      elif letter_index == 19:
          x = 600
          y = 450
  
      width = 150
      height = 150
      th = 3 # thickness
  
      # Text settings
      font_letter = cv2.FONT_HERSHEY_PLAIN
      font_scale = 8
      font_th = 4
      text_size = cv2.getTextSize(text, font_letter, font_scale, font_th)[0]
      width_text, height_text = text_size[0], text_size[1]
      text_x = int((width - width_text) / 2) + x
      text_y = int((height + height_text) / 2) + y
  
      if letter_light is True:
          cv2.rectangle(keyboard, (x + th, y + th), (x + width - th, y + height - th), (0, 255, 0), -1)
          cv2.putText(keyboard, text, (text_x, text_y), font_letter, font_scale, (51, 51, 51), font_th)
      else:
          cv2.rectangle(keyboard, (x + th, y + th), (x + width - th, y + height - th), (51, 51, 51), -1)
          cv2.putText(keyboard, text, (text_x, text_y), font_letter, font_scale, (255, 255, 255), font_th)
  
  
  def draw_menu():
      rows, cols, _ = keyboard.shape
      th_lines = 4    # thickness lines
      cv2.line(keyboard, (int(cols/2) - int(th_lines/2), 0), (int(cols/2) - int(th_lines/2), rows), (255, 0, 255), th_lines)
      cv2.putText(keyboard, "LEFT", (55, 300), font, 6, (0, 255, 255), 5)
      cv2.putText(keyboard, "RIGHT", (50 + int(cols/2), 300), font, 6, (0, 255, 255), 5)
  
  
  def midpoint(p1, p2):
      return int((p1.x + p2.x)/2), int((p1.y + p2.y)/2)
  
  
  font = cv2.FONT_HERSHEY_PLAIN
  
  
  def get_blinking_ratio(eye_points, facial_landmarks):
      left_point = (facial_landmarks.part(eye_points[0]).x, facial_landmarks.part(eye_points[0]).y)
      right_point = (facial_landmarks.part(eye_points[3]).x, facial_landmarks.part(eye_points[3]).y)
      center_top = midpoint(facial_landmarks.part(eye_points[1]), facial_landmarks.part(eye_points[2]))
      center_bottom = midpoint(facial_landmarks.part(eye_points[5]), facial_landmarks.part(eye_points[4]))
  
      hor_line_lenght = hypot((left_point[0] - right_point[0]), (left_point[1] - right_point[1]))
      ver_line_lenght = hypot((center_top[0] - center_bottom[0]), (center_top[1] - center_bottom[1]))
  
      ratio = hor_line_lenght / ver_line_lenght
      return ratio
  
  
  def eyes_contour_points(facial_landmarks):
      left_eye = []
      right_eye = []
      for n in range(36, 42):
          x = facial_landmarks.part(n).x
          y = facial_landmarks.part(n).y
          left_eye.append([x, y])
      for n in range(42, 48):
          x = facial_landmarks.part(n).x
          y = facial_landmarks.part(n).y
          right_eye.append([x, y])
      left_eye = np.array(left_eye, np.int32)
      right_eye = np.array(right_eye, np.int32)
      return left_eye, right_eye
  
  
  def get_gaze_ratio(eye_points, facial_landmarks):
      left_eye_region = np.array([(facial_landmarks.part(eye_points[0]).x, facial_landmarks.part(eye_points[0]).y),
                                  (facial_landmarks.part(eye_points[1]).x, facial_landmarks.part(eye_points[1]).y),
                                  (facial_landmarks.part(eye_points[2]).x, facial_landmarks.part(eye_points[2]).y),
                                  (facial_landmarks.part(eye_points[3]).x, facial_landmarks.part(eye_points[3]).y),
                                  (facial_landmarks.part(eye_points[4]).x, facial_landmarks.part(eye_points[4]).y),
                                  (facial_landmarks.part(eye_points[5]).x, facial_landmarks.part(eye_points[5]).y)], np.int32)
  
      height, width, _ = frame.shape
      mask = np.zeros((height, width), np.uint8)
      cv2.polylines(mask, [left_eye_region], True, 255, 2)
      cv2.fillPoly(mask, [left_eye_region], 255)
      eye = cv2.bitwise_and(gray, gray, mask=mask)
  
      min_x = np.min(left_eye_region[:, 0])
      max_x = np.max(left_eye_region[:, 0])
      min_y = np.min(left_eye_region[:, 1])
      max_y = np.max(left_eye_region[:, 1])
  
      gray_eye = eye[min_y: max_y, min_x: max_x]
      _, threshold_eye = cv2.threshold(gray_eye, 70, 255, cv2.THRESH_BINARY)
      height, width = threshold_eye.shape
      left_side_threshold = threshold_eye[0: height, 0: int(width / 2)]
      left_side_white = cv2.countNonZero(left_side_threshold)
  
      right_side_threshold = threshold_eye[0: height, int(width / 2): width]
      right_side_white = cv2.countNonZero(right_side_threshold)
  
      if left_side_white == 0:
          gaze_ratio = 1
      elif right_side_white == 0:
          gaze_ratio = 5
      else:
          gaze_ratio = left_side_white / right_side_white
      return gaze_ratio
  
  
  # Counters
  frames = 0
  letter_index = 0
  blinking_frames = 0
  frames_to_blink = 6
  frames_active_letter = 9
  
  
  # Text and keyboard settings
  text = ""
  keyboard_selected = "left"
  last_keyboard_selected = "left"
  select_keyboard_menu = True
  keyboard_selection_frames = 0
  
  
  while True:
      _, frame = cap.read()
      frame = cv2.resize(frame, None, fx=0.8, fy=0.8)
      rows, cols, _ = frame.shape
      keyboard[:] = (0, 0, 0)
      frames += 1
      gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
  
      # Draw a white space for loading bar
      frame[rows - 50: rows, 0: cols] = (255, 255, 255)
  
      if select_keyboard_menu is True:
          draw_menu()
  
      # Keyboard selected
      if keyboard_selected == "left":
          keys_set = keys_set_1
      else:
          keys_set = keys_set_2
      active_letter = keys_set[letter_index]
  
      # Face detection
      faces = detector(gray)
      for face in faces:
          landmarks = predictor(gray, face)
  
          left_eye, right_eye = eyes_contour_points(landmarks)
  
          # Detect blinking
          left_eye_ratio = get_blinking_ratio([36, 37, 38, 39, 40, 41], landmarks)
          right_eye_ratio = get_blinking_ratio([42, 43, 44, 45, 46, 47], landmarks)
          blinking_ratio = (left_eye_ratio + right_eye_ratio) / 2
  
          # Eyes color
          cv2.polylines(frame, [left_eye], True, (0, 0, 255), 2)
          cv2.polylines(frame, [right_eye], True, (0, 0, 255), 2)
  
  
          if select_keyboard_menu is True:
              # Detecting gaze to select Left or Right keybaord
              gaze_ratio_left_eye = get_gaze_ratio([36, 37, 38, 39, 40, 41], landmarks)
              gaze_ratio_right_eye = get_gaze_ratio([42, 43, 44, 45, 46, 47], landmarks)
              gaze_ratio = (gaze_ratio_right_eye + gaze_ratio_left_eye) / 2
  
              if gaze_ratio <= 0.9:
                  keyboard_selected = "right"
                  keyboard_selection_frames += 1
                  cv2.putText(frame, "RIGHT", (50, 150), font, 3, (0, 0, 255), 4)
                  # If Kept gaze on one side more than 20 frames, move to keyboard
                  if keyboard_selection_frames == 20:
                      select_keyboard_menu = False
  
                      # Set frames count to 0 when keyboard selected
                      frames = 0
                      keyboard_selection_frames = 0
                  if keyboard_selected != last_keyboard_selected:
                      last_keyboard_selected = keyboard_selected
                      keyboard_selection_frames = 0
              else:
                  keyboard_selected = "left"
                  keyboard_selection_frames += 1
                  cv2.putText(frame, "LEFT", (50, 150), font, 3, (0, 0, 255), 4)
                  # If Kept gaze on one side more than 20 frames, move to keyboard
                  if keyboard_selection_frames == 20:
                      select_keyboard_menu = False
  
                      # Set frames count to 0 when keyboard selected
                      frames = 0
                  if keyboard_selected != last_keyboard_selected:
                      last_keyboard_selected = keyboard_selected
                      keyboard_selection_frames = 0
  
          else:
              # Detect the blinking to select the key that is lighting up
              if blinking_ratio > 5:
                  cv2.putText(frame, "BLINKING", (50, 150), font, 4, (0, 255, 0), thickness=3)
                  blinking_frames += 1
                  frames -= 1
  
                  # Show green eyes when closed
                  cv2.polylines(frame, [left_eye], True, (0, 255, 0), 2)
                  cv2.polylines(frame, [right_eye], True, (0, 255, 0), 2)
  
                  # Typing letter
                  if blinking_frames == frames_to_blink:
                      if active_letter != "<" and active_letter != "_":
                          text += active_letter
                      if active_letter == "_":
                          text += " "
  
                      select_keyboard_menu = True
  
              else:
                  blinking_frames = 0
  
  
  # Display letters on the keyboard
      if select_keyboard_menu is False:
          if frames == frames_active_letter:
              letter_index += 1
              frames = 0
          if letter_index == 20:
              letter_index = 0
          for i in range(20):
              if i == letter_index:
                  light = True
              else:
                  light = False
              draw_letters(i, keys_set[i], light)
  
      # Show the text we're writing on the board
      cv2.putText(board, text, (80, 100), font, 4, 0, 3)
  
      # Blinking loading bar
      percentage_blinking = blinking_frames / frames_to_blink
      loading_x = int(cols * percentage_blinking)
      cv2.rectangle(frame, (0, rows - 50), (loading_x, rows), (0, 255, 0), -1)
  
  
      cv2.imshow("Frame", frame)
      cv2.imshow("Virtual keyboard", keyboard)
      cv2.imshow("Board", board)
  
      key = cv2.waitKey(1)
      if key == 27:
          break
  
  cap.release()
  cv2.destroyAllWindows()
  
  return 'Completed.'

if __name__ == '__main__':
  app.run(debug=True)

  ##################################################


