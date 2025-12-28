#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script interactivo para obtener seguidores de artistas de Spotify
y exportarlos a CSV ordenados de mayor a menor.
"""

import sys
import os
import csv
import time
from datetime import datetime
from typing import List, Dict, Optional

# Importaciones locales (todos los módulos están en el mismo directorio)
try:
    import spotipy
    from spotipy.oauth2 import SpotifyClientCredentials
    from artist_ids import spotify_ids
    from spotify_credentials import client_id, client_secret
    from bs import get_monthly_listeners
except ImportError as e:
    print(f"Error al importar módulos: {e}")
    print("Por favor, instala las dependencias con: pip install -r requirements.txt")
    sys.exit(1)


class SpotifyFollowersManager:
    """Gestor para obtener y gestionar seguidores de artistas en Spotify."""
    
    def __init__(self):
        """Inicializa el cliente de Spotify."""
        try:
            client_credentials_manager = SpotifyClientCredentials(
                client_id=client_id,
                client_secret=client_secret
            )
            self.sp = spotipy.Spotify(client_credentials_manager=client_credentials_manager)
            self.artists_data = []
        except Exception as e:
            print(f"Error al inicializar Spotify: {e}")
            sys.exit(1)
    
    def get_artist_followers(self, artist_id: str, artist_name: str) -> Optional[Dict]:
        """
        Obtiene los seguidores de un artista.
        
        Args:
            artist_id: ID del artista en Spotify
            artist_name: Nombre del artista
            
        Returns:
            Diccionario con información del artista o None si hay error
        """
        try:
            artist = self.sp.artist(artist_id)
            return {
                'name': artist_name,
                'id': artist_id,
                'followers': artist['followers']['total'],
                'popularity': artist['popularity'],
                'genres': ', '.join(artist['genres'][:3]) if artist['genres'] else 'N/A'
            }
        except Exception as e:
            print(f"Error al obtener datos de {artist_name}: {e}")
            return None
    
    def fetch_all_followers(self) -> List[Dict]:
        """
        Obtiene los seguidores de todos los artistas.
        
        Returns:
            Lista de diccionarios con información de los artistas
        """
        print("\n📊 Obteniendo seguidores de los artistas...")
        print(f"Total de artistas a procesar: {len(spotify_ids)}\n")
        
        artists_data = []
        total = len(spotify_ids)
        
        for idx, artist in enumerate(spotify_ids, 1):
            print(f"[{idx}/{total}] Procesando: {artist['name']}...", end=' ')
            
            data = self.get_artist_followers(artist['id'], artist['name'])
            if data:
                artists_data.append(data)
                print(f"✓ {data['followers']:,} seguidores")
            else:
                print("✗ Error")
            
            # Pequeña pausa para evitar rate limiting
            time.sleep(0.1)
        
        return artists_data
    
    def sort_by_followers(self, data: List[Dict], reverse: bool = True) -> List[Dict]:
        """
        Ordena los artistas por cantidad de seguidores.
        
        Args:
            data: Lista de diccionarios con datos de artistas
            reverse: Si True, ordena de mayor a menor
            
        Returns:
            Lista ordenada
        """
        return sorted(data, key=lambda x: x['followers'], reverse=reverse)
    
    def export_to_csv(self, data: List[Dict], filename: str = 'spotify_followers.csv'):
        """
        Exporta los datos a un archivo CSV.
        
        Args:
            data: Lista de diccionarios con datos de artistas
            filename: Nombre del archivo CSV
        """
        if not data:
            print("⚠️  No hay datos para exportar.")
            return
        
        # Ordenar antes de exportar
        sorted_data = self.sort_by_followers(data)
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['posicion', 'nombre', 'id', 'seguidores', 'popularidad', 'generos']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for idx, artist in enumerate(sorted_data, 1):
                    writer.writerow({
                        'posicion': idx,
                        'nombre': artist['name'],
                        'id': artist['id'],
                        'seguidores': artist['followers'],
                        'popularidad': artist['popularity'],
                        'generos': artist['genres']
                    })
            
            print(f"\n✅ Datos exportados exitosamente a: {filename}")
            print(f"   Total de artistas: {len(sorted_data)}")
        except Exception as e:
            print(f"\n❌ Error al exportar CSV: {e}")
    
    def display_top_artists(self, data: List[Dict], top_n: int = 10):
        """
        Muestra los top N artistas por seguidores.
        
        Args:
            data: Lista de diccionarios con datos de artistas
            top_n: Número de artistas a mostrar
        """
        if not data:
            print("⚠️  No hay datos para mostrar.")
            return
        
        sorted_data = self.sort_by_followers(data)
        top_artists = sorted_data[:top_n]
        
        print(f"\n🏆 TOP {top_n} ARTISTAS POR SEGUIDORES:\n")
        print(f"{'Pos':<5} {'Nombre':<30} {'Seguidores':<15} {'Popularidad':<12}")
        print("-" * 65)
        
        for idx, artist in enumerate(top_artists, 1):
            print(f"{idx:<5} {artist['name']:<30} {artist['followers']:>13,} {artist['popularity']:>10}")
    
    def display_statistics(self, data: List[Dict]):
        """
        Muestra estadísticas de los artistas.
        
        Args:
            data: Lista de diccionarios con datos de artistas
        """
        if not data:
            print("⚠️  No hay datos para mostrar estadísticas.")
            return
        
        total_followers = sum(artist['followers'] for artist in data)
        avg_followers = total_followers / len(data)
        max_followers = max(data, key=lambda x: x['followers'])
        min_followers = min(data, key=lambda x: x['followers'])
        
        print("\n📈 ESTADÍSTICAS:\n")
        print(f"Total de artistas: {len(data)}")
        print(f"Total de seguidores: {total_followers:,}")
        print(f"Promedio de seguidores: {avg_followers:,.0f}")
        print(f"Artista con más seguidores: {max_followers['name']} ({max_followers['followers']:,})")
        print(f"Artista con menos seguidores: {min_followers['name']} ({min_followers['followers']:,})")
    
    def get_artist_monthly_listeners(self, artist_id: str, artist_name: str) -> Optional[Dict]:
        """
        Obtiene los monthly listeners de un artista usando scraping web.
        Obtiene el nombre real del artista desde la API de Spotify.
        
        Args:
            artist_id: ID del artista en Spotify
            artist_name: Nombre del artista (fallback si falla la API)
            
        Returns:
            Diccionario con información del artista o None si hay error
        """
        try:
            # Obtener nombre real de la API de Spotify
            artist = self.sp.artist(artist_id)
            spotify_name = artist['name']
            
            # Obtener monthly listeners de bs.py (scraping web)
            monthly_listeners = get_monthly_listeners(artist_id)
            
            return {
                'name': spotify_name,  # Nombre de la API de Spotify
                'id': artist_id,
                'monthly_listeners': monthly_listeners
            }
        except Exception as e:
            print(f"Error al obtener monthly listeners de {artist_name}: {e}")
            return None
    
    def fetch_all_monthly_listeners(self) -> List[Dict]:
        """
        Obtiene los monthly listeners de todos los artistas.
        
        Returns:
            Lista de diccionarios con información de los artistas
        """
        print("\n📊 Obteniendo monthly listeners de los artistas...")
        print(f"Total de artistas a procesar: {len(spotify_ids)}\n")
        
        artists_data = []
        total = len(spotify_ids)
        
        for idx, artist in enumerate(spotify_ids, 1):
            print(f"[{idx}/{total}] Procesando: {artist['name']}...", end=' ')
            
            data = self.get_artist_monthly_listeners(artist['id'], artist['name'])
            if data:
                artists_data.append(data)
                print(f"✓ {data['monthly_listeners']:,} monthly listeners")
            else:
                print("✗ Error")
            
            # Pausa para evitar rate limiting del scraping
            time.sleep(0.5)
        
        return artists_data
    
    def sort_by_monthly_listeners(self, data: List[Dict], reverse: bool = True) -> List[Dict]:
        """
        Ordena los artistas por cantidad de monthly listeners.
        
        Args:
            data: Lista de diccionarios con datos de artistas
            reverse: Si True, ordena de mayor a menor
            
        Returns:
            Lista ordenada
        """
        return sorted(data, key=lambda x: x['monthly_listeners'], reverse=reverse)
    
    def export_monthly_listeners_to_csv(self, data: List[Dict], filename: str):
        """
        Exporta los datos de monthly listeners a un archivo CSV.
        
        Args:
            data: Lista de diccionarios con datos de artistas
            filename: Nombre del archivo CSV
        """
        if not data:
            print("⚠️  No hay datos para exportar.")
            return
        
        # Ordenar antes de exportar
        sorted_data = self.sort_by_monthly_listeners(data)
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['posicion', 'nombre', 'id', 'monthly_listeners']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for idx, artist in enumerate(sorted_data, 1):
                    writer.writerow({
                        'posicion': idx,
                        'nombre': artist['name'],
                        'id': artist['id'],
                        'monthly_listeners': artist['monthly_listeners']
                    })
            
            print(f"\n✅ Datos exportados exitosamente a: {filename}")
            print(f"   Total de artistas: {len(sorted_data)}")
        except Exception as e:
            print(f"\n❌ Error al exportar CSV: {e}")
    
    def display_top_monthly_listeners(self, data: List[Dict], top_n: int = 10):
        """
        Muestra los top N artistas por monthly listeners.
        
        Args:
            data: Lista de diccionarios con datos de artistas
            top_n: Número de artistas a mostrar
        """
        if not data:
            print("⚠️  No hay datos para mostrar.")
            return
        
        sorted_data = self.sort_by_monthly_listeners(data)
        top_artists = sorted_data[:top_n]
        
        print(f"\n🏆 TOP {top_n} ARTISTAS POR MONTHLY LISTENERS:\n")
        print(f"{'Pos':<5} {'Nombre':<30} {'Monthly Listeners':<20}")
        print("-" * 60)
        
        for idx, artist in enumerate(top_artists, 1):
            print(f"{idx:<5} {artist['name']:<30} {artist['monthly_listeners']:>18,}")


def generate_timestamp_filename(prefix: str = "top-raperos-spotify") -> str:
    """
    Genera un nombre de archivo con timestamp.
    
    Args:
        prefix: Prefijo del nombre del archivo
        
    Returns:
        Nombre del archivo con formato: prefix-YYYYMMDD-HHMMSS.csv
    """
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{prefix}-{timestamp}.csv"


def show_menu():
    """Muestra el menú principal."""
    print("\n" + "="*60)
    print("🎵 GESTOR DE SEGUIDORES DE SPOTIFY")
    print("="*60)
    print("\nOpciones disponibles:")
    print("1. Obtener seguidores de todos los artistas")
    print("2. Mostrar top 10 artistas")
    print("3. Mostrar top N artistas (personalizado)")
    print("4. Mostrar estadísticas")
    print("5. Exportar a CSV")
    print("6. Obtener seguidores y exportar a CSV (todo en uno)")
    print("7. Obtener monthly listeners y exportar a CSV (automático)")
    print("0. Salir")
    print("\n" + "-"*60)


def get_user_choice() -> str:
    """Obtiene la opción del usuario."""
    return input("\nSelecciona una opción: ").strip()


def main():
    """Función principal del script."""
    manager = SpotifyFollowersManager()
    
    while True:
        show_menu()
        choice = get_user_choice()
        
        if choice == '0':
            print("\n👋 ¡Hasta luego!")
            break
        
        elif choice == '1':
            manager.artists_data = manager.fetch_all_followers()
            if manager.artists_data:
                print(f"\n✅ Se obtuvieron datos de {len(manager.artists_data)} artistas.")
        
        elif choice == '2':
            if not manager.artists_data:
                print("\n⚠️  Primero debes obtener los datos (opción 1).")
            else:
                manager.display_top_artists(manager.artists_data, 10)
        
        elif choice == '3':
            if not manager.artists_data:
                print("\n⚠️  Primero debes obtener los datos (opción 1).")
            else:
                try:
                    top_n = int(input("\n¿Cuántos artistas quieres ver? "))
                    manager.display_top_artists(manager.artists_data, top_n)
                except ValueError:
                    print("❌ Por favor, ingresa un número válido.")
        
        elif choice == '4':
            if not manager.artists_data:
                print("\n⚠️  Primero debes obtener los datos (opción 1).")
            else:
                manager.display_statistics(manager.artists_data)
        
        elif choice == '5':
            if not manager.artists_data:
                print("\n⚠️  Primero debes obtener los datos (opción 1).")
            else:
                filename = input("\nNombre del archivo CSV (Enter para 'spotify_followers.csv'): ").strip()
                if not filename:
                    filename = 'spotify_followers.csv'
                if not filename.endswith('.csv'):
                    filename += '.csv'
                manager.export_to_csv(manager.artists_data, filename)
        
        elif choice == '6':
            print("\n🔄 Obteniendo datos y exportando a CSV...")
            manager.artists_data = manager.fetch_all_followers()
            if manager.artists_data:
                filename = input("\nNombre del archivo CSV (Enter para 'spotify_followers.csv'): ").strip()
                if not filename:
                    filename = 'spotify_followers.csv'
                if not filename.endswith('.csv'):
                    filename += '.csv'
                manager.export_to_csv(manager.artists_data, filename)
                manager.display_top_artists(manager.artists_data, 10)
        
        elif choice == '7':
            print("\n🔄 Obteniendo monthly listeners y generando CSV...")
            monthly_listeners_data = manager.fetch_all_monthly_listeners()
            if monthly_listeners_data:
                filename = generate_timestamp_filename()
                manager.export_monthly_listeners_to_csv(monthly_listeners_data, filename)
                manager.display_top_monthly_listeners(monthly_listeners_data, 10)
        
        else:
            print("\n❌ Opción no válida. Por favor, selecciona una opción del menú.")
        
        if choice != '0':
            input("\nPresiona Enter para continuar...")


if __name__ == '__main__':
    main()

