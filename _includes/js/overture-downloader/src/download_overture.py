#!/usr/bin/env python3
"""
Download Overture Maps data (water and land features) from Wherobots S3 bucket.
Filters by bounding box and saves output as GeoJSON files.
"""

import json
import boto3
from botocore import UNSIGNED
from botocore.config import Config
import geopandas as gpd
import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Wherobots S3 bucket configuration
S3_BUCKET = "wherobots-open-data-prod"
S3_PREFIX = "community/overture_maps_foundation"

# Define the bounding box: [minX, minY, maxX, maxY]
# NYC area: [-73.8, 40.4, -73.33, 40.93]
BBOX = [-73.8, 40.4, -73.33, 40.93]
MIN_LONG, MIN_LAT, MAX_LONG, MAX_LAT = BBOX

# Feature types to download
FEATURE_TYPES = ["water", "land"]

# Output directory
OUTPUT_DIR = Path(__file__).parent.parent / "data"
OUTPUT_DIR.mkdir(exist_ok=True)

# Initialize S3 client (public bucket - no credentials required)
# The Wherobots bucket allows public access
s3_client = boto3.client(
    's3',
    region_name='us-west-2',
    config=Config(signature_version=UNSIGNED)
)


def get_s3_paths_for_feature(feature_type: str, max_files: int = 3) -> List[str]:
    """
    Get parquet files from S3 for a feature type.
    Tries multiple methods to handle restricted list access.
    
    Args:
        feature_type: Type of features (e.g., "water", "land")
        max_files: Maximum number of files to retrieve
    
    Returns:
        List of S3 object keys
    """
    prefix = f"{S3_PREFIX}/base_{feature_type}/release/2024-12-19.0/theme=base/type={feature_type}/"
    logger.info(f"Searching S3 for {feature_type} data...")
    
    paths = []
    
    try:
        # Try to list objects
        response = s3_client.list_objects_v2(
            Bucket=S3_BUCKET,
            Prefix=prefix,
            MaxKeys=max_files + 10
        )
        
        if 'Contents' in response:
            for obj in response['Contents']:
                if obj['Key'].endswith('.parquet'):
                    paths.append(obj['Key'])
                    if len(paths) >= max_files:
                        break
    
    except Exception as e:
        logger.warning(f"Could not list S3 objects: {e}")
        logger.info("Trying alternative access methods...")
        
        # Try common file naming patterns for Overture Maps
        for i in range(max_files + 5):
            test_key = f"{prefix}{i:05d}-00000000-0000-0000-0000-000000000000.parquet"
            try:
                s3_client.head_object(Bucket=S3_BUCKET, Key=test_key)
                paths.append(test_key)
                logger.info(f"Found: {test_key}")
                if len(paths) >= max_files:
                    break
            except:
                continue
    
    if not paths:
        logger.warning(f"Could not find any {feature_type} parquet files")
    else:
        logger.info(f"Found {len(paths)} {feature_type} files")
    
    return paths


def download_s3_parquet(s3_key: str) -> Optional[pd.DataFrame]:
    """
    Download and read a parquet file from S3.
    
    Args:
        s3_key: S3 object key
    
    Returns:
        DataFrame with the parquet data or None if failed
    """
    try:
        logger.info(f"Downloading {s3_key}...")
        s3_url = f"s3://{S3_BUCKET}/{s3_key}"
        # Use anonymous access with storage_options
        df = pd.read_parquet(s3_url, storage_options={'anon': True})
        logger.info(f"Downloaded {len(df)} rows from {s3_key}")
        return df
    except Exception as e:
        logger.error(f"Error downloading {s3_key}: {e}")
        return None


def filter_by_bbox(gdf: gpd.GeoDataFrame, bbox: List[float]) -> gpd.GeoDataFrame:
    """
    Filter GeoDataFrame by bounding box.
    
    Args:
        gdf: GeoDataFrame with geometry column
        bbox: [minX, minY, maxX, maxY]
    
    Returns:
        Filtered GeoDataFrame
    """
    min_long, min_lat, max_long, max_lat = bbox
    return gdf.cx[min_long:max_long, min_lat:max_lat]


def download_overture_data(feature_type: str, bbox: List[float]) -> Optional[gpd.GeoDataFrame]:
    """
    Download Overture Maps data for a given feature type and bounding box from S3.
    
    Args:
        feature_type: Type of features to download (e.g., "water", "land")
        bbox: Bounding box [minX, minY, maxX, maxY]
    
    Returns:
        GeoDataFrame with features or None if failed
    """
    logger.info(f"Downloading {feature_type} data for bbox {bbox}...")
    
    # Get list of parquet files for this feature type
    s3_paths = get_s3_paths_for_feature(feature_type)
    
    if not s3_paths:
        logger.warning(f"No S3 files found for {feature_type}")
        return None
    
    logger.info(f"Found {len(s3_paths)} parquet files for {feature_type}")
    
    # Download and combine parquet files
    all_data = []
    for s3_key in s3_paths[:3]:  # Limit to first 3 files for testing
        df = download_s3_parquet(s3_key)
        if df is not None:
            all_data.append(df)
    
    if not all_data:
        logger.warning(f"Could not download any {feature_type} data")
        return None
    
    # Combine all dataframes
    combined_df = pd.concat(all_data, ignore_index=True)
    logger.info(f"Combined {len(combined_df)} total {feature_type} features")
    
    # Convert to GeoDataFrame if it has geometry
    try:
        gdf = gpd.GeoDataFrame(combined_df, geometry='geometry', crs='EPSG:4326')
        
        # Filter by bbox
        filtered_gdf = filter_by_bbox(gdf, bbox)
        logger.info(f"Filtered to {len(filtered_gdf)} features in bbox")
        
        return filtered_gdf
    except Exception as e:
        logger.error(f"Error creating GeoDataFrame: {e}")
        return None


def save_geojson(gdf: gpd.GeoDataFrame, feature_type: str, bbox: List[float]):
    """
    Save GeoDataFrame as GeoJSON file.
    
    Args:
        gdf: GeoDataFrame with features
        feature_type: Type of features
        bbox: Bounding box used for filtering
    """
    if gdf is None or len(gdf) == 0:
        logger.info(f"No {feature_type} features to save")
        return
    
    output_file = OUTPUT_DIR / f"{feature_type}_{bbox[0]}_{bbox[1]}_{bbox[2]}_{bbox[3]}.geojson"
    
    gdf.to_file(output_file, driver='GeoJSON')
    logger.info(f"Saved {len(gdf)} {feature_type} features to {output_file}")


def main():
    """Main function to download and save Overture Maps data from S3."""
    logger.info("=" * 60)
    logger.info("Overture Maps Downloader (S3 - Wherobots)")
    logger.info(f"Bounding Box: {BBOX}")
    logger.info(f"Feature Types: {', '.join(FEATURE_TYPES)}")
    logger.info(f"S3 Bucket: {S3_BUCKET}")
    logger.info("=" * 60)
    logger.info("")
    
    for feature_type in FEATURE_TYPES:
        logger.info(f"Processing {feature_type}...")
        gdf = download_overture_data(feature_type, BBOX)
        save_geojson(gdf, feature_type, BBOX)
        logger.info("")
    
    logger.info("Download complete!")


if __name__ == "__main__":
    main()
