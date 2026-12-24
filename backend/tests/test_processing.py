import os
from app import main as main_module
from app.generator import build_grounded_prompt
from app.models import (
    FlashcardItem,
    QuizOption,
    QuizQuestion,
    StudySetResponse,
    TranscriptSegment,
)
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.anyio
async def test_process_materials_invalid_extension():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        files = [
            ("files", ("bad_file.exe", b"binary content", "application/octet-stream"))
        ]
        response = await client.post("/api/process-materials", files=files)
        assert response.status_code == 400
        assert "Unsupported file format '.exe'" in response.json()["detail"]

@pytest.mark.anyio
async def test_process_materials_empty_file():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        files = [
            ("files", ("empty.pdf", b"", "application/pdf"))
        ]
        response = await client.post("/api/process-materials", files=files)
        assert response.status_code == 400
        assert "is empty" in response.json()["detail"]

@pytest.mark.anyio
async def test_process_materials_pdf_audio_and_study_without_external_providers(monkeypatch):
    temp_paths = []
    save_temp_file = main_module.save_temp_file

    def save_and_track(filename, content):
        path = save_temp_file(filename, content)
        temp_paths.append(path)
        return path

    async def generate_note(sources, title_hint=None):
        _, citations = build_grounded_prompt(sources)
        return "<h2>Sample generated note</h2><p>Source material was processed.</p>", citations

    async def generate_study(note_id, note_title, note_content, citations=None, **kwargs):
        return StudySetResponse(
            note_id=note_id,
            note_title=note_title,
            quiz_questions=[
                QuizQuestion(
                    id=1,
                    topic="Source check",
                    question="Which source was processed?",
                    options=[
                        QuizOption(id="A", text="Slide 1", correct=True),
                        QuizOption(id="B", text="Slide 2", correct=False),
                        QuizOption(id="C", text="Slide 3", correct=False),
                        QuizOption(id="D", text="Slide 4", correct=False),
                    ],
                    explanation="The synthetic test used the first slide.",
                    source_ref="[Slide 1]",
                )
            ],
            flashcards=[
                FlashcardItem(id=1, term="Source", definition="Uploaded lecture material", source_ref="[Slide 1]")
            ],
        )

    monkeypatch.setattr(main_module, "save_temp_file", save_and_track)
    monkeypatch.setattr(
        main_module,
        "transcribe_audio_file",
        lambda _: (
            [TranscriptSegment(id=1, start_time=0.0, end_time=1.0, timestamp_label="00:00 - 00:01", text="Synthetic spoken content.")],
            1.0,
        ),
    )
    monkeypatch.setattr("app.generator.generate_structured_note", generate_note)
    monkeypatch.setattr("app.generator.generate_study_set", generate_study)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        with open("tests/test_slides.pdf", "rb") as f_pdf, open("tests/test_audio.wav", "rb") as f_audio:
            files = [
                ("files", ("test_slides.pdf", f_pdf.read(), "application/pdf")),
                ("files", ("test_audio.wav", f_audio.read(), "audio/wav")),
            ]
            response = await client.post(
                "/api/process-materials",
                files=files,
                data={"workspace": "Data Science"}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "completed"
            assert data["note_id"] is not None
            assert len(data["sources"]) == 2
            
            # Check PDF source
            pdf_src = next(s for s in data["sources"] if s["file_type"] == "pdf")
            assert pdf_src["total_slides"] == 1
            assert len(pdf_src["slide_pages"]) == 1
            assert pdf_src["slide_pages"][0]["page_number"] == 1

            # Check Audio source
            audio_src = next(s for s in data["sources"] if s["file_type"] == "audio")
            assert audio_src["duration_seconds"] == 1.0

            # Verify associated note was created
            note_res = await client.get(f"/api/notes/{data['note_id']}")
            assert note_res.status_code == 200
            created_note = note_res.json()
            assert created_note["workspace"] == "Data Science"
            assert "test slides" in created_note["title"].lower()
            assert len(created_note["content"]) > 0
            assert len(created_note["citations"]) >= 1
            assert any(c["type"] == "slide" for c in created_note["citations"])
            assert len({c["id"] for c in created_note["citations"]}) == len(created_note["citations"])

            study_res = await client.get(f"/api/notes/{data['note_id']}/study")
            assert study_res.status_code == 200
            assert study_res.json()["quiz_questions"][0]["source_ref"] == "[Slide 1]"

            # Verify job can be queried by ID
            job_res = await client.get(f"/api/jobs/{data['job_id']}")
            assert job_res.status_code == 200
            assert job_res.json()["job_id"] == data["job_id"]

    assert temp_paths
    assert all(not os.path.exists(path) for path in temp_paths)
