# Spotify Followers Manager

Script interactivo para obtener y gestionar seguidores de artistas de Spotify.

## Estructura del Proyecto

```
aritstats/
├── README.md                 # Documentación del proyecto
├── requirements.txt          # Dependencias de Python
├── .gitignore                # Archivos a ignorar en git
└── app/
    ├── spotify_followers.py     # Script principal ejecutable
    ├── artist_ids.py            # IDs de artistas de Spotify
    ├── spotify_credentials.py   # Credenciales de la API de Spotify
    └── bs.py                    # Funciones de scraping web
```

## Instalación

1. Instalar dependencias:
```bash
pip install -r requirements.txt
```

## Uso

Ejecutar el script desde el directorio raíz:
```bash
python app/spotify_followers.py
```

O desde dentro del directorio app:
```bash
cd app
python spotify_followers.py
```

O directamente (si tiene permisos de ejecución):
```bash
./app/spotify_followers.py
```

## Funcionalidades

- Obtener seguidores de todos los artistas desde la API de Spotify
- Ordenar artistas de mayor a menor seguidores
- Exportar datos a CSV
- Ver estadísticas y rankings
- Menú interactivo con múltiples opciones

