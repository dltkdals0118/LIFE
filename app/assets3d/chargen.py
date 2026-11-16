"""LIFE 캐릭터 3D 빌더 — Character.tsx 의 2D 스펙을 그대로 세운다.

작성: WACUS

레퍼런스는 손으로 그린 SVG(`app/src/Character.tsx`)다. 그 주석이 디자인 정본이고,
여기서 새로 디자인하지 않는다:

    4등신 · 턱이 좁은 얼굴 · 가는 팔다리
    의상 다섯: 목에 묶은 스카프 · 허리에 묶은 옷 · 손가락 없는 장갑
               · 걷어올린 바지 · 끈 부츠
    "이 다섯이 빠지면 그냥 티셔츠 입은 아이로 돌아간다."

왜 스크립트인가: 손으로 만든 .blend 는 **왜 그 치수인가**를 남기지 않는다.
SVG 좌표가 바뀌면 3D 를 다시 맞출 근거가 사라진다. 그래서 치수는 전부
아래 SVG 상수에서 나오고, .blend 와 .glb 는 이 파일의 **산물**이다.

좌표계 변환 — SVG 는 발바닥이 원점이고 위가 음수다. 블렌더는 위가 +Z 다:
    blender(x, y, z) = (svg_x * S, depth, -svg_y * S)
깊이(Y)는 SVG 에 없으므로 여기서 정한다(정면도만 있는 그림을 세우는 일이다).

실행:
    blender 안에서 —
        import sys, importlib; sys.path.insert(0, r"<이 폴더>")
        import chargen; importlib.reload(chargen); chargen.build()
"""

import math
import bpy
import bmesh
from mathutils import Vector, Matrix

# ── 축척 ────────────────────────────────────────────────────────────────
# SVG 전체 높이 ≒ 347 단위(머리칼 끝). S=0.004 면 1.39 m — 4등신 소년의
# 납득할 키다. 이걸 키우면 웹 쪽 카메라 거리도 같이 바뀐다.
S = 0.004


def P(x, y):
    """SVG 좌표 → 블렌더 (x, z). y 는 음수가 위다."""
    return (x * S, -y * S)


def Z(y):
    return -y * S


def X(x):
    return x * S


# ── SVG 스펙에서 읽은 치수 (Character.tsx) ──────────────────────────────
SOLE_Z = Z(0)          # 발바닥
BOOT_SHAFT_TOP = Z(-50)
BOOT_TOE_Z = Z(-23)
CUFF_Z = Z(-64)        # 걷어올린 바짓단
PANT_HEM = Z(-56)
PANT_LEG_TOP = Z(-128)
HIP_TOP = Z(-158)
SASH_TOP = Z(-156)     # 허리에 묶은 옷
SASH_BOT = Z(-141)
TUNIC_HEM = Z(-152)
SHOULDER_Z = Z(-224)
ARM_TOP_Z = Z(-196)
HAND_Z = Z(-142)
NECK_BOT = Z(-216)
NECK_TOP = Z(-238)
CHIN_Z = Z(-222)
HEAD_TOP = Z(-310)
HAIR_TOP = Z(-347)

HEAD_HW = X(34)        # 머리 반폭
SHOULDER_HW = X(33)
HAND_X = X(50)
LEG_X = X(17)          # 다리 중심 (바지 -31..-4 → 중심 17.5)
PANT_HW = X(13.5)

# 깊이 — SVG 에 없다. 여기서 정하는 값이고, 폭에 대한 비율로 둔다.
DEPTH_HEAD = 0.88
DEPTH_TORSO = 0.80
DEPTH_LIMB = 1.0


# ── 색 — SVG 그라디언트의 중간 스톱 ─────────────────────────────────────
def srgb(hexstr):
    """#rrggbb → 선형 RGBA. 블렌더 입력은 선형이라 변환 없이 넣으면 바래 보인다."""
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


