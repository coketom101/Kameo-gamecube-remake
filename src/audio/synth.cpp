#include "audio/synth.h"

#include <algorithm>
#include <cmath>

namespace k64 {
namespace {
float midi(int n) { return 440.f * std::pow(2.f, (n - 69) / 12.f); }
}

void Synth::add(Wave w, float f0, float f1, float dur, float vol, float delay, float duty, bool music, float pan) {
    Voice v;
    v.wave = w;
    v.freq = f0;
    v.freqEnd = f1;
    v.dur = dur;
    v.vol = vol;
    v.delay = delay;
    v.duty = duty;
    v.music = music;
    v.pan = pan;
    v.noise = 0x9E3779B9u ^ uint32_t(voices_.size() * 2654435761u);
    if (voices_.size() < 96) voices_.push_back(v);
}

void Synth::play(Sfx s) {
    std::lock_guard<std::mutex> lk(m_);
    switch (s) {
        case Sfx::Jump: add(Square, 300, 620, 0.12f, 0.25f, 0, 0.25f); break;
        case Sfx::Land: add(Noise, 400, 100, 0.06f, 0.2f); break;
        case Sfx::Bolt: add(Saw, 1200, 500, 0.15f, 0.18f); add(Sine, 1800, 900, 0.15f, 0.12f); break;
        case Sfx::Hit: add(Noise, 1500, 300, 0.1f, 0.35f); add(Square, 180, 90, 0.1f, 0.2f); break;
        case Sfx::EnemyDie:
            add(Noise, 2000, 100, 0.35f, 0.3f);
            add(Square, 400, 60, 0.3f, 0.2f, 0, 0.125f);
            break;
        case Sfx::Collect:
            add(Square, midi(84), midi(84), 0.07f, 0.18f, 0, 0.25f);
            add(Square, midi(91), midi(91), 0.12f, 0.18f, 0.07f, 0.25f);
            break;
        case Sfx::Transform:
            for (int i = 0; i < 6; ++i) add(Triangle, midi(60 + i * 4), midi(62 + i * 4), 0.09f, 0.22f, i * 0.05f);
            add(Noise, 3000, 6000, 0.35f, 0.08f);
            break;
        case Sfx::Rescue: {
            const int mel[] = {67, 71, 74, 79, 78, 79};
            for (int i = 0; i < 6; ++i) add(Square, midi(mel[i]), midi(mel[i]), i == 5 ? 0.5f : 0.12f, 0.2f, i * 0.12f, 0.25f);
            for (int i = 0; i < 3; ++i) add(Triangle, midi(43 + i * 7), midi(43 + i * 7), 0.8f, 0.2f, 0.36f);
            break;
        }
        case Sfx::Melt: add(Noise, 5000, 2000, 0.25f, 0.12f); break;
        case Sfx::Break:
            add(Noise, 800, 60, 0.6f, 0.45f);
            add(Square, 90, 40, 0.5f, 0.3f, 0, 0.5f);
            break;
        case Sfx::Splash: add(Noise, 3000, 500, 0.3f, 0.25f); break;
        case Sfx::Hurt: add(Square, 500, 150, 0.2f, 0.3f, 0, 0.5f); break;
        case Sfx::MenuMove: add(Square, midi(76), midi(76), 0.04f, 0.15f, 0, 0.25f); break;
        case Sfx::MenuSelect:
            add(Square, midi(72), midi(72), 0.06f, 0.18f, 0, 0.25f);
            add(Square, midi(79), midi(79), 0.1f, 0.18f, 0.06f, 0.25f);
            break;
        case Sfx::Charge: add(Saw, 80, 160, 0.5f, 0.25f); add(Noise, 300, 200, 0.5f, 0.15f); break;
        case Sfx::Flame: add(Noise, 900, 1300, 0.12f, 0.12f); break;
        case Sfx::Spit: add(Sine, 300, 900, 0.12f, 0.25f); break;
        case Sfx::Heartstone: {
            const int mel[] = {72, 76, 79, 84, 79, 84, 88};
            for (int i = 0; i < 7; ++i) add(Triangle, midi(mel[i]), midi(mel[i]), 0.3f, 0.22f, i * 0.15f);
            break;
        }
        case Sfx::Count: break;
    }
}

void Synth::setMusic(int track) {
    std::lock_guard<std::mutex> lk(m_);
    if (track == track_) return;
    track_ = track;
    bar_ = 0;
    musicClock_ = 0;
    for (auto& v : voices_)
        if (v.music) v.t = v.dur;  // stop current notes
}

void Synth::setVolumes(float master, float music, float sfx) {
    std::lock_guard<std::mutex> lk(m_);
    master_ = master;
    music_ = music;
    sfx_ = sfx;
}

// Original compositions written for this project (not transcribed from any game).
void Synth::scheduleMusic() {
    const float beat = track_ == 0 ? 0.42f : 0.3f;
    // Glade theme: I - vi - IV - V in D major, pentatonic lead.
    static const int chords[4][3] = {{50, 54, 57}, {47, 50, 54}, {43, 47, 50}, {45, 49, 52}};
    static const int lead[8][8] = {
        {74, 0, 76, 78, 0, 81, 78, 76}, {74, 0, 71, 0, 69, 71, 74, 0}, {71, 74, 76, 0, 74, 71, 69, 0},
        {69, 0, 71, 73, 76, 0, 73, 0}, {78, 0, 76, 74, 0, 76, 78, 81}, {83, 0, 81, 78, 0, 76, 74, 0},
        {74, 76, 78, 0, 81, 0, 78, 76}, {76, 0, 73, 0, 69, 0, 0, 0}};
    int c = bar_ % 4;
    int phrase = bar_ % 8;
    for (int i = 0; i < 8; ++i) {
        float t = i * beat * 0.5f;
        // bass on beats
        if (i % 2 == 0) add(Triangle, midi(chords[c][0] - 12), midi(chords[c][0] - 12), beat * 0.45f, 0.22f, t, 0.5f, true);
        // plucked arpeggio
        int n = chords[c][i % 3] + 12;
        add(Square, midi(n), midi(n), beat * 0.22f, 0.05f, t, 0.125f, true, (i % 2) ? 0.4f : -0.4f);
        if (track_ == 1) {
            int l = lead[phrase][i];
            if (l) add(Triangle, midi(l), midi(l), beat * 0.45f, 0.14f, t, 0.5f, true, 0.1f);
        } else if (i == 0) {
            add(Sine, midi(chords[c][2] + 24), midi(chords[c][2] + 24), beat * 3.5f, 0.08f, t, 0.5f, true);
        }
    }
    musicClock_ += beat * 4;
    ++bar_;
}

void Synth::mix(float* out, int frames, int rate) {
    std::lock_guard<std::mutex> lk(m_);
    const float dt = 1.f / rate;
    for (int i = 0; i < frames * 2; ++i) out[i] = 0;
    if (track_ >= 0) {
        musicClock_ -= frames * double(dt);
        while (musicClock_ < 0.05) scheduleMusic();
    }
    for (Voice& v : voices_) {
        float gain = (v.music ? music_ : sfx_) * master_;
        float pl = std::sqrt(0.5f * (1 - v.pan)), pr = std::sqrt(0.5f * (1 + v.pan));
        for (int i = 0; i < frames; ++i) {
            if (v.delay > 0) { v.delay -= dt; continue; }
            if (v.t >= v.dur) break;
            float k = v.t / v.dur;
            float f = v.freq + (v.freqEnd - v.freq) * k;
            v.phase += f * dt;
            v.phase -= std::floor(v.phase);
            float s = 0;
            switch (v.wave) {
                case Square: s = v.phase < v.duty ? 1.f : -1.f; break;
                case Triangle: s = 4.f * std::fabs(v.phase - 0.5f) - 1.f; break;
                case Saw: s = 2.f * v.phase - 1.f; break;
                case Sine: s = std::sin(v.phase * 6.2831853f); break;
                case Noise:
                    v.noise ^= v.noise << 13; v.noise ^= v.noise >> 17; v.noise ^= v.noise << 5;
                    s = (v.noise & 0xFFFF) / 32768.f - 1.f;
                    break;
            }
            // short attack, exponential-ish release
            float env = std::min(1.f, v.t * 200.f) * (1.f - k) * (1.f - k * 0.5f);
            float smp = s * env * v.vol * gain;
            out[i * 2] += smp * pl;
            out[i * 2 + 1] += smp * pr;
            v.t += dt;
        }
    }
    voices_.erase(std::remove_if(voices_.begin(), voices_.end(), [](const Voice& v) { return v.delay <= 0 && v.t >= v.dur; }),
                  voices_.end());
    for (int i = 0; i < frames * 2; ++i) out[i] = std::tanh(out[i]);
}

}  // namespace k64
