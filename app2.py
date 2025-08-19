import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="管理方格·情境仿真（单场景）", layout="centered")

# ---------------------
# 侧栏：说明 & 评分仓
# ---------------------
st.sidebar.title("情境评分")
if "task_push" not in st.session_state:
    st.session_state.task_push = 0   # 任务硬度积分
if "rel_care" not in st.session_state:
    st.session_state.rel_care = 0    # 人际关怀积分

st.sidebar.write("当前任务硬度：", st.session_state.task_push)
st.sidebar.write("当前人际关怀：", st.session_state.rel_care)

st.title("会计场景：月结关账 · 发票异常处理")

st.markdown("""
**背景**：月底关账在即，需在24小时内完成 **300张**发票核验。  
系统（AI）已初筛，标红 **48张**（含3张“疑似误判”）。团队出现压力与情绪波动。
""")

st.subheader("第1步：你的总体策略？")
choice1 = st.radio(
    "请选择：",
    [
        "A. 结果优先：今晚全部审完，先把红单逐张过一遍",
        "B. 温度优先：先安抚团队情绪，明早再集中攻坚",
        "C. 协同策略：分层分流（AI审常规，人审疑难）+ 弹性关怀"
    ]
)

if choice1.startswith("A"):
    st.session_state.task_push += 2
elif choice1.startswith("B"):
    st.session_state.rel_care += 2
else:
    st.session_state.task_push += 2
    st.session_state.rel_care += 2

st.divider()
st.subheader("第2步：遇到 AI 误判，怎么处理？")

st.caption("情况：其中1张差旅发票少了1元停车费小票，AI判定“不合格”。实际为司机口头收费，无法补票。")
choice2 = st.selectbox(
    "你的决策：",
    [
        "维持一刀切规则：判定不合格，全部退回补证据",
        "例外通过：直接人工放行，不留痕迹",
        "设置“特殊备注+人工复核”通道，并在系统中记录一次性例外"
    ]
)

if choice2.startswith("维持"):
    st.session_state.task_push += 2
elif choice2.startswith("例外通过"):
    st.session_state.rel_care += 1
else:
    st.session_state.task_push += 1
    st.session_state.rel_care += 1

st.divider()
st.subheader("第3步：团队疲劳，如何安排？")

choice3 = st.radio(
    "选择一个安排：",
    [
        "继续冲刺：统一加班到凌晨2点（第二天正常上班）",
        "弹性关怀：关键岗留下轮班，其他人明早7:30接力；加班者可晚到1小时",
        "集体休整：今晚全部休息，明天全员早到加班"
    ]
)

if choice3.startswith("继续"):
    st.session_state.task_push += 2
elif choice3.startswith("弹性"):
    st.session_state.task_push += 1
    st.session_state.rel_care += 2
else:
    st.session_state.rel_care += 2

st.divider()
st.subheader("结果判定")

task9 = min(9, max(1, 4 + st.session_state.task_push))     # 粗略映射：起点4，根据选择加分
rel9  = min(9, max(1, 4 + st.session_state.rel_care))

st.write(f"你的当前落点 ≈ **({task9}, {rel9})**")

def classify(t, r):
    if t <= 3 and r <= 3: return "(1,1) 贫乏型"
    if t <= 3 and r >= 7: return "(1,9) 乡村俱乐部型"
    if 4 <= t <= 6 and 4 <= r <= 6: return "(5,5) 中间型"
    if t >= 7 and r <= 3: return "(9,1) 任务型"
    if t >= 7 and r >= 7: return "(9,9) 团队型"
    # 过渡区
    if t >= 7 and 4 <= r <= 6: return "近似 (9,1) → (9,9) 过渡区"
    if r >= 7 and 4 <= t <= 6: return "近似 (1,9) → (9,9) 过渡区"
    return "混合/过渡区"

style = classify(task9, rel9)
st.success(f"风格判定：**{style}**")

st.subheader("即时建议（走向 9,9）")
if "9,9" in style:
    st.write("- 巩固：轮值晨会、共创SOP、人机分工（AI常规/人审异常）。")
elif "9,1" in style or "→ (9,9)" in style and "9,1" in style:
    st.write("- 保标准、加关怀：设“特殊备注+人工复核”；加班次日可晚到；公开认可具体贡献。")
elif "1,9" in style:
    st.write("- 加任务靶心：设里程碑、可视化进度；保持温度但不放松标准。")
elif "(5,5)" in style:
    st.write("- 提标不提压：标准上移一点点，流程减负、周复盘。")
else:
    st.write("- 先补“最小目标+最小支持”：今日三件事清单+15分钟对齐。")

st.info("提示：刷新页面可重新来一轮决策。")
