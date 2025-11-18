#!/usr/bin/env python3
"""
Ostateczny test - sprawdźmy KOD ŹRÓDŁOWY OpenDeck zamiast przechwytywać
"""

import subprocess
import os
import sys

def check_opendeck_code():
    """Analizuje kod źródłowy OpenDeck"""
    print("=" * 70)
    print("ANALIZA KODU ŹRÓDŁOWEGO OPENDECK")
    print("=" * 70)
    print("""
OpenDeck to open source! Możemy sprawdzić dokładnie co robi.

Repozytorium: https://github.com/4ndv/opendeck-ui

Kluczowe pliki do sprawdzenia:
1. src-tauri/src/devices/mod.rs - główna logika urządzeń
2. Używa biblioteki mirajazz: https://github.com/4ndv/mirajazz

Z kodu mirajazz wiemy że:
- Używa Protocol v3 dla PID 0x3010
- Struktura BAT: [0x00, CRT, BAT, 0x00, 0x00, MSB, LSB, key+1]
- Format obrazu: PNG (zgodnie z IMAGE_FORMAT w kodzie)

KLUCZOWE ODKRYCIE z Issue #7:
Użytkownik potwierdził że mirajazz działa lokalnie w Rust!
Różnica między naszym kodem a mirajazz może być w:
1. Bibliotece USB (hidapi-rs vs Python hidapi)
2. Implementacji write() w Rust vs Python
    """)

def download_opendeck():
    """Pobiera kod źródłowy OpenDeck"""
    print("\n" + "=" * 70)
    print("POBIERANIE KODU ŹRÓDŁOWEGO")
    print("=" * 70)
    
    if os.path.exists('/tmp/opendeck-ui'):
        print("✅ Kod już pobrany w /tmp/opendeck-ui")
    else:
        print("Pobieram OpenDeck...")
        try:
            subprocess.run([
                'git', 'clone', 
                'https://github.com/4ndv/opendeck-ui.git',
                '/tmp/opendeck-ui'
            ], check=True)
            print("✅ Pobrano")
        except:
            print("❌ Błąd pobierania (git może nie być zainstalowany)")
            return False
    
    if os.path.exists('/tmp/mirajazz'):
        print("✅ Mirajazz już pobrany w /tmp/mirajazz")
    else:
        print("Pobieram mirajazz...")
        try:
            subprocess.run([
                'git', 'clone',
                'https://github.com/4ndv/mirajazz.git',
                '/tmp/mirajazz'
            ], check=True)
            print("✅ Pobrano")
        except:
            print("❌ Błąd pobierania")
            return False
    
    return True

def analyze_mirajazz_code():
    """Analizuje kod mirajazz"""
    print("\n" + "=" * 70)
    print("ANALIZA MIRAJAZZ V3.RS")
    print("=" * 70)
    
    v3_path = '/tmp/mirajazz/src/devices/v3.rs'
    
    if not os.path.exists(v3_path):
        print("❌ Nie znaleziono pliku v3.rs")
        return
    
    with open(v3_path, 'r') as f:
        code = f.read()
    
    # Znajdź kluczowe funkcje
    print("\nSzukam kluczowych funkcji...\n")
    
    if 'send_image' in code:
        print("✅ Znaleziono funkcję send_image:")
        # Wyciągnij funkcję
        start = code.find('async fn send_image')
        if start != -1:
            end = code.find('\n    }', start) + 6
            func = code[start:end]
            print("-" * 70)
            print(func)
            print("-" * 70)
    
    if 'write_extended_data' in code:
        print("\n✅ Znaleziono funkcję write_extended_data:")
        start = code.find('async fn write_extended_data')
        if start != -1:
            end = code.find('\n    }', start) + 6
            func = code[start:end]
            print("-" * 70)
            print(func)
            print("-" * 70)
    
    if 'write_image_data_reports' in code:
        print("\n✅ Znaleziono funkcję write_image_data_reports:")
        start = code.find('async fn write_image_data_reports')
        if start != -1:
            end = code.find('\n    }', start) + 6
            func = code[start:end]
            print("-" * 70)
            print(func)
            print("-" * 70)

