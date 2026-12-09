"""Arranges the Zenodo input package (inputs/ folder of zenodo_inputs.zip) into the 01_brutos/ and 02_grade/
layout expected by the scripts. Usage, from the repository root:  python 09_scripts/00_setup_inputs.py path/to/inputs
The original SICAR polygons are not archived, so 17_car_rasterize.py is replaced by the CAR rasters copied here."""
import shutil, sys
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else "inputs")
dst = Path("01_brutos"); grid = Path("02_grade")
folders = {"A1_GHI_LABREN_INPE": "A1_GHI_LABREN", "A2_temperature_IPEF": "A2_temperatura_IPEF",
           "C1C2_grid_substations_EPE": "C1C2_rede_subestacoes_EPE", "C3_roads_IBGE_BC250": "C3_rodovias_BR",
           "exclusions": "exclusoes", "boundaries_IBGE": "limites_IBGE", "PV_plants_EPE": "validacao_UFV_EPE"}
for a, b in folders.items():
    shutil.copytree(src / a, dst / b, dirs_exist_ok=True); print(f"{a} -> 01_brutos/{b}")
car = src / "CAR"
(dst / "CAR_regioes").mkdir(parents=True, exist_ok=True); (dst / "CAR_shp").mkdir(parents=True, exist_ok=True); grid.mkdir(exist_ok=True)
for a, b in {"CAR_region_Southeast.tif": "4bb13b01-sudeste_area.tif", "CAR_region_South.tif": "6d0e890a-Sul_R.tif",
             "CAR_region_CentreWest.tif": "9a7d7e02-Centro_oeste_R.tif"}.items():
    shutil.copy2(car / a, dst / "CAR_regioes" / b)
shutil.copy2(car / "CAR_BA_raster_author.tif", dst / "CAR_shp" / "CAR_BA_raster.tif")
for f in (car / "states_rasterized_0004deg").glob("CAR_*.tif"):
    shutil.copy2(f, grid / f.name)
print("CAR rasters copied; skip 17_car_rasterize.py and run 18_tabela4.py directly.")
