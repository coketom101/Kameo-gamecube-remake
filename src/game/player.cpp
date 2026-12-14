// Player movement state machine, transformations and camera.
#include "core/log.h"
#include "game/game.h"
#include "render/meshbuild.h"

namespace k64 {
namespace {
Vec3 forwardOf(float yaw) { return {-std::sin(yaw), 0, -std::cos(yaw)}; }
float yawOf(const Vec3& d) { return std::atan2(-d.x, -d.z); }

float stageMul(const SaveData& s, Form f, float perStage) {
    return 1.f + perStage * float(s.progress[f].stage());
}
}  // namespace

bool Game::transformTo(Form f) {
    if (f == p_.form) return false;
    if (!save_.unlocked[f]) {
        showMessage("You haven't rescued that creature yet.");
        return false;
    }
    const FormStats& to = formStats(f);
    bool inDeep = p_.state == PState::Swim || p_.state == PState::Dive;
    if (inDeep && !to.canSwim && f != FORM_ABYSSHELL) {
        showMessage(std::string(to.name) + " can't swim! Get to shore first.");
        return false;
    }
    if (p_.state == PState::Dive) {
        showMessage("Surface before transforming.");
        return false;
    }
    if (p_.state == PState::Climb) {
        showMessage("You can't transform while climbing.");
        return false;
    }
    if (p_.burrowed) {
        showMessage("Surface first (press K).");
        return false;
    }
    if (p_.dashRod >= 0) return false;
    p_.perchRod = -1;
    p_.dashT = -1;
    // Make sure the larger body fits here.
    Vec3 test = p_.pos;
    world_.resolveCylinder(test, to.radius, to.height);
    if (lenXZ(test - p_.pos) > 0.6f) {
        showMessage("Not enough room to transform here.");
        return false;
    }
    p_.pos = test;
    p_.form = f;
    world_.revealPhantoms = f == FORM_LUMISPRITE;
    p_.transformFlash = 1.f;
    p_.attackT = p_.specialT = -1;
    p_.leaping = p_.leapStomp = p_.emberDive = false;
    if (inDeep) p_.state = f == FORM_ABYSSHELL ? PState::Air : PState::Swim;  // Abysshell sinks to the bed
    else if (p_.state != PState::Air && p_.state != PState::Glide) p_.state = PState::Ground;
    else p_.state = PState::Air;
    Vec3 c = f == FORM_EMBERCLAW ? Vec3{1, 0.5f, 0.2f}
             : f == FORM_TIDEFIN ? Vec3{0.3f, 0.7f, 1}
             : f == FORM_STONEHORN ? Vec3{0.8f, 0.7f, 0.4f}
             : f == FORM_THORNROOT ? Vec3{0.4f, 0.9f, 0.3f}
             : f == FORM_GALECREST ? Vec3{0.85f, 0.95f, 1.0f}
             : f == FORM_MAGMABACK ? Vec3{1.0f, 0.45f, 0.1f}
             : f == FORM_CLINGTAIL ? Vec3{0.55f, 0.85f, 0.35f}
             : f == FORM_SPRINGHOP ? Vec3{0.75f, 0.85f, 1.0f}
             : f == FORM_LUMISPRITE ? Vec3{1.0f, 0.95f, 0.6f}
             : f == FORM_FROSTMAW ? Vec3{0.75f, 0.9f, 1.0f}
             : f == FORM_PYROWING ? Vec3{1.0f, 0.55f, 0.15f}
             : f == FORM_BURROWFANG ? Vec3{0.75f, 0.6f, 0.35f}
             : f == FORM_STORMTAIL ? Vec3{0.5f, 0.85f, 1.0f}
             : f == FORM_ABYSSHELL ? Vec3{0.3f, 0.6f, 0.65f}
                                   : Vec3{0.7f, 1, 0.9f};
    burst(p_.pos + Vec3{0, 0.8f, 0}, c, 28, 5.f, 0.5f, 0.7f);
    synth_.play(Sfx::Transform);
    logf("transform -> %s", to.name);
    return true;
}

int Game::maxFlaps() const { return save_.progress[FORM_PYROWING].stage() >= 2 ? 3 : 2; }

void Game::updatePlayer(float dt, const InputState& in) {
    const FormStats& fs = formStats(p_.form);
    world_.burrowing = p_.burrowed;
    p_.animTime += dt;
    p_.stateT += dt;
    p_.invuln = std::max(0.f, p_.invuln - dt);
    p_.transformFlash = std::max(0.f, p_.transformFlash - dt * 3.f);
    p_.magic = std::min(p_.maxMagic, p_.magic + 6.f * dt);
    p_.energy = std::min(100.f, p_.energy + 12.f * dt);
    if (p_.attackT >= 0) {
        p_.attackT += dt / (p_.form == FORM_EMBERCLAW ? 0.22f : 0.35f);
        if (p_.attackT >= 1) p_.attackT = -1;
    }

    // Camera-relative movement
    Vec3 camF = forwardOf(camYaw_), camR{std::cos(camYaw_), 0, -std::sin(camYaw_)};
    Vec3 wish = camR * in.moveX + camF * in.moveY;
    // Lock-on: move relative to the target instead (left/right circle-strafes it) and keep facing it.
    Vec3 lockDir{0, 0, 0};
    if (lockTarget_ >= 0 && lockTarget_ < int(enemies_.size()) && enemies_[lockTarget_].alive &&
        (p_.state == PState::Ground || p_.state == PState::Air)) {
        Vec3 f = enemies_[lockTarget_].pos - p_.pos;
        f.y = 0;
        float l = length(f);
        if (l > 0.3f) {
            f = f / l;
            lockDir = f;
            Vec3 right{-f.z, 0, f.x};
            // Pure sideways input orbits at the radius Fenna had when she started circling.
            if (std::fabs(in.moveY) > 0.2f || std::fabs(in.moveX) < 0.2f || strafeR_ <= 0) strafeR_ = l;
            float hold = std::fabs(in.moveY) > 0.2f ? 0.f : clampf((l - strafeR_) * 1.5f, -0.6f, 0.6f);
            wish = right * in.moveX + f * (in.moveY + hold);
        }
    }
    const bool strafing = lenXZ(lockDir) > 0.5f;
    if (!strafing) strafeR_ = 0;
    float mag = std::min(1.f, length(wish));
    if (mag > 0.001f) wish = wish / length(wish);
    bool walk = in.held[BTN_WALK];
    float topSpeed = walk ? fs.walkSpeed : lerp(fs.walkSpeed, fs.runSpeed, saturate((mag - 0.5f) * 2.f));
    if (p_.form == FORM_EMBERCLAW) topSpeed *= stageMul(save_, FORM_EMBERCLAW, 0.08f);
    if (p_.burrowed) topSpeed *= 1.2f * stageMul(save_, FORM_BURROWFANG, 0.1f);
    const bool submerged = p_.form == FORM_ABYSSHELL && world_.inWater(p_.pos.x, p_.pos.z) &&
                           p_.pos.y + fs.height * 0.5f < world_.waterLevel();
    if (submerged) topSpeed *= 0.8f;
    if (p_.form == FORM_ABYSSHELL && p_.specialT >= 0) topSpeed *= 0.35f;  // shuffling inside the shell
    float targetSpeed = mag * topSpeed * (strafing ? 0.85f : 1.f);

    auto setState = [&](PState s) {
        if (p_.state != s) {
            p_.state = s;
            p_.stateT = 0;
        }
    };
    auto steerHorizontal = [&](float accel, float speed) {
        Vec3 target = wish * speed * (mag > 0 ? 1.f : 0.f);
        Vec3 hv{p_.vel.x, 0, p_.vel.z};
        Vec3 diff = target - hv;
        float dl = length(diff);
        float step = accel * dt;
        if (dl > step) diff = diff * (step / dl);
        p_.vel.x += diff.x;
        p_.vel.z += diff.z;
    };
    auto faceWish = [&](float rate) {
        if (strafing) {
            float d = wrapAngle(yawOf(lockDir) - p_.yaw);
            p_.yaw = wrapAngle(p_.yaw + clampf(d, -rate * 1.5f * dt, rate * 1.5f * dt));
            return;
        }
        if (mag < 0.1f) return;
        float d = wrapAngle(yawOf(wish) - p_.yaw);
        p_.yaw = wrapAngle(p_.yaw + clampf(d, -rate * dt, rate * dt));
    };

    // Actions available in most states
    bool canAct = p_.state == PState::Ground || p_.state == PState::Air || p_.state == PState::Swim ||
                  (p_.state == PState::Dive && p_.form == FORM_TIDEFIN) ||
                  p_.state == PState::Glide;
    if (canAct && in.pressed[BTN_ATTACK] && !p_.burrowed) playerAttack();
    playerSpecial(dt, in.pressed[BTN_SPECIAL], in.held[BTN_SPECIAL]);
    // Magmaback's third ability (stage 2): Dodge lays a Magma Bomb instead of rolling.
    if (in.pressed[BTN_DODGE] && p_.state == PState::Ground && p_.form == FORM_MAGMABACK &&
        save_.progress[FORM_MAGMABACK].stage() >= 2) {
        if (bombs_.size() < 2) {
            bombs_.push_back({p_.pos + forwardOf(p_.yaw) * -0.8f});
            synth_.play(Sfx::Charge);
        }
    } else if (in.pressed[BTN_DODGE] && p_.state == PState::Ground && !p_.burrowed) {
        setState(PState::Dodge);
        synth_.play(Sfx::Dodge);
        Vec3 d = mag > 0.1f ? wish : forwardOf(p_.yaw);
        p_.yaw = yawOf(d);
        p_.vel = d * (p_.form == FORM_STONEHORN ? 9.f : 12.f);
        p_.invuln = 0.4f;
        synth_.play(Sfx::Jump);
    }

    // Stormtail: bolting along a line of lightning to a rod, or perched on a rod's tip.
    if (p_.dashRod >= 0) {
        Vec3 goal = world_.rods[p_.dashRod].tip - Vec3{0, 0.35f, 0};
        Vec3 d = goal - p_.pos;
        float l = length(d), stepLen = 32.f * dt;
        if (lenXZ(d) > 0.1f) p_.yaw = yawOf(Vec3{d.x, 0, d.z});
        burst(p_.pos + Vec3{0, 0.4f, 0}, {0.6f, 0.9f, 1.0f}, 2, 1.5f, 0.2f, 0.25f);
        if (l <= stepLen) {
            p_.pos = goal;
            p_.vel = {0, 0, 0};
            p_.perchRod = p_.dashRod;
            p_.dashRod = -1;
            setState(PState::Air);
            synth_.play(Sfx::Bolt);
            burst(world_.rods[p_.perchRod].tip, {0.6f, 0.9f, 1.0f}, 16, 4.f, 0.3f, 0.4f);
            if (world_.rods[p_.perchRod].dynamo >= 0) chargeDynamo(world_.rods[p_.perchRod].dynamo);
        } else {
            p_.vel = d / l * 32.f;
            p_.pos += d / l * stepLen;
        }
        p_.speed01 = 1.f;
        p_.onGround = false;
        return;
    }
    if (p_.perchRod >= 0) {
        p_.pos = world_.rods[p_.perchRod].tip - Vec3{0, 0.35f, 0};
        p_.vel = {0, 0, 0};
        p_.onGround = false;
        faceWish(6.f);
        if (in.pressed[BTN_JUMP]) {  // let go: a little hop off the rod
            p_.perchRod = -1;
            p_.vel = forwardOf(p_.yaw) * 3.f;
            p_.vel.y = 6.f;
            setState(PState::Air);
            synth_.play(Sfx::Jump);
        } else {
            setState(PState::Air);
            p_.speed01 = 0;
            return;
        }
    }

    const float wl = world_.waterLevel();
    int groundBox = -1;
    float ground = world_.groundHeight(p_.pos.x, p_.pos.z, p_.pos.y, fs.radius, 0.55f, &groundBox);
    float depth = world_.inWater(p_.pos.x, p_.pos.z) ? wl - ground : 0.f;
    bool deep = depth > fs.height * 0.6f;

    switch (p_.state) {
        case PState::Ground: {
            p_.gustUsed = false;
            p_.flaps = 0;
            p_.dashT = -1;
            steerHorizontal(fs.accel, targetSpeed);
            faceWish(12.f);
            p_.vel.y = 0;
            if (in.pressed[BTN_JUMP] && !p_.burrowed) {
                p_.vel.y = fs.jumpVel;
                setState(PState::Air);
                synth_.play(Sfx::Jump);
                p_.jumpHeld = true;
            }
            break;
        }
        case PState::Air:
        case PState::Glide: {
            if (p_.dashT > 0) {  // Stormtail's plain Bolt Dash: a straight, gravity-free streak
                p_.dashT -= dt;
                if (int(p_.dashT * 20) != int((p_.dashT + dt) * 20))
                    hitWorldAt(p_.pos + Vec3{0, 0.5f, 0}, 1.1f, Element::Storm, 1.2f * stageMul(save_, FORM_STORMTAIL, 0.25f));
                burst(p_.pos + Vec3{0, 0.4f, 0}, {0.6f, 0.9f, 1.0f}, 2, 1.5f, 0.2f, 0.25f);
                break;
            }
            steerHorizontal(fs.accel * 0.45f, std::max(targetSpeed, p_.state == PState::Glide ? 6.5f * mag : 0.f));
            faceWish(6.f);
            p_.vel.y -= fs.gravity * (submerged ? 0.35f : 1.f) * dt;  // Abysshell drifts down through water
            if (submerged) p_.vel.y = std::max(p_.vel.y, -5.f);
            if (!in.held[BTN_JUMP]) p_.jumpHeld = false;
            // short hop: release jump early to cut the ascent
            if (!in.held[BTN_JUMP] && p_.vel.y > 0 && p_.state == PState::Air && !p_.leaping) p_.vel.y -= fs.gravity * dt;
            if (fs.canGlide && in.held[BTN_JUMP] && p_.vel.y < 0 && p_.state != PState::Glide) {
                setState(PState::Glide);
                synth_.play(Sfx::Glide);
            }
            // Pyrowing: a few strong wing beats per flight (tap jump in the air). No free flight.
            if (p_.form == FORM_PYROWING && in.pressed[BTN_JUMP] && !p_.emberDive) {
                if (p_.flaps < maxFlaps()) {
                    ++p_.flaps;
                    p_.vel.y = std::max(p_.vel.y, 7.5f);
                    p_.leaping = true;  // a full beat: releasing jump doesn't cut it short
                    setState(PState::Air);
                    p_.jumpHeld = true;
                    burst(p_.pos + Vec3{0, 0.5f, 0}, {1.0f, 0.6f, 0.25f}, 8, 3.f, 0.3f, 0.4f);
                    synth_.play(Sfx::Jump);
                }
            }
            if (p_.state == PState::Glide) {
                if (!in.held[BTN_JUMP]) setState(PState::Air);
                else p_.vel.y = std::max(p_.vel.y, p_.form == FORM_GALECREST ? -0.9f : p_.form == FORM_PYROWING ? -1.4f : -2.2f);
            }
            // Lava updrafts lift Pyrowing; anyone else just feels the scorching heat.
            // Wind columns also carry a gliding Galecrest.
            for (const Updraft& u : world_.updrafts) {
                if (!u.active || lenXZ(p_.pos - u.base) > u.radius || p_.pos.y > u.top) continue;
                bool rides = (p_.form == FORM_PYROWING && !p_.emberDive) ||
                             (u.wind && p_.form == FORM_GALECREST && p_.state == PState::Glide);
                if (rides) {
                    float want = (in.held[BTN_JUMP] ? 10.f : 6.f) * saturate((u.top - p_.pos.y) / 2.5f);
                    p_.vel.y = approach(p_.vel.y, want, 45.f * dt);
                    p_.flaps = 0;
                    if (int(time_ * 10) != int((time_ - dt) * 10))
                        burst(p_.pos, {1.0f, 0.7f, 0.3f}, 2, 2.f, 0.3f, 0.4f);
                } else if (messageT_ <= 0) {
                    showMessage(u.wind ? "A rushing column of wind! Spread some wings and glide into it."
                                       : "A scorching updraft! Only wings of fire could ride it.", 2.f);
                }
            }
            if (p_.vel.y < -30.f) p_.vel.y = -30.f;
            break;
        }
        case PState::Swim: {
            float sp = fs.swimSpeed * (p_.form == FORM_TIDEFIN ? stageMul(save_, FORM_TIDEFIN, 0.15f) : 1.f);
            steerHorizontal(fs.accel * 0.5f, mag * sp);
            faceWish(5.f);
            p_.vel.y = 0;
            p_.pos.y = lerp(p_.pos.y, wl - fs.height * 0.65f, saturate(dt * 8));
            if (in.pressed[BTN_JUMP]) {
                p_.vel.y = fs.jumpVel * 0.85f;
                setState(PState::Air);
                synth_.play(Sfx::Splash);
            }
            if (fs.canDive && in.held[BTN_SPECIAL]) {
                setState(PState::Dive);
                synth_.play(Sfx::Splash);
            }
            if (!deep) setState(PState::Ground);
            break;
        }
        case PState::Dive: {
            float sp = fs.swimSpeed * stageMul(save_, FORM_TIDEFIN, 0.15f);
            steerHorizontal(fs.accel * 0.6f, mag * sp);
            faceWish(5.f);
            float vy = 0.6f;  // gentle buoyancy
            if (in.held[BTN_SPECIAL]) vy = -4.5f;
            if (in.held[BTN_JUMP]) vy = 5.f;
            p_.vel.y = approach(p_.vel.y, vy, 20.f * dt);
            if (p_.pos.y >= wl - fs.height * 0.65f && p_.vel.y >= 0) {
                p_.pos.y = wl - fs.height * 0.65f;
                setState(PState::Swim);
            }
            if (int(time_ * 6) != int((time_ - dt) * 6)) burst(p_.pos + Vec3{0, 0.8f, 0}, {0.8f, 0.9f, 1}, 1, 0.5f, 0.2f, 0.8f);
            break;
        }
        case PState::Climb: {
            p_.vel = {0, 0, 0};
            const Box& b = world_.boxes[p_.climbBox];
            // Climb on any axis-aligned face: yaw points into the wall, `side` runs along it.
            float climbSp = p_.form == FORM_CLINGTAIL ? 1.5f * stageMul(save_, FORM_CLINGTAIL, 0.1f) : 1.f;
            p_.pos.y += in.moveY * 2.6f * climbSp * dt;
            Vec3 side{std::cos(p_.yaw), 0, -std::sin(p_.yaw)};
            p_.pos += side * (in.moveX * 2.0f * climbSp * dt);
            if (std::fabs(side.x) > 0.5f) p_.pos.x = clampf(p_.pos.x, b.mn.x + 0.3f, b.mx.x - 0.3f);
            else p_.pos.z = clampf(p_.pos.z, b.mn.z + 0.3f, b.mx.z - 0.3f);
            p_.speed01 = std::fabs(in.moveY) + std::fabs(in.moveX) * 0.5f;
            if (p_.pos.y >= b.mx.y - 0.4f) {
                // clamber over the top onto the plateau
                p_.pos = p_.pos + forwardOf(p_.yaw) * 1.6f;
                p_.pos.y = b.mx.y + 0.15f;
                p_.vel = forwardOf(p_.yaw) * 2.f;
                setState(PState::Air);
            } else if (in.pressed[BTN_JUMP]) {
                p_.vel = forwardOf(p_.yaw) * -5.f;
                p_.vel.y = 6.f;
                p_.yaw = wrapAngle(p_.yaw + kPi);
                setState(PState::Air);
                synth_.play(Sfx::Jump);
            } else if (in.moveY < 0 && p_.pos.y <= world_.terrainHeight(p_.pos.x, p_.pos.z) + 0.05f) {
                setState(PState::Ground);
            }
            break;
        }
        case PState::Dodge: {
            p_.vel.x *= std::pow(0.02f, dt);
            p_.vel.z *= std::pow(0.02f, dt);
            p_.vel.y -= fs.gravity * dt;
            if (p_.stateT > 0.38f) setState(p_.onGround ? PState::Ground : PState::Air);
            break;
        }
        case PState::Charge: {
            float sp = 15.f * stageMul(save_, FORM_STONEHORN, 0.1f);
            faceWish(2.5f);
            Vec3 f = forwardOf(p_.yaw);
            p_.vel.x = f.x * sp;
            p_.vel.z = f.z * sp;
            p_.vel.y -= fs.gravity * dt;
            if (int(p_.stateT * 20) % 2 == 0)
                burst(p_.pos + Vec3{0, 0.2f, 0}, {0.6f, 0.5f, 0.4f}, 1, 2.f, 0.6f, 0.4f);
            // hit enemies in front
            for (Enemy& e : enemies_)
                if (e.alive && e.hurtT <= 0 && length(e.pos - p_.pos) < fs.radius + 1.0f)
                    damageEnemy(e, 3.f * stageMul(save_, FORM_STONEHORN, 0.25f), Element::Earth, p_.pos);
            for (Cage& c : cages_)
                if (!c.open && lenXZ(c.pos - p_.pos) < 2.4f) hitWorldAt(c.pos + Vec3{0, 1, 0}, 0.5f, Element::Earth, 2);
            if (p_.stateT > 0.8f * stageMul(save_, FORM_STONEHORN, 0.25f)) setState(PState::Ground);
            break;
        }
        case PState::Hurt: {
            p_.vel.x *= std::pow(0.05f, dt);
            p_.vel.z *= std::pow(0.05f, dt);
            p_.vel.y -= fs.gravity * dt;
            if (p_.stateT > 0.35f) setState(p_.onGround ? PState::Ground : PState::Air);
            break;
        }
    }

    // Integrate and collide
    Vec3 old = p_.pos;
    float oldGround = ground;
    if (p_.state != PState::Climb) p_.pos += p_.vel * dt;
    if (p_.burrowed && world_.inWater(p_.pos.x, p_.pos.z) && world_.terrainHeight(p_.pos.x, p_.pos.z) < world_.waterLevel() + 0.2f) {
        p_.pos.x = old.x;  // the soil turns to mud under water (or rock under lava)
        p_.pos.z = old.z;
        p_.vel.x = p_.vel.z = 0;
        if (messageT_ <= 0) showMessage(world_.lava ? "Solid rock under the lava. No way through." : "Too wet to dig any further.", 1.5f);
    }
    int touched = world_.resolveCylinder(p_.pos, fs.radius, fs.height);

    // Charging into breakable / solid walls
    if (p_.state == PState::Charge && touched >= 0) {
        Box& b = world_.boxes[touched];
        if (b.kind == BoxKind::Cracked && b.alive) {
            b.alive = false;
            wallFlag(region_) = true;
            synth_.play(Sfx::Break);
            shake_ = 0.6f;
            burst((b.mn + b.mx) * 0.5f, {0.7f, 0.6f, 0.5f}, 40, 9.f, 0.7f, 1.2f);
            showMessage("The cracked wall crumbles!");
            autosave();
        } else if (!isVine(b.kind) && p_.stateT > 0.1f) {
            shake_ = 0.3f;
            synth_.play(Sfx::Hit);
            p_.vel = forwardOf(p_.yaw) * -4.f;
            p_.vel.y = 3.f;
            setState(PState::Hurt);
        }
    }
    // Walk into a vine (Fenna, Clingtail) or a mossy wall (Clingtail only) -> start climbing
    bool gripMoss = p_.form == FORM_CLINGTAIL;
    if (touched >= 0 && fs.canClimb &&
        (isVine(world_.boxes[touched].kind) || (gripMoss && world_.boxes[touched].kind == BoxKind::Moss)) &&
        (p_.state == PState::Ground || p_.state == PState::Air || p_.state == PState::Glide) && in.moveY > 0.3f) {
        const Box& b = world_.boxes[touched];
        Vec3 c = (b.mn + b.mx) * 0.5f, h = (b.mx - b.mn) * 0.5f;
        float rx = (p_.pos.x - c.x) / std::max(0.01f, h.x), rz = (p_.pos.z - c.z) / std::max(0.01f, h.z);
        Vec3 n = std::fabs(rx) > std::fabs(rz) ? Vec3{rx > 0 ? 1.f : -1.f, 0, 0} : Vec3{0, 0, rz > 0 ? 1.f : -1.f};
        p_.climbBox = touched;
        p_.yaw = std::atan2(n.x, n.z);  // face into the wall
        if (n.x > 0) p_.pos.x = b.mx.x + fs.radius;
        else if (n.x < 0) p_.pos.x = b.mn.x - fs.radius;
        else if (n.z > 0) p_.pos.z = b.mx.z + fs.radius;
        else p_.pos.z = b.mn.z - fs.radius;
        p_.vel = {0, 0, 0};
        setState(PState::Climb);
    }
    if (touched >= 0 && world_.boxes[touched].kind == BoxKind::Moss && !gripMoss && messageT_ <= 0) {
        showMessage(save_.unlocked[FORM_CLINGTAIL] ? "Thick, damp moss. Clingtail's sticky toes could scale it."
                                                   : "A wall of thick, damp moss. Something with sticky feet might climb it.");
    }
    if (touched >= 0 && world_.boxes[touched].kind == BoxKind::Cracked && p_.state != PState::Charge &&
        messageT_ <= 0) {
        showMessage(save_.unlocked[FORM_STONEHORN] ? "Cracked rock... a charging creature could smash it."
                                                   : "The rock here is cracked.");
    }
    if (touched >= 0 && world_.boxes[touched].kind == BoxKind::Obsidian && messageT_ <= 0) {
        showMessage(save_.unlocked[FORM_MAGMABACK] ? "Volcanic glass. Only a mighty Quake Slam could shatter it."
                                                   : "A wall of black volcanic glass. Nothing here can scratch it.");
    }
    if (touched >= 0 && world_.boxes[touched].kind == BoxKind::Palisade && messageT_ <= 0) {
        showMessage(save_.unlocked[FORM_BURROWFANG] ? "A stockade of stakes in soft soil. Burrowfang could tunnel under it."
                                                    : "A tall stockade of sharpened stakes, sunk in soft soil.");
    }
    if (touched >= 0 && world_.boxes[touched].kind == BoxKind::Ice && messageT_ <= 0) {
        showMessage(save_.unlocked[FORM_EMBERCLAW] ? "Solid ice. Fire would melt it." : "A wall of magic ice blocks the way.");
    }

    // Ground follow / landing
    ground = world_.groundHeight(p_.pos.x, p_.pos.z, p_.pos.y, fs.radius, 0.55f, &groundBox);
    bool airborne = p_.state == PState::Air || p_.state == PState::Glide;
    p_.onGround = false;
    if (p_.state == PState::Swim || p_.state == PState::Dive) {
        if (p_.pos.y < ground) p_.pos.y = ground;
        if (p_.state == PState::Swim && !deep && p_.pos.y <= ground + 0.3f) {
            p_.pos.y = ground;
            setState(PState::Ground);
        }
    } else if (p_.state != PState::Climb) {
        if (p_.pos.y <= ground + (airborne ? 0.f : 0.35f) && p_.vel.y <= 0.01f) {
            // steep-slope limit: can't walk up cliffs made of terrain
            Vec3 n = world_.terrainNormal(p_.pos.x, p_.pos.z);
            // (Abysshell clambers up steep lake beds while it's in the water)
            bool wading = p_.form == FORM_ABYSSHELL && world_.inWater(p_.pos.x, p_.pos.z) && p_.pos.y < wl + 0.3f;
            if (groundBox < 0 && n.y < 0.6f && ground > oldGround + 0.02f && !airborne && !wading) {
                p_.pos.x = old.x;
                p_.pos.z = old.z;
                ground = oldGround;
            }
            if (airborne && p_.vel.y < -8.f) synth_.play(Sfx::Land);
            if (airborne && p_.vel.y < -6.f && !world_.inWater(p_.pos.x, p_.pos.z))  // landing dust ring
                burst(p_.pos + Vec3{0, 0.1f, 0}, {0.78f, 0.7f, 0.58f}, 8 + int(formStats(p_.form).radius * 8), 2.5f, 0.35f, 0.45f);
            if (airborne) p_.leaping = false;
            if (airborne && p_.leapStomp) {  // Springhop's landing thump
                p_.leapStomp = false;
                hitWorldAt(p_.pos + Vec3{0, 0.4f, 0}, 2.6f, Element::Storm, 1.5f * stageMul(save_, FORM_SPRINGHOP, 0.25f));
                burst(p_.pos + Vec3{0, 0.2f, 0}, {0.7f, 0.85f, 1.0f}, 20, 6.f, 0.3f, 0.5f);
                if (settings_.screenShake) shake_ = std::max(shake_, 0.2f);
            }
            if (airborne && p_.emberDive) {  // Pyrowing's Ember Dive bursts into flame on impact
                p_.emberDive = false;
                p_.specialT = -1;
                hitWorldAt(p_.pos + Vec3{0, 0.4f, 0}, 2.4f, Element::Fire, 2.f * stageMul(save_, FORM_PYROWING, 0.25f));
                burst(p_.pos + Vec3{0, 0.3f, 0}, {1.0f, 0.55f, 0.15f}, 30, 6.f, 0.4f, 0.6f);
                synth_.play(Sfx::Flame);
                if (settings_.screenShake) shake_ = std::max(shake_, 0.2f);
            }
            if (airborne && p_.vel.y < -6.f) burst(p_.pos, {0.8f, 0.75f, 0.6f}, 6, 2.f, 0.4f, 0.4f);
            p_.pos.y = ground;
            p_.vel.y = 0;
            p_.onGround = true;
            if (airborne) setState(PState::Ground);
        } else if (p_.state == PState::Ground && p_.pos.y > ground + 0.35f) {
            setState(PState::Air);
        }
    }

    // Water handling for land states
    float newDepth = world_.inWater(p_.pos.x, p_.pos.z) ? wl - ground : 0.f;
    bool nowDeep = newDepth > fs.height * 0.6f;
    if (p_.pos.y < world_.pitY) {
        // The thorny dark at the bottom of a pit spits Fenna back up to safe footing.
        synth_.play(Sfx::Hurt);
        showMessage("Thorns in the dark! You scramble back out of the pit.", 2.5f);
        hurtPlayer(1, p_.pos);
        p_.pos = p_.lastSafe;
        p_.vel = {0, 0, 0};
        p_.emberDive = false;
        setState(PState::Ground);
    }
    if (world_.cloudSea && p_.pos.y < wl + 0.05f && newDepth > 0.15f && p_.state != PState::Climb) {
        // Through the clouds: a kindly gust carries the fall back up to the last safe footing.
        synth_.play(Sfx::Splash);
        burst(Vec3{p_.pos.x, wl, p_.pos.z}, {0.95f, 0.97f, 1.0f}, 20, 4.f, 0.5f, 0.8f);
        showMessage("Whoosh! Down through the clouds... a gust carries you back up.", 2.5f);
        hurtPlayer(1, p_.pos);
        p_.pos = p_.lastSafe;
        p_.vel = {0, 0, 0};
        p_.emberDive = false;
        setState(PState::Ground);
        nowDeep = false;
        newDepth = 0;
    }
    if (world_.lava && newDepth > 0.15f && p_.pos.y < wl + 0.05f && p_.state != PState::Climb) {
        // Molten rock: nobody swims here. Singe and hop back to the last safe footing.
        synth_.play(Sfx::Flame);
        burst(Vec3{p_.pos.x, wl, p_.pos.z}, {1.0f, 0.5f, 0.15f}, 20, 4.f, 0.4f, 0.6f);
        showMessage("Yeow! Molten lava! Find another way across.", 2.5f);
        hurtPlayer(1, p_.pos);
        p_.pos = p_.lastSafe;
        p_.vel = {0, 0, 0};
        p_.emberDive = false;
        setState(PState::Ground);
        nowDeep = false;
        newDepth = 0;
    }
    if (nowDeep && p_.pos.y < wl - fs.height * 0.5f &&
        (p_.state == PState::Ground || p_.state == PState::Air || p_.state == PState::Glide ||
         p_.state == PState::Dodge || p_.state == PState::Charge)) {
        if (p_.form == FORM_ABYSSHELL && !world_.lava) {
            // too heavy to float: it just keeps walking along the bottom
        } else if (fs.canSwim && region_ != REGION_FROSTFALL) {
            setState(PState::Swim);
            synth_.play(Sfx::Splash);
            burst(Vec3{p_.pos.x, wl, p_.pos.z}, {0.7f, 0.85f, 1}, 12, 3.f, 0.4f, 0.6f);
        } else {
            synth_.play(Sfx::Splash);
            if (region_ == REGION_FROSTFALL) showMessage("Brr! The lake is far too cold to swim. Freeze it first.");
            else showMessage(std::string(fs.name) + (p_.form == FORM_EMBERCLAW ? " hates water!" : p_.form == FORM_CLINGTAIL ? " can't swim!" : " is too heavy to swim!"));
            hurtPlayer(1, p_.pos);
            p_.pos = p_.lastSafe;
            p_.vel = {0, 0, 0};
            setState(PState::Ground);
        }
    }
    if (p_.state == PState::Ground && !nowDeep && newDepth <= 0.01f && p_.onGround) {
        if (p_.stateT > 0.3f) p_.lastSafe = p_.pos;
    }
    // Underwater currents sweep swimmers and divers along; Abysshell's weight anchors it.
    for (const Current& cu : world_.currents) {
        if (p_.pos.x < cu.mn.x || p_.pos.x > cu.mx.x || p_.pos.z < cu.mn.z || p_.pos.z > cu.mx.z || p_.pos.y > cu.mx.y ||
            p_.pos.y + fs.height < cu.mn.y)
            continue;
        p_.pos += cu.push * ((p_.form == FORM_ABYSSHELL ? 0.1f : 1.f) * dt);
        world_.resolveCylinder(p_.pos, fs.radius, fs.height);
        if (p_.form != FORM_ABYSSHELL && messageT_ <= 0) showMessage("The undertow is far too strong to swim against!", 1.5f);
    }
    if (!world_.plates.empty()) pressPlates();
    // Never sink below terrain
    float th = world_.terrainHeight(p_.pos.x, p_.pos.z);
    if (p_.pos.y < th) p_.pos.y = th;

    float hs = lenXZ(p_.vel);
    if (p_.state != PState::Climb) p_.speed01 = saturate(hs / std::max(1.f, fs.runSpeed));
}

void Game::playerAttack() {
    const FormStats& fs = formStats(p_.form);
    if (p_.attackT >= 0) return;
    Vec3 aim = forwardOf(p_.yaw);
    if (lockTarget_ >= 0 && lockTarget_ < int(enemies_.size()) && enemies_[lockTarget_].alive) {
        aim = normalize(enemies_[lockTarget_].pos + Vec3{0, 0.7f, 0} - (p_.pos + Vec3{0, fs.height * 0.6f, 0}));
        p_.yaw = yawOf(Vec3{aim.x, 0, aim.z});
    }
    Vec3 origin = p_.pos + Vec3{0, fs.height * 0.6f, 0} + forwardOf(p_.yaw) * (fs.radius + 0.2f);
    switch (p_.form) {
        case FORM_HEROINE: {
            if (p_.magic < 8) {
                showMessage("Not enough magic.", 1.5f);
                return;
            }
            p_.magic -= 8;
            p_.attackT = 0;
            projectiles_.push_back({origin, aim * 22.f, 1.2f, 1.f, 0.35f, Element::Magic, true, 0});
            synth_.play(Sfx::Bolt);
            break;
        }
        case FORM_STONEHORN:
            p_.attackT = 0;
            hitWorldAt(origin + forwardOf(p_.yaw) * 0.8f, 1.6f, Element::Earth,
                       2.f * (1.f + 0.25f * save_.progress[FORM_STONEHORN].stage()));
            synth_.play(Sfx::Hit);
            break;
        case FORM_EMBERCLAW:
            p_.attackT = 0;
            hitWorldAt(origin + forwardOf(p_.yaw) * 0.5f, 1.3f, Element::Fire,
                       1.5f * (1.f + 0.25f * save_.progress[FORM_EMBERCLAW].stage()));
            burst(origin + forwardOf(p_.yaw) * 0.6f, {1, 0.6f, 0.2f}, 5, 3.f, 0.35f, 0.25f);
            synth_.play(Sfx::Hit);
            break;
        case FORM_THORNROOT:
            p_.attackT = 0;
            hitWorldAt(origin + forwardOf(p_.yaw) * 1.0f, 1.8f, Element::Plant, 1.5f * (1.f + 0.25f * save_.progress[FORM_THORNROOT].stage()));
            synth_.play(Sfx::Hit);
            break;
        case FORM_GALECREST:
            p_.attackT = 0;
            projectiles_.push_back({origin, aim * 20.f, 0.5f, 1.f + 0.4f * save_.progress[FORM_GALECREST].stage(), 0.6f,
                                    Element::Air, true, 5});
            synth_.play(Sfx::Bolt);
            break;
        case FORM_MAGMABACK:
            p_.attackT = 0;
            hitWorldAt(origin + forwardOf(p_.yaw) * 1.0f, 1.9f, Element::Fire,
                       2.5f * (1.f + 0.25f * save_.progress[FORM_MAGMABACK].stage()));
            synth_.play(Sfx::Hit);
            if (settings_.screenShake) shake_ = std::max(shake_, 0.12f);
            break;
        case FORM_FROSTMAW:  // Frost Swipe
            p_.attackT = 0;
            hitWorldAt(origin + forwardOf(p_.yaw) * 0.7f, 1.6f, Element::Ice, 1.8f * stageMul(save_, FORM_FROSTMAW, 0.25f));
            burst(origin + forwardOf(p_.yaw) * 0.7f, {0.8f, 0.95f, 1}, 5, 3.f, 0.3f, 0.3f);
            synth_.play(Sfx::Hit);
            break;
        case FORM_PYROWING: {  // Fire Dart: a long-range ember bolt that seeks unlit braziers ahead
            p_.attackT = 0;
            if (lockTarget_ < 0) {
                int mask = brazierMask(region_);
                float best = 0.9f;  // cos of the widest angle it will bend toward (~25 degrees)
                for (size_t i = 0; i < world_.braziers.size(); ++i) {
                    if (mask & (1 << i)) continue;
                    Vec3 to = world_.braziers[i] + Vec3{0, 0.9f, 0} - origin;
                    float l = length(to);
                    if (l < 1.f || l > 30.f) continue;
                    float c = dot(Vec3{to.x, 0, to.z} / std::max(0.01f, lenXZ(to)), forwardOf(p_.yaw));
                    if (c > best) {
                        best = c;
                        aim = to / l;
                    }
                }
            }
            projectiles_.push_back({origin, aim * 26.f, 1.2f, 1.2f * stageMul(save_, FORM_PYROWING, 0.25f), 0.4f,
                                    Element::Fire, true, 0});
            burst(origin, {1.0f, 0.6f, 0.2f}, 4, 2.f, 0.25f, 0.25f);
            synth_.play(Sfx::Bolt);
            break;
        }
        case FORM_BURROWFANG:  // Claw Rake: two broad shovel claws
            p_.attackT = 0;
            hitWorldAt(origin + forwardOf(p_.yaw) * 0.6f, 1.6f, Element::Earth, 1.8f * stageMul(save_, FORM_BURROWFANG, 0.25f));
            burst(origin + forwardOf(p_.yaw) * 0.6f, {0.6f, 0.5f, 0.35f}, 5, 3.f, 0.4f, 0.3f);
            synth_.play(Sfx::Hit);
            break;
        case FORM_STORMTAIL:  // Spark Snap: a crackling bite
            p_.attackT = 0;
            hitWorldAt(origin + forwardOf(p_.yaw) * 0.5f, 1.5f, Element::Storm, 1.6f * stageMul(save_, FORM_STORMTAIL, 0.25f));
            burst(origin + forwardOf(p_.yaw) * 0.5f, {0.6f, 0.9f, 1.0f}, 6, 3.f, 0.2f, 0.25f);
            synth_.play(Sfx::Bolt);
            break;
        case FORM_ABYSSHELL:  // Shell Bash: a heavy shove with the domed shell
            p_.attackT = 0;
            hitWorldAt(origin + forwardOf(p_.yaw) * 0.8f, 1.8f, Element::Water, 2.2f * stageMul(save_, FORM_ABYSSHELL, 0.25f));
            burst(origin + forwardOf(p_.yaw) * 0.8f, {0.6f, 0.85f, 0.9f}, 6, 3.f, 0.3f, 0.3f);
            synth_.play(Sfx::Hit);
            if (settings_.screenShake) shake_ = std::max(shake_, 0.1f);
            break;
        case FORM_LUMISPRITE:  // Flare: a quick bolt of light
            p_.attackT = 0;
            projectiles_.push_back({origin, aim * 18.f, 0.9f, 1.f * stageMul(save_, FORM_LUMISPRITE, 0.25f), 0.4f,
                                    Element::Light, true, 0});
            synth_.play(Sfx::Bolt);
            break;
        case FORM_SPRINGHOP:  // Hop Kick: a quick double-legged kick in front
            p_.attackT = 0;
            hitWorldAt(origin + forwardOf(p_.yaw) * 0.6f, 1.4f, Element::Storm, 1.4f * stageMul(save_, FORM_SPRINGHOP, 0.25f));
            if (p_.state == PState::Ground) p_.vel += forwardOf(p_.yaw) * 3.f;
            synth_.play(Sfx::Hit);
            break;
        case FORM_CLINGTAIL:  // Tail Whip: a quick spin that hits all around
            p_.attackT = 0;
            hitWorldAt(p_.pos + Vec3{0, 0.4f, 0}, 1.6f, Element::Earth, 1.2f * stageMul(save_, FORM_CLINGTAIL, 0.25f));
            burst(p_.pos + Vec3{0, 0.3f, 0}, {0.6f, 0.8f, 0.4f}, 6, 3.f, 0.3f, 0.25f);
            synth_.play(Sfx::Hit);
            break;
        case FORM_TIDEFIN:
            p_.attackT = 0;
            projectiles_.push_back({origin, aim * 16.f, 0.9f, 1.f + 0.5f * save_.progress[FORM_TIDEFIN].stage(), 0.4f,
                                    Element::Water, true, 2});
            synth_.play(Sfx::Spit);
            break;
        default: break;
    }
    (void)fs;
}

void Game::playerSpecial(float dt, bool pressed, bool held) {
    switch (p_.form) {
        case FORM_HEROINE:
            // Spirit Lantern: fire a capture bubble at a weakened wild creature.
            if (pressed && p_.attackT < 0) {
                if (p_.magic < 15) {
                    showMessage("Not enough magic for the Spirit Lantern.", 1.5f);
                    break;
                }
                p_.magic -= 15;
                p_.attackT = 0;
                Vec3 aim = forwardOf(p_.yaw);
                if (lockTarget_ >= 0 && lockTarget_ < int(enemies_.size()) && enemies_[lockTarget_].alive) {
                    aim = normalize(enemies_[lockTarget_].pos + Vec3{0, 0.7f, 0} - (p_.pos + Vec3{0, 1.0f, 0}));
                    p_.yaw = yawOf(Vec3{aim.x, 0, aim.z});
                }
                projectiles_.push_back({p_.pos + Vec3{0, 1.0f, 0} + forwardOf(p_.yaw) * 0.6f, aim * 12.f, 1.4f, 0.f, 0.6f,
                                        Element::Magic, true, 4});
                synth_.play(Sfx::Spit);
            }
            break;
        case FORM_STONEHORN:
            if (pressed && p_.state == PState::Ground) {
                if (p_.energy < 25) {
                    showMessage("Stonehorn is out of breath.", 1.5f);
                    break;
                }
                p_.energy -= 25;
                p_.state = PState::Charge;
                p_.stateT = 0;
                synth_.play(Sfx::Charge);
            }
            break;
        case FORM_EMBERCLAW: {
            p_.specialT = -1;
            if (!held || p_.energy <= 0 || p_.state == PState::Swim) break;
            p_.specialT = 0.5f;
            p_.energy -= 30.f * dt;
            flameSfxT_ -= dt;
            if (flameSfxT_ <= 0) {
                synth_.play(Sfx::Flame);
                flameSfxT_ = 0.1f;
            }
            float range = 0.45f + 0.15f * save_.progress[FORM_EMBERCLAW].stage();
            Vec3 f = forwardOf(p_.yaw);
            Vec3 origin = p_.pos + Vec3{0, 0.9f, 0} + f * 0.9f;
            static Rng rng(4242);
            for (int i = 0; i < 2; ++i) {
                Vec3 d = normalize(f + Vec3{rng.range(-0.25f, 0.25f), rng.range(-0.1f, 0.15f), rng.range(-0.25f, 0.25f)});
                projectiles_.push_back({origin, d * 11.f, range, 0.5f, 0.6f, Element::Fire, true, 1});
            }
            break;
        }
        case FORM_THORNROOT:
            if (pressed) {
                Vec3 s = world_.seedSocket;
                if (lenXZ(s - p_.pos) < 3.5f && !save_.vineGrown) {
                    save_.vineGrown = true;
                    for (Box& b : world_.boxes)
                        if (b.kind == BoxKind::GrownVine) b.alive = true;
                    synth_.play(Sfx::Rescue);
                    burst(s + Vec3{0, 2, 0}, {0.4f, 1, 0.4f}, 40, 5.f, 0.5f, 1.2f);
                    showMessage("Thornroot coaxes a great vine up the Sunspire! Fenna can climb it.", 4.f);
                    autosave();
                } else if (p_.energy >= 20) {
                    // Bramble snare: roots burst from the ground around Thornroot.
                    p_.energy -= 20;
                    hitWorldAt(p_.pos + Vec3{0, 0.5f, 0}, 2.8f, Element::Plant, 1.5f);
                    burst(p_.pos, {0.4f, 0.8f, 0.3f}, 20, 4.f, 0.5f, 0.5f);
                    synth_.play(Sfx::Break);
                }
            }
            break;
        case FORM_GALECREST:
            if (pressed && (p_.state == PState::Air || p_.state == PState::Glide) && !p_.gustUsed) {
                p_.gustUsed = true;
                p_.vel.y = 11.f + 1.f * save_.progress[FORM_GALECREST].stage();
                p_.state = PState::Air;
                p_.stateT = 0;
                burst(p_.pos, {0.85f, 0.95f, 1}, 16, 4.f, 0.6f, 0.5f);
                synth_.play(Sfx::Jump);
            } else if (pressed && p_.state == PState::Ground) {
                showMessage("Jump first, then use Gust Jump in mid-air.", 1.5f);
            }
            break;
        case FORM_MAGMABACK:
            // Quake Slam: fists overhead, then a shockwave on impact (after 0.35 s).
            if (p_.specialT >= 0) {
                float before = p_.specialT;
                p_.specialT += dt / 0.7f;
                if (before < 0.5f && p_.specialT >= 0.5f) quakeSlam();
                if (p_.specialT >= 1.f) p_.specialT = -1;
            } else if (pressed && p_.state == PState::Ground) {
                if (p_.energy < 30) {
                    showMessage("Magmaback needs to cool down.", 1.5f);
                    break;
                }
                p_.energy -= 30;
                p_.specialT = 0;
                p_.vel.x = p_.vel.z = 0;
            }
            break;
        case FORM_FROSTMAW: {
            // Freeze Breath: a cone of frost aimed slightly down; it freezes water it touches.
            p_.specialT = -1;
            if (!held || p_.energy <= 0) break;
            p_.specialT = 0.5f;
            p_.energy -= 25.f * dt;
            flameSfxT_ -= dt;
            if (flameSfxT_ <= 0) {
                synth_.play(Sfx::Melt);
                flameSfxT_ = 0.12f;
            }
            float range = 0.6f + 0.15f * save_.progress[FORM_FROSTMAW].stage();
            Vec3 f = forwardOf(p_.yaw);
            Vec3 origin = p_.pos + Vec3{0, 0.8f, 0} + f * 0.9f;
            static Rng frng(777);
            for (int i = 0; i < 2; ++i) {
                Vec3 d = normalize(f + Vec3{frng.range(-0.2f, 0.2f), -0.28f + frng.range(-0.05f, 0.05f), frng.range(-0.2f, 0.2f)});
                projectiles_.push_back({origin, d * 10.f, range, 0.4f, 0.6f, Element::Ice, true, 5});
            }
            break;
        }
        case FORM_LUMISPRITE:
            // Radiant Pulse: heals Fenna a little and dazzles everything nearby.
            if (pressed) {
                if (p_.energy < 40) {
                    showMessage("Lumisprite's light is too dim. Let it recharge.", 1.5f);
                    break;
                }
                p_.energy -= 40;
                p_.health = std::min(p_.maxHealth, p_.health + 1.f + save_.progress[FORM_LUMISPRITE].stage());
                hitWorldAt(p_.pos + Vec3{0, 0.6f, 0}, 4.5f, Element::Light, 1.f);
                burst(p_.pos + Vec3{0, 0.6f, 0}, {1.0f, 0.95f, 0.6f}, 40, 7.f, 0.5f, 0.8f);
                synth_.play(Sfx::Heartstone);
            }
            break;
        case FORM_SPRINGHOP:
            // Coil Leap: hold to coil the hind legs (Springhop slows down), release to launch.
            if (p_.specialT >= 0 && p_.state == PState::Ground) {
                if (held) {
                    p_.specialT = std::min(1.f, p_.specialT + dt / 0.6f);
                    p_.vel.x *= std::pow(0.02f, dt);
                    p_.vel.z *= std::pow(0.02f, dt);
                    if (int(p_.specialT * 10) != int((p_.specialT - dt / 0.6f) * 10))
                        burst(p_.pos + Vec3{0, 0.2f, 0}, {0.7f, 0.85f, 1.0f}, 2, 1.5f, 0.3f, 0.3f);
                } else {
                    float coil = p_.specialT;
                    p_.specialT = -1;
                    if (coil < 0.2f) break;
                    p_.vel.y = lerp(formStats(FORM_SPRINGHOP).jumpVel, 21.f + 1.f * save_.progress[FORM_SPRINGHOP].stage(), coil);
                    p_.leapStomp = coil > 0.6f;
                    p_.leaping = true;
                    p_.state = PState::Air;
                    p_.stateT = 0;
                    p_.jumpHeld = true;
                    synth_.play(Sfx::Jump);
                    burst(p_.pos, {0.7f, 0.85f, 1.0f}, 14, 4.f, 0.4f, 0.5f);
                }
            } else if (p_.specialT >= 0) {
                p_.specialT = -1;  // left the ground while coiling
            } else if (pressed && p_.state == PState::Ground) {
                if (p_.energy < 15) {
                    showMessage("Springhop's legs need a rest.", 1.5f);
                    break;
                }
                p_.energy -= 15;
                p_.specialT = 0;
            }
            break;
        case FORM_CLINGTAIL:
            if (p_.specialT >= 0) {
                p_.specialT += dt / 0.3f;
                if (p_.specialT >= 1.f) p_.specialT = -1;
            } else if (pressed && p_.state != PState::Swim) {
                if (p_.energy < 10) {
                    showMessage("Clingtail's tongue is tired.", 1.5f);
                    break;
                }
                p_.energy -= 10;
                p_.specialT = 0;
                tongueSnap();
            }
            break;
        case FORM_ABYSSHELL:
            // Shell Guard: hold to pull in under the shell; blows glance off while it lasts.
            p_.specialT = -1;
            if (!held || p_.energy <= 0 || (p_.state != PState::Ground && p_.state != PState::Air)) break;
            p_.specialT = 0.5f;
            p_.energy -= 12.f * dt;
            break;
        case FORM_STORMTAIL: {
            // Bolt Dash: snap to the nearest lightning rod ahead, or streak forward if there is none.
            bool free = p_.state == PState::Ground || p_.state == PState::Air || p_.state == PState::Glide;
            if (!pressed || p_.dashRod >= 0 || !free) break;
            if (p_.energy < 15) {
                showMessage("Stormtail needs to build up a charge.", 1.5f);
                break;
            }
            p_.energy -= 15;
            int t = boltTarget();
            if (t >= 0) {
                p_.dashRod = t;
                p_.perchRod = -1;
            } else {
                p_.perchRod = -1;
                p_.dashT = 0.22f;
                p_.vel = forwardOf(p_.yaw) * 24.f;
                p_.vel.y = 1.5f;
                p_.state = PState::Air;
                p_.stateT = 0;
            }
            synth_.play(Sfx::Charge);
            burst(p_.pos + Vec3{0, 0.4f, 0}, {0.6f, 0.9f, 1.0f}, 12, 4.f, 0.3f, 0.3f);
            break;
        }
        case FORM_BURROWFANG:
            // Burrow: dig into soft ground and tunnel along (under stockades), K again to pop up.
            if (p_.burrowed) {
                p_.energy -= 10.f * dt;
                p_.invuln = std::max(p_.invuln, 0.1f);
                if (int(time_ * 8) != int((time_ - dt) * 8) && p_.speed01 > 0.1f)
                    burst(p_.pos + Vec3{0, 0.15f, 0}, {0.5f, 0.4f, 0.28f}, 3, 2.5f, 0.5f, 0.4f);
                if (pressed || p_.energy <= 0) surface();
            } else if (pressed && p_.state == PState::Ground) {
                if (digNear(p_.pos)) break;
                int gb = -1;
                world_.groundHeight(p_.pos.x, p_.pos.z, p_.pos.y, formStats(FORM_BURROWFANG).radius, 0.55f, &gb);
                if (gb >= 0) {
                    showMessage("Too hard to dig here. Find soft ground.", 1.5f);
                } else if (p_.energy < 20) {
                    showMessage("Burrowfang's claws are tired.", 1.5f);
                } else {
                    p_.energy -= 10;
                    p_.burrowed = true;
                    p_.invuln = 0.2f;
                    burst(p_.pos + Vec3{0, 0.3f, 0}, {0.55f, 0.45f, 0.3f}, 24, 4.f, 0.6f, 0.6f);
                    synth_.play(Sfx::Break);
                }
            }
            break;
        case FORM_PYROWING:
            // Ember Dive: fold the wings and plunge head first; flames burst where it lands.
            if (pressed && (p_.state == PState::Air || p_.state == PState::Glide) && !p_.emberDive) {
                if (p_.energy < 20) {
                    showMessage("Pyrowing's embers are burning low.", 1.5f);
                    break;
                }
                p_.energy -= 20;
                p_.emberDive = true;
                p_.specialT = 0;
                p_.vel = forwardOf(p_.yaw) * 7.f;
                p_.vel.y = -20.f;
                p_.state = PState::Air;
                p_.stateT = 0;
                synth_.play(Sfx::Charge);
            } else if (pressed && p_.state == PState::Ground) {
                showMessage("Take off first, then press K to Ember Dive.", 1.5f);
            }
            break;
        case FORM_TIDEFIN:
            if (pressed && p_.state != PState::Swim && p_.state != PState::Dive)
                showMessage("Tidefin can only dive in deep water.", 1.5f);
            break;
        default: break;
    }
}

// Tongue Snap: a long sticky tongue that snatches motes and glowgrubs from afar,
// or flicks the nearest enemy in front of Clingtail.
int Game::tongueSnap() {
    const float range = 7.f + 1.f * save_.progress[FORM_CLINGTAIL].stage();
    Vec3 f = forwardOf(p_.yaw);
    if (p_.state == PState::Climb) f = Vec3{0, 1, 0};  // on a wall the tongue flicks upward
    Vec3 mouth = p_.pos + Vec3{0, 0.5f, 0};
    Vec3 grab = p_.pos + Vec3{0, formStats(p_.form).height * 0.5f, 0};
    auto inCone = [&](const Vec3& at) {
        Vec3 d = at - mouth;
        float l = length(d);
        return l < range && l > 0.01f && dot(d / l, f) > 0.8f;
    };
    int caught = 0;
    Vec3 tip = mouth + f * range;
    for (size_t i = 0; i < world_.motes.size(); ++i)
        if (!save_.motes[region_][i] && inCone(world_.motes[i])) { tip = world_.motes[i]; world_.motes[i] = grab; ++caught; }
    for (size_t i = 0; i < world_.food.size(); ++i)
        if (!foodTaken_[i] && inCone(world_.food[i])) { tip = world_.food[i]; world_.food[i] = grab; ++caught; }
    if (!caught) {
        Enemy* best = nullptr;
        float bd = range;
        for (Enemy& e : enemies_) {
            if (!e.alive || !inCone(e.pos + Vec3{0, 0.5f, 0})) continue;
            float d = length(e.pos - p_.pos);
            if (d < bd) { bd = d; best = &e; }
        }
        if (best) {
            tip = best->pos + Vec3{0, 0.5f, 0};
            damageEnemy(*best, 1.f * stageMul(save_, FORM_CLINGTAIL, 0.25f), Element::Earth, p_.pos);
            ++caught;
        }
    }
    for (int i = 0; i <= 10; ++i)  // the tongue itself, drawn as a line of sparks
        burst(lerp(mouth, tip, i / 10.f), {1.0f, 0.5f, 0.55f}, 1, 0.2f, 0.15f, 0.25f);
    synth_.play(Sfx::Spit);
    return caught;
}

void Game::updateBombs(float dt) {
    for (Bomb& b : bombs_) {
        b.t += dt;
        if (b.t < kBombFuse) continue;
        Vec3 at = b.pos + Vec3{0, 0.5f, 0};
        synth_.play(Sfx::Break);
        if (settings_.screenShake) shake_ = std::max(shake_, 0.45f);
        burst(at, {1.0f, 0.5f, 0.15f}, 40, 9.f, 0.6f, 0.8f);
        hitWorldAt(at, kBombRadius, Element::Fire, 3.f * stageMul(save_, FORM_MAGMABACK, 0.25f));
        for (Box& w : world_.boxes) {  // the blast cracks open rock and volcanic glass
            if (!w.alive || (w.kind != BoxKind::Cracked && w.kind != BoxKind::Obsidian)) continue;
            float dx = std::max({w.mn.x - at.x, 0.f, at.x - w.mx.x}), dz = std::max({w.mn.z - at.z, 0.f, at.z - w.mx.z});
            if (std::sqrt(dx * dx + dz * dz) > kBombRadius * 0.7f) continue;
            w.alive = false;
            if (w.kind == BoxKind::Cracked) wallFlag(region_) = true;
            else save_.obsidianBroken = true;
            burst((w.mn + w.mx) * 0.5f, {0.6f, 0.5f, 0.45f}, 40, 9.f, 0.7f, 1.2f);
            showMessage(w.kind == BoxKind::Cracked ? "The Magma Bomb blasts the cracked wall apart!"
                                                   : "The Magma Bomb shatters the obsidian!");
            autosave();
        }
    }
    bombs_.erase(std::remove_if(bombs_.begin(), bombs_.end(), [](const Bomb& b) { return b.t >= kBombFuse; }), bombs_.end());
}

void Game::renderBombs(Rasterizer& r) {
    static Mesh ball;
    if (ball.verts.empty()) {
        Prim p;
        p.color = {0.25f, 0.2f, 0.2f};
        p.uvScale = 0;
        addSphere(ball, 0.45f, 7, 5, p);
    }
    for (const Bomb& b : bombs_) {
        DrawParams d;
        d.dynamicLight = true;
        bool blink = std::fmod(b.t * (2.f + 6.f * b.t / kBombFuse), 1.f) < 0.5f;
        d.tint = blink ? Vec3{2.2f, 1.2f, 0.5f} : Vec3{1, 1, 1};
        d.model = Mat4::translate(b.pos + Vec3{0, 0.45f, 0});
        r.draw(ball, d);
        r.billboard(b.pos + Vec3{0, 1.0f, 0}, blink ? 1.2f : 0.6f, {1.0f, 0.6f, 0.2f}, 0.8f, Blend::Additive, tex_.get(TEX_SPARK));
    }
}

// Freeze a 2.2 m floe onto the water at p (snapped to a 2 m grid so breath builds a walkway).
void Game::freezeWaterAt(const Vec3& p) {
    float gx = std::round(p.x / 2.f) * 2.f, gz = std::round(p.z / 2.f) * 2.f;
    if (world_.lava || world_.cloudSea) return;  // frost just hisses away on molten rock, or drifts off into cloud
    if (world_.terrainHeight(gx, gz) > world_.waterLevel() - 0.05f) return;  // dry ground (shallows freeze too)
    for (const Box& b : world_.boxes)
        if (b.kind == BoxKind::Floe && b.alive && std::fabs((b.mn.x + b.mx.x) * 0.5f - gx) < 0.1f &&
            std::fabs((b.mn.z + b.mx.z) * 0.5f - gz) < 0.1f)
            return;
    float wl = world_.waterLevel();
    Box b;
    b.mn = {gx - 1.1f, wl - 0.6f, gz - 1.1f};
    b.mx = {gx + 1.1f, wl + 0.25f, gz + 1.1f};
    b.kind = BoxKind::Floe;
    world_.boxes.push_back(b);
    burst({gx, wl + 0.3f, gz}, {0.85f, 0.95f, 1.0f}, 8, 2.f, 0.4f, 0.5f);
}

void Game::quakeSlam() {
    const float radius = 4.5f + 0.5f * save_.progress[FORM_MAGMABACK].stage();
    Vec3 at = p_.pos + forwardOf(p_.yaw) * 1.2f;
    synth_.play(Sfx::Break);
    if (settings_.screenShake) shake_ = 0.5f;
    burst(at, {1.0f, 0.5f, 0.15f}, 36, 8.f, 0.6f, 0.8f);
    burst(at, {0.4f, 0.35f, 0.3f}, 20, 5.f, 0.8f, 1.0f);
    stunGolem(at, radius);
    hitWorldAt(at + Vec3{0, 0.5f, 0}, radius, Element::Fire, 3.f * stageMul(save_, FORM_MAGMABACK, 0.25f));
    for (Box& b : world_.boxes) {
        if (b.kind != BoxKind::Obsidian || !b.alive) continue;
        Vec3 c = (b.mn + b.mx) * 0.5f;
        float dx = std::max({b.mn.x - at.x, 0.f, at.x - b.mx.x}), dz = std::max({b.mn.z - at.z, 0.f, at.z - b.mx.z});
        if (std::sqrt(dx * dx + dz * dz) > radius * 0.6f) continue;
        b.alive = false;
        save_.obsidianBroken = true;
        burst(c, {0.35f, 0.25f, 0.45f}, 50, 9.f, 0.7f, 1.3f);
        showMessage("The obsidian barrier shatters!");
        autosave();
    }
}

void Game::updateCamera(float dt, const InputState& in) {
    const FormStats& fs = formStats(p_.form);
    float ySign = settings_.invertY ? -1.f : 1.f;
    camYaw_ = wrapAngle(camYaw_ - in.lookX);
    camPitch_ = clampf(camPitch_ + in.lookY * ySign, -0.25f, 1.2f);
    bool manual = std::fabs(in.lookX) + std::fabs(in.lookY) > 1e-4f;
    idleCamT_ = manual ? 0 : idleCamT_ + dt;

    if (lockTarget_ >= 0 && (lockTarget_ >= int(enemies_.size()) || !enemies_[lockTarget_].alive ||
                             length(enemies_[lockTarget_].pos - p_.pos) > 22)) lockTarget_ = -1;
    if (lockTarget_ >= 0) {
        Vec3 d = p_.pos - enemies_[lockTarget_].pos;
        float want = std::atan2(d.x, d.z);
        camYaw_ = wrapAngle(camYaw_ + wrapAngle(want - camYaw_) * saturate(dt * 6));
    } else if (settings_.autoCamera && idleCamT_ > 1.0f && p_.speed01 > 0.2f && p_.state != PState::Climb) {
        float diff = wrapAngle(p_.yaw - camYaw_);
        // don't swing round when running toward the camera
        if (std::fabs(diff) < 2.4f) camYaw_ = wrapAngle(camYaw_ + diff * saturate(dt * 1.2f * p_.speed01));
    }
    if (p_.state == PState::Climb) camPitch_ = approach(camPitch_, 0.15f, dt);

    Vec3 target = p_.pos + Vec3{0, fs.height * 0.85f + 0.5f, 0};
    // Look a little ahead of a moving character so the path ahead stays in frame.
    Vec3 ahead{p_.vel.x, 0, p_.vel.z};
    float aheadLen = lenXZ(ahead);
    if (aheadLen > 0.5f) target += ahead * (std::min(aheadLen * 0.16f, 1.4f) / aheadLen);
    // With a lock-on, frame the target too: aim part-way toward it.
    if (lockTarget_ >= 0) target = lerp(target, enemies_[lockTarget_].pos + Vec3{0, 0.8f, 0}, 0.3f);
    camTarget_ = lerp(camTarget_, target, saturate(dt * 8));
    // Bigger forms pull the camera back so the whole body stays in shot.
    float dist = camDist_ * clampf(0.82f + fs.height * 0.16f, 1.f, 1.35f);
    Vec3 off{std::sin(camYaw_) * std::cos(camPitch_), std::sin(camPitch_), std::cos(camYaw_) * std::cos(camPitch_)};
    float safe = world_.cameraRay(camTarget_, off, dist);
    Vec3 want = camTarget_ + off * safe;
    camPos_ = lerp(camPos_, want, saturate(dt * 14));
    float minY = world_.terrainHeight(camPos_.x, camPos_.z) + 0.4f;
    if (camPos_.y < minY) camPos_.y = minY;
}

// Burrowfang pops back up: a little hop and a shower of earth that knocks back anything close.
void Game::surface() {
    const FormStats& fs = formStats(FORM_BURROWFANG);
    world_.burrowing = false;
    Vec3 test = p_.pos;
    world_.resolveCylinder(test, fs.radius, fs.height);
    if (lenXZ(test - p_.pos) > 0.05f) {
        world_.burrowing = true;
        if (messageT_ <= 0) showMessage("No room to surface here. Tunnel clear of the stakes first.", 1.5f);
        return;
    }
    p_.burrowed = false;
    p_.vel.y = 6.f;
    p_.state = PState::Air;
    p_.stateT = 0;
    burst(p_.pos + Vec3{0, 0.3f, 0}, {0.55f, 0.45f, 0.3f}, 30, 5.f, 0.6f, 0.7f);
    synth_.play(Sfx::Break);
    hitWorldAt(p_.pos + Vec3{0, 0.5f, 0}, 2.f, Element::Earth, 1.5f * stageMul(save_, FORM_BURROWFANG, 0.25f));
    digNear(p_.pos);
}

// Dig spots: soft, glinting mounds. Burrowfang digs a glowgrub (or a little XP) out of each.
bool Game::digNear(const Vec3& at) {
    if (p_.form != FORM_BURROWFANG) return false;
    int& mask = save_.dug[region_];
    for (size_t i = 0; i < world_.digSpots.size(); ++i) {
        if ((mask & (1 << i)) || lenXZ(world_.digSpots[i] - at) > 1.6f) continue;
        mask |= 1 << i;
        burst(world_.digSpots[i] + Vec3{0, 0.4f, 0}, {0.6f, 0.5f, 0.3f}, 30, 5.f, 0.6f, 0.8f);
        synth_.play(Sfx::Collect);
        giveFormXp(FORM_BURROWFANG, 15);
        if (save_.food < kMaxFood) {
            ++save_.food;
            showMessage("Burrowfang digs up a buried glowgrub! Feed it to a creature from the Creatures screen.", 3.f);
        } else {
            showMessage("Burrowfang digs up an old bone and chews it happily. +15 XP", 3.f);
        }
        autosave();
        return true;
    }
    return false;
}

// The rod a Bolt Dash would snap to: the nearest one within range and roughly ahead.
int Game::boltTarget() const {
    float range = 9.f + 1.f * save_.progress[FORM_STORMTAIL].stage();
    Vec3 f = forwardOf(p_.yaw), from = p_.pos + Vec3{0, 0.5f, 0};
    int best = -1;
    float bestD = 1e9f;
    for (size_t i = 0; i < world_.rods.size(); ++i) {
        if (int(i) == p_.perchRod) continue;
        Vec3 to = world_.rods[i].tip - from;
        float d = length(to), h = lenXZ(to);
        if (d > range || d < 0.5f) continue;
        if (h > 0.5f && dot(Vec3{to.x, 0, to.z} / h, f) < 0.8f) continue;  // within about 37 degrees of facing
        if (d < bestD) {
            bestD = d;
            best = int(i);
        }
    }
    return best;
}

// Tidewell Sanctum: heavy plates on the lake bed latch down under Abysshell's weight.
void Game::pressPlates() {
    const FormStats& fs = formStats(p_.form);
    for (size_t i = 0; i < world_.plates.size(); ++i) {
        const Vec3& pl = world_.plates[i];
        if ((save_.sanctumPlates & (1 << i)) || lenXZ(p_.pos - pl) > 1.3f || std::fabs(p_.pos.y - pl.y) > 0.7f) continue;
        if (p_.form != FORM_ABYSSHELL || !p_.onGround) {
            if (messageT_ <= 0) showMessage("A heavy stone plate. " + std::string(fs.name) + " is far too light to press it down.", 2.f);
            continue;
        }
        save_.sanctumPlates |= 1 << i;
        synth_.play(Sfx::Break);
        burst(pl + Vec3{0, 0.3f, 0}, {0.7f, 0.9f, 1.0f}, 30, 4.f, 0.6f, 0.8f);
        if (settings_.screenShake) shake_ = std::max(shake_, 0.3f);
        int n = 0;
        for (int k = 0; k < 3; ++k) n += (save_.sanctumPlates >> k) & 1;
        if (save_.sanctumPlates == 7) {
            for (Box& b : world_.boxes)
                if (b.kind == BoxKind::Gate && b.alive) {
                    b.alive = false;
                    burst((b.mn + b.mx) * 0.5f, {0.5f, 0.85f, 1.0f}, 60, 6.f, 0.7f, 1.4f);
                }
            synth_.play(Sfx::Rescue);
            showMessage("All three plates are down! With a long groan, the temple's Tide Gate sinks open.", 5.f);
        } else {
            showMessage("The plate sinks with a heavy clunk! " + std::to_string(n) + " of 3 pressed.", 3.f);
        }
        autosave();
    }
}

}  // namespace k64
