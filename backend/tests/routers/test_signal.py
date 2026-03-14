# backend/tests/routers/test_signal.py
def test_signal_returns_204(client):
    r = client.post("/signal", json={"paper_id": "2301.00001", "signal_type": "like"})
    assert r.status_code == 204

def test_signal_with_dwell_ms(client):
    r = client.post("/signal", json={
        "paper_id": "2301.00001", "signal_type": "dwell", "dwell_ms": 9500
    })
    assert r.status_code == 204
