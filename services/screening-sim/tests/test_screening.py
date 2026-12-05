"""The screening API, observed through HTTP. Expected values are worked by hand."""

from collections.abc import AsyncIterator
from datetime import UTC, datetime

import pytest
from httpx import ASGITransport, AsyncClient

from screening_sim.app import create_app
from screening_sim.settings import Settings

pytestmark = pytest.mark.anyio

SCREENED_AT = datetime(2026, 12, 5, 10, 30, tzinfo=UTC)


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    app = create_app(Settings(), clock=lambda: SCREENED_AT)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


async def test_a_name_on_a_list_is_a_true_match(client: AsyncClient) -> None:
    response = await client.post("/v1/screen", json={"name": "Borislav Grundmann"})

    assert response.status_code == 200
    # vendor_ref: first 10 hex of sha256("borislav grundmann"), worked with `shasum -a 256`.
    assert response.json() == {
        "vendor_ref": "VND-7a0a19f81b",
        "decision": "true_match",
        "matches": [
            {"list_source": "UN_SC", "matched_name": "Borislav Grundmann", "match_score": 1.0}
        ],
        "screened_at": "2026-12-05T10:30:00Z",
    }


async def test_a_near_spelling_is_a_potential_match(client: AsyncClient) -> None:
    response = await client.post("/v1/screen", json={"name": "Kasimir Novak"})

    # "kasimir novak" (13) vs "kasimir vondrak" (15): blocks "kasimir " (8), "n" (1), "ak" (2)
    # share 11 characters, so the ratio is 2 * 11 / 28 = 0.7857, which rounds to 0.786.
    # Below the 0.92 true-match line, above the 0.75 potential line.
    assert response.json() == {
        "vendor_ref": "VND-03ab316c92",
        "decision": "potential_match",
        "matches": [
            {"list_source": "UN_SC", "matched_name": "Kasimir Vondrak", "match_score": 0.786}
        ],
        "screened_at": "2026-12-05T10:30:00Z",
    }


async def test_an_unrelated_name_is_clear(client: AsyncClient) -> None:
    response = await client.post("/v1/screen", json={"name": "Aarav Menon"})

    assert response.json()["decision"] == "clear"
    assert response.json()["matches"] == []


async def test_word_order_does_not_hide_a_match(client: AsyncClient) -> None:
    response = await client.post("/v1/screen", json={"name": "Grundmann Borislav"})

    body = response.json()
    assert body["decision"] == "true_match"
    assert body["matches"] == [
        {"list_source": "UN_SC", "matched_name": "Borislav Grundmann", "match_score": 1.0}
    ]


async def test_case_punctuation_and_spacing_do_not_hide_a_match(client: AsyncClient) -> None:
    response = await client.post("/v1/screen", json={"name": "  BORISLAV,   grundmann!! "})

    body = response.json()
    assert body["decision"] == "true_match"
    assert body["vendor_ref"] == "VND-7a0a19f81b"  # same reference as the clean spelling
    assert body["matches"] == [
        {"list_source": "UN_SC", "matched_name": "Borislav Grundmann", "match_score": 1.0}
    ]


async def test_the_same_name_always_gets_the_same_answer(client: AsyncClient) -> None:
    first = await client.post("/v1/screen", json={"name": "Kasimir Novak"})
    second = await client.post("/v1/screen", json={"name": "Kasimir Novak"})

    assert first.json() == second.json()


async def test_a_name_only_punctuation_is_clear(client: AsyncClient) -> None:
    response = await client.post("/v1/screen", json={"name": "!!!"})

    assert response.status_code == 200
    assert response.json()["decision"] == "clear"
    assert response.json()["matches"] == []


async def test_the_five_best_matches_are_returned_best_first(client: AsyncClient) -> None:
    # INTERNAL_PEP holds six near-identical "Ramesh Gaikwad Patil" entries, the exact one last
    # in the list. Worked ratios (2 * shared / total length) against "ramesh gaikwad patil" (20):
    #   exact 40/40 = 1.0; "...pathil" (21) 40/41 = 0.976; "...patel" and "ramesh gaykwad..."
    #   (20 each) 38/40 = 0.95; "rameshwar ..." and "... jr" (23 each) 40/43 = 0.930.
    # Six entries qualify, so the sixth (a 0.930) is cut: five come back, the exact one first.
    response = await client.post("/v1/screen", json={"name": "Ramesh Gaikwad Patil"})

    matches = response.json()["matches"]
    assert [m["match_score"] for m in matches] == [1.0, 0.976, 0.95, 0.95, 0.93]
    assert matches[0] == {
        "list_source": "INTERNAL_PEP",
        "matched_name": "Ramesh Gaikwad Patil",
        "match_score": 1.0,
    }
    assert response.json()["decision"] == "true_match"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"name": ""},
        {"name": "   "},
        {"name": "x" * 201},
        {"name": 42},
        {"name": "Aarav Menon", "dob": "1990-01-01"},
    ],
    ids=["missing", "empty", "blank", "too-long", "not-a-string", "extra-field"],
)
async def test_a_bad_request_is_a_400_in_the_shared_error_shape(
    client: AsyncClient, payload: dict[str, object]
) -> None:
    response = await client.post("/v1/screen", json=payload)

    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "invalid_argument"
    assert isinstance(error["message"], str)
    assert error["message"]


async def test_a_body_that_is_not_json_is_a_400(client: AsyncClient) -> None:
    response = await client.post(
        "/v1/screen", content=b"not json", headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_argument"


async def test_the_longest_allowed_name_is_screened_after_trimming(client: AsyncClient) -> None:
    response = await client.post("/v1/screen", json={"name": "  " + "x" * 200 + "  "})

    assert response.status_code == 200
    assert response.json()["decision"] == "clear"
