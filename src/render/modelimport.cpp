// glTF 2.0 / OBJ import, CPU skinning and animation sampling.
#include "render/modelimport.h"

#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstring>
#include <fstream>
#include <map>
#include <sstream>

#define CGLTF_IMPLEMENTATION
#include "cgltf/cgltf.h"
#define STB_IMAGE_IMPLEMENTATION
#define STBI_ONLY_PNG
#define STBI_ONLY_JPEG
#define STBI_ONLY_BMP
#define STBI_ONLY_TGA
#include "stb/stb_image.h"

namespace k64 {

// ---------------- math helpers ----------------
Quat slerp(const Quat& a, const Quat& bIn, float t) {
    Quat b = bIn;
    float d = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w;
    if (d < 0) { b = {-b.x, -b.y, -b.z, -b.w}; d = -d; }
    Quat r;
    if (d > 0.9995f) {  // nearly parallel: lerp
        r = {a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t, a.w + (b.w - a.w) * t};
    } else {
        float th = std::acos(d), s = std::sin(th);
        float wa = std::sin((1 - t) * th) / s, wb = std::sin(t * th) / s;
        r = {a.x * wa + b.x * wb, a.y * wa + b.y * wb, a.z * wa + b.z * wb, a.w * wa + b.w * wb};
    }
    float n = std::sqrt(r.x * r.x + r.y * r.y + r.z * r.z + r.w * r.w);
    if (n > 0) { r.x /= n; r.y /= n; r.z /= n; r.w /= n; }
    return r;
}

Mat4 composeTRS(const Vec3& t, const Quat& q, const Vec3& s) {
    Mat4 m = Mat4::identity();
    float x = q.x, y = q.y, z = q.z, w = q.w;
    m.at(0, 0) = (1 - 2 * (y * y + z * z)) * s.x;
    m.at(1, 0) = (2 * (x * y + z * w)) * s.x;
    m.at(2, 0) = (2 * (x * z - y * w)) * s.x;
    m.at(0, 1) = (2 * (x * y - z * w)) * s.y;
    m.at(1, 1) = (1 - 2 * (x * x + z * z)) * s.y;
    m.at(2, 1) = (2 * (y * z + x * w)) * s.y;
    m.at(0, 2) = (2 * (x * z + y * w)) * s.z;
    m.at(1, 2) = (2 * (y * z - x * w)) * s.z;
    m.at(2, 2) = (1 - 2 * (x * x + y * y)) * s.z;
    m.at(0, 3) = t.x;
    m.at(1, 3) = t.y;
    m.at(2, 3) = t.z;
    return m;
}

namespace {
std::string lower(std::string s) {
    for (char& c : s) c = char(std::tolower(static_cast<unsigned char>(c)));
    return s;
}
std::string dirOf(const std::string& p) {
    size_t k = p.find_last_of("/\\");
    return k == std::string::npos ? std::string() : p.substr(0, k + 1);
}
std::string extOf(const std::string& p) {
    size_t k = p.find_last_of('.');
    return k == std::string::npos ? std::string() : lower(p.substr(k + 1));
}
int stageFromName(const std::string& n) {
    std::string l = lower(n);
    if (l.find("_stage2") != std::string::npos) return 2;
    if (l.find("_stage1") != std::string::npos) return 1;
    return 0;
}
int floorPow2(int v) {
    int p = 1;
    while (p * 2 <= v) p *= 2;
    return p;
}

// Decode an image and box-filter it to a power-of-two size within maxSize.
bool makeTexture(const unsigned char* bytes, size_t len, int maxSize, Texture& out, int& srcMax) {
    int w, h, n;
    unsigned char* px = stbi_load_from_memory(bytes, int(len), &w, &h, &n, 4);
    if (!px) return false;
    srcMax = std::max(w, h);
    int tw = std::min(floorPow2(w), floorPow2(std::max(1, maxSize)));
    int th = std::min(floorPow2(h), floorPow2(std::max(1, maxSize)));
    out.w = tw;
    out.h = th;
    out.rgba.assign(size_t(tw) * th * 4, 0.f);
    for (int y = 0; y < th; ++y)
        for (int x = 0; x < tw; ++x) {
            int x0 = x * w / tw, x1 = std::max(x0 + 1, (x + 1) * w / tw);
            int y0 = y * h / th, y1 = std::max(y0 + 1, (y + 1) * h / th);
            float acc[4] = {0, 0, 0, 0};
            int cnt = 0;
            for (int sy = y0; sy < y1; ++sy)
                for (int sx = x0; sx < x1; ++sx) {
                    const unsigned char* p = px + (size_t(sy) * w + sx) * 4;
                    for (int k = 0; k < 4; ++k) acc[k] += p[k];
                    ++cnt;
                }
            float* o = &out.rgba[(size_t(y) * tw + x) * 4];
            for (int k = 0; k < 4; ++k) o[k] = acc[k] / (255.f * cnt);
        }
    stbi_image_free(px);
    return true;
}

bool readFile(const std::string& path, std::vector<unsigned char>& data) {
    std::ifstream f(path, std::ios::binary);
    if (!f) return false;
    data.assign(std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>());
    return true;
}

void finishBounds(ImportedModel& m) {
    std::vector<Mat4> g;
    m.pose(-1, 0, g);
    std::vector<Mesh> meshes;
    m.buildMeshes(g, 2, meshes);
    m.boundsMin = {1e9f, 1e9f, 1e9f};
    m.boundsMax = {-1e9f, -1e9f, -1e9f};
    for (const Mesh& me : meshes)
        for (const Vertex& v : me.verts) {
            m.boundsMin = {std::min(m.boundsMin.x, v.p.x), std::min(m.boundsMin.y, v.p.y), std::min(m.boundsMin.z, v.p.z)};
            m.boundsMax = {std::max(m.boundsMax.x, v.p.x), std::max(m.boundsMax.y, v.p.y), std::max(m.boundsMax.z, v.p.z)};
        }
}

void computeFlatNormals(ImportPrim& p) {
    for (auto& v : p.verts) v.n = {0, 0, 0};
    for (size_t i = 0; i + 2 < p.idx.size(); i += 3) {
        ImportVertex &a = p.verts[p.idx[i]], &b = p.verts[p.idx[i + 1]], &c = p.verts[p.idx[i + 2]];
        Vec3 n = cross(b.p - a.p, c.p - a.p);
        a.n += n;
        b.n += n;
        c.n += n;
    }
    for (auto& v : p.verts) v.n = normalize(v.n);
}

// ---------------- glTF ----------------
bool loadGLTF(const std::string& path, ImportedModel& m, std::string* err, const ImportOptions& opt) {
    cgltf_options options{};
    cgltf_data* data = nullptr;
    cgltf_result res = cgltf_parse_file(&options, path.c_str(), &data);
    if (res != cgltf_result_success) {
        if (err) *err = "could not parse glTF file (error " + std::to_string(int(res)) + ")";
        return false;
    }
    res = cgltf_load_buffers(&options, data, path.c_str());
    if (res != cgltf_result_success) {
        if (err) *err = "could not load glTF buffers (missing .bin?)";
        cgltf_free(data);
        return false;
    }
    auto nodeIndex = [&](const cgltf_node* n) { return n ? int(n - data->nodes) : -1; };

    // Nodes
    m.nodes.resize(data->nodes_count);
    for (size_t i = 0; i < data->nodes_count; ++i) {
        const cgltf_node& n = data->nodes[i];
        ImportNode& o = m.nodes[i];
        o.name = n.name ? n.name : "";
        o.parent = nodeIndex(n.parent);
        if (n.has_matrix) {
            // Decompose (no shear): translation, scale from column lengths, rotation from the rest.
            const float* mm = n.matrix;
            o.t = {mm[12], mm[13], mm[14]};
            Vec3 c0{mm[0], mm[1], mm[2]}, c1{mm[4], mm[5], mm[6]}, c2{mm[8], mm[9], mm[10]};
            o.s = {length(c0), length(c1), length(c2)};
            c0 = c0 * (1 / o.s.x); c1 = c1 * (1 / o.s.y); c2 = c2 * (1 / o.s.z);
            float tr = c0.x + c1.y + c2.z;
            Quat q;
            if (tr > 0) {
                float s = std::sqrt(tr + 1) * 2;
                q = {(c1.z - c2.y) / s, (c2.x - c0.z) / s, (c0.y - c1.x) / s, 0.25f * s};
            } else if (c0.x > c1.y && c0.x > c2.z) {
                float s = std::sqrt(1 + c0.x - c1.y - c2.z) * 2;
                q = {0.25f * s, (c1.x + c0.y) / s, (c2.x + c0.z) / s, (c1.z - c2.y) / s};
            } else if (c1.y > c2.z) {
                float s = std::sqrt(1 + c1.y - c0.x - c2.z) * 2;
                q = {(c1.x + c0.y) / s, 0.25f * s, (c2.y + c1.z) / s, (c2.x - c0.z) / s};
            } else {
                float s = std::sqrt(1 + c2.z - c0.x - c1.y) * 2;
                q = {(c2.x + c0.z) / s, (c2.y + c1.z) / s, 0.25f * s, (c0.y - c1.x) / s};
            }
            o.r = q;
        } else {
            if (n.has_translation) o.t = {n.translation[0], n.translation[1], n.translation[2]};
            if (n.has_rotation) o.r = {n.rotation[0], n.rotation[1], n.rotation[2], n.rotation[3]};
            if (n.has_scale) o.s = {n.scale[0], n.scale[1], n.scale[2]};
        }
    }

    // Textures (one per image)
    std::map<const cgltf_image*, int> imageTex;
    std::string dir = dirOf(path);
    for (size_t i = 0; i < data->images_count; ++i) {
        const cgltf_image& im = data->images[i];
        std::vector<unsigned char> bytes;
        if (im.buffer_view) {
            const unsigned char* p = static_cast<const unsigned char*>(im.buffer_view->buffer->data) + im.buffer_view->offset;
            bytes.assign(p, p + im.buffer_view->size);
        } else if (im.uri && std::strncmp(im.uri, "data:", 5) == 0) {
            const char* comma = std::strchr(im.uri, ',');
            if (comma) {
                std::string b64 = comma + 1;
                size_t len = b64.size() / 4 * 3;
                while (!b64.empty() && b64.back() == '=') { b64.pop_back(); --len; }
                void* out = nullptr;
                if (cgltf_load_buffer_base64(&options, len, comma + 1, &out) == cgltf_result_success) {
                    bytes.assign(static_cast<unsigned char*>(out), static_cast<unsigned char*>(out) + len);
                    std::free(out);
                }
            }
        } else if (im.uri) {
            std::string uri = im.uri;
            std::vector<char> tmp(uri.begin(), uri.end());
            tmp.push_back(0);
            cgltf_decode_uri(tmp.data());
            readFile(dir + tmp.data(), bytes);
        }
        Texture t;
        int srcMax = 0;
        if (!bytes.empty() && makeTexture(bytes.data(), bytes.size(), opt.maxTextureSize, t, srcMax)) {
            imageTex[&im] = int(m.textures.size());
            m.textures.push_back(std::move(t));
            m.sourceTextureSize.push_back(srcMax);
        }
    }

    // Skin (first one)
    const cgltf_skin* skin = data->skins_count ? &data->skins[0] : nullptr;
    if (skin) {
        for (size_t j = 0; j < skin->joints_count; ++j) {
            m.joints.push_back(nodeIndex(skin->joints[j]));
            Mat4 ib = Mat4::identity();
            if (skin->inverse_bind_matrices) cgltf_accessor_read_float(skin->inverse_bind_matrices, j, ib.m, 16);
            m.inverseBind.push_back(ib);
        }
    }

    // Mesh primitives, one entry per node instance
    for (size_t ni = 0; ni < data->nodes_count; ++ni) {
        const cgltf_node& node = data->nodes[ni];
        if (!node.mesh) continue;
        bool skinned = node.skin != nullptr && node.skin == skin;
        for (size_t pi = 0; pi < node.mesh->primitives_count; ++pi) {
            const cgltf_primitive& prim = node.mesh->primitives[pi];
            if (prim.type != cgltf_primitive_type_triangles) continue;
            ImportPrim p;
            p.node = int(ni);
            p.skinned = skinned;
            p.minStage = std::max(stageFromName(node.name ? node.name : ""), stageFromName(node.mesh->name ? node.mesh->name : ""));
            const cgltf_accessor *pos = nullptr, *nor = nullptr, *uv = nullptr, *colr = nullptr, *jnt = nullptr, *wgt = nullptr;
            for (size_t a = 0; a < prim.attributes_count; ++a) {
                const cgltf_attribute& at = prim.attributes[a];
                if (at.type == cgltf_attribute_type_position) pos = at.data;
                else if (at.type == cgltf_attribute_type_normal) nor = at.data;
                else if (at.type == cgltf_attribute_type_texcoord && at.index == 0) uv = at.data;
                else if (at.type == cgltf_attribute_type_color && at.index == 0) colr = at.data;
                else if (at.type == cgltf_attribute_type_joints && at.index == 0) jnt = at.data;
                else if (at.type == cgltf_attribute_type_weights && at.index == 0) wgt = at.data;
            }
            if (!pos) continue;
            p.verts.resize(pos->count);
            for (size_t v = 0; v < pos->count; ++v) {
                ImportVertex& o = p.verts[v];
                float f[4] = {0, 0, 0, 1};
                cgltf_accessor_read_float(pos, v, f, 3);
                o.p = {f[0], f[1], f[2]};
                if (nor) { cgltf_accessor_read_float(nor, v, f, 3); o.n = {f[0], f[1], f[2]}; }
                if (uv) { cgltf_accessor_read_float(uv, v, f, 2); o.u = f[0]; o.v = f[1]; }
                if (colr) {
                    float c[4] = {1, 1, 1, 1};
                    cgltf_accessor_read_float(colr, v, c, colr->type == cgltf_type_vec4 ? 4 : 3);
                    o.c = {c[0], c[1], c[2]};
                }
                if (skinned && jnt && wgt) {
                    cgltf_uint jj[4] = {0, 0, 0, 0};
                    cgltf_accessor_read_uint(jnt, v, jj, 4);
                    float ww[4] = {0, 0, 0, 0};
                    cgltf_accessor_read_float(wgt, v, ww, 4);
                    float sum = ww[0] + ww[1] + ww[2] + ww[3];
                    for (int k = 0; k < 4; ++k) {
                        o.j[k] = uint16_t(std::min<cgltf_uint>(jj[k], cgltf_uint(m.joints.size() ? m.joints.size() - 1 : 0)));
                        o.w[k] = sum > 0 ? ww[k] / sum : (k == 0 ? 1.f : 0.f);
                    }
                }
            }
            if (prim.indices) {
                p.idx.resize(prim.indices->count);
                for (size_t k = 0; k < prim.indices->count; ++k) p.idx[k] = uint32_t(cgltf_accessor_read_index(prim.indices, k));
            } else {
                p.idx.resize(pos->count);
                for (size_t k = 0; k < pos->count; ++k) p.idx[k] = uint32_t(k);
            }
            if (!nor) computeFlatNormals(p);
            if (skinned && !(jnt && wgt)) p.skinned = false;
            if (const cgltf_material* mat = prim.material) {
                const auto& pbr = mat->pbr_metallic_roughness;
                p.baseColor = {pbr.base_color_factor[0], pbr.base_color_factor[1], pbr.base_color_factor[2]};
                p.alpha = pbr.base_color_factor[3];
                if (pbr.base_color_texture.texture && pbr.base_color_texture.texture->image) {
                    auto it = imageTex.find(pbr.base_color_texture.texture->image);
                    if (it != imageTex.end()) p.texture = it->second;
                }
                p.alphaBlend = mat->alpha_mode == cgltf_alpha_mode_blend;
                p.alphaMask = mat->alpha_mode == cgltf_alpha_mode_mask;
                p.doubleSided = mat->double_sided;
                if (!p.minStage && mat->name) p.minStage = stageFromName(mat->name);
                p.emissive = (mat->name && lower(mat->name).find("glow") != std::string::npos) ||
                             mat->emissive_factor[0] + mat->emissive_factor[1] + mat->emissive_factor[2] > 0.5f;
            }
            m.prims.push_back(std::move(p));
        }
    }

    // Animations
    for (size_t ai = 0; ai < data->animations_count; ++ai) {
        const cgltf_animation& an = data->animations[ai];
        AnimClip clip;
        clip.name = an.name ? an.name : ("clip" + std::to_string(ai));
        for (size_t ci = 0; ci < an.channels_count; ++ci) {
            const cgltf_animation_channel& ch = an.channels[ci];
            if (!ch.target_node || !ch.sampler) continue;
            int path = ch.target_path == cgltf_animation_path_type_translation ? 0
                       : ch.target_path == cgltf_animation_path_type_rotation ? 1
                       : ch.target_path == cgltf_animation_path_type_scale    ? 2
                                                                              : -1;
            if (path < 0) continue;
            AnimChannel c;
            c.node = nodeIndex(ch.target_node);
            c.path = path;
            c.step = ch.sampler->interpolation == cgltf_interpolation_type_step;
            bool cubic = ch.sampler->interpolation == cgltf_interpolation_type_cubic_spline;
            const cgltf_accessor* in = ch.sampler->input;
            const cgltf_accessor* out = ch.sampler->output;
            int comps = path == 1 ? 4 : 3;
            c.times.resize(in->count);
            for (size_t k = 0; k < in->count; ++k) cgltf_accessor_read_float(in, k, &c.times[k], 1);
            c.values.resize(in->count * comps);
            for (size_t k = 0; k < in->count; ++k) {
                // cubic spline stores in-tangent, value, out-tangent: keep the value only
                size_t src = cubic ? k * 3 + 1 : k;
                cgltf_accessor_read_float(out, src, &c.values[k * comps], comps);
            }
            if (!c.times.empty()) clip.duration = std::max(clip.duration, c.times.back());
            clip.channels.push_back(std::move(c));
        }
        m.clips.push_back(std::move(clip));
    }
    cgltf_free(data);
    return true;
}

// ---------------- OBJ ----------------
bool loadMTL(const std::string& path, std::map<std::string, std::pair<Vec3, std::string>>& mats) {
    std::ifstream f(path);
    if (!f) return false;
    std::string line, cur;
    while (std::getline(f, line)) {
        std::istringstream ss(line);
        std::string k;
        ss >> k;
        if (k == "newmtl") { ss >> cur; mats[cur] = {{1, 1, 1}, ""}; }
        else if (k == "Kd" && !cur.empty()) ss >> mats[cur].first.x >> mats[cur].first.y >> mats[cur].first.z;
        else if (k == "map_Kd" && !cur.empty()) {
            std::string rest;
            std::getline(ss, rest);
            size_t s = rest.find_last_of(' ');  // last token is the file (options come first)
            mats[cur].second = s == std::string::npos ? rest : rest.substr(s + 1);
        }
    }
    return true;
}

bool loadOBJ(const std::string& path, ImportedModel& m, std::string* err, const ImportOptions& opt) {
    std::ifstream f(path);
    if (!f) {
        if (err) *err = "could not open file";
        return false;
    }
    std::string dir = dirOf(path);
    std::vector<Vec3> P, N;
    std::vector<std::pair<float, float>> T;
    std::map<std::string, std::pair<Vec3, std::string>> mats;
    std::map<std::string, int> texByFile;
    std::map<std::string, int> primByMat;
    m.nodes.push_back(ImportNode{"root", -1, {}, {}, {1, 1, 1}});
    auto primFor = [&](const std::string& mat) -> ImportPrim& {
        auto it = primByMat.find(mat);
        if (it != primByMat.end()) return m.prims[it->second];
        ImportPrim p;
        p.node = 0;
        p.minStage = stageFromName(mat);
        auto mt = mats.find(mat);
        if (mt != mats.end()) {
            p.baseColor = mt->second.first;
            const std::string& file = mt->second.second;
            if (!file.empty()) {
                auto tt = texByFile.find(file);
                if (tt != texByFile.end()) p.texture = tt->second;
                else {
                    std::vector<unsigned char> bytes;
                    Texture t;
                    int srcMax = 0;
                    if (readFile(dir + file, bytes) && makeTexture(bytes.data(), bytes.size(), opt.maxTextureSize, t, srcMax)) {
                        p.texture = texByFile[file] = int(m.textures.size());
                        m.textures.push_back(std::move(t));
                        m.sourceTextureSize.push_back(srcMax);
                    }
                }
            }
        }
        primByMat[mat] = int(m.prims.size());
        m.prims.push_back(std::move(p));
        return m.prims.back();
    };
    std::string curMat;
    bool anyNormals = false;
    std::string line;
    while (std::getline(f, line)) {
        std::istringstream ss(line);
        std::string k;
        ss >> k;
        if (k == "v") { Vec3 v; ss >> v.x >> v.y >> v.z; P.push_back(v); }
        else if (k == "vn") { Vec3 v; ss >> v.x >> v.y >> v.z; N.push_back(v); }
        else if (k == "vt") { float u = 0, v = 0; ss >> u >> v; T.push_back({u, 1.f - v}); }  // OBJ v is bottom-up
        else if (k == "mtllib") { std::string mf; ss >> mf; loadMTL(dir + mf, mats); }
        else if (k == "usemtl") ss >> curMat;
        else if (k == "f") {
            ImportPrim& p = primFor(curMat);
            std::vector<uint32_t> face;
            std::string tok;
            while (ss >> tok) {
                int vi = 0, ti = 0, nn = 0;
                // v, v/t, v//n, v/t/n (1-based, negatives are relative)
                std::sscanf(tok.c_str(), "%d", &vi);
                size_t s1 = tok.find('/');
                if (s1 != std::string::npos) {
                    size_t s2 = tok.find('/', s1 + 1);
                    if (s2 != s1 + 1) std::sscanf(tok.c_str() + s1 + 1, "%d", &ti);
                    if (s2 != std::string::npos) std::sscanf(tok.c_str() + s2 + 1, "%d", &nn);
                }
                auto fix = [](int i, size_t n) { return i < 0 ? int(n) + i : i - 1; };
                vi = fix(vi, P.size());
                ti = ti ? fix(ti, T.size()) : -1;
                nn = nn ? fix(nn, N.size()) : -1;
                if (vi < 0 || vi >= int(P.size())) continue;
                ImportVertex v;
                v.p = P[vi];
                if (ti >= 0 && ti < int(T.size())) { v.u = T[ti].first; v.v = T[ti].second; }
                if (nn >= 0 && nn < int(N.size())) { v.n = N[nn]; anyNormals = true; }
                face.push_back(uint32_t(p.verts.size()));
                p.verts.push_back(v);
            }
            for (size_t i = 1; i + 1 < face.size(); ++i) p.idx.insert(p.idx.end(), {face[0], face[i], face[i + 1]});
        }
    }
    if (!anyNormals)
        for (auto& p : m.prims) computeFlatNormals(p);
    if (m.prims.empty()) {
        if (err) *err = "no faces found";
        return false;
    }
    return true;
}
}  // namespace

// ---------------- ImportedModel ----------------
int ImportedModel::triangleCount() const {
    size_t n = 0;
    for (const auto& p : prims) n += p.idx.size() / 3;
    return int(n);
}

int ImportedModel::findClip(const std::string& name) const {
    std::string l = lower(name);
    for (size_t i = 0; i < clips.size(); ++i)
        if (lower(clips[i].name) == l) return int(i);
    return -1;
}

void ImportedModel::sampleLocal(int clip, float t, std::vector<Vec3>& T, std::vector<Quat>& R, std::vector<Vec3>& S) const {
    T.resize(nodes.size());
    R.resize(nodes.size());
    S.resize(nodes.size());
    for (size_t i = 0; i < nodes.size(); ++i) { T[i] = nodes[i].t; R[i] = nodes[i].r; S[i] = nodes[i].s; }
    if (clip < 0 || clip >= int(clips.size())) return;
    const AnimClip& c = clips[clip];
    if (c.duration > 0) t = std::fmod(std::max(0.f, t), c.duration);
    for (const AnimChannel& ch : c.channels) {
        if (ch.node < 0 || ch.node >= int(nodes.size()) || ch.times.empty()) continue;
        int comps = ch.path == 1 ? 4 : 3;
        size_t k = 0;
        while (k + 1 < ch.times.size() && ch.times[k + 1] <= t) ++k;
        size_t k2 = std::min(k + 1, ch.times.size() - 1);
        float span = ch.times[k2] - ch.times[k];
        float a = (ch.step || span <= 0 || t <= ch.times[k]) ? 0.f : std::min(1.f, (t - ch.times[k]) / span);
        const float* v0 = &ch.values[k * comps];
        const float* v1 = &ch.values[k2 * comps];
        if (ch.path == 1) {
            R[ch.node] = slerp(Quat{v0[0], v0[1], v0[2], v0[3]}, Quat{v1[0], v1[1], v1[2], v1[3]}, a);
        } else {
            Vec3 x{v0[0] + (v1[0] - v0[0]) * a, v0[1] + (v1[1] - v0[1]) * a, v0[2] + (v1[2] - v0[2]) * a};
            (ch.path == 0 ? T : S)[ch.node] = x;
        }
    }
}

void ImportedModel::composeGlobal(const std::vector<Vec3>& T, const std::vector<Quat>& R, const std::vector<Vec3>& S,
                                  std::vector<Mat4>& g) const {
    g.assign(nodes.size(), Mat4::identity());
    // parents always precede children in our traversal: resolve recursively with memo
    std::vector<char> done(nodes.size(), 0);
    for (size_t i = 0; i < nodes.size(); ++i) {
        std::vector<int> chain;
        for (int n = int(i); n >= 0 && !done[n]; n = nodes[n].parent) chain.push_back(n);
        for (auto it = chain.rbegin(); it != chain.rend(); ++it) {
            int n = *it;
            Mat4 local = composeTRS(T[n], R[n], S[n]);
            g[n] = nodes[n].parent >= 0 ? g[nodes[n].parent] * local : local;
            done[n] = 1;
        }
    }
}

void ImportedModel::pose(int clip, float t, std::vector<Mat4>& g) const {
    static thread_local std::vector<Vec3> T, S;
    static thread_local std::vector<Quat> R;
    sampleLocal(clip, t, T, R, S);
    composeGlobal(T, R, S, g);
}

void ImportedModel::poseBlend(int fromClip, float fromT, int clip, float t, float w, std::vector<Mat4>& g) const {
    static thread_local std::vector<Vec3> T0, S0, T1, S1;
    static thread_local std::vector<Quat> R0, R1;
    sampleLocal(fromClip, fromT, T0, R0, S0);
    sampleLocal(clip, t, T1, R1, S1);
    w = std::clamp(w, 0.f, 1.f);
    for (size_t i = 0; i < nodes.size(); ++i) {
        T1[i] = T0[i] + (T1[i] - T0[i]) * w;
        S1[i] = S0[i] + (S1[i] - S0[i]) * w;
        R1[i] = slerp(R0[i], R1[i], w);
    }
    composeGlobal(T1, R1, S1, g);
}

void ImportedModel::buildMeshes(const std::vector<Mat4>& g, int stage, std::vector<Mesh>& out) const {
    out.resize(prims.size());
    std::vector<Mat4> jm(joints.size());
    for (size_t j = 0; j < joints.size(); ++j)
        jm[j] = (joints[j] >= 0 ? g[joints[j]] : Mat4::identity()) * inverseBind[j];
    for (size_t pi = 0; pi < prims.size(); ++pi) {
        const ImportPrim& p = prims[pi];
        Mesh& m = out[pi];
        m.clear();
        if (p.minStage > stage) continue;
        Mat4 nodeM = rootFix * (p.node >= 0 && p.node < int(g.size()) ? g[p.node] : Mat4::identity());
        m.verts.resize(p.verts.size());
        for (size_t i = 0; i < p.verts.size(); ++i) {
            const ImportVertex& s = p.verts[i];
            Vertex& d = m.verts[i];
            if (p.skinned && !jm.empty()) {
                Vec3 pp{0, 0, 0}, nn{0, 0, 0};
                for (int k = 0; k < 4; ++k) {
                    if (s.w[k] <= 0) continue;
                    const Mat4& M = jm[s.j[k]];
                    pp += M.transformPoint(s.p) * s.w[k];
                    nn += M.transformDir(s.n) * s.w[k];
                }
                d.p = rootFix.transformPoint(pp);
                d.n = normalize(rootFix.transformDir(nn));
            } else {
                d.p = nodeM.transformPoint(s.p);
                d.n = normalize(nodeM.transformDir(s.n));
            }
            d.c = {s.c.x * p.baseColor.x, s.c.y * p.baseColor.y, s.c.z * p.baseColor.z};
            d.a = p.alpha;
            d.u = s.u;
            d.v = s.v;
        }
        m.idx = p.idx;
    }
}

void ImportedModel::draw(Rasterizer& r, const Mat4& root, int clip, float t, int stage, const DrawParams& base) const {
    drawBlend(r, root, -1, 0.f, clip, t, 1.f, stage, base);
}

void ImportedModel::drawBlend(Rasterizer& r, const Mat4& root, int fromClip, float fromT, int clip, float t, float w, int stage,
                              const DrawParams& base) const {
    static thread_local std::vector<Mat4> g;
    static thread_local std::vector<Mesh> meshes;
    if (w >= 1.f) pose(clip, t, g);
    else poseBlend(fromClip, fromT, clip, t, w, g);
    buildMeshes(g, stage, meshes);
    for (size_t i = 0; i < prims.size(); ++i) {
        if (meshes[i].idx.empty()) continue;
        const ImportPrim& p = prims[i];
        DrawParams d = base;
        d.model = root;
        d.tex = p.texture >= 0 ? &textures[p.texture] : nullptr;
        d.cull = !p.doubleSided && base.cull;
        d.alphaTest = p.alphaMask;
        if (p.emissive) d.dynamicLight = false;
        if (p.alphaBlend || p.alpha < 0.99f) {
            d.blend = Blend::Alpha;
            d.depthWrite = false;
        } else if (base.alpha < 0.99f) {  // whole-model fade keeps depth
            d.blend = Blend::Alpha;
        }
        r.draw(meshes[i], d);
    }
}

bool loadModel(const std::string& path, ImportedModel& out, std::string* err, const ImportOptions& opt) {
    out = ImportedModel{};
    out.source = path;
    std::string e = extOf(path);
    bool ok = false;
    if (e == "gltf" || e == "glb") ok = loadGLTF(path, out, err, opt);
    else if (e == "obj") ok = loadOBJ(path, out, err, opt);
    else if (err) *err = "unsupported format ." + e + " (use .glb, .gltf or .obj)";
    if (!ok) return false;
    out.rootFix = Mat4::scale({opt.scale, opt.scale, opt.scale});
    if (opt.faceMinusZ) out.rootFix = Mat4::rotateY(kPi) * out.rootFix;
    finishBounds(out);
    return true;
}

ModelBudget budgetFor(const std::string& kind) {
    ModelBudget b;
    std::string k = lower(kind);
    if (k == "hero") { b.maxTriangles = 4000; b.maxTextures = 4; b.maxJoints = 48; }
    else if (k == "creature") { b.maxTriangles = 3500; b.maxTextures = 3; b.maxJoints = 40; }
    else if (k == "boss") { b.maxTriangles = 8000; b.maxTextures = 6; b.maxJoints = 64; }
    else if (k == "enemy") { b.maxTriangles = 1500; b.maxTextures = 2; b.maxJoints = 24; b.maxTextureSize = 128; }
    else if (k == "prop") { b.maxTriangles = 800; b.maxTextures = 2; b.maxJoints = 8; b.maxTextureSize = 128; }
    return b;
}

std::vector<std::string> checkBudget(const ImportedModel& m, const ModelBudget& b) {
    std::vector<std::string> w;
    int tris = m.triangleCount();
    if (tris > b.maxTriangles)
        w.push_back("triangles: " + std::to_string(tris) + " (budget " + std::to_string(b.maxTriangles) + ")");
    if (int(m.textures.size()) > b.maxTextures)
        w.push_back("textures: " + std::to_string(m.textures.size()) + " (budget " + std::to_string(b.maxTextures) + ")");
    for (size_t i = 0; i < m.sourceTextureSize.size(); ++i)
        if (m.sourceTextureSize[i] > b.maxTextureSize)
            w.push_back("texture " + std::to_string(i) + " is " + std::to_string(m.sourceTextureSize[i]) +
                        " px; it was shrunk to fit (budget " + std::to_string(b.maxTextureSize) + " px)");
    if (int(m.joints.size()) > b.maxJoints)
        w.push_back("joints: " + std::to_string(m.joints.size()) + " (budget " + std::to_string(b.maxJoints) + ")");
    return w;
}

}  // namespace k64
