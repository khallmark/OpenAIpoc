#pragma once

#include "library/sp.h"
#include "library/strings.h"

namespace OpenApoc
{

class Data;
class ImageSet;

class PCKLoader
{
  public:
	static sp<ImageSet> load(Data &data, UString PckFilename, UString TabFilename);
	static sp<ImageSet> loadStrat(Data &data, UString PckFilename, UString TabFilename);
	// Every shadow starts at a row of its own. Without atStart they all start at the top, which is
	// what the offsets of craft, units and objects are made for.
	static sp<ImageSet> loadShadow(Data &data, UString PckFilename, UString TabFilename,
	                               bool atStart = false, unsigned shadedIdx = 244);
};

}; // namespace OpenApoc
