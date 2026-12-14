// Scene rendering, HUD, menus and overlays.
#include "game/game.h"
#include "render/meshbuild.h"
#include "core/log.h"
#include "render/font.h"

#include <sstream>

namespace k64 {
namespace {
const Vec3 kGold{1.0f, 0.85f, 0.35f}, kWhite{1, 1, 1}, kDim{0.7f, 0.7f, 0.8f};

ModelId modelFor(Form f) {
    switch (f) {
        case FORM_STONEHORN: return MDL_STONEHORN;
        case FORM_EMBERCLAW: return MDL_EMBERCLAW;
        case FORM_TIDEFIN: return MDL_TIDEFIN;
        case FORM_THORNROOT: return MDL_THORNROOT;
        case FORM_GALECREST: return MDL_GALECREST;
        case FORM_MAGMABACK: return MDL_MAGMABACK;
        case FORM_CLINGTAIL: return MDL_CLINGTAIL;
        case FORM_SPRINGHOP: return MDL_SPRINGHOP;
        case FORM_LUMISPRITE: return MDL_LUMISPRITE;
        case FORM_FROSTMAW: return MDL_FROSTMAW;
        case FORM_PYROWING: return MDL_PYROWING;
        case FORM_BURROWFANG: return MDL_BURROWFANG;
        case FORM_STORMTAIL: return MDL_STORMTAIL;
        case FORM_ABYSSHELL: return MDL_ABYSSHELL;
        default: return MDL_FENNA;
    }
}

AnimMode animFor(PState s) {
    switch (s) {
        case PState::Air: return AnimMode::Air;
        case PState::Glide: return AnimMode::Glide;
        case PState::Swim: case PState::Dive: return AnimMode::Swim;
        case PState::Climb: return AnimMode::Climb;
        case PState::Dodge: return AnimMode::Dodge;
        case PState::Charge: return AnimMode::Charge;
        case PState::Hurt: return AnimMode::Hurt;
        default: return AnimMode::Ground;
    }
}

bool project(const Rasterizer& r, const Vec3& p, int& sx, int& sy) {
    Vec4 c = r.proj * (r.view * Vec4{p.x, p.y, p.z, 1});
    if (c.w < 0.1f) return false;
    sx = int((c.x / c.w * 0.5f + 0.5f) * r.width());
    sy = int((1 - (c.y / c.w * 0.5f + 0.5f)) * r.height());
    return true;
}

int uiScale(const Rasterizer& r, bool large) { return std::max(1, r.height() / 240) + (large ? 1 : 0); }

void centerText(Rasterizer& r, int y, const std::string& s, const Vec3& c, int sc) {
    drawText(r, (r.width() - textWidth(s, sc)) / 2, y, s, c, sc);
}

// Word-wrap into lines of at most `cols` characters.
std::vector<std::string> wrap(const std::string& s, int cols) {
    std::vector<std::string> out;
    std::string line, word;
    auto flush = [&] {
        if (!line.empty()) out.push_back(line);
        line.clear();
    };
    for (size_t i = 0; i <= s.size(); ++i) {
        char c = i < s.size() ? s[i] : ' ';
        if (c == ' ') {
            if (int(line.size() + word.size() + 1) > cols) flush();
            if (!word.empty()) line += (line.empty() ? "" : " ") + word;
            word.clear();
        } else word += c;
    }
    flush();
    return out;
}
}  // namespace

void Game::render(Rasterizer& r) {
    applyPresentation();
    bool retro = settings_.retro();
    r.filter = retro ? (settings_.threePointFilter ? TexFilter::ThreePoint : TexFilter::Nearest) : TexFilter::Bilinear;
    float aspect = float(r.width()) / float(r.height());
    r.proj = Mat4::perspective(60.f * kPi / 180.f, aspect, 0.25f, 500.f);

    Vec3 eye = camPos_, target = camTarget_;
    if (mode_ == Mode::BossIntro) {
        // slow push-in on the boss from Fenna's side
        Vec3 toP = p_.pos - introPos_;
        toP.y = 0;
        toP = length(toP) > 0.1f ? normalize(toP) : Vec3{0, 0, 1};
        float k = saturate(bossIntroT_ / 3.f);
        target = introPos_ + Vec3{0, 2.0f, 0};
        // stay between the boss and Fenna so she never blocks the shot, even in tight arenas
        float dist = std::min(lenXZ(p_.pos - introPos_) * 0.75f, 11.f) - 2.f * k;
        dist = std::max(dist, 7.f);
        Vec3 side{toP.z, 0, -toP.x};
        eye = introPos_ + toP * dist + side * (1.5f - k) + Vec3{0, 2.4f + 0.6f * k, 0};
        float floorY = world_.terrainHeight(eye.x, eye.z) + 0.5f;
        if (eye.y < floorY) eye.y = floorY;
    }
    if (mode_ == Mode::Title) {
        target = {0, 2.5f, 10};
        eye = target + Vec3{std::sin(camYaw_) * 30, 12, std::cos(camYaw_) * 30};
    }
    if (shake_ > 0 && settings_.screenShake) {
        eye += Vec3{std::sin(time_ * 90) * shake_ * 0.4f, std::cos(time_ * 77) * shake_ * 0.4f, 0};
    }
    r.eye = eye;
    r.view = Mat4::lookAt(eye, target, {0, 1, 0});
    r.lightWrap = retro ? 0.f : 0.35f;  // N64 Retro keeps plain Lambert lighting
    r.rimStrength = retro ? 0.f : 0.5f;
    bool underwater = world_.inWater(eye.x, eye.z) && eye.y < world_.waterLevel();
    float fogScale = retro ? 0.65f : 1.f;  // N64 Retro keeps its shorter draw distance
    r.fogColor = underwater ? Vec3{0.15f, 0.35f, 0.55f} : world_.horizon;
    r.fogNear = underwater ? 2.f : world_.fogNear * fogScale;
    r.fogFar = underwater ? 22.f : world_.fogFar * (retro ? 0.68f : 1.f);
    r.clearSky(world_.skyTop, world_.horizon, world_.horizon * 0.9f);

    world_.render(r, tex_, time_);

    // Cages, collectibles
    for (const Cage& c : cages_) {
        if (c.open) continue;
        float sh = c.shake > 0 ? std::sin(time_ * 80) * 0.08f : 0;
        AnimState a;
        a.time = time_;
        a.speed01 = 0.3f;
        models_.draw(r, tex_, modelFor(c.creature), Mat4::translate(c.pos + Vec3{0, 0.1f, 0}) * Mat4::rotateY(time_ * 0.3f), a);
        AnimState s;
        models_.draw(r, tex_, MDL_CAGE, Mat4::translate(c.pos + Vec3{sh, 0, 0}), s);
    }
    for (size_t i = 0; i < world_.motes.size(); ++i) {
        if (i < save_.motes[region_].size() && save_.motes[region_][i]) continue;
        AnimState a;
        a.time = time_ + i;
        models_.draw(r, tex_, MDL_MOTE, Mat4::translate(world_.motes[i]), a);
    }
    renderBoss(r);
    renderGolem(r);
    renderHydra(r);
    renderBombs(r);
    renderHailmother(r);
    renderWyrm(r);
    renderSeneschal(r);
    renderGloomeel(r);
    renderVeilwing(r);
    renderThornwarden(r);
    renderRegionProps(r);
    {  // dig spots: soft mounds of turned earth with a glint
        static Mesh soil;
        if (soil.verts.empty()) {
            Prim sp;
            sp.color = {0.48f, 0.37f, 0.25f};
            sp.uvScale = 0;
            sp.xf = Mat4::scale({1.f, 0.35f, 1.f});
            addSphere(soil, 0.7f, 7, 4, sp);
        }
        for (size_t i = 0; i < world_.digSpots.size(); ++i) {
            if (save_.dug[region_] & (1 << i)) continue;
            DrawParams d;
            d.dynamicLight = true;
            d.model = Mat4::translate(world_.digSpots[i]);
            r.draw(soil, d);
            float tw = 0.5f + 0.5f * std::sin(time_ * 3.f + i * 1.7f);
            r.billboard(world_.digSpots[i] + Vec3{0.2f, 0.35f, 0.1f}, 0.5f + 0.3f * tw, {1.0f, 0.9f, 0.6f}, 0.4f + 0.5f * tw,
                        Blend::Additive, tex_.get(TEX_SPARK));
        }
    }
    for (size_t i = 0; i < world_.food.size(); ++i) {  // glowgrubs
        if (i < foodTaken_.size() && foodTaken_[i]) continue;
        AnimState a;
        a.time = time_ * 0.6f + i;
        Vec3 at = world_.food[i] + Vec3{0, 0.1f * std::sin(time_ * 3 + i), 0};
        models_.draw(r, tex_, MDL_MOTE, Mat4::translate(at) * Mat4::scale({0.6f, 0.45f, 0.6f}), a, {0.6f, 1.2f, 0.4f});
        r.billboard(at, 0.9f, {0.6f, 1, 0.4f}, 0.45f, Blend::Additive, tex_.get(TEX_SPARK));
    }
    if (world_.hasHeartbloom && !save_.heartbloom) {
        AnimState a;
        a.time = time_;
        models_.draw(r, tex_, MDL_MOTE, Mat4::translate(world_.heartbloom) * Mat4::scale({2.2f, 2.2f, 2.2f}), a, {1.0f, 0.45f, 0.7f});
    }
    if (region_ == REGION_GLADE && !save_.vineGrown && p_.form == FORM_THORNROOT) {
        r.billboard(world_.seedSocket + Vec3{0, 0.6f, 0}, 1.4f + 0.2f * std::sin(time_ * 5), {0.4f, 1, 0.4f}, 0.6f,
                    Blend::Additive, tex_.get(TEX_SPARK));
    }
    if (world_.hasHeartstone && !hasRegionHeartstone(region_)) {
        AnimState a;
        a.time = time_;
        models_.draw(r, tex_, MDL_HEARTSTONE, Mat4::translate(world_.heartstone), a);
        if ((region_ == REGION_GLADE && !save_.bossDefeated) || (region_ == REGION_FROSTFALL && !save_.hailDefeated) ||
            (region_ == REGION_HIGHLANDS && !save_.wyrmDefeated) || (region_ == REGION_KEEP && !save_.seneschalDefeated) ||
            (region_ == REGION_SANCTUM && !save_.gloomeelDefeated) || (region_ == REGION_SKY && !save_.veilwingDefeated)) {
            AnimState s;
            models_.draw(r, tex_, MDL_CAGE, Mat4::translate(world_.heartstone - Vec3{0, 1.2f, 0}) * Mat4::scale({1.3f, 1.2f, 1.3f}), s);
        }
        r.billboard(world_.heartstone + Vec3{0, 0.4f, 0}, 2.5f + 0.3f * std::sin(time_ * 4), {0.4f, 1, 0.6f}, 0.5f,
                    Blend::Additive, tex_.get(TEX_SPARK));
    }
    // Enemies
    for (const Enemy& e : enemies_) {
        if (!e.alive) continue;
        AnimState a;
        a.time = e.animTime;
        a.speed01 = saturate(lenXZ(e.vel) / 3.f);
        a.flash = e.hurtT > 0 ? 0.7f : 0;
        models_.draw(r, tex_, MDL_BRAMBLE, Mat4::translate(e.pos) * Mat4::rotateY(e.yaw), a);
    }
    // Companions (tamed Thornlings: green-tinted, grow with evolution)
    for (const Companion& c : companions_) {
        AnimState a;
        a.time = c.animTime;
        a.speed01 = saturate(lenXZ(c.vel) / 4.f);
        int st = c.index < int(save_.thornlings.size()) ? save_.thornlings[c.index].stage() : 0;
        float s = 0.6f + 0.15f * st;
        Mat4 root = Mat4::translate(c.pos) * Mat4::rotateY(c.yaw) * Mat4::scale({s, s, s});
        a.flash = 0;
        models_.draw(r, tex_, MDL_BRAMBLE, root, a, Vec3{0.55f, 1.3f, 0.6f});
    }
    // Player
    if (mode_ != Mode::Title) {
        bool blink = p_.invuln > 0 && p_.state != PState::Dodge && int(time_ * 20) % 2 == 0;
        if (p_.burrowed) {  // only a moving hump of earth shows where Burrowfang is
            static Mesh mound;
            if (mound.verts.empty()) {
                Prim mp;
                mp.color = {0.5f, 0.38f, 0.26f};
                mp.uvScale = 0;
                mp.xf = Mat4::scale({1.f, 0.4f, 1.3f});
                addSphere(mound, 0.6f, 8, 4, mp);
            }
            DrawParams d;
            d.dynamicLight = true;
            d.model = Mat4::translate(p_.pos + Vec3{0, 0.02f * std::sin(time_ * 20.f), 0}) * Mat4::rotateY(p_.yaw);
            r.draw(mound, d);
            blink = true;
        }
        if (!blink) {
            AnimState a;
            a.time = p_.animTime;
            a.speed01 = p_.speed01;
            a.mode = animFor(p_.state);
            a.attackT = p_.attackT;
            a.specialT = p_.specialT;
            a.flash = p_.transformFlash;
            a.stage = p_.form == FORM_HEROINE ? 0 : save_.progress[p_.form].stage();
            a.owner = &p_;
            Mat4 root = Mat4::translate(p_.pos) * Mat4::rotateY(p_.yaw);
            if (p_.transformFlash > 0 && !retro) {  // the new body pops in: starts small, overshoots, settles
                float k = p_.transformFlash;
                float sxz = 1.f - 0.3f * k * k + 0.14f * std::sin(k * kPi);
                float sy = 1.f - 0.4f * k * k + 0.2f * std::sin(k * kPi);
                root = root * Mat4::scale({sxz, sy, sxz});
            }
            if (p_.state == PState::Dodge) root = root * Mat4::translate({0, 0.5f, 0}) * Mat4::rotateX(-p_.stateT / 0.38f * 2 * kPi) * Mat4::translate({0, -0.5f, 0});
            if (p_.form != FORM_HEROINE && settings_.ghostShell) {
                // Morph shell: Fenna rides inside, curled up and glowing faintly, and the creature
                // is drawn see-through around her (documented 2001 idea, original look).
                const FormStats& fs = formStats(p_.form);
                float s = std::clamp(fs.height * 0.25f, 0.3f, 0.55f);
                AnimState fa;
                fa.time = time_;
                fa.mode = AnimMode::Glide;  // arms out, wings folded back
                Mat4 inner = root * Mat4::translate({0, fs.height * 0.33f, 0}) * Mat4::scale({s, s, s});
                models_.draw(r, tex_, MDL_FENNA, inner, fa, {1.25f, 1.2f, 1.35f});
                a.alpha = 0.75f;
            }
            models_.draw(r, tex_, modelFor(p_.form), root, a);
        }
        // blob shadow (classic N64 drop shadow)
        float g = world_.groundHeight(p_.pos.x, p_.pos.z, p_.pos.y + 0.1f, 0.3f);
        if (!world_.inWater(p_.pos.x, p_.pos.z) || g > world_.waterLevel()) {
            Mesh sh;
            for (int i = 0; i < 8; ++i) {
                float a0 = i * kPi / 4;
                Vertex v;
                v.p = {std::cos(a0) * formStats(p_.form).radius * 1.2f, 0, std::sin(a0) * formStats(p_.form).radius * 1.2f};
                v.c = {0, 0, 0};
                sh.verts.push_back(v);
            }
            for (uint32_t i = 1; i + 1 < 8; ++i) sh.idx.insert(sh.idx.end(), {0, i + 1, i});
            DrawParams d;
            d.model = Mat4::translate({p_.pos.x, g + 0.04f, p_.pos.z});
            d.blend = Blend::Alpha;
            d.alpha = 0.45f;
            d.depthWrite = false;
            d.cull = false;
            r.draw(sh, d);
        }
        // Emberclaw tail flame
        if (p_.form == FORM_EMBERCLAW) {
            Vec3 tail = p_.pos + Vec3{std::sin(p_.yaw) * 1.2f, 1.1f, std::cos(p_.yaw) * 1.2f};
            r.billboard(tail, 0.6f + 0.15f * std::sin(time_ * 25), {1, 0.55f, 0.15f}, 0.9f, Blend::Additive, tex_.get(TEX_SPARK));
        }
    }
    // Projectiles and particles
    for (const Projectile& pr : projectiles_) {
        if (pr.kind == 4) {
            r.billboard(pr.pos, 1.1f + 0.15f * std::sin(time_ * 20), {0.8f, 0.6f, 1.0f}, 0.8f, Blend::Additive, tex_.get(TEX_SPARK));
            continue;
        }
        Vec3 c = pr.kind == 0 ? Vec3{0.7f, 1, 0.9f} : pr.kind == 1 ? Vec3{1, 0.5f, 0.12f}
               : pr.kind == 3 ? Vec3{0.9f, 0.3f, 0.6f} : Vec3{0.5f, 0.75f, 1};
        float sz = pr.kind == 1 ? 0.6f + (0.6f - pr.life) * 2.5f : 0.7f;
        r.billboard(pr.pos, sz, c, pr.kind == 1 ? saturate(pr.life * 3) : 1.f, Blend::Additive, tex_.get(TEX_SPARK));
    }
    for (const Particle& p : particles_)
        r.billboard(p.pos, p.size, p.color, saturate(p.life / p.maxLife), Blend::Additive, tex_.get(TEX_SPARK));

    world_.renderWater(r, tex_, time_);
    if (underwater) r.fillRect(0, 0, r.width(), r.height(), {0.1f, 0.3f, 0.6f}, 0.3f);
    if (settings_.useBloom()) r.applyBloom();

    switch (mode_) {
        case Mode::Title: renderTitle(r); break;
        case Mode::Paused: renderHud(r); renderPause(r); break;
        case Mode::Wheel: renderHud(r); renderWheel(r); break;
        case Mode::Capture: renderCapture(r); break;
        case Mode::BossIntro: renderBossIntro(r); break;
        case Mode::Prologue: renderPrologue(r); break;
        case Mode::Credits: renderCredits(r); break;
        case Mode::Map: renderMap(r); break;
        case Mode::Files:
            if (filesSaving_) renderHud(r);
            renderFiles(r);
            break;
        case Mode::Complete: renderHud(r); renderPause(r); break;
        case Mode::Collection: renderHud(r); renderCollection(r); break;
        case Mode::Settings:
        case Mode::Controls:
            if (settingsReturn_ != Mode::Title) renderHud(r);
            renderSettings(r);
            break;
        default: renderHud(r); break;
    }
    if (consoleOpen) renderConsole(r);
}

void Game::renderHud(Rasterizer& r) {
    int sc = uiScale(r, settings_.largeText);
    int x = 8 * sc, y = 8 * sc;
    // The Thornwarden's ward element as words too, so the fight never depends on colour alone.
    if (region_ == REGION_CITADEL && warden_.awake && !warden_.defeated) {
        std::string w;
        Vec3 wc = kGold;
        if (warden_.exposedT > 0) {
            w = "HEART BARE - STRIKE!";
            wc = {0.6f, 1.0f, 0.5f};
        } else {
            Element e = warden_.wardElement();
            const char* nm = e == Element::Fire ? "FIRE" : e == Element::Water ? "WATER" : e == Element::Storm ? "STORM" : "EARTH";
            w = std::string("WARD: ") + nm + "  (" + std::to_string(warden_.layers) + " left)";
            wc = e == Element::Fire ? Vec3{1.0f, 0.6f, 0.3f} : e == Element::Water ? Vec3{0.5f, 0.75f, 1.0f}
               : e == Element::Storm ? Vec3{0.8f, 0.95f, 1.0f} : Vec3{0.85f, 0.7f, 0.45f};
        }
        drawPanel(r, (r.width() - textWidth(w, sc)) / 2 - 4 * sc, 26 * sc, textWidth(w, sc) + 8 * sc, 11 * sc, 0.7f);
        centerText(r, 28 * sc, w, wc, sc);
    }
    // hearts: 2 health units per heart
    int hearts = int(std::ceil(p_.maxHealth / 2));
    for (int i = 0; i < hearts; ++i) {
        float fill = saturate((p_.health - i * 2) / 2.f);
        drawHeart(r, x + i * 9 * sc, y, fill, sc);
    }
    y += 10 * sc;
    // magic bar
    Vec3 frame = settings_.highContrastHud ? kWhite : Vec3{0.1f, 0.1f, 0.2f};
    r.fillRect(x - 1, y - 1, 52 * sc + 2, 4 * sc + 2, frame);
    r.fillRect(x, y, int(52 * sc * p_.magic / p_.maxMagic), 4 * sc, {0.3f, 0.8f, 1.0f});
    y += 6 * sc;
    if (p_.form != FORM_HEROINE) {
        r.fillRect(x - 1, y - 1, 52 * sc + 2, 3 * sc + 2, frame);
        r.fillRect(x, y, int(52 * sc * p_.energy / 100.f), 3 * sc, {1.0f, 0.6f, 0.2f});
    }
    // form panel (top right)
    const FormStats& fs = formStats(p_.form);
    std::string nm = fs.name;
    if (p_.form != FORM_HEROINE) nm += " LV" + std::to_string(save_.progress[p_.form].level());
    int w = textWidth(nm, sc) + 8 * sc;
    drawPanel(r, r.width() - w - 6 * sc, 6 * sc, w, 20 * sc);
    drawText(r, r.width() - w - 2 * sc, 8 * sc, nm, kGold, sc);
    drawText(r, r.width() - w - 2 * sc, 17 * sc, elementName(fs.element), kDim, sc);
    // quick-swap slots (bottom right): key and creature name, lit when active
    {
        std::string keys[3];
        for (int k = 0; k < 3; ++k) {
            auto it = settings_.keys.find("slot" + std::to_string(k + 1));
            keys[k] = it != settings_.keys.end() ? it->second : "?";
        }
        int sy = r.height() - 14 * sc - (messageT_ > 0 ? 40 * sc : 0);
        int sx = r.width() - 6 * sc;
        for (int k = 2; k >= 0; --k) {
            int f = save_.slots[k];
            std::string label = keys[k] + " " + (f > 0 ? formStats(Form(f)).name : "-");
            int lw = textWidth(label, sc) + 6 * sc;
            sx -= lw + 2 * sc;
            bool active = f > 0 && p_.form == f;
            drawPanel(r, sx, sy, lw, 11 * sc, active ? 0.95f : 0.55f);
            drawText(r, sx + 3 * sc, sy + 2 * sc, label, active ? kGold : (f > 0 ? kWhite : kDim), sc);
        }
        // companion order, just above the slots
        if (!companions_.empty()) {
            auto it = settings_.keys.find("command");
            std::string label = (it != settings_.keys.end() ? it->second : "?") + " ALLIES: " + orderName(order_);
            int lw = textWidth(label, sc) + 6 * sc;
            int ox = r.width() - 8 * sc - lw;
            drawPanel(r, ox, sy - 13 * sc, lw, 11 * sc, 0.55f);
            drawText(r, ox + 3 * sc, sy - 11 * sc, label, order_ == ORDER_FOLLOW ? kWhite : kGold, sc);
        }
    }
    // mote counter
    std::string mc = "* " + std::to_string(motesCollected()) + "/" + std::to_string(world_.motes.size());
    drawText(r, r.width() - textWidth(mc, sc) - 8 * sc, 30 * sc, mc, kGold, sc);
    // lock-on reticle
    if (lockTarget_ >= 0 && lockTarget_ < int(enemies_.size()) && enemies_[lockTarget_].alive) {
        int sx, sy;
        if (project(r, enemies_[lockTarget_].pos + Vec3{0, 1.6f, 0}, sx, sy)) {
            Vec3 c{1, 0.3f, 0.3f};
            int s = 4 * sc + int(std::sin(time_ * 8) * sc);
            r.fillRect(sx - s, sy - s, 2 * s, sc, c);
            r.fillRect(sx - s, sy + s, 2 * s, sc, c);
            r.fillRect(sx - s, sy - s, sc, 2 * s, c);
            r.fillRect(sx + s, sy - s, sc, 2 * s + sc, c);
        }
    }
    // region title card on arrival
    if (regionBannerT_ > 0 && mode_ != Mode::Wheel) {
        float a = saturate(regionBannerT_ * 1.5f) * saturate((3.5f - regionBannerT_) * 3.f);
        std::string nm = regionName(region_);
        int tw = textWidth(nm, sc * 2);
        drawPanel(r, (r.width() - tw) / 2 - 8 * sc, r.height() / 4 - 6 * sc, tw + 16 * sc, 26 * sc, 0.6f * a);
        centerText(r, r.height() / 4, nm, kGold * a + kDim * (1 - a) * 0.3f, sc * 2);
    }
    // talk prompt
    if (p_.form == FORM_HEROINE && messageT_ <= 0)
        for (const Npc& n : world_.npcs)
            if (lenXZ(p_.pos - n.pos) < 2.6f) {
                int sx, sy;
                if (project(r, n.pos + Vec3{0, 3.2f, 0}, sx, sy))
                    drawText(r, sx - textWidth("Talk", sc) / 2, sy, "Talk", kWhite, sc);
            }
    // message box
    if (messageT_ > 0 && !message_.empty()) {
        int cols = std::max(10, (r.width() - 24 * sc) / (6 * sc));
        auto lines = wrap(message_, cols);
        int bh = int(lines.size()) * 9 * sc + 8 * sc;
        int by = r.height() - bh - 8 * sc;
        drawPanel(r, 8 * sc, by, r.width() - 16 * sc, bh, 0.7f * saturate(messageT_ * 2));
        for (size_t i = 0; i < lines.size(); ++i) centerText(r, by + 4 * sc + int(i) * 9 * sc, lines[i], kWhite, sc);
    }
}

void Game::renderBossIntro(Rasterizer& r) {
    // Fighting-game style face-off card (original layout).
    int sc = uiScale(r, settings_.largeText);
    int w = r.width(), h = r.height();
    float t = bossIntroT_;
    int bar = int(h * 0.12f * saturate(t * 4));
    r.fillRect(0, 0, w, bar, {0, 0, 0});
    r.fillRect(0, h - bar, w, bar, {0, 0, 0});
    float slide = 1.f - saturate((t - 0.3f) * 3.f);
    const std::string& name = introName_;
    const std::string& title = introTitle_;
    int tw = std::max(textWidth(name, sc * 2), textWidth(title, sc));
    int nx = w - tw - 12 * sc + int(slide * w * 0.6f);
    drawPanel(r, nx - 6 * sc, h / 2 - 30 * sc, tw + 12 * sc, 30 * sc, 0.75f);
    drawText(r, nx, h / 2 - 26 * sc, name, {1.0f, 0.45f, 0.55f}, sc * 2);
    drawText(r, nx, h / 2 - 9 * sc, title, kDim, sc);
    float slide2 = 1.f - saturate((t - 0.9f) * 3.f);
    int fx = 12 * sc - int(slide2 * w * 0.6f);
    drawPanel(r, fx - 6 * sc, h / 2 + 14 * sc, textWidth("FENNA", sc * 2) + 12 * sc, 22 * sc, 0.75f);
    drawText(r, fx, h / 2 + 18 * sc, "FENNA", kGold, sc * 2);
    if (t > 1.3f) {
        float pulse = 1.f + 0.15f * std::sin(t * 12.f);
        int vs = std::max(1, int(sc * 3 * pulse));
        centerText(r, h / 2 - 4 * sc, "VS", {1, 1, 1}, vs);
    }
    if (t > 0.5f) drawText(r, w - textWidth("Skip: Enter", sc) - 6 * sc, h - bar - 10 * sc, "Skip: Enter", kDim, sc);
}

void Game::renderTitle(Rasterizer& r) {
    int sc = uiScale(r, false);
    int big = sc * 3;
    r.fillRect(0, 0, r.width(), 70 * sc, {0.05f, 0.05f, 0.2f}, 0.35f);
    centerText(r, 14 * sc, "SHAPEBLOOM", kGold, big);
    if (save_.thornwardenDefeated) centerText(r, 4 * sc, "* CLEARED *", kGold, sc);
    centerText(r, 40 * sc, "FENNA AND THE GREAT TREE", kWhite, sc);
    centerText(r, 52 * sc, std::string("FAN-MADE HOMAGE - PROTOTYPE ") + K64_VERSION, kDim, sc);
    std::string presentationLabel = std::string("Look: ") + settings_.presentationName();
    const char* items[] = {"New Game", "Continue", "Load Game", "Settings", "Credits", "Quit"};
    int y = r.height() / 2 - 6 * sc;
    for (int i = 0; i < 6; ++i) {
        bool sel = i == menuIndex_;
        centerText(r, y + i * 10 * sc, (sel ? "> " : "  ") + std::string(items[i]) + (sel ? " <" : "  "), sel ? kGold : kWhite, sc);
    }
    centerText(r, r.height() - 22 * sc, "Not affiliated with Rare or Microsoft.", kDim, sc);
    centerText(r, r.height() - 12 * sc, "All characters and assets are original.", kDim, sc);
    if (messageT_ > 0 && message_ == "No save found.") centerText(r, y - 12 * sc, message_, {1, 0.5f, 0.5f}, sc);
}

// Word-wrap a line of text to fit `width` pixels at scale sc.
static std::vector<std::string> wrapText(const std::string& s, int width, int sc) {
    std::vector<std::string> lines;
    std::string line, word;
    std::stringstream ss(s);
    while (ss >> word) {
        std::string trial = line.empty() ? word : line + " " + word;
        if (textWidth(trial, sc) > width && !line.empty()) {
            lines.push_back(line);
            line = word;
        } else {
            line = trial;
        }
    }
    if (!line.empty()) lines.push_back(line);
    return lines;
}

const char* storyCardText(int i);

void Game::renderPrologue(Rasterizer& r) {
    int sc = uiScale(r, settings_.largeText);
    int bar = r.height() / 6;
    r.fillRect(0, 0, r.width(), bar, {0, 0, 0}, 1.f);
    r.fillRect(0, r.height() - bar, r.width(), bar, {0, 0, 0}, 1.f);
    r.fillRect(0, bar, r.width(), r.height() - 2 * bar, {0.05f, 0.02f, 0.08f}, 0.55f);
    float fade = std::min(1.f, std::min(storyT_ * 2.f, (6.f - storyT_) * 2.f));
    Vec3 c = kWhite * std::max(0.f, fade);
    std::vector<std::string> lines = wrapText(storyCardText(storyCard_), r.width() * 3 / 4, sc);
    int y = r.height() / 2 - int(lines.size()) * 6 * sc;
    for (size_t i = 0; i < lines.size(); ++i) centerText(r, y + int(i) * 12 * sc, lines[i], c, sc);
    drawText(r, r.width() - textWidth("Next: Enter   Skip: Esc", sc) - 6 * sc, r.height() - bar / 2 - 3 * sc,
             "Next: Enter   Skip: Esc", kDim, sc);
}

void Game::renderCredits(Rasterizer& r) {
    int sc = uiScale(r, settings_.largeText);
    r.fillRect(0, 0, r.width(), r.height(), {0.03f, 0.02f, 0.06f}, 0.75f);
    static const char* const kLines[] = {
        "#SHAPEBLOOM", "Fenna and the Great Tree", "", "",
        "#Project lead", "Thomas", "",
        "#Design, code, models and music", "Claude (Anthropic), working with Thomas", "",
        "#Engine", "Custom software rasteriser in C++20", "",
        "#Libraries", "SDL3 (zlib licence)", "cgltf (MIT licence)", "",
        "#Inspiration", "The creature-transformation adventures", "of the early 2000s", "",
        "All characters, creatures, worlds, art,", "sound and music are original.", "",
        "Not affiliated with or endorsed by", "Rare or Microsoft.", "", "",
        "#Thank you for playing!",
    };
    int n = int(sizeof(kLines) / sizeof(kLines[0]));
    int lineH = 11 * sc;
    int y0 = r.height() - int(creditsT_ * 14.f * sc);
    // Hold the last block in the middle of the screen once it scrolls up there.
    int minY0 = r.height() / 2 - (n - 1) * lineH;
    if (y0 < minY0) y0 = minY0;
    for (int i = 0; i < n; ++i) {
        int y = y0 + i * lineH;
        if (y < -lineH || y > r.height()) continue;
        const char* t = kLines[i];
        if (t[0] == '#') centerText(r, y, t + 1, kGold, sc);
        else centerText(r, y, t, kWhite, sc);
    }
    drawText(r, 6 * sc, 6 * sc, "Back: Esc", kDim, sc);
}

void Game::renderPause(Rasterizer& r) {
    int sc = uiScale(r, settings_.largeText);
    bool complete = mode_ == Mode::Complete;
    int w = 200 * sc, h = complete ? 110 * sc : 110 * sc;
    int x = (r.width() - w) / 2, y = (r.height() - h) / 2;
    drawPanel(r, x, y, w, h, 0.85f);
    std::vector<std::string> items;
    if (complete && region_ == REGION_CITADEL) {
        centerText(r, y + 8 * sc, "THE GREAT TREE BLOOMS AGAIN!", kGold, sc);
        centerText(r, y + 20 * sc, "The Hollow Bloom is gone.", kWhite, sc);
        centerText(r, y + 30 * sc, "Thank you for playing!", kWhite, sc);
        char buf[64];
        std::snprintf(buf, sizeof buf, "Heartstones %d/8   Time %d:%02d", heartstoneCount(), int(save_.playTime) / 60,
                      int(save_.playTime) % 60);
        centerText(r, y + 40 * sc, buf, kDim, sc);
        items = {"Keep exploring", "Return to title"};
    } else if (complete) {
        centerText(r, y + 8 * sc, "FOREST HEARTSTONE RECOVERED!", kGold, sc);
        centerText(r, y + 20 * sc, "More realms await beyond the tree.", kWhite, sc);
        char buf[64];
        std::snprintf(buf, sizeof buf, "Motes %d/%zu   Time %d:%02d", motesCollected(), world_.motes.size(),
                      int(save_.playTime) / 60, int(save_.playTime) % 60);
        centerText(r, y + 32 * sc, buf, kDim, sc);
        items = {"Keep exploring", "Return to title"};
    } else {
        centerText(r, y + 8 * sc, "PAUSED", kGold, sc * 2);
        std::string presentationLabel = std::string("Look: ") + settings_.presentationName();
        items = {"Resume", "Creatures", "Map", "Save game", "Settings", "Quit to title"};
    }
    int iy = y + (complete ? 56 : 30) * sc;
    for (size_t i = 0; i < items.size(); ++i) {
        bool sel = int(i) == menuIndex_;
        centerText(r, iy + int(i) * 11 * sc, (sel ? "> " : "") + items[i], sel ? kGold : kWhite, sc);
    }
    if (!complete && messageT_ > 0 && message_.find("save") != std::string::npos)
        centerText(r, y + h - 12 * sc, message_, kDim, sc);
}

void Game::renderFiles(Rasterizer& r) {
    int sc = uiScale(r, settings_.largeText);
    int first = filesSaving_ ? 1 : 0;
    int rows = kSaveFiles - first + 1;
    int rowH = 22 * sc;
    int w = std::min(r.width() - 8 * sc, 250 * sc), h = 30 * sc + rows * rowH + 14 * sc;
    int x = (r.width() - w) / 2, y = (r.height() - h) / 2;
    drawPanel(r, x, y, w, h, 0.9f);
    centerText(r, y + 6 * sc, filesSaving_ ? "SAVE GAME" : "LOAD GAME", kGold, sc * 2);
    for (int i = 0; i < rows; ++i) {
        int slot = first + i;
        int ry = y + 26 * sc + i * rowH;
        bool sel = i == menuIndex_;
        if (sel) r.fillRect(x + 4 * sc, ry - 2 * sc, w - 8 * sc, rowH - 2 * sc, {0.35f, 0.3f, 0.1f}, 0.5f);
        SlotSummary info = peekSlot(slot);
        std::string name = slot == 0 ? "Autosave" : "File " + std::to_string(slot);
        if (slot == activeFile_ && slot > 0 && filesSaving_) name += " (current)";
        if (info.cleared) name += "  * cleared *";
        drawText(r, x + 8 * sc, ry, (sel ? "> " : "  ") + name, sel ? kGold : kWhite, sc);
        if (!info.exists) {
            drawText(r, x + 20 * sc, ry + 9 * sc, "- empty -", kDim, sc);
            continue;
        }
        char buf[96];
        int t = int(info.playTime);
        std::snprintf(buf, sizeof buf, "%s  Hs %d/8  Cr %d/14  %d:%02d", regionName(info.region), info.heartstones,
                      info.creatures, t / 3600, (t / 60) % 60);
        drawText(r, x + 20 * sc, ry + 9 * sc, buf, kDim, sc);
    }
    int by = y + 26 * sc + rows * rowH;
    bool backSel = menuIndex_ == rows;
    drawText(r, x + 8 * sc, by, backSel ? "> Back" : "  Back", backSel ? kGold : kWhite, sc);
    if (filesConfirm_ >= 0)
        centerText(r, y + h + 4 * sc, "File " + std::to_string(filesConfirm_) + " holds another game. Press again to overwrite.",
                   {1, 0.6f, 0.5f}, sc);
    else if (messageT_ > 0 && message_ == "That file is empty.")
        centerText(r, y + h + 4 * sc, message_, {1, 0.6f, 0.5f}, sc);
}

// ---------------- Region map ----------------
// Top-down map of the current region: terrain shaded by height, walls, waygates,
// cages, the keeper and Fenna. Glimmer motes stay hidden; only the count shows.
void Game::renderMap(Rasterizer& r) {
    int sc = uiScale(r, settings_.largeText);
    r.fillRect(0, 0, r.width(), r.height(), {0.03f, 0.04f, 0.08f}, 0.88f);
    int legendW = 110 * sc;
    int side = std::min(r.height() - 24 * sc, r.width() - legendW - 16 * sc);
    int mx0 = 8 * sc, my0 = (r.height() - side) / 2 + 4 * sc;
    const float half = 72.f;
    auto toMap = [&](float x, float z, int& px, int& py) {
        px = mx0 + int((x + half) / (2 * half) * side);
        py = my0 + int((z + half) / (2 * half) * side);
    };
    // Region palette: low ground, high ground, and the colour of the "water".
    Vec3 lo{0.25f, 0.45f, 0.2f}, hi{0.6f, 0.75f, 0.45f}, wet{0.15f, 0.35f, 0.7f};
    switch (region_) {
        case REGION_CAVERNS: lo = {0.25f, 0.22f, 0.32f}; hi = {0.55f, 0.5f, 0.65f}; break;
        case REGION_RUINS: lo = {0.3f, 0.38f, 0.22f}; hi = {0.62f, 0.62f, 0.5f}; break;
        case REGION_FROSTFALL: lo = {0.6f, 0.68f, 0.78f}; hi = {0.95f, 0.97f, 1.0f}; wet = {0.25f, 0.45f, 0.75f}; break;
        case REGION_HIGHLANDS: lo = {0.25f, 0.18f, 0.16f}; hi = {0.55f, 0.4f, 0.32f}; break;
        case REGION_KEEP: lo = {0.35f, 0.33f, 0.3f}; hi = {0.65f, 0.6f, 0.52f}; break;
        case REGION_SANCTUM: lo = {0.35f, 0.45f, 0.4f}; hi = {0.7f, 0.72f, 0.6f}; break;
        case REGION_SKY: lo = {0.45f, 0.5f, 0.42f}; hi = {0.75f, 0.8f, 0.65f}; break;
        case REGION_CITADEL: lo = {0.3f, 0.22f, 0.3f}; hi = {0.55f, 0.45f, 0.55f}; break;
        default: break;
    }
    if (world_.lava) wet = {0.95f, 0.4f, 0.1f};
    if (world_.cloudSea) wet = {0.85f, 0.88f, 0.95f};
    const int cells = 72;
    float cellW = float(side) / cells;
    float hmin = 1e9f, hmax = -1e9f;
    static std::vector<float> hs;
    hs.assign(cells * cells, 0.f);
    for (int j = 0; j < cells; ++j)
        for (int i = 0; i < cells; ++i) {
            float x = -half + (i + 0.5f) * 2 * half / cells, z = -half + (j + 0.5f) * 2 * half / cells;
            float h = world_.terrainHeight(x, z);
            hs[j * cells + i] = h;
            hmin = std::min(hmin, h);
            hmax = std::max(hmax, h);
        }
    {
        // Shade by the 5th..92nd height percentile so the tall rim cliffs don't flatten the interior.
        std::vector<float> sorted = hs;
        std::sort(sorted.begin(), sorted.end());
        hmin = sorted[sorted.size() * 5 / 100];
        hmax = std::max(hmin + 1.f, sorted[sorted.size() * 92 / 100]);
    }
    float wl = world_.waterLevel();
    bool hasWater = world_.lava || world_.cloudSea || wl > hmin + 0.01f;
    for (int j = 0; j < cells; ++j)
        for (int i = 0; i < cells; ++i) {
            float h = hs[j * cells + i];
            Vec3 c;
            if (hasWater && h < wl) c = wet * (0.8f + 0.2f * clampf((h - hmin) / std::max(0.1f, wl - hmin), 0.f, 1.f));
            else c = lerp(lo, hi, clampf((h - hmin) / std::max(1.f, hmax - hmin), 0.f, 1.f));
            int px = mx0 + int(i * cellW), py = my0 + int(j * cellW);
            int pw = mx0 + int((i + 1) * cellW) - px, ph = my0 + int((j + 1) * cellW) - py;
            r.fillRect(px, py, pw, ph, c);
        }
    // Walls, ledges and other raised blocks.
    for (const Box& b : world_.boxes) {
        if (!b.alive) continue;
        float ground = world_.terrainHeight((b.mn.x + b.mx.x) * 0.5f, (b.mn.z + b.mx.z) * 0.5f);
        if (b.mx.y < ground + 0.6f) continue;
        int x0, y0, x1, y1;
        toMap(b.mn.x, b.mn.z, x0, y0);
        toMap(b.mx.x, b.mx.z, x1, y1);
        Vec3 c{0.22f, 0.2f, 0.2f};
        if (b.kind == BoxKind::Ice) c = {0.6f, 0.85f, 1.0f};
        else if (b.kind == BoxKind::Cracked) c = {0.5f, 0.35f, 0.25f};
        r.fillRect(x0, y0, std::max(1, x1 - x0), std::max(1, y1 - y0), c, 0.85f);
    }
    auto dot = [&](const Vec3& p, int rad, const Vec3& c) {
        int px, py;
        toMap(p.x, p.z, px, py);
        r.fillRect(px - rad - sc, py - rad - sc, 2 * (rad + sc) + 1, 2 * (rad + sc) + 1, {0, 0, 0}, 0.7f);
        r.fillRect(px - rad, py - rad, 2 * rad + 1, 2 * rad + 1, c);
    };
    for (const Portal& pt : world_.portals)
        dot(pt.pos, 3 * sc, portalOpen(pt) ? Vec3{1.0f, 0.85f, 0.35f} : Vec3{0.45f, 0.45f, 0.5f});
    int caged = 0;
    for (const Cage& c : cages_)
        if (!c.open) { dot(c.pos, 2 * sc, {0.95f, 0.3f, 0.3f}); ++caged; }
    for (const Npc& n : world_.npcs) dot(n.pos, 2 * sc, {0.4f, 0.95f, 0.5f});
    // Fenna: a white dot with a nose pointing where she faces (blinks gently).
    {
        int px, py;
        toMap(p_.pos.x, p_.pos.z, px, py);
        float blink = 0.75f + 0.25f * std::sin(time_ * 6.f);
        r.fillRect(px - 3 * sc, py - 3 * sc, 7 * sc, 7 * sc, {0, 0, 0}, 0.8f);
        r.fillRect(px - 2 * sc, py - 2 * sc, 5 * sc, 5 * sc, Vec3{1, 1, 1} * blink);
        float fx = -std::sin(p_.yaw), fz = -std::cos(p_.yaw);
        for (int k = 3; k <= 6; ++k)
            r.fillRect(px + int(fx * k * sc) - sc / 2, py + int(fz * k * sc) - sc / 2, sc + 1, sc + 1, {1, 0.9f, 0.4f});
    }
    // Frame and legend.
    r.fillRect(mx0 - sc, my0 - sc, side + 2 * sc, sc, kGold);
    r.fillRect(mx0 - sc, my0 + side, side + 2 * sc, sc, kGold);
    r.fillRect(mx0 - sc, my0, sc, side, kGold);
    r.fillRect(mx0 + side, my0, sc, side, kGold);
    int lx = mx0 + side + 8 * sc, ly = my0;
    drawText(r, lx, 4 * sc, "MAP", kGold, sc * 2);
    for (const std::string& line : wrapText(regionName(region_), r.width() - lx - 4 * sc, sc)) {
        drawText(r, lx, ly, line, kWhite, sc);
        ly += 10 * sc;
    }
    ly += 4 * sc;
    char buf[64];
    std::snprintf(buf, sizeof buf, "Motes %d/%zu", motesCollected(), world_.motes.size());
    drawText(r, lx, ly, buf, kDim, sc);
    ly += 10 * sc;
    if (region_ != REGION_HUB) {
        drawText(r, lx, ly, heartstoneFoundIn(region_) ? "Heartstone: found" : "Heartstone: lost", kDim, sc);
        ly += 10 * sc;
        if (region_ != REGION_HUB)
            drawText(r, lx, ly, bossBeatenIn(region_) ? "Guardian: beaten" : "Guardian: waiting", kDim, sc);
        ly += 10 * sc;
    } else {
        std::snprintf(buf, sizeof buf, "Heartstones %d/8", heartstoneCount());
        drawText(r, lx, ly, buf, kDim, sc);
        ly += 10 * sc;
    }
    if (region_ != REGION_HUB) {
        std::snprintf(buf, sizeof buf, "Seeds %d/%d", __builtin_popcount(unsigned(save_.seeds[region_] & 7)), kSeedsPerRealm);
        drawText(r, lx, ly, buf, kDim, sc);
        ly += 10 * sc;
    }
    if (hasVillager(region_)) {
        bool done = save_.questsDone & (1 << region_);
        std::snprintf(buf, sizeof buf, "%s: %s", villagerName(region_), done ? "helped" : "needs help");
        drawText(r, lx, ly, buf, kDim, sc);
        ly += 10 * sc;
    }
    ly += 6 * sc;
    auto key = [&](const Vec3& c, const char* label) {
        r.fillRect(lx, ly + sc, 5 * sc, 5 * sc, c);
        drawText(r, lx + 9 * sc, ly, label, kWhite, sc);
        ly += 10 * sc;
    };
    key({1, 1, 1}, "Fenna");
    key({1.0f, 0.85f, 0.35f}, "Waygate");
    key({0.45f, 0.45f, 0.5f}, "Sealed gate");
    if (caged) key({0.95f, 0.3f, 0.3f}, "Caged creature");
    if (!world_.npcs.empty()) key({0.4f, 0.95f, 0.5f}, "Friend");
    drawText(r, lx, r.height() - 12 * sc, "Esc: close", kDim, sc);
}

void Game::renderWheel(Rasterizer& r) {
    int sc = uiScale(r, settings_.largeText);
    int cx = r.width() / 2, cy = r.height() / 2;
    r.fillRect(0, 0, r.width(), r.height(), {0.05f, 0.0f, 0.15f}, 0.35f);
    for (int i = 0; i < FORM_COUNT; ++i) {
        Form f = Form(i);
        float ang = i * 2 * kPi / float(FORM_COUNT);
        int px = cx + int(std::sin(ang) * 70 * sc), py = cy - int(std::cos(ang) * 50 * sc);
        bool sel = wheelChoice_ == f;
        bool ok = save_.unlocked[f];
        std::string name = ok ? formStats(f).name : "???";
        int w = textWidth(name, sc) + 10 * sc;
        drawPanel(r, px - w / 2, py - 8 * sc, w, 16 * sc, sel ? 0.95f : 0.6f);
        drawText(r, px - w / 2 + 5 * sc, py - 4 * sc, name, sel ? kGold : (ok ? kWhite : kDim), sc);
    }
    centerText(r, cy - 3 * sc, "CHOOSE", kGold, sc);
}

void Game::renderConsole(Rasterizer& r) {
    int sc = uiScale(r, false);
    int h = 120 * sc;
    r.fillRect(0, 0, r.width(), h, {0, 0, 0}, 0.75f);
    char stats[128];
    std::snprintf(stats, sizeof stats, "TRIS %d  PX %d  POS %.1f %.1f %.1f  PROJ %zu  PART %zu", r.trianglesDrawn,
                  r.pixelsShaded, p_.pos.x, p_.pos.y, p_.pos.z, projectiles_.size(), particles_.size());
    drawText(r, 4 * sc, 4 * sc, stats, {0.6f, 1, 0.6f}, sc, false);
    int y = 14 * sc;
    for (const auto& l : consoleOut_) {
        drawText(r, 4 * sc, y, l.substr(0, size_t(r.width() / (6 * sc))), kWhite, sc, false);
        y += 8 * sc;
    }
    drawText(r, 4 * sc, h - 10 * sc, "] " + consoleLine_ + (int(time_ * 2) % 2 ? "_" : ""), kGold, sc, false);
}

}  // namespace k64