PALETTE = {
    "skin":      ("#f3c49c", 0.55),
    "skin_dark": ("#e3ab7c", 0.55),
    "hair":      ("#6e442b", 0.65),
    "hair_lit":  ("#8a5a38", 0.65),
    "tunic":     ("#d5c8a8", 0.80),
    "scarf":     ("#e0a83b", 0.75),
    "sash":      ("#8d8255", 0.80),
    "pant":      ("#47586a", 0.80),
    "cuff":      ("#4a5c6d", 0.80),
    "boot":      ("#95633a", 0.60),
    "boot_sole": ("#cdc0a6", 0.70),
    "lace":      ("#e5d8bd", 0.70),
    "glove":     ("#4e3524", 0.65),
    "eye":       ("#3f8c69", 0.30),
    "eye_white": ("#fffdfa", 0.25),
    "pupil":     ("#15211b", 0.25),
    "brow":      ("#4e2f1e", 0.60),
    "mouth":     ("#8e5133", 0.55),
}


def material(key):
    name = "ch_" + key
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
    hexstr, rough = PALETTE[key]
    # 노드는 type 으로 찾는다 — 이름은 블렌더 언어 설정에 따라 번역된다.
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = srgb(hexstr)
    bsdf.inputs["Roughness"].default_value = rough
    # 뷰포트 색도 맞춰 둔다 — solid 셰이딩에서 형태를 볼 때 쓴다.
    mat.diffuse_color = srgb(hexstr)
    return mat


# ── 메시 헬퍼 ───────────────────────────────────────────────────────────
COLL = "Character"


def _collection():
    coll = bpy.data.collections.get(COLL)
    if coll is None:
        coll = bpy.data.collections.new(COLL)
        bpy.context.scene.collection.children.link(coll)
    return coll


