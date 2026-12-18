import streamlit as st
from fractions import Fraction

st.set_page_config(page_title="초콜릿 바 대결", page_icon="🍫", layout="centered")

MODE_UNIT = "단위분수 (분자가 1)"
MODE_SAME = "분모가 같은 분수"
COLOR_A = "#8d5524"
COLOR_B = "#d98e04"
EMPTY = "#f6e7d3"
LINE = "#5b3a1a"

# ---------- 상태 ----------
for key, val in {"revealed": False, "correct": None, "score": 0, "rounds": 0}.items():
    if key not in st.session_state:
        st.session_state[key] = val


def reset_round():
    """슬라이더/모드가 바뀌면 이번 판의 예상·결과를 지운다."""
    st.session_state.revealed = False
    st.session_state.correct = None
    st.session_state.pred = None
    st.session_state.reason = None
    st.session_state.sentence = ""
    d = st.session_state.get("d", 7)
    for k in ("na", "nb"):
        if st.session_state.get(k, 1) > d:
            st.session_state[k] = d


def reveal():
    st.session_state.revealed = True
    st.session_state.rounds += 1
    if st.session_state.pred == st.session_state.truth:
        st.session_state.correct = True
        st.session_state.score += 1
    else:
        st.session_state.correct = False


# ---------- 그리기 도구 ----------
def bar_html(total, filled, color):
    cells = []
    for i in range(total):
        bg = color if i < filled else EMPTY
        left = "" if i == 0 else f"border-left:2px solid {LINE};"
        cells.append(f'<div style="flex:1;height:44px;background:{bg};{left}"></div>')
    return (
        f'<div style="display:flex;width:100%;border:3px solid {LINE};'
        f'border-radius:8px;overflow:hidden;box-sizing:border-box">{"".join(cells)}</div>'
    )


def frac_tex(n, d):
    return f"$\\frac{{{n}}}{{{d}}}$"


# ---------- 화면 ----------
st.title("🍫 초콜릿 바 대결")
st.caption("똑같은 길이의 초콜릿 바 두 개를 만들고, 어느 쪽이 더 큰지 먼저 예상해 보세요!")

mode = st.radio("활동 고르기", [MODE_UNIT, MODE_SAME], horizontal=True,
                key="mode", on_change=reset_round)

st.subheader("① 초콜릿 바 만들기")
if mode == MODE_UNIT:
    c1, c2 = st.columns(2)
    with c1:
        tot_a = st.slider("첫째 바: 전체 조각 수", 2, 12, 4, key="ua", on_change=reset_round)
    with c2:
        tot_b = st.slider("둘째 바: 전체 조각 수", 2, 12, 6, key="ub", on_change=reset_round)
    fill_a = fill_b = 1
    st.caption("단위분수 활동에서는 두 바 모두 1조각만 색칠해요.")
else:
    tot_a = tot_b = st.slider("두 바의 전체 조각 수 (같아요)", 3, 12, 7, key="d", on_change=reset_round)
    c1, c2 = st.columns(2)
    with c1:
        fill_a = st.slider("첫째 바: 색칠할 조각", 1, tot_a, min(3, tot_a), key="na", on_change=reset_round)
    with c2:
        fill_b = st.slider("둘째 바: 색칠할 조각", 1, tot_b, min(5, tot_b), key="nb", on_change=reset_round)

fa, fb = Fraction(fill_a, tot_a), Fraction(fill_b, tot_b)
st.session_state.truth = "첫째" if fa > fb else ("둘째" if fb > fa else "같음")

st.markdown(f"**첫째 바** {frac_tex(fill_a, tot_a)}")
st.markdown(bar_html(tot_a, fill_a, COLOR_A), unsafe_allow_html=True)
st.markdown(f"**둘째 바** {frac_tex(fill_b, tot_b)}")
st.markdown(bar_html(tot_b, fill_b, COLOR_B), unsafe_allow_html=True)

