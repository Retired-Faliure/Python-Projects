""""Create an interactive map of Munich and selected landmarks with Folium."""

from pathlib import Path
import argparse
import webbrowser

import folium
from folium.plugins import Fullscreen, MarkerCluster, MeasureControl


MUNICH_CENTER = (48.1351, 11.5820)

LANDMARKS = [
    {"name": "Marienplatz", "coordinates": (48.1374, 11.5755), "category": "Historic city centre", "description": "Munich's central square, known for the New Town Hall.", "color": "red"},
    {"name": "Frauenkirche", "coordinates": (48.1386, 11.5738), "category": "Architecture", "description": "The cathedral recognised by its distinctive twin towers.", "color": "purple"},
    {"name": "English Garden", "coordinates": (48.1642, 11.6055), "category": "Park", "description": "A large urban park with walking paths and open green spaces.", "color": "green"},
    {"name": "BMW Welt", "coordinates": (48.1770, 11.5560), "category": "Museum and exhibition", "description": "A visitor attraction focused on BMW vehicles and mobility.", "color": "blue"},
    {"name": "Nymphenburg Palace", "coordinates": (48.1582, 11.5030), "category": "Palace", "description": "A historic palace complex surrounded by extensive gardens.", "color": "cadetblue"},
]


def build_map() -> folium.Map:
    """Build and return the interactive Munich map."""
    city_map = folium.Map(location=MUNICH_CENTER, zoom_start=12, tiles=None, control_scale=True)
    folium.TileLayer(tiles="OpenStreetMap", name="Street map", control=True).add_to(city_map)
    folium.TileLayer(tiles="CartoDB positron", name="Light map", control=True).add_to(city_map)

    folium.Marker(
        location=MUNICH_CENTER,
        tooltip="Munich city centre",
        popup=folium.Popup("<b>Munich</b><br>City-centre reference point", max_width=250),
        icon=folium.Icon(color="darkblue", icon="info-sign"),
    ).add_to(city_map)

    landmark_group = folium.FeatureGroup(name="Munich landmarks", show=True)
    marker_cluster = MarkerCluster(name="Landmark clusters").add_to(landmark_group)
    for landmark in LANDMARKS:
        popup_html = (
            f"<b>{landmark['name']}</b><br>"
            f"<i>{landmark['category']}</i><br>"
            f"{landmark['description']}"
        )
        folium.Marker(
            location=landmark["coordinates"],
            tooltip=landmark["name"],
            popup=folium.Popup(popup_html, max_width=300),
            icon=folium.Icon(color=landmark["color"], icon="map-marker"),
        ).add_to(marker_cluster)

    landmark_group.add_to(city_map)
    Fullscreen(position="topright", title="Enter fullscreen", title_cancel="Exit fullscreen").add_to(city_map)
    MeasureControl(position="bottomleft", primary_length_unit="kilometers").add_to(city_map)
    folium.LayerControl(collapsed=False).add_to(city_map)
    all_points = [MUNICH_CENTER] + [item["coordinates"] for item in LANDMARKS]
    city_map.fit_bounds(all_points, padding=(25, 25))
    return city_map


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate an interactive Folium map of Munich, Germany.")
    parser.add_argument("-o", "--output", type=Path, default=Path("munich_map.html"), help="HTML output file (default: munich_map.html)")
    parser.add_argument("--open", action="store_true", help="Open the generated map in your default browser.")
    args = parser.parse_args()

    output_path = args.output.expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    build_map().save(str(output_path))
    print(f"Map created successfully: {output_path}")
    if args.open:
        webbrowser.open(output_path.as_uri())


if __name__ == "__main__":
    main()
