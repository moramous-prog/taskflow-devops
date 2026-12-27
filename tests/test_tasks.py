"""Tests des endpoints CRUD et des statistiques des tâches."""

import pytest


def make_task(client, **overrides):
    payload = {"title": "Tâche de test"}
    payload.update(overrides)
    response = client.post("/api/tasks", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


# ---------------------------------------------------------------- création


def test_create_task_minimal(client):
    response = client.post("/api/tasks", json={"title": "Préparer la démonstration"})

    assert response.status_code == 201
    task = response.json()
    assert task["id"] > 0
    assert task["title"] == "Préparer la démonstration"
    assert task["description"] is None
    assert task["status"] == "todo"
    assert task["priority"] == "medium"
    assert task["due_date"] is None
    assert task["created_at"]
    assert task["updated_at"]


def test_create_task_full(client):
    payload = {
        "title": "Rédiger le rapport",
        "description": "Section CI/CD",
        "priority": "high",
        "due_date": "2026-12-31",
    }

    response = client.post("/api/tasks", json=payload)

    assert response.status_code == 201
    task = response.json()
    assert task["description"] == "Section CI/CD"
    assert task["priority"] == "high"
    assert task["due_date"] == "2026-12-31"


def test_create_task_trims_whitespace(client):
    task = make_task(client, title="  Tâche espacée  ", description="  Détails  ")

    assert task["title"] == "Tâche espacée"
    assert task["description"] == "Détails"


def test_create_task_blank_description_becomes_null(client):
    task = make_task(client, description="   ")

    assert task["description"] is None


@pytest.mark.parametrize("title", ["", "   ", "a" * 201])
def test_create_task_invalid_title(client, title):
    response = client.post("/api/tasks", json={"title": title})

    assert response.status_code == 422


def test_create_task_missing_title(client):
    response = client.post("/api/tasks", json={"description": "Sans titre"})

    assert response.status_code == 422


def test_create_task_invalid_priority(client):
    response = client.post("/api/tasks", json={"title": "Test", "priority": "urgent"})

    assert response.status_code == 422


def test_create_task_invalid_due_date(client):
    response = client.post("/api/tasks", json={"title": "Test", "due_date": "demain"})

    assert response.status_code == 422


# ---------------------------------------------------------------- lecture


def test_list_tasks_empty(client):
    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert response.json() == {"items": [], "total": 0}


def test_list_tasks_returns_newest_first(client):
    for title in ("Première", "Deuxième", "Troisième"):
        make_task(client, title=title)

    response = client.get("/api/tasks")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert [task["title"] for task in body["items"]] == ["Troisième", "Deuxième", "Première"]


def test_filter_by_status(client):
    make_task(client, title="À faire")
    done = make_task(client, title="Terminée")
    client.patch(f"/api/tasks/{done['id']}", json={"status": "done"})

    response = client.get("/api/tasks", params={"status": "done"})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["title"] == "Terminée"


def test_filter_by_priority(client):
    make_task(client, title="Basse", priority="low")
    make_task(client, title="Haute", priority="high")

    response = client.get("/api/tasks", params={"priority": "high"})

    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["title"] == "Haute"


def test_search_in_title_and_description(client):
    make_task(client, title="Déployer sur Kubernetes")
    make_task(client, title="Écrire les tests", description="Couvrir le pipeline CI")
    make_task(client, title="Autre chose")

    by_title = client.get("/api/tasks", params={"search": "kubernetes"}).json()
    by_description = client.get("/api/tasks", params={"search": "pipeline"}).json()
    no_match = client.get("/api/tasks", params={"search": "introuvable"}).json()

    assert by_title["total"] == 1
    assert by_title["items"][0]["title"] == "Déployer sur Kubernetes"
    assert by_description["total"] == 1
    assert by_description["items"][0]["title"] == "Écrire les tests"
    assert no_match == {"items": [], "total": 0}


def test_filters_can_be_combined(client):
    make_task(client, title="Haute à faire", priority="high")
    done = make_task(client, title="Haute terminée", priority="high")
    client.patch(f"/api/tasks/{done['id']}", json={"status": "done"})

    response = client.get("/api/tasks", params={"priority": "high", "status": "done"})

    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["title"] == "Haute terminée"


def test_invalid_filter_value_is_rejected(client):
    response = client.get("/api/tasks", params={"status": "inconnu"})

    assert response.status_code == 422


def test_get_task_by_id(client):
    created = make_task(client, title="Tâche ciblée")

    response = client.get(f"/api/tasks/{created['id']}")

    assert response.status_code == 200
    assert response.json()["title"] == "Tâche ciblée"


def test_get_unknown_task_returns_404(client):
    response = client.get("/api/tasks/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Tâche introuvable"


# ---------------------------------------------------------------- mise à jour


def test_partial_update_status(client):
    task = make_task(client, title="À terminer", description="Conserver")

    response = client.patch(f"/api/tasks/{task['id']}", json={"status": "done"})

    assert response.status_code == 200
    updated = response.json()
    assert updated["status"] == "done"
    assert updated["title"] == "À terminer"
    assert updated["description"] == "Conserver"


def test_update_all_fields(client):
    task = make_task(client, title="Ancien titre")

    response = client.patch(
        f"/api/tasks/{task['id']}",
        json={
            "title": "Nouveau titre",
            "description": "Nouvelle description",
            "priority": "low",
            "due_date": "2027-01-15",
        },
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["title"] == "Nouveau titre"
    assert updated["description"] == "Nouvelle description"
    assert updated["priority"] == "low"
    assert updated["due_date"] == "2027-01-15"


def test_update_can_clear_optional_fields(client):
    task = make_task(client, description="À effacer", due_date="2027-01-01")

    response = client.patch(
        f"/api/tasks/{task['id']}",
        json={"description": None, "due_date": None},
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["description"] is None
    assert updated["due_date"] is None


def test_empty_update_changes_nothing(client):
    task = make_task(client, title="Inchangée")

    response = client.patch(f"/api/tasks/{task['id']}", json={})

    assert response.status_code == 200
    assert response.json()["title"] == "Inchangée"
    assert response.json()["status"] == "todo"


@pytest.mark.parametrize("field", ["title", "status", "priority"])
def test_update_rejects_null_for_required_fields(client, field):
    task = make_task(client)

    response = client.patch(f"/api/tasks/{task['id']}", json={field: None})

    assert response.status_code == 422


def test_update_rejects_blank_title(client):
    task = make_task(client)

    response = client.patch(f"/api/tasks/{task['id']}", json={"title": "   "})

    assert response.status_code == 422


def test_update_unknown_task_returns_404(client):
    response = client.patch("/api/tasks/9999", json={"status": "done"})

    assert response.status_code == 404


# ---------------------------------------------------------------- suppression


def test_delete_task(client):
    task = make_task(client)

    response = client.delete(f"/api/tasks/{task['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/api/tasks/{task['id']}").status_code == 404


def test_delete_unknown_task_returns_404(client):
    response = client.delete("/api/tasks/9999")

    assert response.status_code == 404


# ---------------------------------------------------------------- statistiques


def test_stats_empty_database(client):
    response = client.get("/api/stats")

    assert response.status_code == 200
    assert response.json() == {"total": 0, "todo": 0, "done": 0, "completion_rate": 0.0}


def test_stats_with_mixed_tasks(client):
    make_task(client, title="Tâche 1")
    make_task(client, title="Tâche 2")
    done = make_task(client, title="Tâche 3")
    client.patch(f"/api/tasks/{done['id']}", json={"status": "done"})

    response = client.get("/api/stats")

    assert response.status_code == 200
    assert response.json() == {"total": 3, "todo": 2, "done": 1, "completion_rate": 33.3}


def test_stats_after_delete(client):
    task = make_task(client)
    client.delete(f"/api/tasks/{task['id']}")

    assert client.get("/api/stats").json() == {
        "total": 0,
        "todo": 0,
        "done": 0,
        "completion_rate": 0.0,
    }
