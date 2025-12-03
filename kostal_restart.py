#!/usr/bin/env python3
"""
Kostal Plenticore Neustart mit pykoplenti Library
"""

import sys
import argparse
import asyncio
from aiohttp import ClientSession
from pykoplenti import ApiClient

async def restart_inverter(host, password):
    """Startet den Wechselrichter neu"""
    
    async with ClientSession() as session:
        client = ApiClient(session, host)
        
        try:
            print(f"Verbinde mit {host}...")
            
            # Login
            await client.login(password)
            print("✓ Login erfolgreich!")
            
            # Neustart über /system/reboot Endpoint
            print("\nSende Neustart-Befehl...")
            
            try:
                # Session-ID aus dem Client holen
                session_id = getattr(client, 'session_id', None)
                
                if not session_id:
                    print("✗ Keine Session-ID gefunden!")
                    return False
                
                # HTTP-Request mit Authorization Header
                headers = {'Authorization': f'Session {session_id}'}
                base_url = f"http://{host}/api/v1"
                
                async with session.post(
                    f"{base_url}/system/reboot",
                    headers=headers
                ) as response:
                    if response.status == 200:
                        print("✓ Neustart-Befehl erfolgreich gesendet!")
                        print("\nDer Wechselrichter startet jetzt neu.")
                        return True
                    else:
                        text = await response.text()
                        print(f"✗ Fehler beim Neustart: HTTP {response.status}")
                        print(f"   Response: {text}")
                        return False
                        
            except Exception as e:
                print(f"✗ Fehler beim Neustart: {e}")
                import traceback
                traceback.print_exc()
                return False
            
        except Exception as e:
            print(f"\n✗ Fehler: {e}")
            import traceback
            traceback.print_exc()
            return False

def main():
    parser = argparse.ArgumentParser(
        description='Startet einen Kostal Plenticore Wechselrichter neu'
    )
    parser.add_argument('host', help='Hostname oder IP-Adresse')
    parser.add_argument('password', help='Passwort (Web-GUI)')
    
    args = parser.parse_args()
    
    # Asyncio Loop
    success = asyncio.run(restart_inverter(args.host, args.password))
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
