#include "framework/logger.h"
#include "framework/os/app_paths.h"
#include "framework/os/file_picker.h"

#import <UIKit/UIKit.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>

@interface OpenApocCdPickerDelegate : NSObject <UIDocumentPickerDelegate>
// Called with an empty array when the player cancels.
@property(nonatomic, copy) void (^onPicked)(NSArray<NSURL *> *);
@end

@implementation OpenApocCdPickerDelegate
- (void)documentPicker:(UIDocumentPickerViewController *)controller
    didPickDocumentsAtURLs:(NSArray<NSURL *> *)urls
{
	(void)controller;
	self.onPicked(urls);
}

- (void)documentPickerWasCancelled:(UIDocumentPickerViewController *)controller
{
	(void)controller;
	self.onPicked(@[]);
}
@end

namespace OpenApoc
{
static NSString *documentsDirectory()
{
	NSArray<NSURL *> *dirs = [[NSFileManager defaultManager] URLsForDirectory:NSDocumentDirectory
	                                                                inDomains:NSUserDomainMask];
	return dirs.firstObject.path;
}

UString iosDocumentsPath()
{
	const char *path = documentsDirectory().UTF8String;
	return path ? path : "";
}

namespace
{

UString firstDocumentCdPath()
{
	NSString *docs = documentsDirectory();
	if (!docs)
	{
		return "";
	}
	const UString docsPath([docs UTF8String]);
	const UString direct = joinDir(docsPath, "cd.iso");
	if (cdPathLooksValid(direct))
	{
		return direct;
	}
	NSError *error = nil;
	NSArray<NSString *> *entries =
	    [[NSFileManager defaultManager] contentsOfDirectoryAtPath:docs error:&error];
	for (NSString *entry in entries)
	{
		const UString candidate = joinDir(docsPath, [entry UTF8String]);
		if (cdPathLooksValid(candidate))
		{
			return candidate;
		}
	}
	return "";
}

// UIKit is still turning the screen to landscape when SDL calls main(), and a view presented
// during that keeps the portrait width. Give it a few seconds to become active and settle.
void waitForScene()
{
	NSDate *const limit = [NSDate dateWithTimeIntervalSinceNow:5];
	const bool isPad = UIDevice.currentDevice.userInterfaceIdiom == UIUserInterfaceIdiomPad;
	while (limit.timeIntervalSinceNow > 0)
	{
		for (UIScene *scene in UIApplication.sharedApplication.connectedScenes)
		{
			if ([scene isKindOfClass:[UIWindowScene class]] &&
			    scene.activationState == UISceneActivationStateForegroundActive &&
			    (isPad ||
			     UIInterfaceOrientationIsLandscape(((UIWindowScene *)scene).interfaceOrientation)))
			{
				return;
			}
		}
		[[NSRunLoop currentRunLoop] runMode:NSDefaultRunLoopMode
		                         beforeDate:[NSDate dateWithTimeIntervalSinceNow:0.05]];
	}
}

UIViewController *topViewController()
{
	UIWindow *window = nil;
	if (@available(iOS 13.0, *))
	{
		for (UIScene *scene in UIApplication.sharedApplication.connectedScenes)
		{
			if ([scene isKindOfClass:[UIWindowScene class]] &&
			    scene.activationState == UISceneActivationStateForegroundActive)
			{
				for (UIWindow *candidate in ((UIWindowScene *)scene).windows)
				{
					if (candidate.isKeyWindow)
					{
						window = candidate;
						break;
					}
				}
			}
		}
	}
	if (!window)
	{
		window = UIApplication.sharedApplication.windows.firstObject;
	}
	UIViewController *vc = window.rootViewController;
	while (vc.presentedViewController)
	{
		vc = vc.presentedViewController;
	}
	return vc;
}

// Run the main run loop until a UIKit callback sets the flag.
void waitFor(const bool &done)
{
	while (!done)
	{
		[[NSRunLoop currentRunLoop] runMode:NSDefaultRunLoopMode
		                         beforeDate:[NSDate dateWithTimeIntervalSinceNow:0.05]];
	}
}

// Move the picker's copies into Documents and return the one the game can read, or an empty
// string. They are checked in a staging directory first, so a wrong choice never replaces or
// leaves behind anything in the folder the player sees in Files.
UString importCd(NSArray<NSURL *> *urls)
{
	NSFileManager *files = [NSFileManager defaultManager];
	NSURL *documents =
	    [files URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
	NSURL *staging = [files.temporaryDirectory URLByAppendingPathComponent:@"cd-import"];
	[files removeItemAtURL:staging error:nil];
	[files createDirectoryAtURL:staging withIntermediateDirectories:YES attributes:nil error:nil];

	NSMutableArray<NSString *> *names = [NSMutableArray array];
	NSString *playable = nil;
	for (NSURL *url in urls)
	{
		const BOOL accessed = [url startAccessingSecurityScopedResource];
		NSURL *staged = [staging URLByAppendingPathComponent:url.lastPathComponent];
		NSError *error = nil;
		// The picker hands over copies in our own container, so a move keeps a 600 MB disc from
		// briefly needing twice the space.
		if ([files moveItemAtURL:url toURL:staged error:&error] || [files copyItemAtURL:url
		                                                                          toURL:staged
		                                                                          error:&error])
		{
			[names addObject:url.lastPathComponent];
		}
		else
		{
			LogWarning("Could not import \"{0}\": {1}", url.lastPathComponent.UTF8String,
			           error.localizedDescription.UTF8String);
		}
		if (accessed)
		{
			[url stopAccessingSecurityScopedResource];
		}
	}
	for (NSString *name in names)
	{
		if (cdPathLooksValid([staging URLByAppendingPathComponent:name].path.UTF8String))
		{
			playable = name;
		}
	}
	UString result;
	if (playable)
	{
		for (NSString *name in names)
		{
			NSURL *destination = [documents URLByAppendingPathComponent:name];
			[files removeItemAtURL:destination error:nil];
			[files moveItemAtURL:[staging URLByAppendingPathComponent:name]
			               toURL:destination
			               error:nil];
		}
		result = [documents URLByAppendingPathComponent:playable].path.UTF8String;
	}
	[files removeItemAtURL:staging error:nil];
	return result;
}

// Explain what is needed and wait for the player to continue.
void explainCd(UIViewController *host, NSString *title, NSString *message)
{
	__block bool done = false;
	UIAlertController *alert =
	    [UIAlertController alertControllerWithTitle:title
	                                        message:message
	                                 preferredStyle:UIAlertControllerStyleAlert];
	[alert addAction:[UIAlertAction actionWithTitle:@"Choose File"
	                                          style:UIAlertActionStyleDefault
	                                        handler:^(UIAlertAction *) {
		                                      done = true;
	                                        }]];
	[host presentViewController:alert animated:YES completion:nil];
	waitFor(done);
}

NSArray<NSURL *> *chooseFiles(UIViewController *host)
{
	__block bool done = false;
	__block NSArray<NSURL *> *picked = nil;
	OpenApocCdPickerDelegate *delegate = [[OpenApocCdPickerDelegate alloc] init];
	delegate.onPicked = ^(NSArray<NSURL *> *urls) {
	  picked = urls;
	  done = true;
	};
	NSArray<UTType *> *types = @[
		[UTType typeWithFilenameExtension:@"iso"] ?: UTTypeData,
		[UTType typeWithFilenameExtension:@"cue"] ?: UTTypeData,
		[UTType typeWithFilenameExtension:@"bin"] ?: UTTypeData, UTTypeFolder
	];
	UIDocumentPickerViewController *picker =
	    [[UIDocumentPickerViewController alloc] initForOpeningContentTypes:types asCopy:YES];
	picker.delegate = delegate;
	// A cue sheet is useless without the image beside it, so both have to come across together.
	picker.allowsMultipleSelection = YES;
	[host presentViewController:picker animated:YES completion:nil];
	waitFor(done);
	return picked;
}

} // namespace

// Runs on the main thread, before SDL has a window. There is no game without the disc and an iOS
// app has no Quit, so this keeps asking until it has one.
UString pickCdPath()
{
	NSString *const need =
	    @"Choose the .iso file of your original game disc, or its .cue and .bin files together.";
	NSString *title = @"X-COM: Apocalypse disc needed";
	NSString *message = need;
	while (true)
	{
		@autoreleasepool
		{
			const UString existing = firstDocumentCdPath();
			if (!existing.empty())
			{
				LogInfo("Using CD already in Documents: \"{0}\"", existing);
				return existing;
			}
			waitForScene();
			UIViewController *host = topViewController();
			if (!host)
			{
				LogError("No view controller available for CD picker");
				return "";
			}
			explainCd(host, title, message);
			NSArray<NSURL *> *urls = chooseFiles(host);
			if (urls.count == 0)
			{
				continue;
			}
			const UString imported = importCd(urls);
			if (!imported.empty())
			{
				LogInfo("Imported CD \"{0}\"", imported);
				return imported;
			}
			title = @"That is not the game disc";
			message = [NSString stringWithFormat:@"\u201c%@\u201d does not contain X-COM: "
			                                     @"Apocalypse. %@",
			                                     urls.firstObject.lastPathComponent, need];
		}
	}
}

} // namespace OpenApoc
