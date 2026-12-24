#include "framework/stagestack.h"
#include "library/sp.h"

namespace OpenApoc
{

void StageStack::push(sp<Stage> newStage)
{

	// Pause any current stage
	if (this->current())
		this->current()->pause();

	this->Stack.push_back(newStage);
	newStage->begin();
}

sp<Stage> StageStack::pop()
{
	sp<Stage> result = this->current();

	if (result)
	{
		result->finish();
		Stack.pop_back();
	}

	// If there's still an item on the stack, resume it
	if (this->current())
		this->current()->resume();

	return result;
}

sp<Stage> StageStack::current()
{
	if (this->Stack.empty())
		return nullptr;
	else
		return this->Stack.back();
}

sp<Stage> StageStack::previous() { return previous(current()); }

sp<Stage> StageStack::previous(sp<Stage> From)
{
	if (!this->Stack.empty())
	{
		for (unsigned int idx = 1; idx < this->Stack.size(); idx++)
		{
			if (this->Stack.at(idx) == From)
			{
				return this->Stack[idx - 1];
			}
		}
	}
	return nullptr;
}

bool StageStack::isEmpty() { return this->Stack.empty(); }

void StageStack::clear()
{
	while (!this->isEmpty())
		this->pop();
}

bool StageStack::drainCommands(std::list<StageCmd> &commands)
{
	// Pop before invoking callbacks: begin/pause/resume/finish may append more commands.
	unsigned remaining = 1024;
	while (!commands.empty())
	{
		if (!remaining--)
		{
			LogError("Stage command loop exceeded 1024 commands");
			break;
		}
		auto cmd = std::move(commands.front());
		commands.pop_front();
		switch (cmd.cmd)
		{
			case StageCmd::Command::CONTINUE:
				continue;
			case StageCmd::Command::REPLACE:
				pop();
				push(cmd.nextStage);
				break;
			case StageCmd::Command::REPLACEALL:
			{
				// Ignore commands from the discarded stack, but retain the pending tail.
				std::list<StageCmd> tail;
				tail.swap(commands);
				clear();
				commands = std::move(tail);
				push(cmd.nextStage);
				break;
			}
			case StageCmd::Command::PUSH:
				push(cmd.nextStage);
				break;
			case StageCmd::Command::POP:
				pop();
				break;
			case StageCmd::Command::QUIT:
				clear();
				commands.clear();
				return false;
		}
	}
	if (!commands.empty())
	{
		clear();
		commands.clear();
		return false;
	}
	return !isEmpty();
}

}; // namespace OpenApoc
