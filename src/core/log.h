// Logging and crash reporting.
#pragma once
#include <string>
#include <vector>

namespace k64 {

void logInit(const std::string& logPath, const std::string& crashPath);
void logf(const char* fmt, ...);
// Last N log lines (used by the debug console overlay and crash dumps).
const std::vector<std::string>& logTail();
void installCrashHandler();

}  // namespace k64
