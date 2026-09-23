"""
Sobel 入门 3 分钟实验 —— 先跑起来，再谈懂不懂

造一张假图：左半亮、右半暗（中间是竖直边缘）。
跑 Sobel 看输出，你眼睛会告诉你答案，不用背公式。
"""
import cv2
import numpy as np

# 1) 造一张 200x300 的假图：左亮(200) 右暗(50)，中间一条竖的明暗分界
img = np.full((200, 300), 50, np.uint8)
img[:, :150] = 200

# 在原图上写几个字，让图有点"内容"，更好看懂的 Sobel 在干嘛
cv2.putText(img, "bright", (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 1.0, 255, 2)
cv2.putText(img, "dark", (190, 110), cv2.FONT_HERSHEY_SIMPLEX, 1.0, 0, 2)

# 2) 两个"探测器"
gx = cv2.Sobel(img, cv2.CV_64F, 1, 0, ksize=3)   # 管"左右差" -> 找竖边
gy = cv2.Sobel(img, cv2.CV_64F, 0, 1, ksize=3)   # 管"上下差" -> 找横边
mag = cv2.magnitude(gx, gy)                       # 幅度：综合用力抓边缘

# 3) 转成能显示的 0~255 图
gx8 = cv2.convertScaleAbs(gx)
gy8 = cv2.convertScaleAbs(gy)
mag8 = np.uint8(np.clip(mag, 0, 255))

# 4) 四个窗口并排看
print("观察规律：")
print("  Gx  里：边是【竖】亮线   （x=左右方向检测）")
print("  Gy  里：这里几乎是黑的   （因为上下没有变化）")
print("  幅度：边缘被点亮，背景一片黑")
for name, im in [("1.原图", img), ("2.Gx=左右差", gx8), ("3.Gy=上下差", gy8), ("4.幅度=边缘", mag8)]:
    cv2.imshow(name, im)

cv2.waitKey(0)
cv2.destroyAllWindows()
