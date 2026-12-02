#include "../../tools/xray-16/src/xrEngine/TimedKeyHold.h"
#include <cassert>
#include <cstdio>
int main()
{
    xray::TimedKeyHold h;
    assert(h.Poll(0) == 0);
    h.Arm(26, 750);
    // Scheduling delay does not consume any of the requested hold duration.
    assert(h.Poll(9000) == 1 && h.Pressed());
    assert(h.Poll(9749) == 0 && h.Key() == 26);
    assert(h.Poll(9750) == -1 && h.Key() == 0);
    assert(h.Poll(10000) == 0);
    h.Arm(26, 100);
    assert(h.Poll(0xfffffff0u) == 1);
    assert(h.Poll(0x53u) == 0);
    assert(h.Poll(0x54u) == -1);
    h.Arm(26, 5000); h.Reset();
    assert(h.Poll(0) == 0);
    h.Arm(26, 5000); assert(h.Poll(100) == 1); h.Reset();
    assert(h.Poll(101) == 0 && !h.Pressed());
    puts("timed key hold: passed (duration, tick wrap, pending/active cancellation)");
}
