#pragma once

#include "game/ui/tileview/citypatchcache.h"

#ifdef __APPLE__
#include <cstring>
namespace OpenApoc
{
// Cache the filled palette indices, before the renderer applies day/night colours.
// Only the three input sprites affect paintTile. A layout can select different
// donors after damage, so keep multiple variants of the same facade.
class CityPaintCache
{
	using Digest = CityPatches::Digest;
	using Tile = CityMesh::Tile;
	using Paint = decltype(Tile::paint);
	static constexpr uint32_t version = 1;
	static constexpr size_t limit = 4096;
	std::map<Digest, Paint> entries;
	bool dirty = false;

	static Digest key(const Tile &tile, const Tile &below, const Tile &above)
	{
		CC_SHA256_CTX hash;
		CC_SHA256_Init(&hash);
		CC_SHA256_Update(&hash, &version, sizeof(version));
		for (auto input : {&tile, &below, &above})
			CC_SHA256_Update(&hash, input->sprite.data(), input->sprite.size());
		Digest result;
		CC_SHA256_Final(result.data(), &hash);
		return result;
	}

  public:
	void load(const std::string &path)
	{
		std::ifstream in(path, std::ios::binary | std::ios::ate);
		const auto size = in.tellg();
		constexpr size_t row = sizeof(Digest) + sizeof(Paint);
		if (size <= std::streamoff(sizeof(Digest)) ||
		    size > std::streamoff(sizeof(Digest) + limit * row))
			return;
		const size_t bytes = static_cast<size_t>(size) - sizeof(Digest);
		if (bytes % row)
			return;
		in.seekg(0);
		Digest expected, actual;
		std::vector<char> data(bytes);
		if (!in.read(reinterpret_cast<char *>(expected.data()), expected.size()) ||
		    !in.read(data.data(), bytes))
			return;
		CC_SHA256(data.data(), bytes, actual.data());
		if (expected != actual)
			return;
		for (size_t pos = 0; pos < bytes; pos += row)
		{
			Digest id;
			std::memcpy(id.data(), data.data() + pos, id.size());
			std::memcpy(entries[id].data(), data.data() + pos + id.size(), sizeof(Paint));
		}
	}

	template <typename PaintTile>
	void apply(Tile &tile, const Tile &below, const Tile &above, PaintTile paint)
	{
		const auto id = key(tile, below, above);
		auto it = entries.find(id);
		if (it != entries.end())
		{
			tile.paint = it->second;
			return;
		}
		paint(tile, below, above);
		if (entries.size() >= limit)
			entries.clear();
		entries.emplace(id, tile.paint);
		dirty = true;
	}

	void save(const std::string &path) const
	{
		if (!dirty)
			return;
		CityPatches::replaceFile(
		    path,
		    [&](FILE *out)
		    {
			    Digest checksum;
			    CC_SHA256_CTX hash;
			    CC_SHA256_Init(&hash);
			    if (std::fseek(out, checksum.size(), SEEK_SET))
				    return false;
			    for (const auto &[id, paint] : entries)
			    {
				    CC_SHA256_Update(&hash, id.data(), id.size());
				    CC_SHA256_Update(&hash, paint.data(), paint.size());
				    if (fwrite(id.data(), 1, id.size(), out) != id.size() ||
				        fwrite(paint.data(), 1, paint.size(), out) != paint.size())
					    return false;
			    }
			    CC_SHA256_Final(checksum.data(), &hash);
			    return !std::fseek(out, 0, SEEK_SET) &&
			           fwrite(checksum.data(), 1, checksum.size(), out) == checksum.size();
		    });
	}
};
} // namespace OpenApoc
#endif
