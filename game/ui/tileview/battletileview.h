#pragma once

#include "game/state/battle/battleunit.h"
#include "game/ui/tileview/battleplugin.h"
#include "game/ui/tileview/tileview.h"
#include "library/enum_traits.h"
#include "library/sp.h"
#include "library/vec.h"
#include <chrono>
#include <list>
#include <optional>
#include <set>
#include <tuple>
#include <vector>

namespace OpenApoc
{

class TileObjectBattleUnit;
class Battle;
class Form;
class Image;

class BattleTileView : public TileView
{
  protected:
	// Formula: FPS / DESIRED_ANIMATIONS_PER_SECOND

	static const int TARGET_ICONS_ANIMATION_DELAY = 60 / 4;
	static const int HEALING_ICON_ANIMATION_DELAY = 60 / 4;
	static const int PSI_ICON_ANIMATION_DELAY = 60 / 4;
	static const int LOWMORALE_ICON_ANIMATION_DELAY = 60 / 2;

	// Total amount of different focus icon states
	static const int FOCUS_ICONS_ANIMATION_FRAMES = 4;

	// Formula: FPS / FOCUS_ICONS_ANIMATION_FRAMES(both ways) / DESIRED_ANIMATIONS_PER_SECOND
	static const int FOCUS_ICONS_ANIMATION_DELAY = 60 / (2 * FOCUS_ICONS_ANIMATION_FRAMES - 2) / 2;

  public:
	enum class LayerDrawingMode
	{
		UpToCurrentLevel,
		AllLevels,
		OnlyCurrentLevel
	};

  protected:
	sp<Form> hiddenForm;
	void selectAt(Vec2<int> screen);

  private:
	LayerDrawingMode layerDrawingMode;
	// Recast a stationary pointer only when its projection changes.
	std::optional<Vec2<int>> mapPointer;
	std::tuple<double, double, double, Vec3<float>, Vec2<int>, TileViewMode, bool>
	    pointerProjection;
	auto projection() const
	{
		return std::make_tuple(orbit.yaw, orbit.pitch, orbit.scale, centerPos, dpySize, viewMode,
		                       scene3d);
	}
	GameState &state;
	Battle &battle;

	sp<Image> selectedTileEmptyImageBack;
	sp<Image> selectedTileEmptyImageFront;
	sp<Image> selectedTileFilledImageBack;
	sp<Image> selectedTileFilledImageFront;
	sp<Image> selectedTileFireImageBack;
	sp<Image> selectedTileFireImageFront;
	sp<Image> selectedTileBackgroundImageBack;
	sp<Image> selectedTileBackgroundImageFront;
	Vec2<int> selectedTileImageOffset;

	std::vector<sp<Image>> activeUnitSelectionArrow;
	std::vector<sp<Image>> inactiveUnitSelectionArrow;
	std::vector<sp<Image>> arrowHealthBars;
	std::map<BattleUnit::BehaviorMode, sp<Image>> behaviorUnitSelectionUnderlay;
	sp<Image> runningIcon;
	sp<Image> bleedingIcon;
	std::vector<sp<Image>> healingIcons;
	std::vector<sp<Image>> lowMoraleIcons;
	std::map<PsiStatus, std::vector<sp<Image>>> psiIcons;
	std::vector<sp<Image>> targetLocationIcons;
	std::vector<sp<Image>> tuIndicators;
	sp<Image> tuSeparator; // forward slash
	// Must have same amount it items as in targetLocationIcons
	std::vector<sp<Image>> waypointIcons;
	std::vector<sp<Image>> waypointDarkIcons;
	sp<Image> targetTacticalThisLevel;
	sp<Image> targetTacticalOtherLevel;
	sp<Image> selectionImageFriendlySmall;
	sp<Image> selectionImageFriendlyLarge;
	int iconAnimationTicksAccumulated = 0;
	int healingIconTicksAccumulated = 0;
	int lowMoraleIconTicksAccumulated = 0;
	int psiIconTicksAccumulated = 0;
	int focusAnimationTicksAccumulated = 0;
	int selectionFrameTicksAccumulated = 0;

	bool colorForward = true;
	int colorCurrent = 0;
	sp<Palette> palette;
	std::vector<sp<Palette>> modPalette;
	std::vector<sp<Palette>> liftPalette;
	std::chrono::steady_clock::time_point liftFadeStart;

