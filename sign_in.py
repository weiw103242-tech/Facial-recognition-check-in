# 第三步：识别签到
# 1. 导入第三方库
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import os
from datetime import datetime
import cv2
import time

# 2. 在考勤表签字（已改成新版 openpyxl）
def sign_name(idx, name):
    # 打开 Excel
    wb = openpyxl.load_workbook('签到表.xlsx')
    ws = wb.active

    # 定义样式：红色时间、蓝色名字
    red_font = Font(color='FF0000', bold=True, size=12)
    blue_font = Font(color='0000FF', bold=True, size=12)
    center = Alignment(horizontal='center', vertical='center')

    # 写入名字（第 idx 行，第 3 列 → 对应原代码）
    name_cell = ws.cell(row=idx+1, column=3)
    name_cell.value = name
    name_cell.font = blue_font
    name_cell.alignment = center

    # 写入时间（第 idx 行，第 4 列）
    time_cell = ws.cell(row=idx+1, column=4)
    time_cell.value = datetime.now()
    time_cell.font = red_font
    time_cell.alignment = center
    time_cell.number_format = 'DD/MM HH:MM'

    # 设置列宽（和你原来效果一样）
    ws.column_dimensions['A'].width = 6
    ws.column_dimensions['B'].width = 12
    ws.column_dimensions['C'].width = 10
    ws.column_dimensions['D'].width = 12
    ws.column_dimensions['E'].width = 15

    # 保存
    wb.save('签到表1.xlsx')
    print(f"✅ {name} 签到成功！")

# 3. 导入模块，初始化变量
# ✅✅✅ 修复分类器路径（最关键！）
classifier = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

recognizer_create = cv2.face.LBPHFaceRecognizer_create()
recognizer_create.read('face_model.yml')
flag = 0
start_time = time.time()
duration = 25
ID = 'Unknown'
font = cv2.FONT_HERSHEY_SIMPLEX

# 4. 导入应到学生名单（新版读取）
wb = openpyxl.load_workbook('签到表.xlsx')
ws = wb.active

stu_num = []
stu_name = []
for row in range(2, ws.max_row + 1):
    stu_num.append(str(ws.cell(row, 2).value))  # 第 2 列：学号
    stu_name.append(ws.cell(row, 3).value)     # 第 3 列：名字

# 5. 识别签到
capture = cv2.VideoCapture(0)

while capture.isOpened():
    kk = cv2.waitKey(1)
    _, frame = capture.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)  # ✅ 修复颜色通道
    faces = classifier.detectMultiScale(gray, 1.3, 5)

    if len(faces) != 0:
        for x, y, w, h in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 0), 2)
            roi_face = gray[y:y + h, x:x + w]

            # 🔴 核心修复：统一尺寸 + 输出调试信息
            roi_face = cv2.resize(roi_face, (100, 100))
            label, conf = recognizer_create.predict(roi_face)

            print(f"识别标签：{label}，置信度：{conf}")  # 看这里！

            # ✅ 阈值放宽到 100，更容易识别
            if conf < 100:
                index = [i for i, val in enumerate(stu_num) if val == str(label)]
                if index:
                    name = stu_name[index[0]]
                    ID = name
                    flag += 1
                else:
                    ID = 'Unknown'
            else:
                ID = 'Unknown'

        cv2.putText(frame, str(ID), (x, y - 10), font, 0.8, (0, 0, 255), 2)

    cv2.putText(frame, 'press "esc" to quit', (10, 20), font, 0.8, (0, 255, 255), 2)
    cv2.imshow("Face Recognition Sign In", frame)

    if flag > 5:
        sign_name(index[0], name)
        break
    if time.time() - start_time > duration:
        print('❌ 签到超时！')
        break
    if kk == 27:
        print('🛑 程序已退出')
        break

# 6. 退出程序
capture.release()
cv2.destroyAllWindows()