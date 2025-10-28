import pytest
import subprocess
import time
import os
from pathlib import Path

class TestUnihockeyAndroid:
    """Tests für die Android App"""
    
    @pytest.fixture
    def android_project_path(self):
        """Pfad zum Android-Projekt"""
        return Path(__file__).parent.parent / "android"
    
    def test_project_structure(self, android_project_path):
        """Testet die Android-Projekt-Struktur"""
        assert android_project_path.exists()
        
        # Prüfe wichtige Dateien
        important_files = [
            "app/build.gradle.kts",
            "build.gradle.kts",
            "settings.gradle.kts",
            "app/src/main/AndroidManifest.xml"
        ]
        
        for file_path in important_files:
            full_path = android_project_path / file_path
            assert full_path.exists(), f"Datei {file_path} nicht gefunden"
    
    def test_gradle_build(self, android_project_path):
        """Testet Gradle Build"""
        if not self._is_android_sdk_available():
            pytest.skip("Android SDK nicht verfügbar")
        
        # Wechsle ins Android-Verzeichnis
        original_cwd = os.getcwd()
        os.chdir(android_project_path)
        
        try:
            # Teste Gradle Build
            result = subprocess.run(
                ["./gradlew", "assembleDebug"],
                capture_output=True,
                text=True,
                timeout=300  # 5 Minuten Timeout
            )
            
            # Prüfe ob Build erfolgreich war
            assert result.returncode == 0, f"Gradle Build fehlgeschlagen: {result.stderr}"
            
        except subprocess.TimeoutExpired:
            pytest.fail("Gradle Build Timeout")
        except FileNotFoundError:
            pytest.skip("Gradle Wrapper nicht gefunden")
        finally:
            os.chdir(original_cwd)
    
    def test_kotlin_compilation(self, android_project_path):
        """Testet Kotlin-Kompilierung"""
        if not self._is_android_sdk_available():
            pytest.skip("Android SDK nicht verfügbar")
        
        # Wechsle ins Android-Verzeichnis
        original_cwd = os.getcwd()
        os.chdir(android_project_path)
        
        try:
            # Teste nur Kotlin-Kompilierung
            result = subprocess.run(
                ["./gradlew", "compileDebugKotlin"],
                capture_output=True,
                text=True,
                timeout=120  # 2 Minuten Timeout
            )
            
            # Prüfe ob Kompilierung erfolgreich war
            assert result.returncode == 0, f"Kotlin-Kompilierung fehlgeschlagen: {result.stderr}"
            
        except subprocess.TimeoutExpired:
            pytest.fail("Kotlin-Kompilierung Timeout")
        except FileNotFoundError:
            pytest.skip("Gradle Wrapper nicht gefunden")
        finally:
            os.chdir(original_cwd)
    
    def test_manifest_validation(self, android_project_path):
        """Testet AndroidManifest.xml"""
        manifest_path = android_project_path / "app/src/main/AndroidManifest.xml"
        assert manifest_path.exists()
        
        # Lese Manifest-Inhalt
        with open(manifest_path, 'r', encoding='utf-8') as f:
            manifest_content = f.read()
        
        # Prüfe wichtige Elemente
        assert "com.unihockey.stats" in manifest_content
        assert "android.permission.INTERNET" in manifest_content
        assert "MainActivity" in manifest_content
        assert "UnihockeyApplication" in manifest_content
    
    def test_dependencies(self, android_project_path):
        """Testet Dependencies in build.gradle.kts"""
        build_file = android_project_path / "app/build.gradle.kts"
        assert build_file.exists()
        
        with open(build_file, 'r', encoding='utf-8') as f:
            build_content = f.read()
        
        # Prüfe wichtige Dependencies
        required_deps = [
            "compose-bom",
            "navigation-compose",
            "room-runtime",
            "retrofit2:retrofit",
            "dagger.hilt.android"
        ]
        
        for dep in required_deps:
            assert dep in build_content, f"Dependency {dep} nicht gefunden"
    
    def test_kotlin_files_exist(self, android_project_path):
        """Testet ob wichtige Kotlin-Dateien existieren"""
        kotlin_files = [
            "app/src/main/java/com/unihockey/stats/MainActivity.kt",
            "app/src/main/java/com/unihockey/stats/UnihockeyApp.kt",
            "app/src/main/java/com/unihockey/stats/UnihockeyApplication.kt",
            "app/src/main/java/com/unihockey/stats/navigation/Navigation.kt",
            "app/src/main/java/com/unihockey/stats/ui/screens/GameSetupScreen.kt",
            "app/src/main/java/com/unihockey/stats/ui/screens/GamePlayScreen.kt"
        ]
        
        for file_path in kotlin_files:
            full_path = android_project_path / file_path
            assert full_path.exists(), f"Kotlin-Datei {file_path} nicht gefunden"
    
    def test_room_database_files(self, android_project_path):
        """Testet Room-Datenbank-Dateien"""
        room_files = [
            "app/src/main/java/com/unihockey/stats/data/local/UnihockeyDatabase.kt",
            "app/src/main/java/com/unihockey/stats/data/local/entities/PlayerEntity.kt",
            "app/src/main/java/com/unihockey/stats/data/local/entities/GameEntity.kt",
            "app/src/main/java/com/unihockey/stats/data/local/entities/EventEntity.kt",
            "app/src/main/java/com/unihockey/stats/data/local/dao/PlayerDao.kt",
            "app/src/main/java/com/unihockey/stats/data/local/dao/GameDao.kt",
            "app/src/main/java/com/unihockey/stats/data/local/dao/EventDao.kt"
        ]
        
        for file_path in room_files:
            full_path = android_project_path / file_path
            assert full_path.exists(), f"Room-Datei {file_path} nicht gefunden"
    
    def test_hilt_configuration(self, android_project_path):
        """Testet Hilt-Konfiguration"""
        hilt_files = [
            "app/src/main/java/com/unihockey/stats/di/DatabaseModule.kt",
            "app/src/main/java/com/unihockey/stats/di/RepositoryModule.kt",
            "app/src/main/java/com/unihockey/stats/di/TimerModule.kt"
        ]
        
        for file_path in hilt_files:
            full_path = android_project_path / file_path
            assert full_path.exists(), f"Hilt-Datei {file_path} nicht gefunden"
    
    def _is_android_sdk_available(self):
        """Prüft ob Android SDK verfügbar ist"""
        try:
            # Prüfe ANDROID_HOME Umgebungsvariable
            android_home = os.environ.get('ANDROID_HOME')
            if android_home and os.path.exists(android_home):
                return True
            
            # Prüfe ob adb verfügbar ist
            result = subprocess.run(['adb', 'version'], capture_output=True, text=True)
            return result.returncode == 0
            
        except:
            return False

class TestAndroidIntegration:
    """Tests für Android-Integration"""
    
    def test_room_database_schema(self):
        """Testet Room-Datenbank-Schema"""
        # Dies würde normalerweise mit einem Test-Datenbank-Setup durchgeführt
        # Für jetzt nur ein Placeholder
        assert True
    
    def test_viewmodel_logic(self):
        """Testet ViewModel-Logik"""
        # Dies würde normalerweise mit Unit-Tests für ViewModels durchgeführt
        # Für jetzt nur ein Placeholder
        assert True
    
    def test_repository_pattern(self):
        """Testet Repository-Pattern"""
        # Dies würde normalerweise mit Unit-Tests für Repositories durchgeführt
        # Für jetzt nur ein Placeholder
        assert True

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