def new_object(name, verts, faces, mat_key, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    if smooth:
        for poly in me.polygons:
            poly.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(material(mat_key))
    _collection().objects.link(ob)
    return ob


def loft(name, rings, mat_key, cap_start=True, cap_end=True, smooth=True):
    """같은 길이의 고리들을 순서대로 이어 통을 만든다.

    고리는 [(x,y,z), ...] 이고 모든 고리의 점 수가 같아야 한다.
    cap_* 가 True 면 양 끝을 n각형으로 막는다. 끝 고리가 한 점으로 모였으면
    (반지름 0) 막지 말고 False 로 둔다 — 겹친 점이 생긴다.
    """
    verts = [v for ring in rings for v in ring]
    n = len(rings[0])
    faces = []
    for i in range(len(rings) - 1):
        a, b = i * n, (i + 1) * n
        for j in range(n):
            k = (j + 1) % n
            faces.append((a + j, a + k, b + k, b + j))
    if cap_start:
        faces.append(tuple(range(n - 1, -1, -1)))
    if cap_end:
        base = (len(rings) - 1) * n
        faces.append(tuple(range(base, base + n)))
    return new_object(name, verts, faces, mat_key, smooth)


def ellipse_ring(cx, cy, cz, rx, ry, n=16, phase=0.0):
    """XY 평면의 수평 타원 고리. 캐릭터는 서 있으므로 단면은 수평이다."""
    out = []
    for j in range(n):
        a = phase + 2.0 * math.pi * j / n
        out.append((cx + rx * math.cos(a), cy + ry * math.sin(a), cz))
    return out


def profile_rings(axis_pts, widths, depths, n=16):
    """(x, z) 중심선과 폭·깊이 표로 수평 단면을 쌓는다.

    axis_pts: [(cx, cy, cz), ...] 아래→위
    widths/depths: 각 점의 반지름
    """
    return [ellipse_ring(p[0], p[1], p[2], w, d, n)
            for p, w, d in zip(axis_pts, widths, depths)]


def _frames(path):
    """경로 각 점의 (접선, 좌, 상) 프레임. 팔·다리처럼 기울어진 통에 쓴다."""
    out = []
    for i, p in enumerate(path):
        p = Vector(p)
        nxt = Vector(path[min(i + 1, len(path) - 1)])
        prv = Vector(path[max(i - 1, 0)])
        t = (nxt - prv)
        if t.length < 1e-9:
            t = Vector((0, 0, 1))
        t.normalize()
        up = Vector((0, 0, 1))
        if abs(t.dot(up)) > 0.999:
            up = Vector((0, 1, 0))
        side = t.cross(up).normalized()
        up2 = side.cross(t).normalized()
        out.append((p, side, up2))
    return out


def tube(name, path, radii, mat_key, n=10, cap_start=True, cap_end=True,
         squash=1.0, smooth=True):
    """기울어진 경로를 따라가는 통. 팔·다리·스카프 자락."""
    rings = []
    for (p, side, up), r in zip(_frames(path), radii):
        ring = []
        for j in range(n):
            a = 2.0 * math.pi * j / n
            ring.append(tuple(p + side * (r * math.cos(a))
                              + up * (r * squash * math.sin(a))))
        rings.append(ring)
    return loft(name, rings, mat_key, cap_start, cap_end, smooth)


def box(name, cx, cy, cz, hx, hy, hz, mat_key, smooth=False):
    v = [(cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
         (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
         (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
         (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz)]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
         (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return new_object(name, v, f, mat_key, smooth)


def sphere(name, cx, cy, cz, rx, ry, rz, mat_key, seg=16, ring=8, smooth=True):
    rings = []
    for i in range(1, ring):
        t = math.pi * i / ring          # 0=위
        rr = math.sin(t)
        rings.append(ellipse_ring(cx, cy, cz + rz * math.cos(t),
                                  rx * rr, ry * rr, seg))
    ob = loft(name, rings, mat_key, cap_start=False, cap_end=False, smooth=smooth)
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    top = bm.verts.new((cx, cy, cz + rz))
    bot = bm.verts.new((cx, cy, cz - rz))
    bm.verts.ensure_lookup_table()
    # loft 는 아래→위로 쌓으므로 첫 고리가 아래(t 가 큰 쪽)다.
    first = [bm.verts[i] for i in range(seg)]
    last = [bm.verts[len(bm.verts) - 2 - seg + i] for i in range(seg)]
    for j in range(seg):
        bm.faces.new((first[j], first[(j + 1) % seg], bot))
        bm.faces.new((last[(j + 1) % seg], last[j], top))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for poly in me.polygons:
            poly.use_smooth = True
    return ob


def mirror(ob, use_bisect=False):
    """X 미러 모디파이어. 좌우를 따로 만들지 않는다 — 스펙이 좌우 대칭이다."""
    m = ob.modifiers.new("Mirror", "MIRROR")
    m.use_axis[0] = True
    m.use_bisect_axis[0] = use_bisect
    return m


def smoothed(ob, levels=1, render=2):
    m = ob.modifiers.new("Subdiv", "SUBSURF")
    m.levels = levels
    m.render_levels = render
    return m


# ── 머리 ────────────────────────────────────────────────────────────────
# 턱이 좁고 두개골이 넓다. 아래(턱)→위(정수리) 로 폭 배율을 표로 둔다.
# 둥근 공을 쓰면 "티셔츠 입은 아이" 로 돌아간다 — 스펙이 금지한 얼굴이다.
HEAD_PROFILE = [
    (0.00, 0.13), (0.07, 0.36), (0.16, 0.57), (0.27, 0.77),
    (0.40, 0.91), (0.53, 0.98), (0.66, 1.00), (0.78, 0.96),
    (0.88, 0.85), (0.95, 0.63), (1.00, 0.22),
]


def _lerp_table(table, t):
    for i in range(len(table) - 1):
        t0, v0 = table[i]
        t1, v1 = table[i + 1]
        if t0 <= t <= t1:
            k = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
            return v0 + (v1 - v0) * k
    return table[-1][1]


def head_radius(z):
    """그 높이에서의 머리 반폭. 눈·귀·머리칼을 표면에 붙일 때 쓴다."""
    t = (z - CHIN_Z) / (HEAD_TOP - CHIN_Z)
    t = max(0.0, min(1.0, t))
    return HEAD_HW * _lerp_table(HEAD_PROFILE, t)


def build_head():
    pts, ws, ds = [], [], []
    for i in range(len(HEAD_PROFILE)):
        t = HEAD_PROFILE[i][0]
        z = CHIN_Z + (HEAD_TOP - CHIN_Z) * t
        w = HEAD_HW * HEAD_PROFILE[i][1]
        pts.append((0.0, 0.0, z))
        ws.append(w)
        ds.append(w * DEPTH_HEAD)
    rings = profile_rings(pts, ws, ds, n=20)
    ob = loft("head", rings, "skin", cap_start=True, cap_end=True)
    smoothed(ob, 1, 2)
    return ob


def tilt(ob, pivot, angle_y):
    """정점을 피벗 기준으로 기울인다.

    `ob.rotation_euler` 를 쓰면 안 된다 — 오브젝트 원점은 발밑(0,0,0)이라
    머리 옆의 귀가 통째로 날아간다. 실제로 그렇게 떠 있었다.
    """
    m = Matrix.Rotation(angle_y, 4, "Y")
    pv = Vector(pivot)
    for v in ob.data.vertices:
        v.co = pv + m @ (v.co - pv)
    return ob


def build_ears():
    """귀는 크게 뻗는다(스펙). 오른쪽만 만들고 미러로 왼쪽을 낸다."""
    z = Z(-256)
    r = head_radius(z)
    cx = r * 0.93
    ob = sphere("ear", cx, X(1.0), z, X(10), X(4.5), X(16),
                "skin_dark", seg=10, ring=6)
    tilt(ob, (cx, 0.0, z), math.radians(-14))
    mirror(ob)
    smoothed(ob, 1, 2)
    return ob


def build_hair():
    """머리칼 — 덩어리 + 이마 앞머리 + 뒤로 눕는 결 + 구레나룻.

    세 번 틀렸고 원인이 다 달랐다:
      ① 갈래를 수직으로 세웠다 → 왕관
      ② 정수리에서 방사로 뻗었다 → 모히칸
      ③ 덩어리를 **수평 고리**로 쌓았다 → 고리가 머리를 한 바퀴 두르니
         앞면까지 덮여 **얼굴이 사라졌다.** 헬멧을 쓴 그림이 나온다.

    ③ 이 핵심이다. 머리칼의 밑단(헤어라인)은 수평선이 아니다 —
    **앞은 눈썹 위, 옆은 귀 앞, 뒤는 목덜미**로 내려온다. 그래서 고리를
    쌓지 않고, 각도마다 밑단 높이를 따로 주고 거기서 정수리까지 기둥을 세운다.
    """
    obs = []
    n, steps = 24, 8
    z_top = Z(-324)
    z_front, z_side, z_back = Z(-296), Z(-274), Z(-250)
    rings = []
    for i in range(steps):
        t = i / (steps - 1)              # 0 = 밑단, 1 = 정수리
        ring = []
        for j in range(n):
            a = 2.0 * math.pi * j / n
            f = (math.sin(a) + 1.0) * 0.5    # 0 = 앞(-Y), 1 = 뒤(+Y)
            if f < 0.5:
                zb = z_front + (z_side - z_front) * (f / 0.5)
            else:
                zb = z_side + (z_back - z_side) * ((f - 0.5) / 0.5)
            z = zb + (z_top - zb) * t
            r = head_radius(min(z, HEAD_TOP)) + X(3.0) + X(4.0) * t
            if t > 0.86:
                r *= (1.0 - (t - 0.86) / 0.14) * 0.78 + 0.10
            ring.append((r * math.cos(a),
                         r * DEPTH_HEAD * 1.06 * math.sin(a) + X(3.0) * t,
                         z))
        rings.append(ring)
    mass = loft("hair_mass", rings, "hair", cap_start=False, cap_end=True)
    smoothed(mass, 1, 2)
    obs.append(mass)

    # 이마 앞머리 — 헤어라인에서 눈썹 선까지만 내려온다. 더 내리면 눈을 덮는다.
    for i, (sx, lean, ln, th) in enumerate([
            (-27, -40, 8, 6.0), (-14, -18, 12, 7.0), (-1, 4, 13, 7.2),
            (12, 26, 11, 6.4), (25, 46, 8, 5.4)]):
        z_s = Z(-298)
        x0 = X(sx)
        y0 = -head_radius(z_s) * DEPTH_HEAD * 0.86
        dz = -X(ln)
        x1 = x0 + math.tan(math.radians(lean)) * abs(dz)
        path = [(x0 * 0.85, y0 * 0.45, z_s + X(9)),
                (x0, y0 - X(2.5), z_s),
                (x1, y0 - X(3.5), z_s + dz)]
        f = tube("hair_fringe_%d" % i, path, [X(th), X(th * 0.95), X(th * 0.22)],
                 "hair", n=8)
        smoothed(f, 1, 2)
        obs.append(f)

    # 결 — 덩어리 표면을 따라 뒤로 눕는다. 끝이 올라가면 다시 뿔이 된다.
    for i, (sx, sz, yaw, ln, th) in enumerate([
            (-22, -308, -38, 19, 8.5), (-7, -315, -12, 21, 9.0),
            (9, -314, 16, 20, 8.5), (23, -305, 44, 17, 7.5)]):
        x0, z_0 = P(sx, sz)
        L = X(ln)
        ry = math.radians(yaw)
        tipx = x0 + math.sin(ry) * L * 0.75
        tipy = X(8) + L * 0.85
        tipz = z_0 - L * 0.20
        path = [(x0, X(3), z_0),
                ((x0 + tipx) * 0.5, X(4) + tipy * 0.45, z_0 + X(1.5)),
                (tipx, tipy, tipz)]
        t = tube("hair_lock_%d" % i, path, [X(th), X(th * 0.85), X(th * 0.30)],
                 "hair_lit" if i % 2 else "hair", n=8)
        smoothed(t, 1, 2)
        obs.append(t)

    # 구레나룻 — 귀 앞으로 내려오는 짧은 가닥
    for i, sgn in enumerate((-1, 1)):
        x0 = sgn * head_radius(Z(-280)) * 0.96
        path = [(x0, -X(3), Z(-286)), (x0 * 1.02, -X(5), Z(-272)),
                (x0 * 0.96, -X(5), Z(-263))]
        t = tube("hair_side_%d" % i, path, [X(6.5), X(5.0), X(1.5)], "hair", n=6)
        smoothed(t, 1, 2)
        obs.append(t)
    return obs


# ── 목 · 스카프 ─────────────────────────────────────────────────────────
def build_neck():
    pts = [(0, 0, NECK_BOT - X(6)), (0, 0, NECK_TOP)]
    ws = [X(10), X(9)]
    ob = loft("neck", profile_rings(pts, ws, [w * 0.9 for w in ws], n=12),
              "skin_dark", cap_start=True, cap_end=True)
    smoothed(ob, 1, 2)
    return ob


def build_scarf():
    """목에 묶은 스카프 — 의상 다섯 중 하나.

    띠만 두르면 금목걸이로 읽힌다. **매듭과 가슴 위로 늘어진 자락**이 있어야
    "묶었다" 가 보인다.
    """
    obs = []
    rows = [(-216, 16.0), (-226, 16.5), (-236, 13.5)]
    pts = [(0.0, 0.0, Z(y)) for y, _ in rows]
    ws = [X(w) for _, w in rows]
    band = loft("scarf_band", profile_rings(pts, ws, [w * 0.95 for w in ws], n=14),
                "scarf", cap_start=True, cap_end=True)
    smoothed(band, 1, 2)
    obs.append(band)

    knot = sphere("scarf_knot", X(0), -X(15), Z(-214), X(10), X(8), X(8),
                  "scarf", seg=12, ring=6)
    smoothed(knot, 1, 2)
    obs.append(knot)

    for i, (sx, ex, ez, w) in enumerate([(-5, -12, -196, 5.5), (6, 11, -199, 4.8)]):
        x0, z0 = P(sx, -212)
        x1, z1 = P(ex, ez)
        path = [(x0, -X(18), z0),
                ((x0 + x1) * 0.5, -X(26), (z0 + z1) * 0.5),
                (x1, -X(28), z1)]
        t = tube("scarf_tail_%d" % i, path, [X(w), X(w * 0.9), X(w * 0.5)],
                 "scarf", n=8, squash=0.5)
        smoothed(t, 1, 2)
        obs.append(t)
    return obs


# ── 윗옷 · 허리에 묶은 옷 ───────────────────────────────────────────────
def build_tunic():
    obs = []
    rows = [(-152, 37), (-170, 34.5), (-192, 33), (-212, 33.5), (-224, 31)]
    pts = [(0.0, 0.0, Z(y)) for y, _ in rows]
    ws = [X(w) for _, w in rows]
    ob = loft("tunic", profile_rings(pts, ws, [w * DEPTH_TORSO for w in ws], n=18),
              "tunic", cap_start=True, cap_end=True)
    smoothed(ob, 1, 2)
    obs.append(ob)

    # 반소매 — 공을 얹으면 퍼프소매가 된다. 어깨에서 팔로 좁아지는 통으로 만든다.
    sleeve_rows = [(-218, 30, 17), (-206, 40, 16), (-192, 46, 13), (-186, 47, 12)]
    rings = []
    for y, cx, r in sleeve_rows:
        rings.append(ellipse_ring(X(cx), 0.0, Z(y), X(r), X(r) * 0.95, 12))
    sleeve = loft("sleeve", rings, "tunic", cap_start=True, cap_end=True)
    mirror(sleeve)
    smoothed(sleeve, 1, 2)
    obs.append(sleeve)
    return obs


def build_sash():
    """허리에 묶은 옷 — 이 캐릭터의 가장 큰 표식.

    자락이 어두우면 바지에 먹혀 매듭만 뜬다(SVG 주석). 밝은 색 그대로,
    바지 앞으로 띄우고, 무릎 가까이까지 길게 내린다.
    """
    obs = []
    rows = [(-137, 37.5), (-148, 38.5), (-159, 36.5)]
    pts = [(0.0, 0.0, Z(y)) for y, _ in rows]
    ws = [X(w) for _, w in rows]
    band = loft("sash_band", profile_rings(pts, ws, [w * DEPTH_TORSO for w in ws], n=18),
                "sash", cap_start=True, cap_end=True)
    smoothed(band, 1, 2)
    obs.append(band)

    knot = sphere("sash_knot", X(-7), -X(32), Z(-148), X(15), X(10), X(11),
                  "sash", seg=12, ring=6)
    smoothed(knot, 1, 2)
    obs.append(knot)

    tails = [(-18, -142, -30, -100, 11.0), (-4, -141, -7, -92, 9.0)]
    for i, (sx, sy, ex, ey, w) in enumerate(tails):
        x0, z0 = P(sx, sy)
        x1, z1 = P(ex, ey)
        path = [(x0, -X(31), z0),
                ((x0 + x1) * 0.5 - X(3), -X(36), (z0 + z1) * 0.5),
                (x1, -X(35), z1)]
        t = tube("sash_tail_%d" % i, path, [X(w), X(w * 0.9), X(w * 0.5)],
                 "sash", n=8, squash=0.42)
        smoothed(t, 1, 2)
        obs.append(t)
    return obs


# ── 팔 · 손가락 없는 장갑 ───────────────────────────────────────────────
def build_arms():
    """팔은 허벅지 중간까지 내려온다. 짧으면 장갑이 허리 옷에 먹힌다."""
    path = [(X(45), 0.0, Z(-196)),
            (X(49), -X(2), Z(-170)),
            (X(52), -X(3), Z(-144)),
            (X(53), -X(3), Z(-128))]
    ob = tube("arm", path, [X(7.5), X(6.6), X(6.0), X(5.6)], "skin", n=10)
    mirror(ob)
    smoothed(ob, 1, 2)
    return [ob]


def build_hands():
    """손가락 없는 장갑 — 손가락이 보여야 이 의상으로 읽힌다(SVG 주석)."""
    obs = []
    glove = sphere("glove", X(53), -X(1), Z(-124), X(9.5), X(7.5), X(12),
                   "glove", seg=12, ring=6)
    mirror(glove)
    smoothed(glove, 1, 2)
    obs.append(glove)

    for i, (dx, ln, r) in enumerate([(-6.5, 15, 2.7), (-1.5, 17, 2.7),
                                     (3.5, 15, 2.6), (8.0, 11, 2.3)]):
        x = X(53 + dx)
        z0 = Z(-116)
        z1 = Z(-116 + ln)
        path = [(x, -X(1), z0), (x, -X(3), z1 + X(1))]
        f = tube("finger_%d" % i, path, [X(r), X(r * 0.8)],
                 "skin" if i in (1, 2) else "skin_dark", n=6)
        mirror(f)
        obs.append(f)
    return obs


# ── 바지 · 걷어올린 바짓단 ──────────────────────────────────────────────
def build_pants():
    """통이 넓고 발목에서 접힌다(SVG). 좁게 만들면 청바지가 된다."""
    obs = []
    rows = [(-120, 32), (-140, 34.5), (-158, 33)]
    pts = [(0.0, 0.0, Z(y)) for y, _ in rows]
    ws = [X(w) for _, w in rows]
    hip = loft("hip", profile_rings(pts, ws, [w * DEPTH_TORSO for w in ws], n=18),
               "pant", cap_start=True, cap_end=True)
    smoothed(hip, 1, 2)
    obs.append(hip)

    leg_rows = [(-58, 16.0), (-78, 17.5), (-100, 18.5), (-124, 19.0)]
    pts = [(LEG_X, 0.0, Z(y)) for y, _ in leg_rows]
    ws = [X(w) for _, w in leg_rows]
    leg = loft("pant_leg", profile_rings(pts, ws, [w * 0.92 for w in ws], n=12),
               "pant", cap_start=True, cap_end=True)
    mirror(leg)
    smoothed(leg, 1, 2)
    obs.append(leg)

    # 걷어올린 바짓단 — 접혀서 더 두껍다
    cuff_rows = [(-54, 18.0), (-62, 19.5), (-70, 18.0)]
    pts = [(LEG_X, 0.0, Z(y)) for y, _ in cuff_rows]
    ws = [X(w) for _, w in cuff_rows]
    cuff = loft("pant_cuff", profile_rings(pts, ws, [w * 0.92 for w in ws], n=12),
                "cuff", cap_start=True, cap_end=True)
    mirror(cuff)
    smoothed(cuff, 1, 2)
    obs.append(cuff)
    return obs


# ── 끈 부츠 ─────────────────────────────────────────────────────────────
def build_boots():
    """SVG 에서 발끝이 x 로 뻗는 건 정면도의 관례다. 3D 에서는 앞(-Y)으로 뻗는다."""
    obs = []
    shaft_rows = [(-14, 13.5), (-30, 13.5), (-44, 13.0), (-52, 12.0)]
    pts = [(LEG_X, 0.0, Z(y)) for y, _ in shaft_rows]
    ws = [X(w) for _, w in shaft_rows]
    shaft = loft("boot_shaft", profile_rings(pts, ws, [w * 0.95 for w in ws], n=12),
                 "boot", cap_start=True, cap_end=True)
    mirror(shaft)
    smoothed(shaft, 1, 2)
    obs.append(shaft)

    # 발 — 앞코가 살짝 들린다
    foot_rows = [(X(9), X(12), X(11)), (-X(6), X(13), X(12)),
                 (-X(20), X(12), X(10)), (-X(30), X(9), X(8))]
    # 수평이 아니라 앞뒤로 쌓은 단면이라 ellipse_ring 을 쓰지 않고 직접 만든다
    foot_rings = []
    for i, (y, hw, hz) in enumerate(foot_rows):
        lift = X(1.2) * i
        ring = []
        for j in range(12):
            a = 2.0 * math.pi * j / 12
            ring.append((LEG_X + hw * math.cos(a), y,
                         Z(-16) + lift + hz * math.sin(a)))
        foot_rings.append(ring)
    foot = loft("boot_foot", foot_rings, "boot", cap_start=True, cap_end=True)
    mirror(foot)
    smoothed(foot, 1, 2)
    obs.append(foot)

    sole = box("boot_sole", LEG_X, -X(9), Z(-2.5), X(11.0), X(17), X(2.5),
               "boot_sole", smooth=False)
    mirror(sole)
    obs.append(sole)

    # 끈 — 세 줄. 이것이 "끈 부츠" 로 읽히게 하는 유일한 요소다.
    for i, y in enumerate((-30, -37, -44)):
        z = Z(y)
        path = [(LEG_X - X(10), -X(9), z), (LEG_X, -X(13), z + X(1.5)),
                (LEG_X + X(10), -X(9), z)]
        lace = tube("boot_lace_%d" % i, path, [X(1.6), X(1.8), X(1.6)],
                    "lace", n=6)
        mirror(lace)
        obs.append(lace)
    return obs


# ── 얼굴 ────────────────────────────────────────────────────────────────
def face_surface_y(x, z):
    """그 (x, z) 에서 머리 앞면의 Y. 눈·코·입을 표면에 맞춰 앉힌다."""
    rx = head_radius(z)
    ry = rx * DEPTH_HEAD
    k = min(1.0, abs(x) / rx) if rx > 1e-9 else 1.0
    return -ry * math.sqrt(max(0.0, 1.0 - k * k))


def build_face():
    obs = []
    ex, ez = X(16.0), Z(-272)
    surf = face_surface_y(ex, ez)

    white = sphere("eye_white", ex, surf + X(4.5), ez, X(13.0), X(5.5), X(14.5),
                   "eye_white", seg=12, ring=6)
    mirror(white)
    smoothed(white, 1, 2)
    obs.append(white)

    iris = sphere("iris", ex + X(1.5), surf - X(1.0), ez + X(1.0),
                  X(8.4), X(3.2), X(8.4), "eye", seg=10, ring=5)
    mirror(iris)
    obs.append(iris)

    pupil = sphere("pupil", ex + X(1.5), surf - X(1.8), ez + X(1.0),
                   X(3.6), X(2.0), X(3.6), "pupil", seg=8, ring=4)
    mirror(pupil)
    obs.append(pupil)

    # 눈썹 — 가늘게 호를 그린다
    bz = Z(-286)
    bs = face_surface_y(X(16), bz)
    brow_path = [(X(7), bs + X(1.5), bz - X(1.0)),
                 (X(16), bs + X(0.5), bz + X(2.0)),
                 (X(25), bs + X(2.0), bz + X(1.0))]
    brow = tube("brow", brow_path, [X(1.5), X(1.8), X(1.4)], "brow", n=6)
    mirror(brow)
    obs.append(brow)

    # 코 — 작게 돌출
    nz = Z(-257)
    ns = face_surface_y(0.0, nz)
    nose = sphere("nose", X(1), ns - X(2.5), nz, X(4.2), X(4.4), X(5.4),
                  "skin_dark", seg=8, ring=5)
    smoothed(nose, 1, 2)
    obs.append(nose)

    # 입 — 살짝 올라간 호
    mz = Z(-240)
    ms = face_surface_y(0.0, mz)
    mouth_path = [(X(-8), ms + X(1.0), mz + X(1.0)),
                  (X(0), ms - X(0.5), mz - X(1.5)),
                  (X(9), ms + X(1.0), mz + X(1.5))]
    mouth = tube("mouth", mouth_path, [X(1.3), X(1.8), X(1.2)], "mouth", n=6)
    obs.append(mouth)
    return obs


# ── 장면 ────────────────────────────────────────────────────────────────
def clear():
    """이전 빌드 결과만 지운다. 사람이 둔 다른 오브젝트는 건드리지 않는다."""
    coll = bpy.data.collections.get(COLL)
    if coll is not None:
        for ob in list(coll.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
    for name in ("Cube",):          # 기본 시작 파일의 큐브
        ob = bpy.data.objects.get(name)
        if ob is not None and ob.type == "MESH":
            bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)


def setup_scene():
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.render.resolution_x = 1080
    sc.render.resolution_y = 1350
    # 월드 — 밋밋한 회색이면 형태가 안 보인다. 약한 하늘빛을 깐다.
    world = sc.world or bpy.data.worlds.new("World")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.08, 0.10, 0.14, 1.0)
    bg.inputs["Strength"].default_value = 1.0


def build(parts=None):
    clear()
    setup_scene()
    made = []
    made.append(build_head())
    made.append(build_ears())
    made += build_hair()
    made.append(build_neck())
    made += build_scarf()
    made += build_tunic()
    made += build_sash()
    made += build_arms()
    made += build_hands()
    made += build_pants()
    made += build_boots()
    made += build_face()
    print("built %d objects" % len(made))
    print("height: %.3f m (sole -> hair top)" % HAIR_TOP)
    return made
