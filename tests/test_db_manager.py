import pytest
from unittest.mock import MagicMock
from src.db_manager import DBManager


@pytest.fixture
def db_manager():
    """Фикстура для создания экземпляра DBManager с замоканым соединением."""
    manager = DBManager(dbname="test_db", user="test_user", password="test_pass", host="localhost", port=5432)
    manager.conn = MagicMock()

    # Настраиваем mock для контекстного менеджера cursor()
    mock_cursor = MagicMock()
    manager.conn.cursor.return_value.__enter__.return_value = mock_cursor

    return manager, mock_cursor


def test_get_countries_and_aeroplanes_count(db_manager):
    """Проверка метода получения количества самолетов по странам."""
    manager, mock_cursor = db_manager
    mock_cursor.fetchall.return_value = [("Germany", 684), ("France", 7002)]

    result = manager.get_countries_and_aeroplanes_count()

    assert result == [("Germany", 684), ("France", 7002)]
    mock_cursor.execute.assert_called_once()
    assert "JOIN" in mock_cursor.execute.call_args[0][0].upper()
    assert "GROUP BY" in mock_cursor.execute.call_args[0][0].upper()


def test_get_all_aeroplanes(db_manager):
    """Проверка метода получения всех самолетов."""
    manager, mock_cursor = db_manager
    mock_cursor.fetchall.return_value = [("icao1", "CALL1", "Germany", 200.0, 10000.0)]

    result = manager.get_all_aeroplanes()

    assert len(result) == 1
    assert result[0][0] == "icao1"
    assert "JOIN" in mock_cursor.execute.call_args[0][0].upper()


def test_get_avg_speed(db_manager):
    """Проверка метода получения средней скорости."""
    manager, mock_cursor = db_manager
    mock_cursor.fetchone.return_value = (163.96,)

    result = manager.get_avg_speed()

    assert result == 163.96
    assert "AVG" in mock_cursor.execute.call_args[0][0].upper()


def test_get_aeroplanes_with_higher_speed(db_manager):
    """Проверка метода получения самолетов со скоростью выше средней."""
    manager, mock_cursor = db_manager
    mock_cursor.fetchall.return_value = [("icao2", "CALL2", "France", 294.74, 13500.0)]

    result = manager.get_aeroplanes_with_higher_speed()

    assert len(result) == 1
    assert result[0][3] == 294.74
    sql_query = mock_cursor.execute.call_args[0][0].upper()
    assert "AVG" in sql_query


def test_get_aeroplanes_with_keyword(db_manager):
    """Проверка метода поиска самолетов по ключевому слову."""
    manager, mock_cursor = db_manager
    mock_cursor.fetchall.return_value = [("icao3", "DLH123", "Germany", 150.0, 5000.0)]

    result = manager.get_aeroplanes_with_keyword("DLH")

    assert len(result) == 1
    assert result[0][1] == "DLH123"

    call_args = mock_cursor.execute.call_args
    assert "ILIKE" in call_args[0][0].upper()
    assert call_args[0][1][0] == "%DLH%"


def test_connection_error_handling(db_manager):
    """Проверка обработки отсутствия подключения."""
    manager, _ = db_manager
    manager.conn = None

    with pytest.raises(ConnectionError, match="Нет подключения к базе данных"):
        manager.get_avg_speed()
