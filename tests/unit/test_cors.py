from app import create_app


def test_cors_permite_solo_origenes_configurados(monkeypatch):
    origen_permitido = "https://autotech-3d-platform-f.vercel.app"
    monkeypatch.setenv("CORS_ORIGINS", f"{origen_permitido}/")
    app = create_app("development")
    client = app.test_client()

    response = client.options(
        "/api/health",
        headers={
            "Origin": origen_permitido,
            "Access-Control-Request-Method": "GET",
        },
    )
    response_no_permitida = client.options(
        "/api/health",
        headers={
            "Origin": "https://otro-dominio.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.headers["Access-Control-Allow-Origin"] == origen_permitido
    assert "Access-Control-Allow-Origin" not in response_no_permitida.headers