	// The optional 3D view and its input, applied when the next frame is drawn.
	up<BattlePlugin> battlePlugin;
	bool want3d = true, wallsShown = true;
	bool resetOrbit = false;
	double zoomBy = 1;
	Vec2<int> zoomAt{};
	std::chrono::steady_clock::time_point lastOrbit{};
	bool sceneKey(int key, bool down);
	void applyOrbit();
	// The floors on the screen, from x up to but not including y.
	Vec2<int> floorsShown() const;
	// The brackets around a tile, which the classic pictures show from one side only.
	void drawTileBox(Renderer &r, Vec3<int> tile, Colour colour, bool unit,
	                 const BattleUnit *target) const;
	Vec3<float> unitAnchor(const BattleUnit &unit) const;
	void renderSceneOverlay(Renderer &r, int zFrom, int zTo,
	                        const std::map<Vec3<int>, bool> &targets,
	                        const std::map<Vec3<int>, bool> &waypoints,
	                        const std::vector<sp<Image>> &waypointImages,
	                        std::list<std::pair<sp<BattleUnit>, bool>> &selected,
	                        std::list<std::pair<sp<TileObject>, bool>> &focused);
	std::optional<Vec3<float>> nearestFire() const;

  public:
	BattleTileView(TileMap &map, Vec3<int> isoTileSize, Vec2<int> stratTileSize,
	               TileViewMode initialMode, Vec3<float> screenCenterTile, GameState &gameState);
	~BattleTileView() override;

	// In turn-based, preview path cost when hovering over same tile for more than set amount of
	// time
	StateRef<BattleUnit> lastSelectedUnit;
	Vec3<int> lastSelectedUnitPosition;
	Vec2<int> lastSelectedUnitFacing;
	int ticksUntilFireSound = 0;

	int hiddenBarTicksAccumulated = 0;
	void updateHiddenBar();

	sp<Image> pathPreviewTooFar;
	sp<Image> pathPreviewUnreachable;
	std::list<Vec3<int>> pathPreview;
	int pathPreviewTicksAccumulated = 0;
	enum class PreviewedPathCostSpecial : int
	{
		UNREACHABLE = -3,
		TOO_FAR = -2,
		NONE = -1
	};
	int previewedPathCost = static_cast<int>(PreviewedPathCostSpecial::NONE);
	void resetPathPreview();

	sp<Image> attackCostOutOfRange;
	sp<Image> attackCostNoArc;
	int attackCostTicksAccumulated = 0;
	enum class CalculatedAttackCostSpecial : int
	{
		NO_WEAPON = -4,
		NO_ARC = -3,
		OUT_OF_RANGE = -2,
		NONE = -1
	};
	int calculatedAttackCost = static_cast<int>(CalculatedAttackCostSpecial::NONE);
	void resetAttackCost();
	// updateAttackCost is in battleView as it requires data about selection mode

	bool hideDisplay = false;

	bool revealWholeMap = false;

	// What the last frame of the 3D view held, for the harness.
	BattlePlugin::Count sceneCount;
	// The tile under the pointer. In the 3D view it is that of the first unit, wall or floor the
	// player sees there. Units out of sight do not count.
	Vec3<int> tileAt(Vec2<int> screen) const;
	// Zoom the 3D view about the pointer. Returns false in the classic view.
	bool zoomScene(int steps, Vec2<int> at);

	void setZLevel(int zLevel);
	int getZLevel();

	void setScreenCenterTile(Vec2<float> center) override;
	void setScreenCenterTile(Vec3<float> center) override;
	void setScreenCenterTile(Vec2<int> center) override
	{
		this->setScreenCenterTile(Vec2<float>{center.x, center.y});
	}
	void setScreenCenterTile(Vec3<int> center) override
	{
		this->setScreenCenterTile(Vec3<float>{center.x, center.y, center.z});
	}

	void setLayerDrawingMode(LayerDrawingMode mode);

	void setSelectedTilePosition(Vec3<int> newPosition) override;

	void eventOccurred(Event *e) override;
	void render() override;
	void update() override;
};

template <> struct is_partial_enum<BattleTileView::PreviewedPathCostSpecial> : std::true_type
{
};
template <> struct is_partial_enum<BattleTileView::CalculatedAttackCostSpecial> : std::true_type
{
};

} // namespace OpenApoc
