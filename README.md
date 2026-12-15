# Discrete Knowledge Graph

离散数学课程知识图谱项目。

# Python 配置：3.14.0 64-bit
## 环境依赖

- Python
- NetworkX
- Matplotlib

# 请在 VScode 终端输入：
- python -m venv .venv    创建虚拟环境
- .\.venv\Scripts\Activate.ps1    激活虚拟环境
- python -m pip install -r requirements.txt    安装依赖

# 完成以上步骤以复现依赖环境，从而确保代码执行成功。检查方式：
- 在 VScode 终端输入：
- python -c "import networkx as nx; import matplotlib; print(nx.__version__); print(matplotlib.__version__)"
- 若成功输出版本号，则虚拟环境复现成功。


## 运行项目

python main.py

## 运行自动化测试

python -m unittest discover -s tests -v

## 当前功能

- JSON知识文件读取与验证
- 有向多重知识图谱构建
- 锚点查询
- 入边与出边查询
- 度数统计
- 知识图谱可视化
- 自动化测试
