from packing_list import create_app


def test_home_page_shows_the_title():
    response = create_app().test_client().get("/")

    assert response.status_code == 200
    assert "<h1>Packing list</h1>" in response.text
