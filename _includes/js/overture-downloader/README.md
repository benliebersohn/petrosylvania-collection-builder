# Overture Maps Downloader

A Python project to download and process Overture Maps data (water and land features) from the Wherobots S3 bucket using bounding boxes and save as GeoJSON files.

## Project Overview

This tool downloads geospatial data from the [Overture Maps](https://www.overturemaps.org/) via [Wherobots](https://www.wherobots.com/) public S3 bucket for specified geographic areas and saves the results as GeoJSON files for use in GIS applications and web mapping projects.

## Features

- Download water and land features from Wherobots S3 bucket
- Filter data by bounding box (bbox)
- Save results as GeoJSON format
- Support for batch processing multiple feature types
- Handles restricted S3 access with multiple fallback methods

## Installation

### Prerequisites

- Python 3.8+
- pip
- (Optional) AWS credentials configured for authenticated access to S3

### Setup

1. Clone or navigate to this project directory
2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

```bash
python src/download_overture.py
```

This will attempt to download water and land features for the default bounding box (NYC area: [-73.8, 40.4, -73.33, 40.93]).

### Customizing the Bounding Box

Edit the `BBOX` variable in `src/download_overture.py`:

```python
BBOX = [min_longitude, min_latitude, max_longitude, max_latitude]
```

Example for San Francisco:
```python
BBOX = [-122.5, 37.7, -122.4, 37.8]
```

### Adding Additional Feature Types

Edit the `FEATURE_TYPES` list in `src/download_overture.py`:

```python
FEATURE_TYPES = ["water", "land", "building", "transportation"]
```

## Output

Downloaded data is saved as GeoJSON files in the `data/` directory:
- `water_minX_minY_maxX_maxY.geojson`
- `land_minX_minY_maxX_maxY.geojson`

Each file contains a FeatureCollection with all downloaded features and the bounding box metadata.

## S3 Access

### Public Access
The Wherobots S3 bucket (`wherobots-open-data-prod`) contains publicly available Overture Maps data. The script uses anonymous S3 access by default.

**Data Location:** `s3://wherobots-open-data-prod/community/overture_maps_foundation/base_{feature_type}/release/2024-12-19.0/`

### Authentication (if needed)
If you have AWS credentials with appropriate access:
1. Configure AWS credentials:
   ```bash
   aws configure
   ```
2. Remove the `signature_version=UNSIGNED` from the S3 client initialization in `download_overture.py`

## Troubleshooting

### "Access Denied" errors
- The public bucket may have restricted list access. The script will try to discover files using file patterns.
- For guaranteed access, configure AWS credentials as described above.

### No parquet files found
- Verify the S3 paths and release dates in the script match current Overture Maps releases
- Check the Wherobots documentation for updated data locations

### Large file downloads
- The script currently limits downloads to the first 3 matching files to avoid excessive data transfer
- Increase `max_files` parameter in `get_sample_s3_files()` for more comprehensive downloads

## Alternative Methods

### Using Overture Maps API
The original script used the Overture Maps HTTP API. This requires registration but offers more control:
- Register at https://www.overturemaps.org/
- Modify the script to use API endpoints instead

### Downloading via AWS CLI
```bash
aws s3 cp s3://wherobots-open-data-prod/community/overture_maps_foundation/base_water/release/2024-12-19.0/ . --recursive --no-sign-request
```

## API Documentation

For more information about Overture Maps data:
- [Overture Maps Documentation](https://docs.overturemaps.org/)
- [Wherobots Documentation](https://www.wherobots.com/resources/)
- [Overture Maps Data Schema](https://docs.overturemaps.org/schema/schema-overview/)

## Requirements

See `requirements.txt` for all dependencies:
- `requests` - HTTP library for API calls
- `geopandas` - Geospatial data handling
- `shapely` - Geometric objects
- `pandas` - Data manipulation
- `pyproj` - Projection transformations
- `boto3` - AWS S3 access
- `pyarrow` - Parquet file support

## Project Structure

```
overture-downloader/
├── src/
│   └── download_overture.py    # Main download script
├── data/                        # Output GeoJSON files
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── .gitignore                   # Git ignore rules
└── .github/
    └── copilot-instructions.md  # Setup instructions
```

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

