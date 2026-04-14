import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from datetime import datetime
import json
import csv
import os
import platform


# 检查操作系统并设置合适的字体
system = platform.system()
if system == "Darwin":  # macOS
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'Hiragino Sans GB']
elif system == "Windows":  # Windows
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun']
else:  # Linux
    plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'WenQuanYi Micro Hei', 'Noto Sans CJK SC']

plt.rcParams['axes.unicode_minus'] = False  # 正确显示负号

# 数据
peak_numbers = np.array([1, 2, 3, 4, 5, 6])  # 波峰数
V_G2k = np.array([15.6, 27.2, 39.2, 53.1, 63.7, 79.9])  # 电压值，单位V

# 最小二乘法拟合
coefficients = np.polyfit(peak_numbers, V_G2k, 1)
k = coefficients[0]  # 斜率
b = coefficients[1]  # 截距

# 生成拟合直线
x_fit = np.linspace(min(peak_numbers), max(peak_numbers), 100)
y_fit = k * x_fit + b

# 创建结果文件夹
results_dir = Path("拟合结果")
results_dir.mkdir(exist_ok=True)

# 1. 保存拟合图片
plt.figure(figsize=(10, 7))
plt.scatter(peak_numbers, V_G2k, color='red', s=100, label='原始数据点', zorder=5)
plt.plot(x_fit, y_fit, 'b-', linewidth=2, label=f'拟合直线: y = {k:.3f}x + {b:.3f}')

# 绘制误差线（可选）
for i in range(len(peak_numbers)):
    y_pred = k * peak_numbers[i] + b
    plt.plot([peak_numbers[i], peak_numbers[i]], [V_G2k[i], y_pred], 
             'r--', alpha=0.3, linewidth=1)

plt.title('波峰数与$V_{G2k}$关系拟合图', fontsize=16, fontweight='bold')
plt.xlabel('波峰数', fontsize=14)
plt.ylabel(r'$V_{G2k}$ (V)', fontsize=14)
plt.grid(True, linestyle='--', alpha=0.6, which='both')

# 添加文本框
text_str = f'拟合方程: y = {k:.3f}x + {b:.3f}\n\n斜率 k = {k:.3f} V/波峰\n截距 b = {b:.3f} V\n\n决定系数 R² = {np.corrcoef(peak_numbers, V_G2k)[0,1]**2:.4f}'
plt.text(0.05, 0.95, text_str, transform=plt.gca().transAxes, 
         fontsize=12, verticalalignment='top',
         bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9))

plt.legend(fontsize=12, loc='lower right')

# 保存图片
img_path = results_dir / "波峰数-电压关系拟合图.png"
plt.savefig(img_path, dpi=300, bbox_inches='tight')
print(f"✓ 图片已保存到: {img_path}")

# 显示图片
plt.tight_layout()
plt.show()

# 2. 保存文本结果
txt_path = results_dir / "拟合结果.txt"
with open(txt_path, 'w', encoding='utf-8') as f:
    f.write("=" * 50 + "\n")
    f.write("波峰数与电压V_(G2k)关系拟合分析\n")
    f.write("=" * 50 + "\n\n")
    
    f.write("原始数据:\n")
    f.write(f"{'波峰数':<10} {'V_(G2k) (V)':<15}\n")
    f.write("-" * 25 + "\n")
    for i, (x, y) in enumerate(zip(peak_numbers, V_G2k)):
        f.write(f"{x:<10} {y:<15.1f}\n")
    
    f.write("\n" + "=" * 50 + "\n")
    f.write("拟合结果:\n")
    f.write("=" * 50 + "\n\n")
    
    f.write(f"斜率 k = {k:.6f} V/波峰\n")
    f.write(f"截距 b = {b:.6f} V\n")
    f.write(f"拟合直线方程: y = {k:.6f} * x + {b:.6f}\n\n")
    
    # 计算相关统计量
    f.write("数据统计:\n")
    f.write("-" * 40 + "\n")
    f.write(f"数据点数: {len(peak_numbers)}\n")
    f.write(f"相关系数: {np.corrcoef(peak_numbers, V_G2k)[0,1]:.6f}\n")
    f.write(f"决定系数 R²: {np.corrcoef(peak_numbers, V_G2k)[0,1]**2:.6f}\n")
    
    # 计算预测值和误差
    f.write("\n" + "=" * 50 + "\n")
    f.write("预测值与误差分析:\n")
    f.write("=" * 50 + "\n\n")
    f.write(f"{'波峰数':<10} {'实际值(V)':<12} {'预测值(V)':<12} {'误差(V)':<12} {'相对误差%':<12}\n")
    f.write("-" * 60 + "\n")
    
    total_error = 0
    for i, (x, y) in enumerate(zip(peak_numbers, V_G2k)):
        y_pred = k * x + b
        error = y - y_pred
        rel_error = abs(error / y) * 100 if y != 0 else 0
        total_error += abs(error)
        
        f.write(f"{x:<10} {y:<12.2f} {y_pred:<12.2f} {error:<12.2f} {rel_error:<12.2f}\n")
    
    f.write(f"\n平均绝对误差: {total_error/len(peak_numbers):.4f} V\n")

print(f"✓ 文本结果已保存到: {txt_path}")

# 3. 保存CSV数据（方便用Excel打开）
csv_path = results_dir / "原始数据.csv"
csv_data = np.column_stack((peak_numbers, V_G2k))
np.savetxt(csv_path, csv_data, 
           delimiter=',', 
           header='波峰数,V_G2k(V)', 
           fmt=['%d', '%.1f'],
           comments='')
print(f"✓ CSV数据已保存到: {csv_path}")

# 4. 保存拟合方程和预测
pred_path = results_dir / "拟合预测.csv"
with open(pred_path, 'w', encoding='utf-8') as f:
    f.write("波峰数,预测V_G2k(V)\n")
    for x in range(1, 11):  # 预测1-10个波峰
        y_pred = k * x + b
        f.write(f"{x},{y_pred:.2f}\n")
print(f"✓ 预测数据已保存到: {pred_path}")

# 打印总结
print("\n" + "=" * 50)
print("拟合完成！已保存以下文件：")
print("=" * 50)
for file in results_dir.glob("*"):
    print(f"  • {file.name}")
print(f"\n所有文件保存在: {results_dir.absolute()}")