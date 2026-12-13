from rag_golden_qa_builder import build_dataset, validate_lines
from rag_golden_qa_builder.cli import main


def test_valid_dataset():
    lines = ['{"id":"q1","question":"Capital?","answer":"Paris","doc_ids":["d1"]}']
    report = validate_lines(lines)
    assert report.valid is True
    assert report.count == 1


def test_issues():
    lines = [
        '{"id":"q1","question":"","answer":"A","doc_ids":[]}',
        '{"id":"q1","question":"Q","answer":"A","doc_ids":["d1"]}',
        "not json",
    ]
    report = validate_lines(lines)
    assert not report.valid
    assert len(report.issues) >= 3


def test_build_and_cli(tmp_path, capsys):
    records = [{"id": "q1", "question": " Capital? ", "answer": " Paris ", "doc_ids": ["d1"]}]
    out = tmp_path / "gold.jsonl"
    built = build_dataset(records, out, dataset_version="2")
    assert built[0]["question"] == "Capital?"
    assert main(["validate", str(out), "--json"]) == 0
    assert '"valid": true' in capsys.readouterr().out
