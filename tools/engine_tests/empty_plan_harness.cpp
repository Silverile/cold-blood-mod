#include <cassert>
#include <cstring>
#include <stdexcept>
#include <vector>
#include <cstdio>
#include "xrGame/EmptyPlanRecovery.h"
#define IC inline
#define VERIFY(x) assert(x)
struct {unsigned dwTimeGlobal=0;} Device;
struct {const char* Params="-dbgact";} Core;
unsigned reports=0,bad_lookups=0;
template<class... A> void Msg(const char*,A...) {++reports;}
struct Name {const char* c_str() const {return "test_stalker";}};
struct Owner {unsigned ID() {return 29953;} Name cName() {return {};}};
struct Action {const char* m_action_name="test";int starts=0,stops=0,runs=0;void initialize(){++starts;}void finalize(){++stops;}void execute(){++runs;}};
struct Evaluator {};
template<class O> struct Solver {
 struct Entry {unsigned m_operator_id;O* m_operator;};
 std::vector<Entry> entries;
 std::vector<unsigned> plan,next_plan;
 bool m_failed=false,m_actuality=false;int solves=0;
 void setup(){plan.clear();}
 void solve(){++solves;plan=next_plan;m_failed=plan.empty();}
 auto& solution(){return plan;}
 const auto& operators()const{return entries;}
};
template<class T,bool Reverse,class O,class E,class OP,class EP> class CActionPlanner:public Solver<O> {
 using inherited=Solver<O>;
 using _action_id_type=unsigned;
public:
 T* m_object=nullptr;bool m_initialized=false,m_loaded=false,m_solving=false;
 unsigned m_current_action_id=unsigned(-1);
 cb_planner::EmptyPlanRecovery m_empty_plan;
 struct {void clear(){}} m_storage;
 CActionPlanner();~CActionPlanner();void setup(T*);T& object()const;void update();void finalize();
 bool initialized()const{return m_initialized;}
 unsigned current_action_id()const{return m_current_action_id;}
 O& current_action(){for(auto e:this->entries)if(e.m_operator_id==m_current_action_id)return *e.m_operator;++bad_lookups;throw std::runtime_error("invalid action lookup");}
};
// PRODUCTION_PLANNER_BODY
int main(){
 using P=CActionPlanner<Owner,false,Action,Evaluator,Action*,Evaluator*>;
 Owner owner;Action a;P p;p.setup(&owner);p.entries.push_back({1,&a});
 p.update();assert(p.solves==1&&!p.initialized()&&bad_lookups==0&&reports==1);
 Device.dwTimeGlobal=100;p.update();assert(p.solves==1&&reports==1);
 Device.dwTimeGlobal=250;p.next_plan={1};p.update();assert(p.initialized()&&a.starts==1&&a.runs==1);
 Device.dwTimeGlobal=500;p.next_plan={};p.update();assert(!p.initialized()&&a.stops==1&&a.runs==1);
 Device.dwTimeGlobal=600;p.update();assert(a.stops==1&&p.solves==3);
 Device.dwTimeGlobal=750;p.next_plan={1};p.update();assert(a.starts==2&&a.runs==2);
 p.finalize();p.finalize();assert(a.stops==2&&bad_lookups==0);
 // The old action was removed: empty recovery/finalize must not dereference it.
 p.m_initialized=true;p.m_current_action_id=1;p.entries.clear();p.next_plan={};Device.dwTimeGlobal=1000;p.update();assert(bad_lookups==0&&!p.initialized());
 cb_planner::EmptyPlanRecovery r;r.failed(1000);assert(r.blocked(1249)&&!r.blocked(1250)&&!r.blocked(1));r.failed(1250);assert(!r.report);r.failed(2000);assert(r.report);r.success();assert(!r.blocked(2001));
 assert(cb_planner::Owner<Owner>::id(&owner)==29953);
 struct UI{};UI ui;assert(cb_planner::Owner<UI>::id(&ui)==65535);
 std::puts("production planner update/finalize: empty before current-action access, bounded retry/reporting, recovery execution, finalize once/missing operator, clock rollback and owner identity OK (mock solver)");
}
