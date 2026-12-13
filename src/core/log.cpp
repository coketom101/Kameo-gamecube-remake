#include "core/log.h"

#include <csignal>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <mutex>

namespace k64 {
namespace {
std::mutex gMutex;
FILE* gLog = nullptr;
std::string gCrashPath = "crash.log";
std::vector<std::string> gTail;
constexpr size_t kTailMax = 64;

void writeCrash(const char* reason) {
    FILE* f = std::fopen(gCrashPath.c_str(), "w");
    if (!f) return;
    std::fprintf(f, "Kameo 64 reconstruction crashed: %s\n", reason);
    std::time_t t = std::time(nullptr);
    std::fprintf(f, "Time: %s\nRecent log:\n", std::ctime(&t));
    for (const auto& l : gTail) std::fprintf(f, "  %s\n", l.c_str());
    std::fclose(f);
}

void onSignal(int sig) {
    const char* name = "unknown signal";
    switch (sig) {
        case SIGSEGV: name = "SIGSEGV (access violation)"; break;
        case SIGABRT: name = "SIGABRT (abort)"; break;
        case SIGFPE: name = "SIGFPE (arithmetic)"; break;
        case SIGILL: name = "SIGILL (illegal instruction)"; break;
    }
    writeCrash(name);
    if (gLog) std::fflush(gLog);
    std::signal(sig, SIG_DFL);
    std::raise(sig);
}
}  // namespace

void logInit(const std::string& logPath, const std::string& crashPath) {
    std::lock_guard<std::mutex> lk(gMutex);
    gCrashPath = crashPath;
    if (!logPath.empty()) gLog = std::fopen(logPath.c_str(), "w");
}

void logf(const char* fmt, ...) {
    char buf[512];
    va_list ap;
    va_start(ap, fmt);
    std::vsnprintf(buf, sizeof buf, fmt, ap);
    va_end(ap);
    std::lock_guard<std::mutex> lk(gMutex);
    std::fprintf(stderr, "[k64] %s\n", buf);
    if (gLog) { std::fprintf(gLog, "%s\n", buf); std::fflush(gLog); }
    gTail.emplace_back(buf);
    if (gTail.size() > kTailMax) gTail.erase(gTail.begin());
}

const std::vector<std::string>& logTail() { return gTail; }

void installCrashHandler() {
    std::signal(SIGSEGV, onSignal);
    std::signal(SIGABRT, onSignal);
    std::signal(SIGFPE, onSignal);
    std::signal(SIGILL, onSignal);
}

}  // namespace k64
