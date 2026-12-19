import streamlit as st

from backend.bootstrap import create_service
from backend.errors import KnowledgeGraphError

from frontend.graph_view import (
    make_figure,
    RELATION_NAMES,
    select_view
)


st.set_page_config(
    page_title="离散数学知识图谱",
    page_icon="📚",
    layout="wide"
)


# ==============================
# 1. 导航控制函数
# ==============================

def navigate(target_id):

    current = st.session_state.current_id

    if target_id != current:

        st.session_state.history.append(current)

        st.session_state.current_id = target_id

        st.session_state.nav_version += 1


def go_back():

    if st.session_state.history:

        st.session_state.current_id = (
            st.session_state.history.pop()
        )

        st.session_state.nav_version += 1


def go_home(root_id):

    st.session_state.current_id = root_id

    st.session_state.history = []

    st.session_state.nav_version += 1


# ==============================
# 2. 主程序
# ==============================

def main():

    st.title("离散数学知识图谱")

    st.caption(
        "课程知识多维分类与关联分析系统"
    )

    # --------------------------
    # 加载后端
    # --------------------------

    try:

        service = create_service()

        graph_data = service.get_graph()

    except Exception as error:

        st.error(
            f"知识图谱加载失败：{error}"
        )

        st.stop()

    anchors = graph_data["anchors"]
    traces = graph_data["traces"]

    if not anchors:

        st.warning("当前知识图谱为空")

        st.stop()

    names = {
        a["id"]: a["name"]
        for a in anchors
    }

    ids = sorted(names)

    root_id = (
        "course.discrete_math"
        if "course.discrete_math" in names
        else ids[0]
    )

    # --------------------------
    # 初始化会话状态
    # --------------------------

    if "current_id" not in st.session_state:

        st.session_state.current_id = root_id

    if "history" not in st.session_state:

        st.session_state.history = []

    if "nav_version" not in st.session_state:

        st.session_state.nav_version = 0

    # 防止知识文件修改后，
    # 当前节点或历史节点已经不存在
    st.session_state.history = [
        i for i in st.session_state.history
        if i in names
    ]

    if st.session_state.current_id not in names:

        go_home(root_id)

    # --------------------------
    # 左侧控制栏
    # --------------------------

    with st.sidebar:

        st.header("知识导航")

        st.button(
            "返回首页",
            on_click=go_home,
            args=(root_id,)
        )

        st.button(
            "返回上一锚点",
            on_click=go_back,
            disabled=not st.session_state.history
        )

        st.divider()

        keyword = st.text_input(
            "搜索知识"
        )

        if keyword.strip():

            results = service.search(keyword)

            if not results:

                st.info("没有找到匹配知识")

            for item in results:

                st.button(
                    item["name"],
                    key=f"search_{item['id']}",
                    on_click=navigate,
                    args=(item["id"],)
                )

        st.divider()

        relation_choice = st.selectbox(
            "显示关系",
            [
                "全部关系",
                "包含",
                "前置",
                "关联"
            ]
        )

        relation_map = {
            "全部关系": None,
            "包含": "contains",
            "前置": "prerequisite",
            "关联": "related"
        }

        relation = relation_map[
            relation_choice
        ]

        st.divider()

        view = st.radio(
            "图谱视图",
            ["local", "category", "global"],
            format_func=lambda v: {
                "local": "局部知识图谱",
                "category": "知识结构图谱",
                "global": "全局知识图谱",
            }[v],
        )

        depth = 1
        if view == "local":
            depth = st.slider("探索范围（跳数）", 1, 3, 1)
            st.caption("范围包含入边和出边，箭头仍保留原方向。")

        label_mode = st.selectbox(
            "节点名称",
            ["auto", "current", "all"],
            format_func=lambda m: {
                "auto": "自动精简",
                "current": "仅当前锚点",
                "all": "全部名称",
            }[m],
        )

        show_edge_labels = st.checkbox("显示传送迹文字", value=False)
        graph_height = st.slider("图谱高度（像素）", 500, 1000, 700, 50)

        st.divider()

        st.metric(
            "锚点数量",
            len(anchors)
        )

        st.metric(
            "传送迹数量",
            len(traces)
        )

    # --------------------------
    # 获取当前锚点
    # --------------------------

    current_id = (
        st.session_state.current_id
    )

    anchor = service.get_anchor(
        current_id
    )

    # --------------------------
    # 页面分栏
    # --------------------------

    left, right = st.columns([3, 2])

    # --------------------------
    # 中央图谱视图
    # --------------------------

    with left:

        st.subheader("知识图谱")

        st.caption(
            "蓝色圆形：传送锚点；"
            "绿色方形：内容锚点"
        )

        visible = select_view(
            graph_data, current_id, relation, view, depth
        )
        st.caption(
            f"当前显示 {len(visible['anchors'])}/{len(anchors)} 个锚点，"
            f"{len(visible['traces'])}/{len(traces)} 条传送迹。"
            "悬停节点或边中点查看详情。"
        )
        st.caption("灰色：包含；紫色：前置；橙色：关联；深灰：合并关系。")

        if view == "category" and anchor["type"] == "content":
            st.caption("当前内容锚点不在知识结构图谱中，右侧正文仍然保留。")

        figure = make_figure(
            graph_data,
            current_id,
            relation,
            view=view,
            depth=depth,
            label_mode=label_mode,
            show_edge_labels=show_edge_labels,
            height=graph_height,
        )

        event = st.plotly_chart(
            figure,

            key=(
                f"graph_"
                f"{st.session_state.nav_version}_"
                f"{relation}_{view}_{depth}_{label_mode}_{show_edge_labels}_{graph_height}"
            ),

            on_select="rerun",

            selection_mode="points"
        )

        points = event.selection.points

        if points:

            customdata = points[-1].get(
                "customdata"
            )

            if (
                isinstance(
                    customdata,
                    (list, tuple)
                )
                and customdata
            ):

                target_id = customdata[0]

                if (
                    target_id in names
                    and target_id != current_id
                ):

                    navigate(target_id)

                    st.rerun()

        # 保留当前视图中的全部传送迹，
        # 方便检查图形中重叠的边
        with st.expander("查看传送迹数据"):

            visible_traces = visible["traces"]

            st.dataframe(
                visible_traces
            )

    # --------------------------
    # 右侧知识面板
    # --------------------------

    with right:

        st.subheader(
            anchor["name"]
        )

        st.caption(current_id)

        anchor_type = anchor["type"]

        if anchor_type == "teleport":

            st.info("传送锚点")

        else:

            st.success("内容锚点")

        tab1, tab2, tab3 = st.tabs([
            "知识正文",
            "前置知识",
            "学习顺序"
        ])

        # 知识正文
        with tab1:

            content = anchor.get("content")

            if content:

                st.markdown(content)

            else:

                st.caption(
                    "当前锚点主要用于知识导航。"
                )

            metadata = anchor.get("metadata")

            if metadata:

                with st.expander("知识来源"):

                    st.json(metadata)

        # 全部前置知识
        with tab2:

            if anchor_type == "content":

                prerequisites = (
                    service.get_prerequisites(
                        current_id
                    )
                )

                if not prerequisites:

                    st.caption(
                        "暂未记录前置知识"
                    )

                for node_id in prerequisites:

                    st.button(
                        names.get(
                            node_id,
                            node_id
                        ),
                        key=f"pre_{node_id}",
                        on_click=navigate,
                        args=(node_id,)
                    )

            else:

                st.caption(
                    "请选择内容锚点"
                )

        # 学习顺序
        with tab3:

            if anchor_type == "content":

                order = service.learning_order(
                    current_id
                )

                for index, node_id in enumerate(
                    order,
                    start=1
                ):

                    st.write(
                        f"{index}. "
                        f"{names.get(node_id, node_id)}"
                    )

            else:

                st.caption(
                    "请选择内容锚点"
                )

        st.divider()

        # ----------------------
        # 向外跳转
        # ----------------------

        st.subheader("可跳转的锚点")

        neighbors = service.get_neighbors(
            current_id,
            relation=relation
        )

        if not neighbors:

            st.caption(
                "当前筛选条件下没有向外传送迹"
            )

        for index, item in enumerate(
            neighbors
        ):

            relation_name = (
                RELATION_NAMES.get(
                    item["relation"],
                    item["relation"]
                )
            )

            st.button(
                f"{item['name']} · {relation_name}",

                key=(
                    f"neighbor_{current_id}_"
                    f"{index}"
                ),

                on_click=navigate,

                args=(item["id"],)
            )

        st.divider()

        # ----------------------
        # 路径查询
        # ----------------------

        st.subheader("知识路径查询")

        target_id = st.selectbox(
            "选择路径终点",
            options=ids,
            format_func=lambda i: names[i]
        )

        if st.button("查找最短路径"):

            path = service.find_path(
                current_id,
                target_id,
                relation=relation
            )

            if path is None:

                st.warning(
                    "当前关系条件下不存在有向路径"
                )

            else:

                st.write(
                    " → ".join(
                        names[i] for i in path
                    )
                )

                st.caption(
                    f"跳转次数：{len(path) - 1}"
                )


try:

    main()

except KnowledgeGraphError as error:

    st.error(str(error))