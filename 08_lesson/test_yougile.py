import pytest
import requests
import json

# Базовая конфигурация
BASE_URL = "https://ru.yougile.com/api-v2"

# Настройки для авторизации
VALID_USERNAME = "ЛОГИН в письме сдачи ДЗ"
VALID_PASSWORD = "ПАРОЛЬ в письме сдачи ДЗ"
COMPANY_ID = "fa604740-0963-44e2-b73f-60238507570b"

# Глобальная переменная для хранения ключа авторизации
AUTH_KEY = None


# Функция получения ключа авторизации
def get_auth_key():
    global AUTH_KEY
    if AUTH_KEY is None:
        url = f"{BASE_URL}/auth/keys"
        data = {
            "login": VALID_USERNAME,
            "password": VALID_PASSWORD,
            "companyId": COMPANY_ID
        }
        headers = {
            "Content-Type": "application/json"
        }

        try:
            response = requests.post(url, headers=headers, data=json.dumps(data))
            if response.status_code == 201:
                AUTH_KEY = response.json().get("key")
            else:
                print(f"Ошибка получения ключа: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            print(f"Произошла ошибка: {e}")
            return None
    return AUTH_KEY


# Заголовки для запросов
@pytest.fixture
def valid_headers():
    key = get_auth_key()
    if not key:
        raise Exception("Не удалось получить ключ авторизации")
    return {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }


@pytest.fixture
def invalid_headers():
    return {
        "Authorization": "Bearer invalid_token",
        "Content-Type": "application/json"
    }


# Позитивный тест создания проекта
def test_create_project_positive(valid_headers):
    valid_user_id = "a3d34a2d-0600-4fb5-b2c2-ee079ec0a51c"
    payload = {
        "title": "Тестовый проект",
        "users": {
            valid_user_id: "worker"
        }
    }

    response = requests.post(
        f"{BASE_URL}/projects",
        headers=valid_headers,
        json=payload
    )

    print(f"Ответ сервера: {response.text}")
    assert response.status_code == 201
    assert 'id' in response.json(), "ID проекта не возвращен"


# Негативный тест с некорректным токеном
def test_create_project_invalid_token(invalid_headers):
    payload = {
        "title": "Некорректный проект",
        "users": {}
    }

    response = requests.post(
        f"{BASE_URL}/projects",
        headers=invalid_headers,
        json=payload
    )

    print(f"Ответ сервера: {response.text}")
    assert response.status_code == 401, f"Ожидался статус 401, получен {response.status_code}"


# Позитивный тест изменения проекта
def test_update_project_positive(valid_headers):
    project_id = "804b1ac7-814e-4b14-b4a9-3606d48cbbf7"
    payload = {
        "title": "Обновленный проект",
        "users": {
            "a3d34a2d-0600-4fb5-b2c2-ee079ec0a51c": "worker"
        }
    }

    response = requests.put(
        f"{BASE_URL}/projects/{project_id}",
        headers=valid_headers,
        json=payload
    )

    print(f"Ответ сервера: {response.text}")
    assert response.status_code == 200
    assert response.json()['id'] == project_id


# Негативный тест с некорректным ID проекта
def test_update_project_invalid_id(valid_headers):
    project_id = "invalid_id"  # Некорректный ID проекта
    payload = {
        "title": "Некорректный проект",
        "users": {}
    }

    response = requests.put(
        f"{BASE_URL}/projects/{project_id}",
        headers=valid_headers,
        json=payload
    )

    print(f"Ответ сервера: {response.text}")
    assert response.status_code == 404
    assert "Проект не найден" in response.text


# Позитивный тест получения по ID
def test_get_project_by_id(valid_headers):
    project_id = "3586bcff-90a4-445f-9342-bd577575ffe8"
    url = f"{BASE_URL}/projects/{project_id}"

    response = requests.get(url, headers=valid_headers)

    assert response.status_code == 200
    assert "id" in response.json()
    assert response.json()["id"] == project_id


# Негативный тест получения по ID (некорректный ID)
def test_get_project_by_invalid_id(valid_headers):
    invalid_id = "invalid_id"
    url = f"{BASE_URL}/projects/{invalid_id}"

    response = requests.get(url, headers=valid_headers)

    assert response.status_code == 404
    assert "Проект не найден" in response.text
