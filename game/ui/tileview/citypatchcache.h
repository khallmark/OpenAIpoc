#pragma once

#include "game/ui/tileview/citymesh.h"
#include <map>
#include <tuple>
#ifdef __APPLE__
#include <CommonCrypto/CommonDigest.h>
#include <cstdio>
#include <fstream>
#include <type_traits>
#include <unistd.h>
#endif

namespace OpenApoc::CityPatches
{
struct Patch
{
	int plane, u, v, width, height;
};
using Table = std::map<std::tuple<int, int, int>, std::vector<Patch>>;

#ifdef __APPLE__
// The patch algorithm uses only the solid masks. Positions, paint, and damage
// are applied afterwards. Bump this version when the patch algorithm changes.
constexpr uint32_t version = 1;
using Digest = std::array<unsigned char, CC_SHA256_DIGEST_LENGTH>;
inline Digest fingerprint(const std::vector<CityMesh::Tile> &tiles)
{
	CC_SHA256_CTX hash;
	CC_SHA256_Init(&hash);
	CC_SHA256_Update(&hash, &version, sizeof(version));
	for (const auto &tile : tiles)
		CC_SHA256_Update(&hash, &tile.solid, sizeof(tile.solid));
	Digest result;
	CC_SHA256_Final(result.data(), &hash);
	return result;
}

// A corrupt or incompatible cache is a miss, never a partially loaded mesh.
inline Table load(const std::string &path, const Digest &key, int tileCount)
{
	std::ifstream in(path, std::ios::binary | std::ios::ate);
	const auto bytes = in.tellg();
	if (bytes < std::streamoff(key.size()) || bytes > 64 * 1024 * 1024)
		return {};
	in.seekg(0);
	Digest saved;
	if (!in.read(reinterpret_cast<char *>(saved.data()), saved.size()) || saved != key)
		return {};
	Table table;
	while (in.peek() != EOF)
	{
		int row[4];
		if (!in.read(reinterpret_cast<char *>(row), sizeof(row)))
			return {};
		const auto [id, dir, other, count] = row;
		if (id <= 0 || id >= tileCount || dir < 0 || dir >= 5 || other < -1 || other >= tileCount ||
		    count < 0 || count > 32 * 32 * 16)
			return {};
		auto &parts = table[{id, dir, other}];
		parts.resize(count);
		if (count && !in.read(reinterpret_cast<char *>(parts.data()), count * sizeof(Patch)))
			return {};
		for (const auto &p : parts)
			if (p.plane < 0 || p.plane > (dir == 4 ? 16 : 32) || p.u < 0 || p.v < 0 ||
			    p.width < 1 || p.height < 1 || p.width > 32 || p.height > 32 ||
			    p.u > 32 - p.width || p.v > (dir == 4 ? 32 : 16) - p.height)
				return {};
	}
	return table;
}

template <typename Write> inline void replaceFile(const std::string &path, Write write)
{
	// Atomic replacement keeps a cancelled write from breaking the previous cache.
	std::string tmp = path + ".XXXXXX";
	int fd = mkstemp(tmp.data());
	if (fd < 0)
		return;
	FILE *out = fdopen(fd, "wb");
	if (!out)
	{
		close(fd);
		std::remove(tmp.c_str());
		return;
	}
	const bool ok = write(out);
	if (fclose(out) != 0 || !ok || std::rename(tmp.c_str(), path.c_str()) != 0)
		std::remove(tmp.c_str());
}

inline void save(const std::string &path, const Digest &key, const Table &table)
{
	static_assert(std::is_trivially_copyable_v<Patch>);
	replaceFile(path,
	            [&](FILE *out)
	            {
		            bool ok = fwrite(key.data(), 1, key.size(), out) == key.size();
		            for (const auto &[entry, parts] : table)
		            {
			            const auto [id, dir, other] = entry;
			            int row[] = {id, dir, other, static_cast<int>(parts.size())};
			            if (!ok || fwrite(row, sizeof(row), 1, out) != 1 ||
			                (!parts.empty() && fwrite(parts.data(), sizeof(Patch), parts.size(),
			                                          out) != parts.size()))
			            {
				            ok = false;
				            break;
			            }
		            }
		            return ok;
	            });
}
#endif
} // namespace OpenApoc::CityPatches
