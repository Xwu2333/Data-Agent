import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "data_agent_baseline"))

import pytest  # noqa: E402

from agents_v2 import video_result_agent as vra  # noqa: E402
from agents_v2.video_result_agent import VideoResultResult, _pick_final_decision  # noqa: E402


def R(decision, conf=0.5, hda=True, tag=""):
    return VideoResultResult(
        task_id="t", has_video=True, has_displayed_answer=hda,
        decision=decision, confidence=conf, claimed_values=[{"tag": tag or decision}],
    )


A, V, X = "ADOPT", "ADOPT_AND_VERIFY", "RECOMPUTE"


@pytest.mark.parametrize("rounds,expected", [
    # 1) 合并: 采纳组 3 > RECOMPUTE 2 (若 AAV 与 RECOMPUTE 分开计票会平票并按先出现者), 组内 AAV 2 > ADOPT 1
    ([R(X), R(X), R(A), R(V), R(V)], V),
    # 复现 prompt_change run3: ADOPT 2, RECOMPUTE 2, AAV 1 -> 采纳组 3 胜
    ([R(A, 0.9), R(A, 0.9), R(X), R(X), R(V, 0.8)], A),
    # 2) 组内众数
    ([R(A), R(A), R(A), R(V), R(X)], A),
    ([R(V), R(V), R(V), R(A), R(X)], V),
    # RECOMPUTE 组胜出
    ([R(X), R(X), R(X), R(A), R(V)], X),
    # 全部同一类
    ([R(A)] * 5, A),
])
def test_group_and_inner_mode(rounds, expected):
    assert _pick_final_decision(rounds) == expected


def test_inner_tie_uses_mean_confidence():
    # ADOPT 2 票均值 0.6, AAV 2 票均值 0.8 -> 取 AAV (即便 ADOPT 先出现)
    rounds = [R(A, 0.5), R(A, 0.7), R(V, 0.9), R(V, 0.7)]
    assert _pick_final_decision(rounds) == V
    # 反过来
    rounds = [R(V, 0.5), R(V, 0.7), R(A, 0.9), R(A, 0.7)]
    assert _pick_final_decision(rounds) == A


def test_inner_tie_equal_mean_keeps_first_seen():
    assert _pick_final_decision([R(V, 0.6), R(A, 0.6)]) == V
    assert _pick_final_decision([R(A, 0.6), R(V, 0.6)]) == A


def test_inner_tie_single_high_confidence_does_not_beat_better_mean():
    # ADOPT 均值 0.6; AAV 一张 0.95 一张 0.2 均值 0.575 -> 取 ADOPT (不是看最高单票)
    assert _pick_final_decision([R(A, 0.6), R(A, 0.6), R(V, 0.95), R(V, 0.2)]) == A


def test_group_tie_keeps_first_seen_behaviour():
    # 采纳组 2 vs RECOMPUTE 2: 组间平票取先出现者
    assert _pick_final_decision([R(X), R(A), R(V), R(X)]) == X
    # 先出现的是采纳组 -> 进组内: ADOPT 1 vs AAV 1 平票, confidence 相同 -> 先出现者 ADOPT
    assert _pick_final_decision([R(A), R(X), R(X), R(V)]) == A


def _run_voted(monkeypatch, rounds):
    it = iter(rounds)

    async def fake(**kwargs):
        return next(it)

    monkeypatch.setattr(vra, "run_video_result_async", fake)
    return asyncio.run(vra.run_video_result_voted(task_dir=Path("/tmp/task_x"), vote_rounds=len(rounds)))


def test_end_to_end_run3_case(monkeypatch):
    # prompt_change run3 的真实票型: ADOPT 2, RECOMPUTE 2, AAV 1 (均 has_displayed_answer=true)
    rounds = [R(A, 0.9, tag="a1"), R(X, 0.5), R(A, 0.8, tag="a2"), R(X, 0.5), R(V, 0.7)]
    res = _run_voted(monkeypatch, rounds)
    assert res.has_displayed_answer is True
    assert res.decision == A
    assert res.claimed_values == [{"tag": "a1"}]  # 首个决策与最终一致的轮
    assert res.confidence == pytest.approx(0.85)  # 只对同决策轮取均值


def test_end_to_end_majority_false_still_recompute(monkeypatch):
    rounds = [R(A, hda=False), R(A, hda=False), R(A, hda=False), R(A), R(A)]
    res = _run_voted(monkeypatch, rounds)
    assert res.has_displayed_answer is False
    assert res.decision == X


def test_end_to_end_inner_tie(monkeypatch):
    rounds = [R(A, 0.5, tag="a"), R(V, 0.9, tag="v1"), R(A, 0.5), R(V, 0.9), R(X)]
    res = _run_voted(monkeypatch, rounds)
    assert res.decision == V
    assert res.claimed_values == [{"tag": "v1"}]
