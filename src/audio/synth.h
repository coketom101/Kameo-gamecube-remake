// Tiny sample-free synthesiser for original placeholder SFX and music.
// Real-time safe: the frontend calls mix() from the audio thread; play() is
// lock-protected and may be called from the game thread.
#pragma once
#include <cstdint>
#include <mutex>
#include <vector>

namespace k64 {

enum class Sfx {
    Jump, Land, Bolt, Hit, EnemyDie, Collect, Transform, Rescue, Melt, Break, Splash, Hurt, MenuMove,
    MenuSelect, Charge, Flame, Spit, Heartstone,
    Step, StepHeavy, Glide, Dodge, Gate, Roar, Talk, Seed, Evolve, LockOn, Count
};

struct Tune;

class Synth {
public:
    void play(Sfx s);
    // -1 off, 0 title, 1 + region for each region's theme, kTrackBoss, kTrackEnding.
    void setMusic(int track);
    int music() const { return track_; }
    static constexpr int kTrackBoss = 20, kTrackEnding = 21;
    void setVolumes(float master, float music, float sfx);
    // Render `frames` stereo float frames at `rate` Hz.
    void mix(float* out, int frames, int rate);
    int activeVoices() const { return int(voices_.size()); }

private:
    enum Wave { Square, Triangle, Noise, Saw, Sine };
    struct Voice {
        Wave wave;
        float freq, freqEnd;  // linear sweep across duration
        float dur, t = 0;
        float vol;
        float duty = 0.5f;
        float phase = 0;
        float delay = 0;
        float pan = 0;  // -1..1
        bool music = false;
        uint32_t noise = 0x1234567u;
    };
    void add(Wave w, float f0, float f1, float dur, float vol, float delay = 0, float duty = 0.5f, bool music = false,
             float pan = 0);
    void scheduleMusic();
    void scheduleTune(const Tune& t, float beat);

    std::mutex m_;
    std::vector<Voice> voices_;
    float master_ = 0.8f, music_ = 0.6f, sfx_ = 0.9f;
    int track_ = -1;
    double musicClock_ = 0;   // seconds until next bar must be scheduled
    int bar_ = 0;
};

}  // namespace k64
