#include "framework/os/apple_battle.h"
#import <Foundation/Foundation.h>
#import <ImageIO/ImageIO.h>
#import <JavaScriptCore/JavaScriptCore.h>
#include <fstream>
#include <physfs.h>
#include <vector>

namespace OpenApoc
{
std::atomic<BattlePreparation> battleProgress{BattlePreparation{}};
std::atomic<bool> stopBattlePreparation{false};

std::string battleResources()
{
	// Never evaluate scripts supplied by mods, Documents, or a custom data path.
	NSString *root =
	    [NSBundle.mainBundle.resourcePath stringByAppendingPathComponent:@"data/mods/live3d/baker"];
	return root ? root.fileSystemRepresentation : "";
}

namespace
{
NSString *text(NSString *file)
{
	return [NSString stringWithContentsOfFile:file encoding:NSUTF8StringEncoding error:nil];
}

NSString *json(id value)
{
	NSData *data = [NSJSONSerialization dataWithJSONObject:value options:0 error:nil];
	return [[NSString alloc] initWithData:data encoding:NSUTF8StringEncoding];
}

// Only expose files under the mounted XCOM3 tree and the signed model directory.
NSString *discPath(NSString *path)
{
	return [@"xcom3/" stringByAppendingString:path.lowercaseString];
}

JSValue *buffer(NSData *data)
{
	JSContext *ctx = JSContext.currentContext;
	if (!data)
		return [JSValue valueWithNullInContext:ctx];
	void *bytes = malloc(data.length ? data.length : 1);
	if (!bytes)
		return [JSValue valueWithNullInContext:ctx];
	if (data.length)
		memcpy(bytes, data.bytes, data.length);
	auto object = JSObjectMakeArrayBufferWithBytesNoCopy(
	    ctx.JSGlobalContextRef, bytes, data.length, [](void *p, void *) { free(p); }, nullptr,
	    nullptr);
	return [JSValue valueWithJSValueRef:object inContext:ctx];
}

JSContext *context(NSString *script)
{
	JSContext *ctx = [[JSContext alloc] init];
	ctx.exceptionHandler = ^(JSContext *context, JSValue *exception) {
	  NSLog(@"Battle preparation: %@ %@", exception, exception[@"stack"]);
	  context.exception = exception;
	};
	ctx[@"report"] = ^(NSString *message) {
	  NSLog(@"Battle preparation: %@", message);
	};
	ctx[@"atob"] = ^NSString *(NSString *value) {
	  NSData *bytes = [[NSData alloc] initWithBase64EncodedString:value options:0];
	  return [[NSString alloc] initWithData:bytes encoding:NSISOLatin1StringEncoding];
	};
	ctx[@"btoa"] = ^NSString *(NSString *value) {
	  return [[value dataUsingEncoding:NSISOLatin1StringEncoding] base64EncodedStringWithOptions:0];
	};
	[ctx evaluateScript:script];
	return ctx;
}

NSArray *indexDisc(JSContext *ctx, NSString *patches)
{
	ctx[@"listDisc"] = ^NSString *(NSString *path) {
	  char **names = PHYSFS_enumerateFiles(discPath(path).UTF8String);
	  NSMutableArray *list = [NSMutableArray array];
	  if (names)
	  {
		  for (char **p = names; *p; p++)
			  [list addObject:[NSString stringWithUTF8String:*p].uppercaseString];
		  PHYSFS_freeList(names);
	  }
	  return json(list);
	};
	ctx[@"readDisc"] = ^JSValue *(NSString *path) {
	  @autoreleasepool
	  {
		  auto *file = PHYSFS_openRead(discPath(path).UTF8String);
		  if (!file)
			  return buffer(nil);
		  const auto length = PHYSFS_fileLength(file);
		  NSMutableData *data = nil;
		  if (length >= 0 && length <= 32 * 1024 * 1024)
		  {
			  data = [NSMutableData dataWithLength:length];
			  if (PHYSFS_readBytes(file, data.mutableBytes, length) != length)
				  data = nil;
		  }
		  PHYSFS_close(file);
		  return buffer(data);
	  }
	};
	JSValue *result = [ctx[@"buildIndex"] callWithArguments:@[ patches ]];
	if (ctx.exception || !result.isString)
		return nil;
	return [result.toString componentsSeparatedByString:@","];
}

// Reuse the model library and compiled code across maps. Only the current map is published.
bool buildMap(JSContext *ctx, NSString *models, NSString *pack, NSString *stamp, NSString *out)
{
	ctx[@"readModelFile"] = ^JSValue *(NSString *name) {
	  if (![name.lastPathComponent isEqual:name])
		  return buffer(nil);
	  NSString *file =
		  [models stringByAppendingPathComponent:[name stringByAppendingString:@".glb"]];
	  return buffer([NSData dataWithContentsOfFile:file]);
	};
	std::ofstream stream(out.fileSystemRepresentation, std::ios::binary);
	auto *file = &stream;
	ctx[@"writeChunk"] = ^(JSValue *chunk) {
	  auto js = chunk.context.JSGlobalContextRef;
	  auto array = JSValueToObject(js, chunk.JSValueRef, nullptr);
	  auto length = JSObjectGetTypedArrayByteLength(js, array, nullptr);
	  auto offset = JSObjectGetTypedArrayByteOffset(js, array, nullptr);
	  auto data = static_cast<const char *>(JSObjectGetTypedArrayBytesPtr(js, array, nullptr));
	  if (length && data)
		  file->write(data + offset, length);
	  else if (length)
		  file->setstate(std::ios::failbit);
	};
	__block bool ok = false;
	ctx[@"finish"] = ^(NSString *error) {
	  ok = error.length == 0;
	  if (!ok)
		  NSLog(@"Battle preparation: %@", error);
	};
	[ctx[@"makeTiles"] callWithArguments:@[ pack, stamp ]];
	ctx[@"writeChunk"] = nil;
	ctx[@"finish"] = nil;
	stream.close();
	return ok && !ctx.exception && stream.good();
}

bool decode(NSData *model, NSArray *span, int side, std::vector<uint8_t> &rgba)
{
	NSUInteger start = [span[0] unsignedIntegerValue], size = [span[1] unsignedIntegerValue];
	if (start > model.length || size > model.length - start)
		return false;
	NSData *jpeg = [model subdataWithRange:NSMakeRange(start, size)];
	auto source = CGImageSourceCreateWithData((__bridge CFDataRef)jpeg, nullptr);
	if (!source)
		return false;
	auto image = CGImageSourceCreateImageAtIndex(source, 0, nullptr);
	CFRelease(source);
	if (!image)
		return false;
	rgba.resize(side * side * 4);
	auto space = CGColorSpaceCreateDeviceRGB();
	auto target = CGBitmapContextCreate(rgba.data(), side, side, 8, side * 4, space,
	                                    kCGImageAlphaNoneSkipLast);
	CGColorSpaceRelease(space);
	if (target)
	{
		CGContextSetInterpolationQuality(target, kCGInterpolationHigh);
		CGContextDrawImage(target, CGRectMake(0, 0, side, side), image);
		CGContextRelease(target);
	}
	CGImageRelease(image);
	return target != nullptr;
}

// Repack each model's three JPEGs as the two half-size RGBA planes used by BattleTiles.
bool pictures(NSString *root, NSString *out)
{
	NSData *recipe =
	    [NSData dataWithContentsOfFile:[root stringByAppendingPathComponent:@"pictures.json"]];
	if (!recipe)
		return false;
	NSDictionary *index = [NSJSONSerialization JSONObjectWithData:recipe options:0 error:nil];
	if (!index.count)
		return false;
	NSMutableDictionary *places = [NSMutableDictionary dictionary];
	NSArray *names = [index.allKeys sortedArrayUsingSelector:@selector(compare:)];
	uint64_t offset = 0;
	for (NSString *name in names)
	{
		int side = [index[name][0] intValue];
		if (side < 1 || side > 512)
			return false;
		places[name] = @[ @(offset), @(side) ];
		offset += side * side * 8;
	}
	NSData *header = [NSJSONSerialization dataWithJSONObject:places options:0 error:nil];
	uint32_t length = header.length;
	std::ofstream stream(out.fileSystemRepresentation, std::ios::binary);
	stream.write(reinterpret_cast<char *>(&length), 4);
	stream.write(static_cast<const char *>(header.bytes), length);
	int count = 0;
	for (NSString *name in names)
	{
		@autoreleasepool
		{
			if (stopBattlePreparation)
				return false;
			NSArray *row = index[name];
			int side = [row[0] intValue];
			NSString *path = [root
			    stringByAppendingPathComponent:[NSString stringWithFormat:@"models/%@.glb", name]];
			NSData *model = [NSData dataWithContentsOfFile:path];
			std::vector<uint8_t> color, surface, normal;
			if (!decode(model, row[1], side, color) || !decode(model, row[2], side, surface) ||
			    !decode(model, row[3], side, normal))
				return false;
			for (size_t i = 0; i < color.size(); i += 4)
			{
				color[i + 3] = surface[i + 1];
				normal[i + 2] = surface[i + 2];
				normal[i + 3] = surface[i];
			}
			stream.write(reinterpret_cast<char *>(color.data()), color.size());
			stream.write(reinterpret_cast<char *>(normal.data()), normal.size());
			if (!stream)
				return false;
			battleProgress.store({BattlePreparation::Textures, static_cast<uint16_t>(++count),
			                      static_cast<uint16_t>(names.count)});
		}
	}
	stream.close();
	return stream.good();
}

bool prepare(NSString *root, NSString *cache, NSString *disc)
{
	auto fm = NSFileManager.defaultManager;
	NSString *script = text([root stringByAppendingPathComponent:@"battle.js"]);
	if (!script)
		return true; // Classic-only builds.
	NSString *patches = text([root stringByAppendingPathComponent:@"patches.json"]);
	NSString *stamps = text([root stringByAppendingPathComponent:@"stamps.txt"]);
	if (!patches || !stamps)
		return false;
	NSArray *versions = [stamps componentsSeparatedByString:@"\n"];
	NSDictionary *attrs = [fm attributesOfItemAtPath:disc error:nil];
	if (!attrs || versions.count < 100)
		return false;
	// The schema number changes for incompatible native disk layouts. The renderer
	// stamps cover mesh recipes, models and scene inputs, independent of CFBundleVersion.
	NSString *key = [NSString
	    stringWithFormat:@"2-%@-%@-%@-%@", disc.lastPathComponent, attrs[NSFileSize],
	                     @([attrs[NSFileModificationDate] timeIntervalSince1970]), stamps];
	NSString *marker = [cache stringByAppendingPathComponent:@"source"];
	NSString *ready = [cache stringByAppendingPathComponent:@"ready"];
	if (![text(marker) isEqual:key])
	{
		// Only invalidate files written by this generator. Never touch a user's manual packs.
		for (NSString *file in [fm contentsOfDirectoryAtPath:cache error:nil])
		{
			if ([file isEqual:@"props.dat"] || [file isEqual:@"ready"] ||
			    [file isEqual:@"building.tmp"] || [file.pathExtension isEqual:@"bin"])
			{
				if (![fm removeItemAtPath:[cache stringByAppendingPathComponent:file] error:nil])
					return false;
			}
		}
		if (![fm createDirectoryAtPath:cache
		        withIntermediateDirectories:YES
		                         attributes:nil
		                              error:nil])
			return false;
		[[NSURL fileURLWithPath:cache] setResourceValue:@YES
		                                         forKey:NSURLIsExcludedFromBackupKey
		                                          error:nil];
		if (![key writeToFile:marker atomically:YES encoding:NSUTF8StringEncoding error:nil])
			return false;
	}
	NSString *props = [cache stringByAppendingPathComponent:@"props.dat"];
	auto exists = ^(NSString *name) {
	  return [fm attributesOfItemAtPath:name error:nil].fileSize > 0;
	};
	NSString *complete = text(ready);
	if (complete.length && exists(props))
	{
		bool present = true;
		for (NSString *name in [complete componentsSeparatedByString:@","])
			present &= exists([cache stringByAppendingPathComponent:name]);
		if (present)
			return true;
	}
	battleProgress.store({BattlePreparation::Reading, 0, 0});
	auto ctx = context(script);
	NSArray *names = indexDisc(ctx, patches);
	if (!names.count)
		return false;
	NSString *tmp = [cache stringByAppendingPathComponent:@"building.tmp"];
	if (!exists(props) && (!pictures(root, tmp) ||
	                       rename(tmp.fileSystemRepresentation, props.fileSystemRepresentation)))
		return false;
	JSContext *builder = context(script);
	NSMutableArray *files = [NSMutableArray array];
	for (NSUInteger i = 0; i < names.count; i++)
	{
		@autoreleasepool
		{
			if (stopBattlePreparation)
				return false;
			battleProgress.store({BattlePreparation::Maps, static_cast<uint16_t>(i),
			                      static_cast<uint16_t>(names.count)});
			NSString *name = names[i];
			NSString *file = [name.lowercaseString stringByAppendingString:@".bin"];
			[files addObject:file];
			NSString *out = [cache stringByAppendingPathComponent:file];
			if (exists(out))
				continue;
			NSString *stamp = versions[[name substringToIndex:2].intValue];
			NSString *pack = [ctx[@"packAt"] callWithArguments:@[ @(i) ]].toString;
			if (!buildMap(builder, [root stringByAppendingPathComponent:@"models"], pack, stamp,
			              tmp) ||
			    !exists(tmp) || rename(tmp.fileSystemRepresentation, out.fileSystemRepresentation))
			{
				NSLog(@"Could not prepare %@", name);
				return false;
			}
			JSGarbageCollect(builder.JSGlobalContextRef);
			NSLog(@"Prepared %@ (%lu/%lu)", name, i + 1, names.count);
		}
	}
	return [[files componentsJoinedByString:@","] writeToFile:ready
	                                               atomically:YES
	                                                 encoding:NSUTF8StringEncoding
	                                                    error:nil];
}
} // namespace

bool prepareAppleBattles(const std::string &resources, const std::string &cache,
                         const std::string &disc)
{
	@autoreleasepool
	{
		bool ok = prepare(@(resources.c_str()), @(cache.c_str()), @(disc.c_str()));
		// A warm launch stays silent. Only announce a completed generation.
		if (!ok)
			battleProgress.store({BattlePreparation::Failed, 0, 0});
		else if (battleProgress.load().phase == BattlePreparation::Maps)
			battleProgress.store({BattlePreparation::Ready, 0, 0});
		return ok;
	}
}
} // namespace OpenApoc
