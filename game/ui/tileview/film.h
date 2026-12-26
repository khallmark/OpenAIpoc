#pragma once
// Film copy only: draws a scripted shot off screen, one simulated step at a time.
#include <cstdint>
#include <functional>
#include <map>
#include <string>
#include <vector>
namespace OpenApoc::Film
{
inline bool on = false;
inline double hour = -1;
inline float dt = 1.f / 60;
inline std::function<void(const uint8_t *, int, int)> sink;

// A turntable in the battle view: these people and things instead of the battle's own, on what is
// left of its floor.
struct Pose
{
	std::string type, look, armour[5], item; // a type alone is a thing, not a person
	bool thing = false;
	float x = 0, y = 0, z = 0; // tiles
	float facing = 0, spin = 0, stride = 0, pace = 0, aim = 0;
	int body = 0, hand = 0, gait = 0, cloaked = 0, large = 0;
	float handDone = 1;
};
struct Stage
{
	bool on = false;
	float x = 0, y = 0, z = 0, radius = 0;
	std::map<std::string, Pose> poses;
};
inline Stage stage;
} // namespace OpenApoc::Film
