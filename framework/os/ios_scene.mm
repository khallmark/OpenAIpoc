#include "framework/os/ios_scene.h"
#import <UIKit/UIKit.h>

@interface OpenApocSceneDelegate : UIResponder <UIWindowSceneDelegate>
@property(nonatomic, strong) UIWindow *window;
@end

@implementation OpenApocSceneDelegate
- (void)showWindowInScene:(UIWindowScene *)scene
{
	// SDL2 exposes its game window through the app delegate. It already exists on
	// reconnect, but on first launch the CD picker runs before SDL_CreateWindow.
	self.window = UIApplication.sharedApplication.delegate.window;
	if (self.window)
	{
		self.window.windowScene = scene;
	}
	else
	{
		self.window = [[UIWindow alloc] initWithWindowScene:scene];
		self.window.rootViewController = [[UIViewController alloc] init];
		// The backdrop is black, which leaves a light alert grey on grey.
		self.window.overrideUserInterfaceStyle = UIUserInterfaceStyleDark;
	}
	[self.window makeKeyAndVisible];
}

- (void)scene:(UIScene *)scene
    willConnectToSession:(UISceneSession *)session
                 options:(UISceneConnectionOptions *)options
{
	UIWindowScene *windowScene = (UIWindowScene *)scene;
	[self showWindowInScene:windowScene];
	UIWindowSceneGeometryPreferencesIOS *landscape = [[UIWindowSceneGeometryPreferencesIOS alloc]
	    initWithInterfaceOrientations:UIInterfaceOrientationMaskLandscape];
	[windowScene requestGeometryUpdateWithPreferences:landscape errorHandler:nil];
}
@end

bool OpenApoc::iosIsPad()
{
	return UIDevice.currentDevice.userInterfaceIdiom == UIUserInterfaceIdiomPad;
}

const char *OpenApoc::iosOrientations()
{
	// iPadOS 26 and later show even a landscape-only app upright when the iPad is held that way.
	// Unless SDL accepts it too, it lays the game out sideways and the right side is off screen.
	if (iosIsPad())
	{
		return "LandscapeLeft LandscapeRight Portrait PortraitUpsideDown";
	}
	return "LandscapeLeft LandscapeRight";
}

void OpenApoc::attachIosGameWindow()
{
	// SDL2 creates a window without a scene, so UIKit never presents its frames.
	for (UIScene *scene in UIApplication.sharedApplication.connectedScenes)
	{
		if ([scene.delegate isKindOfClass:[OpenApocSceneDelegate class]])
		{
			OpenApocSceneDelegate *delegate = (OpenApocSceneDelegate *)scene.delegate;
			[delegate showWindowInScene:(UIWindowScene *)scene];
		}
	}
}

void OpenApoc::fitIosGameView()
{
	for (UIScene *scene in UIApplication.sharedApplication.connectedScenes)
	{
		if ([scene.delegate isKindOfClass:[OpenApocSceneDelegate class]])
		{
			UIView *view = ((OpenApocSceneDelegate *)scene.delegate).window.rootViewController.view;
			CGRect frame = view.frame;
			// Keep the origin: SDL slides the view up to show a text field above the keyboard.
			frame.size = view.superview.bounds.size;
			view.frame = frame;
		}
	}
}
