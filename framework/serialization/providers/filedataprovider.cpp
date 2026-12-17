#include "framework/serialization/providers/filedataprovider.h"
#include "framework/filesystem.h"
#include "framework/logger.h"
#include "library/strings.h"
#include <cstdint>
#include <fstream>
#include <limits>

namespace OpenApoc
{
bool FileDataProvider::openArchive(const UString &path, bool write)
{
	std::error_code error;
	if (write)
	{
		fs::create_directories(path, error);
	}
	if (error || !fs::is_directory(path, error))
	{
		LogWarning("Failed to open directory \"{0}\"", path);
		return false;
	}
	archivePath = path;
	return true;
}
bool FileDataProvider::readDocument(const UString &path, UString &result)
{
	std::string documentPath = (static_cast<fs::path>(archivePath) / path).string();
	std::error_code error;
	if (!fs::is_regular_file(documentPath, error))
	{
		return false;
	}
	std::ifstream in(documentPath, std::ios::binary | std::ios::ate);
	if (!in)
	{
		LogInfo("File \"{0}\" not found in \"{1}\"", path, archivePath);
		return false;
	}
	// Read it in one go: copying the stream buffer (oss << in.rdbuf()) goes a character at a time
	// in MSVC's library
	const std::streamoff size = in.tellg();
	if (size < 0 || size > std::numeric_limits<std::streamsize>::max() ||
	    static_cast<std::uintmax_t>(size) > result.max_size())
	{
		LogWarning("Failed to read \"{0}\" in \"{1}\"", path, archivePath);
		return false;
	}
	result.resize(static_cast<size_t>(size));
	in.seekg(0);
	if (!in.read(result.data(), static_cast<std::streamsize>(size)))
	{
		LogWarning("Failed to read \"{0}\" in \"{1}\"", path, archivePath);
		return false;
	}
	return true;
}

bool FileDataProvider::saveDocument(const UString &path, const UString &contents)
{
	if (contents.size() > static_cast<std::uintmax_t>(std::numeric_limits<std::streamsize>::max()))
	{
		return false;
	}
	fs::path documentPath = (static_cast<fs::path>(archivePath) / path);
	fs::path directoryPath = documentPath.parent_path();
	std::error_code error;
	fs::create_directories(directoryPath, error);
	if (error)
	{
		LogWarning("Failed to create directory \"{0}\": {1}", directoryPath.string(),
		           error.message());
		return false;
	}
	std::ofstream out(documentPath.string(), std::ios::binary | std::ios::trunc);
	if (!out)
	{
		LogWarning("Failed to open \"{0}\" for writing", documentPath.string());
		return false;
	}
	out.write(contents.data(), static_cast<std::streamsize>(contents.size()));
	out.close();
	return !out.fail();
}
bool FileDataProvider::finalizeSave() { return true; }
} // namespace OpenApoc