def compare_with_our_code():
    """Porównuje z naszym kodem"""
    print("\n" + "=" * 70)
    print("PORÓWNANIE Z NASZYM KODEM")
    print("=" * 70)
    print("""
NASZE PODEJŚCIE (Python + hidapi):
    device.write(bytes([0x00, 0x43, 0x52, 0x54, ...]))
    
MIRAJAZZ (Rust + hidapi-rs):
    device.write(&buf)?
    
gdzie buf to Vec<u8>

KLUCZOWE RÓŻNICE DO SPRAWDZENIA:
1. Report Type:
   - My: device.write() -> Output Report
   - Mirajazz: może używa set_feature_report()?

2. Biblioteka hidapi:
   - Python: pip install hidapi
   - Rust: hidapi-rs
   - Czy są różnice w implementacji?

3. Interfejs USB:
   - My: Usage Page 65440, Usage 1
   - Mirajazz: czy ten sam?

4. Async vs Sync:
   - Mirajazz używa async/await
   - My: synchroniczne wywołania
   - Czy to ma znaczenie?
    """)

def suggest_next_steps():
    """Sugeruje następne kroki"""
    print("\n" + "=" * 70)
    print("NASTĘPNE KROKI")
    print("=" * 70)
    print("""
OPCJA 1: Przetestuj mirajazz lokalnie (ZALECANE)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
cd /tmp/mirajazz
cargo build --example basic
cargo run --example basic

Jeśli mirajazz DZIAŁA w Rust, to problem jest w:
- Bindingach hidapi Python vs Rust
- Implementacji device.write()

OPCJA 2: Użyj pyusb zamiast hidapi
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
pip install pyusb
# Spróbuj bezpośredniej komunikacji USB

OPCJA 3: Użyj ctypes do wywołania hidapi C bezpośrednio
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
import ctypes
# Pomiń Python wrapper, użyj C lib bezpośrednio

OPCJA 4: Zapytaj autora mirajazz
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Issue już istnieje na GitHubie: #7
Zapytaj czy są znane problemy z hidapi Python

OPCJA 5: Sprawdź czy OpenDeck używa feature reports
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
W kodzie mirajazz sprawdź czy używa:
- hid_write() <- Output Report
- hid_send_feature_report() <- Feature Report
    """)

def test_feature_report():
    """Testuje wysyłanie przez Feature Report zamiast Output Report"""
    print("\n" + "=" * 70)
    print("TEST: FEATURE REPORT VS OUTPUT REPORT")
    print("=" * 70)
    
    try:
        import hid
    except ImportError:
        print("❌ hidapi nie zainstalowane")
        return
    
    VENDOR_ID = 0x0300
    PRODUCT_ID = 0x3010
    
    # Połącz
    device = None
    for dev in hid.enumerate(VENDOR_ID, PRODUCT_ID):
        if dev['usage_page'] == 65440 and dev['usage'] == 1:
            device = hid.device()
            device.open_path(dev['path'])
            device.set_nonblocking(1)
            print(f"✅ Połączono")
            break
    
    if not device:
        print("❌ Urządzenie niedostępne")
        return
    
    print("\nSprawdzam różnicę między Output Report a Feature Report...")
    
    # Test 1: Output Report (device.write) - jak dotychczas
    print("\n1. Output Report (device.write):")
    packet = bytearray([0x43, 0x52, 0x54, 0x00, 0x00, 0x44, 0x49, 0x53])
    packet.extend([0x00] * (1024 - len(packet)))
    try:
        result = device.write(bytes(packet))
        print(f"   ✅ Wysłano {result} bajtów")
    except Exception as e:
        print(f"   ❌ Błąd: {e}")
    
    # Test 2: Feature Report (send_feature_report)
    print("\n2. Feature Report (send_feature_report):")
    packet = bytearray([0x00, 0x43, 0x52, 0x54, 0x00, 0x00, 0x44, 0x49, 0x53])
    packet.extend([0x00] * (1024 - len(packet)))
    try:
        result = device.send_feature_report(bytes(packet))
        print(f"   ✅ Wysłano {result} bajtów")
    except Exception as e:
        print(f"   ❌ Błąd: {e}")
    
    device.close()
    
    print("\n" + "=" * 70)
    print("Jeśli Feature Report działa - TO JEST ROZWIĄZANIE!")
    print("=" * 70)

def main():
    print("=" * 70)
    print("OSTATECZNA ANALIZA - OPENDECK")
    print("=" * 70)
    
    # Sprawdź kod
    check_opendeck_code()
    
    # Pobierz kod
    if download_opendeck():
        analyze_mirajazz_code()
    
    # Porównaj
    compare_with_our_code()
    
    # Test Feature Report
    print("\n" + "=" * 70)
    test_choice = input("Czy przetestować Feature Report? (t/n): ")
    if test_choice.lower() in ['t', 'tak', 'y', 'yes']:
        test_feature_report()
    
    # Sugestie
    suggest_next_steps()
    
    print("\n✅ Analiza zakończona")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Przerwano")
    except Exception as e:
        print(f"\n❌ Błąd: {e}")
        import traceback
        traceback.print_exc()
