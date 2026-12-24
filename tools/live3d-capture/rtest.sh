ls -la /tmp/ct | head -5
for i in 1 2 3; do ctest --test-dir /tmp/ct -R 'test_tile_renderer|test_city_explorer' 2>&1 | grep -E 'Test +#|tests passed'; done
