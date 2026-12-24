#include "framework/stagestack.h"
#include <functional>

using namespace OpenApoc;

class TestStage final : public Stage
{
  public:
	std::function<void()> onBegin = [] {};
	std::function<void()> onFinish = [] {};
	void begin() override { onBegin(); }
	void finish() override { onFinish(); }
	void pause() override {}
	void resume() override {}
	void eventOccurred(Event *) override {}
	void update() override {}
	void render() override {}
	bool isTransition() override { return false; }
};

int main()
{
	using Command = StageCmd::Command;
	StageStack stack;
	std::list<StageCmd> commands;
	auto old = mksp<TestStage>();
	auto next = mksp<TestStage>();
	auto queued = mksp<TestStage>();
	auto popup = mksp<TestStage>();
	old->onFinish = [&] { commands.emplace_back(Command::QUIT); };
	next->onBegin = [&] { commands.emplace_back(Command::PUSH, popup); };
	stack.push(old);
	commands.emplace_back(Command::REPLACEALL, next);
	commands.emplace_back(Command::PUSH, queued);
	if (!stack.drainCommands(commands) || !commands.empty() || stack.current() != popup ||
	    stack.previous() != queued)
		return 1;
	popup->onFinish = [&] { commands.emplace_back(Command::PUSH, old); };
	commands.emplace_back(Command::POP);
	if (!stack.drainCommands(commands) || stack.current() != old)
		return 2;
	commands.emplace_back(Command::QUIT);
	commands.emplace_back(Command::PUSH, next);
	if (stack.drainCommands(commands) || !stack.isEmpty() || !commands.empty())
		return 3;
	return 0;
}
