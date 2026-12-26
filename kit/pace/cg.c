#include <valgrind/callgrind.h>
void cg_on(void){ CALLGRIND_START_INSTRUMENTATION; CALLGRIND_ZERO_STATS; }
void cg_off(void){ CALLGRIND_STOP_INSTRUMENTATION; }
void cg_dump(void){ CALLGRIND_DUMP_STATS; }
