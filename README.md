# Monocular-vision-system
Real-time visual perception pipeline for autonomous mobile robots. Features dynamic HSV segmentation, morphological filtering, and monocular distance estimation based on the pinhole camera model.
# 👁️ Real-Time Object Tracking & Ranging System

## 📖 Introduction
本项目是一个面向 **Autonomous Mobile Robots (自主移动机器人)** 开发的视觉感知子系统。

在非结构化的真实环境中，机器人的感知层需要具备极高的鲁棒性。本项目旨在通过计算机视觉算法，从 2D 视频流中提取关键的环境信息（目标位置、距离），为下游的 **Decision-making (决策层)** and **Closed-loop Control (闭环控制层)** 提供可靠的状态输入。

## ✨ Key Features
* **Robust Color Segmentation**: 使用 HSV (Hue, Saturation, Value) 颜色空间替代 RGB，有效抑制光照强度变化对识别精度的干扰。
* **Signal Conditioning**: 集成腐蚀 (Erosion) 与膨胀 (Dilation) 等形态学算法，作为视觉信号的“低通滤波器”，消除环境高频噪点。
* **Monocular Depth Estimation**: 基于针孔相机模型 (Pinhole Camera Model) 和相似三角形原理，通过单目摄像头反解算目标物体的物理深度 (Z-distance)。
* **Real-time Debugging UI**: 内置动态调参接口，支持在 Runtime 阶段实时调整阈值参数，适应不同的现场光照环境。

## 🛠️ Tech Stack
* **Language**: Python 3.8+
* **Computer Vision**: OpenCV (cv2)
* **Computation**: NumPy
* **Hardware Compatibility**: Compatible with USB Webcams, Raspberry Pi Camera, and Nvidia Jetson CSI cameras.

## 🧠 Algorithmic Pipeline
1.  **Image Preprocessing**: Gaussian Blur for noise reduction.
2.  **Thresholding**: Dynamic HSV range filtering.
3.  **Morphological Operations**: Removing artifacts using Opening/Closing kernels.
4.  **Feature Extraction**: Contour analysis to determine object centroid $(C_x, C_y)$ and bounding box.
5.  **State Estimation**: Calculating deviation error and physical distance for feedback control loops.

## 🚀 Usage
```bash
git clone [https://github.com/your-username/vision-perception-system.git](https://github.com/your-username/vision-perception-system.git)
pip install -r requirements.txt
python src/tracker.py
