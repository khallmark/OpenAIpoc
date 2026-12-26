#pragma once

#include "forms/control.h"
#include "forms/forms_enums.h"
#include "library/sp.h"

namespace OpenApoc
{

class Image;
class Sample;

class ScrollBar : public Control
{
  private:
	bool capture;
	// A finger dragging the content: where it went down, in unscaled form pixels, and Value then.
	bool dragging = false;
	int dragStart = 0;
	int dragStartValue = 0;
	float grippersize;
	float segmentsize;
	sp<Image> gripperbutton;
	sp<Sample> buttonerror;

	int Value;
	Orientation BarOrientation;
	void loadResources();
	void updateGeometry();

  protected:
	void onRender() override;

	int Minimum;
	int Maximum;

  public:
	enum class ScrollBarRenderStyle
	{
		Flat,
		Menu
	};

	ScrollBarRenderStyle RenderStyle;
	Colour GripperColour;
	int ScrollChange;
	int ScrollPercent;

	void updateScrollChangeValue();

	ScrollBar(sp<Image> gripperImage = nullptr);
	~ScrollBar() override;

	void eventOccured(Event *e) override;
	void unloadResources() override;
	virtual int getValue() const { return Value; }
	virtual int getMinimum() const { return Minimum; }
	virtual int getMaximum() const { return Maximum; }
	virtual bool setValue(int newValue);
	virtual bool setMinimum(int newMininum);
	virtual bool setMaximum(int newMaximum);
	virtual void scrollPrev(int amount = 0);
	virtual void scrollNext(int amount = 0);
	void scrollMin() { setValue(Minimum); }
	void scrollMax() { setValue(Maximum); }
	void scrollWheel(Event *e);
	// Let a finger drag the content this bar scrolls. True while the event belongs to that drag,
	// and then the content must not act on it. A drag across the scroll direction is left alone,
	// so an item can still be dragged out of a list.
	bool dragContent(Event *e, const Control &content, Orientation direction);

	sp<Control> copyTo(sp<Control> CopyParent) override;
	void configureSelfFromXml(pugi::xml_node *node) override;
};

}; // namespace OpenApoc
