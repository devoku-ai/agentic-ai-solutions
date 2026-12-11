import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import run_loop  # noqa: E402
import score_tasks  # noqa: E402

CSV = os.path.join(ROOT, "tasks.example.csv")


class ScoreTests(unittest.TestCase):
    def test_costly_task_needs_approval(self):
        rows = score_tasks.load(CSV)
        refunds = next(r for r in rows if r["task"].startswith("Approve vendor"))
        self.assertEqual(refunds["oversight"], "human approval before action")

    def test_clean_high_volume_task_ranks_above_vague_one(self):
        rows = {r["task"]: r["score"] for r in score_tasks.load(CSV)}
        self.assertGreater(rows["Route shared inbox emails"], rows["Write board summary"])


class LoopTests(unittest.TestCase):
    def test_supervisor_beats_no_supervisor_when_runs_stall(self):
        kw = dict(ticks=400, fail_rate=0.1, stall_rate=0.08, seed=3)
        with_sup = run_loop.summarize(run_loop.simulate(supervisor=True, **kw), 400)
        without = run_loop.summarize(run_loop.simulate(supervisor=False, **kw), 400)
        self.assertGreater(with_sup["jobs_completed"], without["jobs_completed"])

    def test_same_seed_same_result(self):
        self.assertEqual(run_loop.simulate(seed=11), run_loop.simulate(seed=11))


if __name__ == "__main__":
    unittest.main()
