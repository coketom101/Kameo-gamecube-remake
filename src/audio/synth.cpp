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
        // Soft footfalls: a short filtered tick; heavy forms thud lower.
        case Sfx::Step: add(Noise, 900, 500, 0.035f, 0.06f); break;
        case Sfx::StepHeavy: add(Noise, 260, 120, 0.08f, 0.14f); add(Sine, 70, 50, 0.08f, 0.12f); break;
        case Sfx::Glide: add(Noise, 600, 1400, 0.35f, 0.08f); add(Sine, 520, 660, 0.25f, 0.05f); break;
        case Sfx::Dodge: add(Noise, 1800, 600, 0.16f, 0.14f); break;
        case Sfx::Gate:
            add(Sine, 200, 900, 0.5f, 0.18f);
            add(Noise, 2000, 6000, 0.45f, 0.06f, 0.05f);
            for (int i = 0; i < 4; ++i) add(Triangle, midi(76 + i * 3), midi(76 + i * 3), 0.12f, 0.12f, 0.15f + i * 0.07f);
            break;
        case Sfx::Roar:
            add(Saw, 110, 55, 0.9f, 0.28f);
            add(Noise, 500, 120, 0.9f, 0.22f);
            add(Square, 82, 61, 0.7f, 0.12f, 0.1f, 0.3f);
            break;
        case Sfx::Talk:  // a little chirpy voice blip
            for (int i = 0; i < 3; ++i) add(Square, midi(74 + (i * 5) % 7), midi(72 + (i * 5) % 7), 0.05f, 0.1f, i * 0.06f, 0.35f);
            break;
        case Sfx::Seed: {
            const int mel[] = {84, 88, 91, 96};
            for (int i = 0; i < 4; ++i) add(Sine, midi(mel[i]), midi(mel[i]), 0.25f, 0.16f, i * 0.06f);
            add(Noise, 6000, 9000, 0.3f, 0.03f);
            break;
        }
        case Sfx::Evolve: {
            const int mel[] = {60, 64, 67, 72, 76, 79, 84};
            for (int i = 0; i < 7; ++i) add(Triangle, midi(mel[i]), midi(mel[i] + 1), 0.16f, 0.2f, i * 0.07f);
            add(Square, midi(84), midi(84), 0.6f, 0.12f, 0.5f, 0.25f);
            add(Noise, 2500, 8000, 0.6f, 0.05f, 0.3f);
            break;
        }
        case Sfx::LockOn: add(Square, midi(88), midi(88), 0.03f, 0.1f, 0, 0.25f); add(Square, midi(93), midi(93), 0.04f, 0.1f, 0.04f, 0.25f); break;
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

// A region theme, generated by fixed rules from a seed: a key, a mode, a four-chord loop
// and an eight-bar phrase that repeats. Original music for this project; nothing here is
// transcribed from any game.
struct Tune {
    int root;          // MIDI note of the tonic (bass octave)
    int mode;          // 0 major, 1 minor, 2 dorian, 3 lydian, 4 phrygian, 5 mixolydian
    float beat;        // seconds per beat
    int prog[4];       // scale degree of each bar's chord
    int lead, arp;     // Wave of the lead and the arpeggio
    uint32_t seed;
    float leadVol, restChance;
    bool drive;        // eighth-note bass (boss fights)
};

