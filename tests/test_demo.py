import json
import pytest
import verify_end_state
from pipeline import demo, store
from pipeline.apply import decide


def test_demo_end_to_end_passes_the_independent_audit(capsys):
    db, crm = demo.start()
    fps = [r["fingerprint"] for r in db.execute("SELECT fingerprint FROM proposals")]
    assert len(fps) == 29
    for fp in fps:
        assert decide(db, crm, fp, "approve", "test")["status"] == "applied"
    assert demo.run(db, crm) == {"new": 0, "already_known": 0, "obsolete": 0}   # re-run proposes nothing
    with pytest.raises(SystemExit) as e:
        verify_end_state.main(json.load(open(demo.FIX / "website_snapshot.json")), crm.all_accounts())
    assert e.value.code == 0, capsys.readouterr().out
