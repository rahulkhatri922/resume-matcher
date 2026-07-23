from tests.conftest import JD_TEXT, SAMPLE_RESUME_TEXT


def _upload(client, name="resume.txt"):
    return client.post(
        "/api/resumes/upload",
        files={"file": (name, SAMPLE_RESUME_TEXT, "text/plain")},
    )


def _make_job(client):
    return client.post(
        "/api/jobs", json={"title": "Backend Engineer", "description": JD_TEXT}
    )


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["provider"] == "heuristic"


def test_upload_parses_and_stores(client):
    r = _upload(client)
    assert r.status_code == 201
    data = r.json()
    assert data["data"]["name"] == "Jane Doe"
    assert "python" in data["data"]["skills"]
    assert len(data["data"]["experience"]) == 2
    rid = data["id"]
    assert client.get(f"/api/resumes/{rid}").status_code == 200


def test_upload_unsupported_type(client):
    r = client.post(
        "/api/resumes/upload", files={"file": ("r.rtf", "x", "application/rtf")}
    )
    assert r.status_code == 415


def test_upload_empty(client):
    r = client.post(
        "/api/resumes/upload", files={"file": ("r.txt", "", "text/plain")}
    )
    assert r.status_code == 400


def test_get_resume_404(client):
    assert client.get("/api/resumes/nope").status_code == 404


def test_list_resumes(client):
    _upload(client)
    _upload(client)
    r = client.get("/api/resumes")
    assert r.status_code == 200
    assert len(r.json()) == 2
    assert "python" in r.json()[0]["skills"]


def test_create_job_extracts_skills(client):
    r = _make_job(client)
    assert r.status_code == 201
    required = r.json()["required_skills"]
    assert "python" in required
    assert "kubernetes" in required


def test_job_requires_description(client):
    assert client.post("/api/jobs", json={"description": "   "}).status_code == 400


def test_list_and_get_job(client):
    jid = _make_job(client).json()["id"]
    listing = client.get("/api/jobs")
    assert listing.status_code == 200
    assert len(listing.json()) == 1
    assert client.get(f"/api/jobs/{jid}").status_code == 200
    assert client.get("/api/jobs/nope").status_code == 404


def test_match(client):
    rid = _upload(client).json()["id"]
    jid = _make_job(client).json()["id"]
    r = client.post("/api/match", json={"resume_id": rid, "job_id": jid})
    assert r.status_code == 200
    data = r.json()
    assert 0 <= data["score"] <= 100
    assert "python" in data["matched_skills"]
    assert "kubernetes" in data["missing_skills"]


def test_match_missing_ids(client):
    assert client.post(
        "/api/match", json={"resume_id": "x", "job_id": "y"}
    ).status_code == 404


def test_candidates_ranked(client):
    _upload(client)
    _upload(client, name="second.txt")
    jid = _make_job(client).json()["id"]
    r = client.get(f"/api/jobs/{jid}/candidates")
    assert r.status_code == 200
    body = r.json()
    assert len(body) == 2
    assert body[0]["score"] >= body[1]["score"]
    assert "matched_skills" in body[0]


def test_candidates_job_404(client):
    assert client.get("/api/jobs/nope/candidates").status_code == 404