namespace {
const int kModes[6][7] = {{0, 2, 4, 5, 7, 9, 11}, {0, 2, 3, 5, 7, 8, 10}, {0, 2, 3, 5, 7, 9, 10},
                          {0, 2, 4, 6, 7, 9, 11}, {0, 1, 3, 5, 7, 8, 10}, {0, 2, 4, 5, 7, 9, 10}};
int degreeNote(const Tune& t, int deg) {
    int o = deg >= 0 ? deg / 7 : -((6 - deg) / 7);
    int i = deg - o * 7;
    return t.root + kModes[t.mode][i] + 12 * o;
}
uint32_t hashMix(uint32_t x) {
    x ^= x >> 16; x *= 0x7feb352d; x ^= x >> 15; x *= 0x846ca68b; x ^= x >> 16;
    return x;
}
// Square=0, Triangle=1, Noise=2, Saw=3, Sine=4 (matches Synth::Wave).
const Tune kTunes[] = {
    // hub: warm F major, I - IV - vi - V
    {41, 0, 0.38f, {0, 3, 5, 4}, 1, 0, 11, 0.13f, 0.25f, false},
    // caverns: echoing E minor, i - VI - iv - v
    {40, 1, 0.42f, {0, 5, 3, 4}, 4, 1, 23, 0.12f, 0.4f, false},
    // ruins: A dorian, i - IV - i - VII
    {45, 2, 0.34f, {0, 3, 0, 6}, 1, 0, 37, 0.13f, 0.3f, false},
    // frostfall: sparse B lydian, I - II
    {47, 3, 0.46f, {0, 1, 0, 1}, 4, 4, 41, 0.12f, 0.45f, false},
    // highlands: D phrygian, i - II - i - VII
    {38, 4, 0.27f, {0, 1, 0, 6}, 3, 0, 53, 0.07f, 0.3f, true},
    // keep: G mixolydian, I - VII - IV - I
    {43, 5, 0.31f, {0, 6, 3, 0}, 0, 1, 67, 0.08f, 0.3f, false},
    // sanctum: C# minor, i - iv - VI - v
    {37, 1, 0.44f, {0, 3, 5, 4}, 4, 1, 71, 0.12f, 0.35f, false},
    // sky: Eb lydian, I - II - vi - V
    {39, 3, 0.36f, {0, 1, 5, 4}, 1, 4, 83, 0.13f, 0.3f, false},
    // citadel: C minor, i - VI - III - VII
    {36, 1, 0.29f, {0, 5, 2, 6}, 3, 0, 97, 0.07f, 0.25f, true},
};
const Tune kBossTune = {40, 1, 0.22f, {0, 5, 3, 4}, 0, 3, 131, 0.08f, 0.2f, true};
const Tune kEndingTune = {38, 0, 0.5f, {0, 4, 5, 3}, 1, 4, 149, 0.14f, 0.2f, false};
}  // namespace

void Synth::scheduleTune(const Tune& t, float beat) {
    int bar = bar_;
    int deg = t.prog[bar % 4];
    int phrase = bar % 8;
    int prevLead = 7 + deg + 2;  // start near the chord's third, an octave up
    for (int i = 0; i < 8; ++i) {
        float at = i * beat * 0.5f;
        int bassN = degreeNote(t, deg);
        if (i % 2 == 0 || t.drive)
            add(Triangle, midi(bassN), midi(bassN), beat * (t.drive ? 0.3f : 0.45f), 0.22f, at, 0.5f, true);
        int arpN = degreeNote(t, deg + (i % 3) * 2) + 12;
        add(Wave(t.arp), midi(arpN), midi(arpN), beat * 0.22f, t.arp == Sine ? 0.06f : 0.045f, at, 0.125f, true,
            (i % 2) ? 0.4f : -0.4f);
        // Lead: chord tones on strong beats, stepwise motion between, a fixed phrase per bar.
        uint32_t r = hashMix(t.seed * 7919u + uint32_t(phrase) * 131u + uint32_t(i));
        bool strong = i == 0 || i == 4;
        if (!strong && float(r % 1000) / 1000.f < t.restChance) continue;
        int ld;
        if (strong) {
            ld = 14 + deg + int((r >> 10) % 3) * 2;  // root, third or fifth, two octaves up
        } else {
            int step = int((r >> 12) % 5) - 2;
            ld = std::clamp(prevLead + (step == 0 ? 1 : step), 12, 22);
        }
        prevLead = ld;
        if (phrase == 7 && i >= 6) continue;  // breathe at the end of the phrase
        int n = degreeNote(t, ld) - 12;
        float len = beat * (strong ? 0.9f : 0.45f);
        add(Wave(t.lead), midi(n), midi(n), len, t.leadVol, at, 0.25f, true, 0.1f);
    }
    if (t.drive && bar % 2 == 1) add(Noise, 6000, 3000, 0.05f, 0.05f, beat * 3.5f, 0.5f, true);
    musicClock_ += beat * 4;
    ++bar_;
}

// Original compositions written for this project (not transcribed from any game).
void Synth::scheduleMusic() {
    if (track_ == kTrackBoss) return scheduleTune(kBossTune, kBossTune.beat);
    if (track_ == kTrackEnding) return scheduleTune(kEndingTune, kEndingTune.beat);
    if (track_ >= 2 && track_ - 2 < int(sizeof(kTunes) / sizeof(kTunes[0]))) {
        const Tune& t = kTunes[track_ - 2];
        return scheduleTune(t, t.beat);
    }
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
