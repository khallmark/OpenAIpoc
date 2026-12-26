set -x
cd /home/user/toronto-src
curl -sSfL --retry 5 -C - -o centreline.gpkg https://ckan0.cf.opendata.inter.prod-toronto.ca/dataset/1d079757-377b-4564-82df-eb5638583bfb/resource/07b7d034-98a8-4666-be76-8450d6395c53/download/centreline-version-2-2952.gpkg
curl -sSfL --retry 5 -C - -o massing.zip https://ckan0.cf.opendata.inter.prod-toronto.ca/dataset/387b2e3b-2a76-4199-8b3b-0b7d22e2ec10/resource/667237d6-4d3c-4cf3-8cb7-e91c48d59375/download/3dmassingshapefile_2025_wgs84.zip
curl -sSfL --retry 5 -C - -o multipatch.zip https://ckan0.cf.opendata.inter.prod-toronto.ca/dataset/387b2e3b-2a76-4199-8b3b-0b7d22e2ec10/resource/9925f118-2bae-4da5-aa23-41797e33eb5c/download/3dmassingmultipatch_2026_wgs84.zip
mkdir -p massing multipatch lidar
python3 -I -m zipfile -e massing.zip massing
python3 -I -m zipfile -e multipatch.zip multipatch
echo fetched
