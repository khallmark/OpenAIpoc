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
