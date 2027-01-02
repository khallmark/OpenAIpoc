#include "framework/logger.h"
#include "framework/os/app_paths.h"
#include "framework/os/file_picker.h"

#import <AppKit/AppKit.h>

namespace OpenApoc
{

namespace
{
// Keep a private ISO across app updates. A directory or CUE may reference siblings,
// so those selections stay in place. Never replace an existing image.
UString importDisc(NSURL *source)
{
	const UString selected(source.path.UTF8String);
	if (![source.pathExtension.lowercaseString isEqual:@"iso"] || isPortableMode() ||
	    !cdPathLooksValid(selected))
		return selected;
	const auto pref = physfsPrefDir();
	if (pref.empty())
		return selected;
	const auto dest = joinDir(pref, "cd.iso");
	auto fm = NSFileManager.defaultManager;
	NSString *path = @(dest.c_str());
	if ([fm fileExistsAtPath:path])
		return selected;
	NSString *stage = [path stringByAppendingFormat:@".%@.iso", NSUUID.UUID.UUIDString];
	NSError *error = nil;
	if ([fm copyItemAtPath:source.URLByResolvingSymlinksInPath.path toPath:stage error:&error])
	{
		if (cdPathLooksValid(stage.UTF8String) && [fm moveItemAtPath:stage
		                                                      toPath:path
		                                                       error:&error])
			return dest;
		[fm removeItemAtPath:stage error:nil];
	}
	LogWarning("Could not copy the ISO into Application Support. Using the selected file.");
	return selected;
}
} // namespace

UString pickCdPath()
{
	__block UString result;
	auto runPanel = ^{
	  @autoreleasepool
	  {
		  NSOpenPanel *panel = [NSOpenPanel openPanel];
		  panel.canChooseFiles = YES;
		  panel.canChooseDirectories = YES;
		  panel.allowsMultipleSelection = NO;
		  panel.canCreateDirectories = NO;
		  panel.title = @"Select X-COM Apocalypse CD";
		  panel.message = @"Choose the original game ISO, CUE sheet, or an extracted CD folder "
			              @"(must contain music/ or xcom3/). The game copies a new ISO to "
			              @"Application Support and prepares 3D battles locally.";
		  panel.allowedFileTypes = @[ @"iso", @"cue", @"bin" ];
		  const NSModalResponse response = [panel runModal];
		  if (response == NSModalResponseOK && panel.URLs.count > 0)
		  {
			  NSString *path = panel.URLs.firstObject.path;
			  if (path)
			  {
				  result = importDisc(panel.URLs.firstObject);
			  }
		  }
	  }
	};

	if ([NSThread isMainThread])
	{
		runPanel();
	}
	else
	{
		dispatch_sync(dispatch_get_main_queue(), runPanel);
	}

	if (result.empty())
	{
		LogWarning("CD path picker cancelled");
	}
	else
	{
		LogInfo("CD path picker selected \"{0}\"", result);
	}
	return result;
}

} // namespace OpenApoc
