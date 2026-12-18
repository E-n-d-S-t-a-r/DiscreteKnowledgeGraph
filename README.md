# Discrete Knowledge Graph

离散数学课程知识图谱项目。

# Python 配置：3.14.0 64-bit
## 环境依赖

- Python
- NetworkX
- Matplotlib
- Neo4j
- python-dotenv
- Streamlit
- plotly
- FastAPI
- uvicorn
- Requests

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

# 图算法

- 增加关系子图构建
- 增加BFS和DFS
- 增加前置关系传递闭包
- 增加关系环检测
- 增加目标知识点学习顺序
- 增加L4测试程序

## 验证结果

- python main.py
- python test_l4.py

## 注意事项

- 拓扑排序只应用于prerequisite关系子图
- 原始graph.json只保存直接关系
- 传递闭包只在运行时推导

## 图谱构建检查

- 某个节点是否有前置关系环？
- 某个知识点是否不可达？
- 是否存在没有分类入口的知识点？
- 某个分类能否到达所有下属知识？


# Neo4j图数据库连接

- 增加Neo4j Python驱动配置
- 增加Neo4j连接验证
- 增加Anchor唯一性约束
- 增加JSON到Neo4j的事务导入
- 增加锚点、邻居和前置关系查询
- 增加.env.example配置模板

## 验证结果

- python test_neo4j_connection.py
- python import_neo4j.py
- 重复导入后节点和关系数量不增加
- Neo4j重启后数据仍可查询

## 安全检查

- .env未提交
- 真实密码未写入代码
- Neo4j数据库文件未提交


# 常用命令

- 启动 FastAPI 连接前端和后端：uvicorn api.app:app --reload
- 启动 Streamlit 打开网页前端UI：python -m streamlit run app.py
- 将新图谱导入 Neo4j 数据库：python -m scripts.import_neo4j --replace-local
- 配置1 基于当前 data 数据打开UI：$env:KG_SOURCE = "json"
python -m streamlit run app.py
- 配置2 基于数据库数据打开UI：$env:KG_SOURCE = "neo4j"
python -m streamlit run app.py
- 在终端检查 data json 文件格式是否正确：python -m scripts.check_data