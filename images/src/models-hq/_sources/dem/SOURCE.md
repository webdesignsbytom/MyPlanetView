# Elevation tiles (real terrain)

Ground heights for the natural landmarks' dioramas, read by `elevation()` in `../../hq.py`: Mapzen's
Terrain Tiles (terrarium format, zoom 14, about 8 m a pixel, or zoom 12, about 30 m), from the Registry of Open Data on AWS,
https://registry.opendata.aws/terrain-tiles/ (`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png`),
downloaded 26 Nov 2026, unchanged. Files are `<model>_<zoom>_<x>_<y>.png`.

The tiles are made from open sources, which their documentation asks to be credited:
https://github.com/tilezen/joerd/blob/master/docs/attribution.md. For these models: SRTM (NASA,
public domain) and, for Australia, Geoscience Australia's elevation data (© Commonwealth of Australia
(Geoscience Australia), CC BY 4.0), and, for Europe, EU-DEM ("Produced using Copernicus data and
information funded by the European Union - EU-DEM layers"). Credit wherever the model's picture is
shown: "Terrain: Mapzen Terrain Tiles; SRTM (NASA); © Commonwealth of Australia (Geoscience
Australia), CC BY 4.0; produced using Copernicus data and information funded by the European Union -
EU-DEM layers".

- `table_14_*`: Table Mountain, Cape Town (x 9028–9031, y 9834–9838).
- `uluru_14_*`: Uluru (x 14154–14156, y 9383–9386).
- `vesuvius_12_*`: Vesuvius, behind Pompeii (zoom 12, x 2210–2213, y 1538–1541).
- `sierra_12_*`: the Sierra Nevada, behind the Alhambra (zoom 12, x 2008–2012, y 1591–1594).
- `matterhorn_13_*`: the Matterhorn (zoom 13, x 4269–4271, y 2914–2916).
- `canyon_13_*`: the Grand Canyon at Grand Canyon Village (zoom 13, x 1543–1546, y 3212–3215).
- `kilimanjaro_11_*`: Kilimanjaro, Kibo and Mawenzi (zoom 11, x 1235–1238, y 1040–1042).
- `lijiang_15_*`: Lion Hill and the old town of Lijiang, under Wangu Tower and the Mu Mansion (zoom 15, x 25506–25507, y 13842–13843; SRTM).
- `banaue_15_*`: the amphitheatre of Batad's rice terraces (zoom 15, x 27409–27410, y 14819–14820; SRTM).
- `athos_13_*`: the southern end of Mount Athos, from Agiou Pavlou round the cape to Kafsokalyvia (zoom 13, x 4648–4650, y 3095–3098; SRTM).
- `gto_15_*`: the old town of Guanajuato in its valley, from the Basilica and the University to the hill of El Pípila (zoom 15, x 7167, y 14426; SRTM).
- `mys_15_*`: the hill of Mystras, from the lower town by the Metropolis up to the castle (zoom 15, x 18419–18420, y 12745–12746; SRTM).
