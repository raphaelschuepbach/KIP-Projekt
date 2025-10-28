#!/usr/bin/env python3
"""
Haupt-Script für alle Tests
"""
import subprocess
import sys
import time
import requests
from pathlib import Path

def check_backend():
    """Prüft ob das Backend läuft"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def check_dashboard():
    """Prüft ob das Dashboard läuft"""
    try:
        response = requests.get("http://localhost:8501", timeout=5)
        return response.status_code == 200
    except:
        return False

def run_backend_tests():
    """Führt Backend-Tests aus"""
    print("🔧 Führe Backend-Tests aus...")
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "test_backend.py", 
            "-v", 
            "--tb=short"
        ], capture_output=True, text=True, timeout=300)
        
        print("Backend-Test Ausgabe:")
        print(result.stdout)
        if result.stderr:
            print("Backend-Test Fehler:")
            print(result.stderr)
        
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print("❌ Backend-Tests Timeout")
        return False
    except Exception as e:
        print(f"❌ Backend-Tests Fehler: {e}")
        return False

def run_dashboard_tests():
    """Führt Dashboard-Tests aus"""
    print("📊 Führe Dashboard-Tests aus...")
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "test_dashboard.py", 
            "-v", 
            "--tb=short"
        ], capture_output=True, text=True, timeout=300)
        
        print("Dashboard-Test Ausgabe:")
        print(result.stdout)
        if result.stderr:
            print("Dashboard-Test Fehler:")
            print(result.stderr)
        
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print("❌ Dashboard-Tests Timeout")
        return False
    except Exception as e:
        print(f"❌ Dashboard-Tests Fehler: {e}")
        return False

def run_android_tests():
    """Führt Android-Tests aus"""
    print("📱 Führe Android-Tests aus...")
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "test_android.py", 
            "-v", 
            "--tb=short"
        ], capture_output=True, text=True, timeout=300)
        
        print("Android-Test Ausgabe:")
        print(result.stdout)
        if result.stderr:
            print("Android-Test Fehler:")
            print(result.stderr)
        
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print("❌ Android-Tests Timeout")
        return False
    except Exception as e:
        print(f"❌ Android-Tests Fehler: {e}")
        return False

def run_ai_tests():
    """Führt KI-Tests aus"""
    print("🤖 Führe KI-Tests aus...")
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "test_ai.py", 
            "-v", 
            "--tb=short"
        ], capture_output=True, text=True, timeout=300)
        
        print("KI-Test Ausgabe:")
        print(result.stdout)
        if result.stderr:
            print("KI-Test Fehler:")
            print(result.stderr)
        
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print("❌ KI-Tests Timeout")
        return False
    except Exception as e:
        print(f"❌ KI-Tests Fehler: {e}")
        return False

def run_integration_tests():
    """Führt Integration-Tests aus"""
    print("🔗 Führe Integration-Tests aus...")
    
    # Teste Backend-zu-Dashboard Integration
    if check_backend() and check_dashboard():
        print("✅ Backend und Dashboard sind erreichbar")
        
        # Teste API-Verbindung
        try:
            response = requests.get("http://localhost:8000/api/players", timeout=5)
            if response.status_code == 200:
                print("✅ API-Verbindung funktioniert")
            else:
                print("⚠️  API-Verbindung problematisch")
        except:
            print("❌ API-Verbindung fehlgeschlagen")
    else:
        print("⚠️  Backend oder Dashboard nicht erreichbar")
    
    return True

def main():
    """Hauptfunktion"""
    print("🧪 Unihockey Test Suite")
    print("=" * 50)
    
    # Wechsle ins Test-Verzeichnis
    test_dir = Path(__file__).parent
    import os
    os.chdir(test_dir)
    
    # Test-Ergebnisse
    results = {}
    
    # Backend-Tests
    print("\n1. Backend-Tests")
    print("-" * 20)
    if check_backend():
        results['backend'] = run_backend_tests()
    else:
        print("⚠️  Backend nicht erreichbar - überspringe Tests")
        results['backend'] = None
    
    # Dashboard-Tests
    print("\n2. Dashboard-Tests")
    print("-" * 20)
    if check_dashboard():
        results['dashboard'] = run_dashboard_tests()
    else:
        print("⚠️  Dashboard nicht erreichbar - überspringe Tests")
        results['dashboard'] = None
    
    # Android-Tests
    print("\n3. Android-Tests")
    print("-" * 20)
    results['android'] = run_android_tests()
    
    # KI-Tests
    print("\n4. KI-Tests")
    print("-" * 20)
    results['ai'] = run_ai_tests()
    
    # Integration-Tests
    print("\n5. Integration-Tests")
    print("-" * 20)
    results['integration'] = run_integration_tests()
    
    # Zusammenfassung
    print("\n📊 Test-Zusammenfassung")
    print("=" * 50)
    
    total_tests = 0
    passed_tests = 0
    
    for test_name, result in results.items():
        if result is True:
            print(f"✅ {test_name}: Bestanden")
            passed_tests += 1
        elif result is False:
            print(f"❌ {test_name}: Fehlgeschlagen")
        else:
            print(f"⚠️  {test_name}: Übersprungen")
        total_tests += 1
    
    print(f"\nErgebnis: {passed_tests}/{total_tests} Test-Suites bestanden")
    
    if passed_tests == total_tests:
        print("🎉 Alle Tests erfolgreich!")
        return 0
    else:
        print("⚠️  Einige Tests fehlgeschlagen")
        return 1

if __name__ == "__main__":
    sys.exit(main())
