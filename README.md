# Image Inventory

Image Inventory creates a CSV list of common raster images in a directory. Each row contains a relative path, format, pixel width, pixel height, and file size in bytes. It reads image headers without decoding pixel data and uses only the Python standard library.

## Usage

Python 3.10 or newer is required.

```bash
python image_inventory.py ./assets --output images.csv
python image_inventory.py ./assets --recursive --min-width 1200
python image_inventory.py ./assets --recursive > images.csv
```

The scanner recognizes PNG, JPEG, GIF, BMP, and WebP. It can scan one directory level or include subdirectories with `--recursive`. Minimum width and height filters are optional. Without `--output`, CSV is written to standard output.

## Notes

The tool only reads image headers, so it does not verify that every pixel can be decoded. Unsupported formats and files without recognized image headers are skipped. File paths are relative to the scanned directory so the CSV can be moved with the directory tree.

## License

MIT
