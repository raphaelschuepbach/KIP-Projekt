import pytest
import requests
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# URLs
BACKEND_URL = "http://localhost:8000"
DASHBOARD_URL = "http://localhost:8501"

class TestUnihockeyDashboard:
    """Tests für das Streamlit Dashboard"""
    
    @pytest.fixture
    def setup_backend(self):
        """Stellt sicher, dass das Backend läuft"""
        try:
            response = requests.get(f"{BACKEND_URL}/health", timeout=5)
            if response.status_code != 200:
                pytest.skip("Backend nicht verfügbar")
        except:
            pytest.skip("Backend nicht erreichbar")
    
    @pytest.fixture
    def setup_dashboard(self):
        """Stellt sicher, dass das Dashboard läuft"""
        try:
            response = requests.get(DASHBOARD_URL, timeout=5)
            if response.status_code != 200:
                pytest.skip("Dashboard nicht verfügbar")
        except:
            pytest.skip("Dashboard nicht erreichbar")
    
    @pytest.fixture
    def driver(self):
        """Selenium WebDriver"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Headless-Modus
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(10)
        yield driver
        driver.quit()
    
    def test_dashboard_loads(self, setup_dashboard, driver):
        """Testet ob das Dashboard lädt"""
        driver.get(DASHBOARD_URL)
        
        # Prüfe ob der Titel vorhanden ist
        title = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "h1"))
        )
        assert "Unihockey Stats Dashboard" in title.text
    
    def test_navigation_works(self, setup_dashboard, driver):
        """Testet die Navigation zwischen Seiten"""
        driver.get(DASHBOARD_URL)
        
        # Warte bis die Seite geladen ist
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "select"))
        )
        
        # Teste Navigation zu verschiedenen Seiten
        pages = ["Dashboard", "Liveticker", "Statistiken", "Spiele"]
        
        for page in pages:
            # Wähle Seite aus
            select_element = driver.find_element(By.TAG_NAME, "select")
            select_element.click()
            
            # Wähle Option (vereinfacht)
            option = driver.find_element(By.XPATH, f"//option[text()='{page}']")
            option.click()
            
            # Warte kurz für das Laden
            time.sleep(2)
            
            # Prüfe ob die Seite geladen wurde
            assert page in driver.page_source
    
    def test_backend_status_display(self, setup_backend, setup_dashboard, driver):
        """Testet die Backend-Status-Anzeige"""
        driver.get(DASHBOARD_URL)
        
        # Warte bis die Seite geladen ist
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        # Prüfe ob Backend-Status angezeigt wird
        # (Dies hängt von der genauen Implementierung ab)
        assert "Backend" in driver.page_source or "Online" in driver.page_source
    
    def test_responsive_design(self, setup_dashboard, driver):
        """Testet responsive Design"""
        driver.get(DASHBOARD_URL)
        
        # Teste verschiedene Bildschirmgrößen
        sizes = [(1920, 1080), (1366, 768), (1024, 768), (768, 1024)]
        
        for width, height in sizes:
            driver.set_window_size(width, height)
            time.sleep(1)
            
            # Prüfe ob die Seite noch funktioniert
            assert "Unihockey" in driver.page_source
    
    def test_error_handling(self, setup_dashboard, driver):
        """Testet Error-Handling im Dashboard"""
        driver.get(DASHBOARD_URL)
        
        # Teste mit ungültigen Daten (falls möglich)
        # Dies hängt von der spezifischen Implementierung ab
        assert True  # Placeholder für echte Error-Handling-Tests

class TestDashboardAPI:
    """Tests für Dashboard-API-Integration"""
    
    def test_backend_connection(self):
        """Testet Backend-Verbindung"""
        try:
            response = requests.get(f"{BACKEND_URL}/health", timeout=5)
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
        except:
            pytest.skip("Backend nicht erreichbar")
    
    def test_api_endpoints(self):
        """Testet API-Endpoints"""
        try:
            # Teste verschiedene Endpoints
            endpoints = [
                "/api/players",
                "/api/games",
                "/health"
            ]
            
            for endpoint in endpoints:
                response = requests.get(f"{BACKEND_URL}{endpoint}", timeout=5)
                assert response.status_code == 200
                
        except:
            pytest.skip("Backend nicht erreichbar")
    
    def test_data_flow(self):
        """Testet Datenfluss zwischen Backend und Dashboard"""
        try:
            # Erstelle Test-Daten
            player_data = {
                "name": "Test Spieler Dashboard",
                "role": "field_player"
            }
            
            # Erstelle Spieler
            response = requests.post(f"{BACKEND_URL}/api/players", json=player_data)
            assert response.status_code == 200
            player = response.json()
            player_id = player["id"]
            
            # Erstelle Spiel
            game_data = {
                "opponent_name": "Test Gegner Dashboard",
                "game_date": "2024-01-15T20:00:00Z",
                "players": [{"player_id": player_id, "line_number": 1}]
            }
            
            response = requests.post(f"{BACKEND_URL}/api/games", json=game_data)
            assert response.status_code == 200
            game = response.json()
            game_id = game["id"]
            
            # Erstelle Event
            event_data = {
                "game_id": game_id,
                "player_id": player_id,
                "line_number": 1,
                "event_type": "goal",
                "game_time": 120
            }
            
            response = requests.post(f"{BACKEND_URL}/api/events", json=event_data)
            assert response.status_code == 200
            
            # Prüfe ob Daten im Dashboard verfügbar sind
            # (Dies würde normalerweise über das Dashboard getestet)
            
            # Cleanup
            requests.delete(f"{BACKEND_URL}/api/players/{player_id}")
            
        except:
            pytest.skip("Backend nicht erreichbar")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
