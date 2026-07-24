# Overture Maps Downloader - Project Setup Checklist

## Project Overview
Python project to download and process Overture Maps data (water and land features) from the Overture Maps API using bounding boxes and save as GeoJSON files.

## Setup Checklist

- [x] Create copilot-instructions.md file
- [x] Scaffold project structure (Python, requirements.txt, src/)
- [x] Install required dependencies (requests, geopandas, etc.)
- [x] Implement download script for Overture Maps API
- [x] Create tasks.json for VS Code
- [x] Update README.md with documentation

## Project Structure
```
overture-downloader/
├── .github/
│   └── copilot-instructions.md
├── src/
│   └── download_overture.py
├── data/
│   └── (output GeoJSON files)
├── requirements.txt
├── README.md
└── .gitignore
```

## Configuration
- **Bounding Box:** [-73.8, 40.4, -73.33, 40.93] (NYC area)
- **Data Types:** water, land
- **Output Format:** GeoJSON
- **API:** Overture Maps API
