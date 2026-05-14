import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import cartopy.io.shapereader as shpreader
import contextily as ctx
import warnings
warnings.filterwarnings('ignore')

# ISO3 codes for the 50 selected countries
selected_iso3 = {
    'SAU', 'ARM', 'AUT', 'AZE', 'BEL',
    'BLR', 'BGR', 'CAN', 'CHN', 'CYP',
    'KOR', 'HRV', 'DNK', 'SVK', 'SVN',
    'ESP', 'EST', 'PHL', 'FIN', 'FRA',
    'GEO', 'GRC', 'HUN', 'IRL', 'ITA',
    'KAZ', 'LVA', 'LTU', 'LUX', 'MKD',
    'MYS', 'MLT', 'MEX', 'MDA', 'NOR',
    'OMN', 'NLD', 'POL', 'PRT', 'GBR',
    'CZE', 'ROU', 'RUS', 'LKA', 'SWE',
    'CHE', 'TJK', 'TUR', 'TKM', 'UKR'
}

# --- Crear figura con proyección Mercator (necesaria para contextily) ---
fig = plt.figure(figsize=(20, 11), facecolor='#0d1b2a')
ax = fig.add_subplot(1, 1, 1, projection=ccrs.Mercator())
ax.set_facecolor('#0d1b2a')

# Limitar la vista al mundo sin los polos extremos
ax.set_extent([-170, 180, -60, 80], crs=ccrs.PlateCarree())

# --- Añadir tiles de satélite como fondo ---
# Opciones de proveedor (prueba el que funcione mejor):
# ctx.providers.Esri.WorldImagery          <- satélite Esri (recomendado)
# ctx.providers.Stamen.Terrain             <- relieve
# ctx.providers.CartoDB.DarkMatter         <- oscuro sin satélite
try:
    ctx.add_basemap(
        ax,
        crs=ccrs.Mercator(),
        source=ctx.providers.Esri.WorldImagery,
        zoom=3,
        attribution=False,
    )
    print("Tiles de satélite cargados correctamente")
except Exception as e:
    print(f"Error cargando tiles: {e}")
    print("Usando fondo oscuro alternativo...")
    ax.add_feature(cfeature.OCEAN, facecolor='#1a3a5c', zorder=0)
    ax.add_feature(cfeature.LAND,  facecolor='#2c3e50', zorder=1)

# --- Cargar y dibujar países ---
shpfilename = shpreader.natural_earth(
    resolution='110m',
    category='cultural',
    name='admin_0_countries'
)
reader   = shpreader.Reader(shpfilename)
countries = list(reader.records())

for country in countries:
    iso = country.attributes.get('ADM0_A3', '')
    if iso in selected_iso3:
        ax.add_geometries(
            [country.geometry],
            ccrs.PlateCarree(),
            facecolor='#e74c3c',
            edgecolor='#ffffff',
            linewidth=0.7,
            alpha=0.65,      # semitransparente para que se vea el satélite debajo
            zorder=3,
        )
    else:
        ax.add_geometries(
            [country.geometry],
            ccrs.PlateCarree(),
            facecolor='none',
            edgecolor='#aaaaaa',
            linewidth=0.25,
            zorder=2,
        )

# Fronteras y costas encima
ax.add_feature(cfeature.BORDERS,    linewidth=0.35, edgecolor='#cccccc', zorder=4)
ax.coastlines(resolution='110m',    color='#dddddd', linewidth=0.5,       zorder=5)

# --- Título ---
ax.set_title(
    'Distribución geográfica de los 50 países seleccionados para el análisis',
    color='white',
    fontsize=14,
    fontweight='bold',
    pad=14,
    fontfamily='DejaVu Sans'
)

# --- Leyenda ---
selected_patch = mpatches.Patch(
    facecolor='#e74c3c', edgecolor='white',
    linewidth=0.8, alpha=0.75,
    label='Países seleccionados (n = 50)'
)
other_patch = mpatches.Patch(
    facecolor='none', edgecolor='#aaaaaa',
    linewidth=0.5,
    label='Resto de países'
)
ax.legend(
    handles=[selected_patch, other_patch],
    loc='lower left',
    fontsize=11,
    framealpha=0.4,
    facecolor='#0d1b2a',
    edgecolor='#2e5f8a',
    labelcolor='white',
    borderpad=0.9,
    handlelength=1.5,
)

# --- Nota fuente ---
fig.text(
    0.99, 0.01,
    'Fuente: World Development Indicators, Banco Mundial  |  Mapa base: Esri World Imagery',
    ha='right', va='bottom',
    fontsize=7.5, color='#aaaaaa', style='italic'
)

plt.tight_layout(pad=0.5)
plt.savefig(
    'mapa_paises_satelite.png',
    dpi=250,
    bbox_inches='tight',
    facecolor='#0d1b2a',
    edgecolor='none'
)
plt.close()
print("Mapa guardado como mapa_paises_satelite.png")