# ---- 예상 ----
st.subheader("② 어느 쪽이 더 클까요?")
st.radio("색칠한 부분의 크기를 예상해 보세요.", ["첫째", "둘째", "같음"],
         format_func=lambda x: {"첫째": "첫째 바가 더 커요", "둘째": "둘째 바가 더 커요",
                                "같음": "두 바가 같아요"}[x],
         index=None, key="pred", horizontal=True, disabled=st.session_state.revealed)

# ---- 겹쳐 보기 ----
st.subheader("③ 겹쳐서 확인하기")
st.button("🔍 겹쳐 보기", on_click=reveal, disabled=(st.session_state.revealed or st.session_state.get("pred") is None))
if st.session_state.get("pred") is None and not st.session_state.revealed:
    st.caption("먼저 ②에서 예상을 골라야 겹쳐 볼 수 있어요.")

if st.session_state.revealed:
    line_pos = float(min(fa, fb)) * 100
    overlay = (
        '<div style="position:relative;padding:8px 0">'
        f'<div style="margin-bottom:8px">{bar_html(tot_a, fill_a, COLOR_A)}</div>'
        f'{bar_html(tot_b, fill_b, COLOR_B)}'
        f'<div style="position:absolute;top:0;bottom:0;left:{line_pos}%;'
        'border-left:3px dashed #d62828"></div></div>'
    )
    st.markdown(overlay, unsafe_allow_html=True)
    st.caption("빨간 점선은 더 짧게 색칠한 쪽의 끝을 나타내요.")

    truth = st.session_state.truth
    if truth == "같음":
        st.info("두 바의 색칠한 부분은 길이가 같아요.")
    else:
        bigger = "첫째" if truth == "첫째" else "둘째"
        st.info(f"색칠한 부분은 **{bigger} 바**가 더 길어요.")

    if st.session_state.correct:
        st.success("🎉 예상이 맞았어요!")
    else:
        st.warning("예상과 달랐어요. 전체를 몇 조각으로 나눴는지 다시 살펴볼까요? "
                   "한 조각의 크기도 비교해 보세요.")

    # ---- 이유 ----
    st.subheader("④ 이유 말해 보기")
    if mode == MODE_UNIT:
        if truth == "같음":
            opts = ["나눈 조각 수가 같으니 한 조각의 크기도 같아요",
                    "조각 수가 같아도 한 조각의 크기는 달라요",
                    "색칠한 조각이 많아서 같아요"]
            ans = opts[0]
        else:
            opts = ["조각 수가 많을수록 한 조각도 커요",
                    "전체를 더 많은 조각으로 나누면 한 조각이 작아져요",
                    "바의 길이가 달라서 그래요"]
            ans = opts[1]
    else:
        if truth == "같음":
            opts = ["색칠한 조각 수가 같아서 크기도 같아요",
                    "분모가 같아서 색칠한 조각 수와 상관없이 같아요",
                    "색칠한 조각이 적을수록 커요"]
            ans = opts[0]
        else:
            opts = ["분모가 같으니 색칠한 조각이 적은 쪽이 더 커요",
                    "한 조각의 크기가 같으니 색칠한 조각이 많은 쪽이 더 커요",
                    "분모가 같으면 분자와 상관없이 크기가 같아요"]
            ans = opts[1]

    reason = st.radio("결과가 그렇게 나온 까닭을 골라 보세요.", opts, index=None, key="reason")
    if reason is not None:
        if reason == ans:
            st.success("맞아요! 막대를 가리키며 내 말로도 설명해 볼까요?")
        else:
            st.info("막대를 다시 보고 한 조각의 크기를 떠올려 보세요.")
    st.text_input("내 말로 한 문장 써 보기 (선택)", key="sentence",
                  placeholder="예) 전체를 6조각으로 나누면 한 조각이 더 작아서…")

    st.button("🔄 다시 하기", on_click=reset_round)

st.divider()
st.caption(f"맞힌 횟수: {st.session_state.score} / 해 본 횟수: {st.session_state.rounds}")
