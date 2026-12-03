#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using u32 = unsigned;
using shared_str = std::string;
using DIALOG_ID_VECTOR = std::vector<shared_str>;
template<class T, class U> T smart_cast(U* p) { return dynamic_cast<T>(p); }
struct Character { DIALOG_ID_VECTOR dialogs{"npc_topic"}; const auto& ActorDialogs() { return dialogs; } };
struct CInventoryOwner {
    virtual ~CInventoryOwner() = default;
    Character info;
    Character& CharacterInfo() { return info; }
    bool IsTradeEnabled() { return true; }
};
struct Fvector { float y = 0; };
struct CGameObject : CInventoryOwner { Fvector Position() { return {}; } };
struct INFO_DATA { std::string info_id; };
struct Registry {
    std::vector<INFO_DATA> infos{{"info"}};
    Registry& registry() { return *this; }
    auto* objects_ptr() { return &infos; }
};
struct CInfoPortion {
    void Load(const std::string&) {}
    const DIALOG_ID_VECTOR& DialogNames() { static DIALOG_ID_VECTOR names{"info_topic"}; return names; }
};
struct CPhraseDialogManager {
    virtual ~CPhraseDialogManager() = default;
    std::vector<std::string> m_AvailableDialogs, m_CheckedDialogs;
    int sorted = 0;
    void AddAvailableDialog(const std::string& id, CPhraseDialogManager* p) {
        assert(p); m_AvailableDialogs.push_back(id);
    }
    void UpdateAvailableDialogs(CPhraseDialogManager*) { ++sorted; }
};
struct CActor : CGameObject, CPhraseDialogManager {
    Registry registry_data;
    Registry* m_known_info_registry = &registry_data;
    bool talking = true;
    bool IsTalking() { return talking; }
    void UpdateAvailableDialogs(CPhraseDialogManager*);
};
struct Partner : CGameObject, CPhraseDialogManager {};
bool g_actor = true;
struct CUIGameSP { void* TopInputReceiver() { return nullptr; } };
CUIGameSP* CurrentGameUI() { return nullptr; }
struct BaseWindow { int base_updates = 0; void Update() { ++base_updates; } };
struct InnerWindow {
    int layouts = 0;
    bool IsShown() { return true; }
    void Show() {}
    void UpdateButtonsLayout(bool, bool) { ++layouts; }
};
struct Sound { void set_position(Fvector) {} };
struct CUITalkWnd : BaseWindow {
    using inherited = BaseWindow;
    CActor* m_pActor = nullptr;
    CInventoryOwner* m_pOurInvOwner = nullptr;
    CInventoryOwner* m_pOthersInvOwner = nullptr;
    bool m_bNeedToUpdateQuestions = true;
    bool shown = true;
    int closes = 0, questions = 0, camera_updates = 0;
    InnerWindow inner;
    InnerWindow* UITalkDialogWnd = &inner;
    Sound m_sound;
    void StopTalk() { HideDialog(); }
    void HideDialog() { shown = false; ++closes; }
    void UpdateQuestions() { assert(shown); ++questions; }
    void UpdateCameraDirection(CGameObject* p) { assert(p); ++camera_updates; }
    bool CanStopTalk() { return true; }
    bool playing_sound() { return false; }
    void Update();
};
// PRODUCTION_METHODS
int main() {
    CActor actor;
    actor.m_AvailableDialogs = {"stale"}; actor.m_CheckedDialogs = {"stale"};
    actor.UpdateAvailableDialogs(nullptr);
    assert(actor.m_AvailableDialogs.empty() && actor.m_CheckedDialogs.empty() && actor.sorted == 0);
    CPhraseDialogManager non_inventory_partner;
    actor.UpdateAvailableDialogs(&non_inventory_partner);
    assert(actor.m_AvailableDialogs.empty() && actor.sorted == 0);
    Partner partner;
    actor.UpdateAvailableDialogs(&partner);
    assert((actor.m_AvailableDialogs == DIALOG_ID_VECTOR{"info_topic", "npc_topic"}) && actor.sorted == 1);
    CUITalkWnd closed;
    closed.m_pActor = &actor; actor.talking = false;
    closed.Update();
    assert(closed.closes == 1 && closed.questions == 0 && closed.base_updates == 0 && closed.inner.layouts == 0);
    CUITalkWnd missing;
    actor.talking = true; missing.m_pActor = &actor; missing.m_pOurInvOwner = &actor;
    missing.Update();
    assert(missing.closes == 1 && missing.questions == 0 && missing.camera_updates == 0);
    CUITalkWnd valid;
    valid.m_pActor = &actor; valid.m_pOurInvOwner = &actor; valid.m_pOthersInvOwner = &partner;
    valid.Update();
    assert(valid.closes == 0 && valid.questions == 1 && valid.base_updates == 1 && valid.inner.layouts == 1);
    std::cout << "Talk lifetime: actual actor/window methods pass null/wrong partner, stop/hide early return and valid dialog paths (mock lifecycle)\n";
}
