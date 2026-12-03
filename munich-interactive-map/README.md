# Munich Interactive Map

An interactive map of Munich, Germany, built with **Python** and **Folium**. The original single-marker map has been expanded into a landmark explorer with clustered markers, switchable basemaps, measurement tools, and fullscreen viewing.

## Features

- Munich city-centre reference marker
- Five example landmarks: Marienplatz, Frauenkirche, English Garden, BMW Welt, and Nymphenburg Palace
- Marker clustering to keep nearby markers readable
- OpenStreetMap and CartoDB Positron basemap choices
- Informative popups and hover tooltips
- Fullscreen control and distance measurement
- Configurable HTML output path and optional browser opening

## Requirements

- Python 3.9 or newer
- pip

## Installation

Create and activate a virtual environment (recommended):

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\\Scripts\\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Generate `munich_map.html` in the current directory:

```bash
python map.py
```

Choose an output path:

```bash
python map.py --output output/munich.html
```

Generate and open the map in your default browser:

```bash
python map.py --open
```

## Project structure

```text
munich-interactive-map/
├── map.py
├── requirements.txt
└── README.md
```

## How it works

- `build_map()` creates the Folium map, basemaps, landmarks, and interactive controls.
- `main()` handles command-line options, creates the output directory, and saves the HTML file.
- Add another location by appending an entry to the `LANDMARKS` list in `map.py`.

The generated HTML loads map tiles and supporting JavaScript/CSS from online services, so an internet connection is needed when viewing the map.

## Data and attribution

The landmark coordinates are example locations included in the source code. The default street-map layer is OpenStreetMap and its attribution is displayed on the map. Review the selected tile provider's terms before commercial use.

## License

For learning and personal portfolio use. Add a formal license before redistributing the project under specific open-source terms.
